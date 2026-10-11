import 'package:flutter/foundation.dart';

import '../../models/email.dart';
import '../api_client.dart';
import 'email_local_store.dart';

/// Pulls the backend's delivery outbox into the device's own corpus
/// (Phase 20 — see docs/LOCAL_FIRST.md).
///
/// The cursor lives HERE, not on the server: we send the highest delivery seq
/// we have stored and the backend answers with what follows. That is why two
/// devices stay independently correct — each simply holds its own cursor — and
/// why the server needs no per-device bookkeeping at all.
///
/// Ordering is the contract that makes a crash safe: the backend returns rows
/// ascending, and the cursor is only advanced to a row that is already written
/// locally. If the app dies mid-page, the next pull resumes from the last
/// *stored* row and re-delivers the rest. Re-delivery is harmless because the
/// store upserts by email id.
class DeliverySyncService {
  DeliverySyncService({
    required ApiClient client,
    EmailLocalStore? store,
  })  : _client = client,
        _store = store ?? EmailLocalStore();

  final ApiClient _client;
  final EmailLocalStore _store;

  static const _cursorKey = 'delivery_cursor';

  /// One page. The backend caps this; 100 keeps a cold start to a few trips
  /// without holding a large response in memory.
  static const _pageSize = 100;

  /// Guards against a push and a resume both syncing at once, which would
  /// double-fetch the same page and race on the cursor.
  bool _running = false;

  Future<int> get cursor async {
    final raw = await _store.getMeta(_cursorKey);
    return int.tryParse(raw ?? '') ?? 0;
  }

  /// Drains the outbox into the local store. Returns how many emails landed.
  ///
  /// Never throws: this runs on push receipt and app resume, where a failure
  /// should leave the cursor untouched and be retried, not surface an error to
  /// someone who did not ask for a sync.
  Future<int> sync() async {
    if (_running) return 0;
    _running = true;
    var total = 0;
    try {
      var cursorValue = await cursor;
      var hasMore = true;
      // Bounded so a backend that always reports has_more cannot spin forever.
      var pages = 0;
      while (hasMore && pages < 50) {
        pages++;
        final res = await _client.get(
          '/api/v1/sync/deliveries',
          queryParameters: {'after': cursorValue, 'limit': _pageSize},
        );
        final map = res as Map<String, dynamic>;
        final rows = (map['deliveries'] as List<dynamic>? ?? const []);
        if (rows.isEmpty) break;

        for (final row in rows) {
          final entry = row as Map<String, dynamic>;
          final seq = entry['seq'] as int?;
          final payload = entry['email'];
          if (seq == null || payload is! Map<String, dynamic>) continue;
          try {
            await _store.upsert(Email.fromJson(payload));
          } catch (e) {
            // A single unparseable delivery must not wedge the cursor behind
            // it forever — skip the row and keep going.
            debugPrint('[DeliverySync] skipping seq $seq: $e');
          }
          // Advance only past rows we have attempted to store, in order.
          cursorValue = seq;
          total++;
        }
        await _store.setMeta(_cursorKey, cursorValue.toString());
        hasMore = map['has_more'] == true;
      }
      if (total > 0) debugPrint('[DeliverySync] stored $total email(s)');
      return total;
    } catch (e) {
      debugPrint('[DeliverySync] sync failed (cursor unchanged): $e');
      return total;
    } finally {
      _running = false;
    }
  }

  /// Forgets the cursor so the next [sync] re-pulls everything still queued.
  /// Used after a local wipe — the corpus and the cursor must reset together,
  /// or the device would skip rows it no longer holds.
  Future<void> resetCursor() => _store.setMeta(_cursorKey, '0');
}
