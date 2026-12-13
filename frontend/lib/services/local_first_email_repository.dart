import 'package:flutter/foundation.dart';

import '../dto/ai_mode_dto.dart';
import '../dto/auth_flow_dto.dart';
import '../dto/auth_status_dto.dart';
import '../dto/email_state_dto.dart';
import '../dto/full_email_dto.dart';
import '../dto/gmail_sync_dto.dart';
import '../dto/monitor_check_dto.dart';
import '../dto/pending_action_dto.dart';
import '../dto/reminder_dto.dart';
import '../dto/reply_dto.dart';
import '../dto/system_status_dto.dart';
import '../dto/upcoming_deadline_dto.dart';
import '../models/agent_analysis.dart';
import '../models/email.dart';
import '../models/notification_event.dart';
import '../models/reminder.dart';
import 'api_client.dart';
import 'email_repository.dart';
import 'local/delivery_sync_service.dart';
import 'local/email_local_store.dart';

/// Wraps another [EmailRepository] so the device keeps its own copy of every
/// email it has seen (Phase 20, local-first — see docs/LOCAL_FIRST.md).
///
/// Phase 1 behaviour, deliberately conservative: the network stays the source
/// of truth and every successful response is written through to
/// [EmailLocalStore]. The cache is read only when the network **fails**, which
/// turns "no signal" from an error screen into the inbox you had a moment ago.
/// Nothing about the app's online behaviour changes, so this is safe to ship on
/// its own.
///
/// Phase 2 flips the direction: once the backend exposes a delivery cursor, the
/// local store becomes authoritative and the network becomes the thing that
/// tops it up.
///
/// Failures are never swallowed into an empty list. If the network fails and
/// the cache is empty the original error is rethrown — an empty inbox and an
/// unreachable backend must not look the same to the user.
class LocalFirstEmailRepository implements EmailRepository {
  LocalFirstEmailRepository({
    required EmailRepository inner,
    EmailLocalStore? store,
    ApiClient? client,
    DeliverySyncService? deliverySync,
  })  : _inner = inner,
        _store = store ?? EmailLocalStore() {
    // The sync service MUST share this repository's store, or the drained
    // deliveries would land in a different database than the one the fallback
    // reads from.
    _deliverySync = deliverySync ??
        (client == null
            ? null
            : DeliverySyncService(client: client, store: _store));
  }

  final EmailRepository _inner;
  final EmailLocalStore _store;
  final _mailOperations = <Future<Object?>>{};
  Future<int>? _resetInFlight;

  /// Null when no [ApiClient] was supplied (tests, mock wiring) — the cache
  /// still works, it just never receives outbox deliveries.
  late final DeliverySyncService? _deliverySync;

  /// Exposed so callers can reach the same cache.
  EmailLocalStore get store => _store;

  /// Drains the backend outbox into the local corpus. Best-effort and silent:
  /// it runs on every list refresh, so a failure here must not turn a working
  /// online refresh into an error. [DeliverySyncService.sync] never throws and
  /// leaves its cursor untouched on failure, so the rows arrive next time.
  Future<void> _drain() async {
    final sync = _deliverySync;
    if (sync == null) return;
    await sync.sync();
  }

  // ------------------------------------------------------- cached reads

  Future<List<Email>> _fetchWithConcurrentDrain(
    Future<List<Email>> Function() fetchRemote,
    Future<List<Email>> Function() readLocal,
  ) => _trackMailOperation(() => _fetchAndCache(fetchRemote, readLocal));

  Future<T> _trackMailOperation<T>(Future<T> Function() run) async {
    final reset = _resetInFlight;
    if (reset != null) await reset;
    final operation = run();
    _mailOperations.add(operation);
    try {
      return await operation;
    } finally {
      _mailOperations.remove(operation);
    }
  }

  Future<List<Email>> _fetchAndCache(
    Future<List<Email>> Function() fetchRemote,
    Future<List<Email>> Function() readLocal,
  ) async {
    // Pick up outbox deliveries in parallel with the authoritative list
    // request so we do not pay two sequential network round-trips.
    final drainFuture = _drain();
    try {
      final fresh = await fetchRemote();
      await drainFuture;
      await _store.upsertAll(fresh);
      return fresh;
    } catch (e) {
      await drainFuture;
      return _fallback(e, readLocal);
    }
  }

  @override
  Future<int> resetMail() => _resetInFlight ??= _clearMail().whenComplete(() {
    _resetInFlight = null;
  });

  Future<int> _clearMail() async {
    for (final operation in _mailOperations.toList()) {
      try {
        await operation;
      } catch (_) {
        // Failed reads have no cache writes left to wait for.
      }
    }
    final deleted = await _inner.resetMail();
    if (!kIsWeb) await _store.wipe();
    return deleted;
  }

  @override
  Future<List<Email>> getEmails({
    String? priority,
    String? category,
    bool? actionRequired,
    bool? viewed,
    bool? completed,
    bool? active,
    int limit = 100,
  }) {
    return _fetchWithConcurrentDrain(
      () => _inner.getEmails(
        priority: priority,
        category: category,
        actionRequired: actionRequired,
        viewed: viewed,
        completed: completed,
        active: active,
        limit: limit,
      ),
      () => _store.query(
        priority: priority,
        category: category,
        actionRequired: actionRequired,
        viewed: viewed,
        completed: completed,
        active: active,
        limit: limit,
      ),
    );
  }

  @override
  Future<Email?> getEmailById(String id) => _trackMailOperation(() async {
    try {
      final fresh = await _inner.getEmailById(id);
      if (fresh != null) await _store.upsert(fresh);
      return fresh;
    } catch (e) {
      final cached = await _store.byId(id);
      if (cached != null) {
        debugPrint('[LocalFirst] getEmailById($id) served from cache: $e');
        return cached;
      }
      rethrow;
    }
  });

  @override
  Future<List<Email>> getNeedsAttentionEmails() {
    return _fetchWithConcurrentDrain(
      () => _inner.getNeedsAttentionEmails(),
      () => _store.query(active: true),
    );
  }

  @override
  Future<List<Email>> getDeadlineEmails({int? withinHours}) => _trackMailOperation(() async {
    try {
      final fresh = await _inner.getDeadlineEmails(withinHours: withinHours);
      await _store.upsertAll(fresh);
      return fresh;
    } catch (e) {
      return _fallback(e, () => _store.withDeadlines(withinHours: withinHours));
    }
  });

  // ------------------------------------------------- write-through writes

  @override
  Future<Email> markEmailViewed(String emailId) =>
      _writeThrough(() => _inner.markEmailViewed(emailId));

  @override
  Future<Email> markEmailComplete(String emailId) =>
      _writeThrough(() => _inner.markEmailComplete(emailId));

  @override
  Future<Email> reopenEmail(String emailId) =>
      _writeThrough(() => _inner.reopenEmail(emailId));

  @override
  Future<Email> snoozeEmail(String emailId, DateTime until) =>
      _writeThrough(() => _inner.snoozeEmail(emailId, until));

  @override
  Future<Email> clearSnooze(String emailId) =>
      _writeThrough(() => _inner.clearSnooze(emailId));

  @override
  Future<Email> completeAction(String emailId, String actionRef) =>
      _writeThrough(() => _inner.completeAction(emailId, actionRef));

  @override
  Future<Email> dismissAction(String emailId, String actionRef) =>
      _writeThrough(() => _inner.dismissAction(emailId, actionRef));

  @override
  Future<Email> submitClassificationFeedback(
    String emailId,
    PrimaryCategory category,
  ) =>
      _writeThrough(
          () => _inner.submitClassificationFeedback(emailId, category));

  @override
  Future<int> clearAcknowledged() async {
    final n = await _inner.clearAcknowledged();
    // This resolves an unbounded set server-side, so the cheapest correct
    // thing is to let the next refresh rewrite the rows rather than guess
    // which ones changed here.
    return n;
  }

  @override
  @override
  Future<Email> dismissDeadline(String emailId) =>
      _writeThrough(() => _inner.dismissDeadline(emailId));

  @override
  Future<int> clearExpiredDeadlines({bool evenIfUnread = true}) async {
    final n = await _inner.clearExpiredDeadlines(evenIfUnread: evenIfUnread);
    return n;
  }

  /// Logout must not leave one user's mail readable to the next person who
  /// opens the app on a shared device.
  @override
  Future<void> logout({String? fcmToken}) async {
    try {
      await _inner.logout(fcmToken: fcmToken);
    } finally {
      await _store.wipe();
    }
  }

  @override
  Future<void> disconnectGmail() async {
    try {
      await _inner.disconnectGmail();
    } finally {
      await _store.wipe();
    }
  }

  // ------------------------------------------------------- pass-through

  @override
  Future<GoogleAuthStartDto> startGoogleAuth() => _inner.startGoogleAuth();

  @override
  Future<GoogleSessionDto> exchangeSession(String code, {String? state}) =>
      _inner.exchangeSession(code, state: state);

  @override
  Future<GoogleSessionDto?> pollGoogleSession(String flowId) =>
      _inner.pollGoogleSession(flowId);

  @override
  Future<AuthMeDto> getCurrentUser() => _inner.getCurrentUser();

  @override
  Future<void> registerDevice({
    required String fcmToken,
    String platform = 'android',
    String? deviceLabel,
    String? appVersion,
    String? previousToken,
  }) =>
      _inner.registerDevice(
        fcmToken: fcmToken,
        platform: platform,
        deviceLabel: deviceLabel,
        appVersion: appVersion,
        previousToken: previousToken,
      );

  @override
  Future<void> unregisterDevice(String fcmToken) =>
      _inner.unregisterDevice(fcmToken);

  @override
  Future<SystemStatusDto> getSystemStatus() => _inner.getSystemStatus();

  @override
  Future<AiModeDto> getAiMode() => _inner.getAiMode();

  @override
  Future<AiModeDto> setAiMode(String mode) => _inner.setAiMode(mode);

  @override
  Future<AuthStatusDto> getAuthStatus() => _inner.getAuthStatus();

  @override
  Future<GmailSyncResultDto> syncGmail() => _inner.syncGmail();

  @override
  Future<GmailSyncStatusDto> getGmailSyncStatus() =>
      _inner.getGmailSyncStatus();

  @override
  Future<EmailStateDetailOutDto?> getEmailDetailDto(String id) =>
      _inner.getEmailDetailDto(id);

  @override
  Future<List<ProcessingRunDto>> getEmailProcessingRuns(String id) =>
      _inner.getEmailProcessingRuns(id);

  /// Never cached: the body is fetched live from Gmail and deliberately not
  /// persisted anywhere — not on the server, and not here either.
  @override
  Future<FullEmailDto> getFullEmail(String emailId) =>
      _inner.getFullEmail(emailId);

  @override
  Future<ReplySuggestionsDto> getReplySuggestions(String emailId) =>
      _inner.getReplySuggestions(emailId);

  @override
  Future<ReplySendResultDto> sendReply(String emailId, String body) =>
      _inner.sendReply(emailId, body);

  @override
  Future<List<PendingActionDto>> getPendingActions({int limit = 100}) =>
      _inner.getPendingActions(limit: limit);

  @override
  Future<List<UpcomingDeadlineDto>> getUpcomingDeadlinesDto({
    int? withinHours,
    int limit = 100,
  }) =>
      _inner.getUpcomingDeadlinesDto(withinHours: withinHours, limit: limit);

  @override
  Future<List<ReminderItem>> getReminders({String? status}) =>
      _inner.getReminders(status: status);

  @override
  Future<List<ReminderOutDto>> getEmailReminders(String emailId) =>
      _inner.getEmailReminders(emailId);

  @override
  Future<ReminderItem> createReminder({
    required String emailId,
    required DateTime reminderAt,
    String? actionRef,
    String? note,
    ReminderType type = ReminderType.userScheduled,
  }) =>
      _inner.createReminder(
        emailId: emailId,
        reminderAt: reminderAt,
        actionRef: actionRef,
        note: note,
        type: type,
      );

  @override
  Future<void> cancelReminder(String emailId, int reminderId) =>
      _inner.cancelReminder(emailId, reminderId);

  @override
  Future<List<NotificationEvent>> getNotifications({
    bool? requiresAlarm,
    String? severity,
    String? type,
  }) =>
      _inner.getNotifications(
        requiresAlarm: requiresAlarm,
        severity: severity,
        type: type,
      );

  @override
  Future<MonitorCheckResultDto> runDeadlineCheck({DateTime? now}) =>
      _inner.runDeadlineCheck(now: now);

  // --------------------------------------------------------- internals

  /// Runs a mutation against the network and mirrors the authoritative result
  /// locally. The write is NOT attempted offline: a queued-mutation design
  /// needs conflict resolution against Gmail state, which is Phase 2 work.
  Future<Email> _writeThrough(Future<Email> Function() op) => _trackMailOperation(() async {
    final updated = await op();
    await _store.upsert(updated);
    return updated;
  });

  /// Serves [fromCache] after a network failure, but only if the cache can
  /// actually answer. An empty cache rethrows [error] so the UI distinguishes
  /// "offline" from "nothing here".
  Future<List<Email>> _fallback(
    Object error,
    Future<List<Email>> Function() fromCache,
  ) async {
    final cached = await fromCache();
    if (cached.isEmpty) throw error;
    debugPrint('[LocalFirst] served ${cached.length} cached emails: $error');
    return cached;
  }
}
