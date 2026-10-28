import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:agent_amar/models/agent_analysis.dart';
import 'package:agent_amar/models/email.dart';
import 'package:agent_amar/models/user_state.dart';
import 'package:agent_amar/models/notification_event.dart';
import 'package:agent_amar/models/reminder.dart';
import 'package:agent_amar/screens/deadlines_screen.dart';
import 'package:agent_amar/services/email_repository.dart';
import 'package:agent_amar/services/home_widget_service.dart';
import 'package:agent_amar/services/local_schedule_service.dart';
import 'package:agent_amar/services/schedule_notifier.dart';
import 'package:agent_amar/services/scheduled_event_store.dart';
import 'package:agent_amar/state/inbox_controller.dart';

class _NoopNotifier implements ScheduleNotifier {
  @override
  Future<void> scheduleEvent({
    required int id,
    required String title,
    required String body,
    required DateTime scheduledAt,
    bool isAlarm = false,
    String? emailId,
  }) async {}

  @override
  Future<void> cancelEvent(int id) async {}
}

InboxController _createTestController(_TestRepo repo) {
  return InboxController(
    repository: repo,
    scheduleService: LocalScheduleService.forTest(
      store: InMemoryScheduleStore(),
      notifier: _NoopNotifier(),
    ),
    widgetService: HomeWidgetService.forTest(FakeHomeWidgetPort()),
    enableCountdownTimer: false,
    autoRefreshInterval: null,
  );
}

Email _makeDeadlineEmail({
  required String id,
  required String subject,
  required DateTime deadline,
  bool isUnread = true,
  PrimaryCategory primaryCategory = PrimaryCategory.actionRequired,
}) =>
    Email(
      id: id,
      senderName: 'Sender $id',
      senderEmail: '$id@example.com',
      subject: subject,
      body: 'Body for $subject',
      snippet: 'Snippet for $subject',
      receivedAt: DateTime.now().subtract(const Duration(days: 2)),
      isUnread: isUnread,
      primaryCategory: primaryCategory,
      analysis: AgentAnalysis(
        category: 'Action Required',
        priority: PriorityLevel.high,
        actionRequired: true,
        reasoningSummary: 'Deadline test email',
        deadline: deadline,
      ),
      userState: const UserState(),
    );

class _TestRepo extends MockEmailRepository {
  List<Email> emails;
  int clearExpiredCalls = 0;

  _TestRepo(this.emails);

  @override
  Future<List<Email>> getEmails({
    String? priority,
    String? category,
    bool? actionRequired,
    bool? viewed,
    bool? completed,
    bool? active,
    int limit = 100,
  }) async {
    var list = List<Email>.from(emails);
    if (active != null) list = list.where((e) => e.isActive == active).toList();
    return list;
  }

  @override
  Future<List<ReminderItem>> getReminders({String? status}) async => const [];

  @override
  Future<List<NotificationEvent>> getNotifications({
    bool? requiresAlarm,
    String? severity,
    String? type,
  }) async =>
      const [];

  @override
  Future<int> clearExpiredDeadlines({bool evenIfUnread = true}) async {
    clearExpiredCalls++;
    final now = DateTime.now();
    var n = 0;
    for (var i = 0; i < emails.length; i++) {
      final e = emails[i];
      if (e.userState.isCompleted) continue;
      if (e.analysis.deadline == null) continue;
      if (!evenIfUnread && e.isUnread) continue;
      if (e.analysis.deadline!.isBefore(now)) {
        emails[i] = e.copyWith(
          userState: e.userState.copyWith(isCompleted: true),
        );
        n++;
      }
    }
    return n;
  }
}

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();
  setUpAll(() => SharedPreferences.setMockInitialValues({}));

  group('Expired Deadlines & Timeline Mails Removal', () {
    test('InboxController correctly partitions upcoming and expired deadline emails', () async {
      final pastEmail = _makeDeadlineEmail(
        id: 'past_1',
        subject: 'Past Deadline Item',
        deadline: DateTime.now().subtract(const Duration(hours: 5)),
        isUnread: true,
      );

      final futureEmail = _makeDeadlineEmail(
        id: 'future_1',
        subject: 'Future Deadline Item',
        deadline: DateTime.now().add(const Duration(days: 3)),
        isUnread: true,
      );

      final repo = _TestRepo([pastEmail, futureEmail]);
      final controller = _createTestController(repo);

      await controller.loadData();

      expect(controller.deadlineEmails.length, 2);
      expect(controller.expiredDeadlineEmails.length, 1);
      expect(controller.expiredDeadlineEmails.first.id, 'past_1');
      expect(controller.upcomingDeadlineEmails.length, 1);
      expect(controller.upcomingDeadlineEmails.first.id, 'future_1');

      controller.dispose();
    });

    test('clearExpiredDeadlines removes expired deadline even if unread', () async {
      final pastEmail = _makeDeadlineEmail(
        id: 'past_unread',
        subject: 'Unread Expired Mail',
        deadline: DateTime.now().subtract(const Duration(days: 1)),
        isUnread: true,
      );

      final futureEmail = _makeDeadlineEmail(
        id: 'future_item',
        subject: 'Future Important Mail',
        deadline: DateTime.now().add(const Duration(days: 2)),
        isUnread: true,
      );

      final repo = _TestRepo([pastEmail, futureEmail]);
      final controller = _createTestController(repo);

      await controller.loadData();
      expect(controller.expiredDeadlineEmails.length, 1);

      // Execute clearing expired deadlines even if unread
      final cleared = await controller.clearExpiredDeadlines(evenIfUnread: true);

      expect(cleared, 1);
      expect(repo.clearExpiredCalls, 1);

      // Active feed no longer has the expired email
      expect(controller.allEmails.any((e) => e.id == 'past_unread'), isFalse);
      expect(controller.expiredDeadlineEmails, isEmpty);

      // Future email is preserved
      expect(controller.allEmails.any((e) => e.id == 'future_item'), isTrue);
      expect(controller.upcomingDeadlineEmails.length, 1);

      controller.dispose();
    });

    testWidgets('DeadlinesScreen renders EXPIRED / OVERDUE section and clears expired items',
        (tester) async {
      tester.view.physicalSize = const Size(800, 1200);
      tester.view.devicePixelRatio = 1.0;
      addTearDown(() => tester.view.resetPhysicalSize());

      final pastEmail = _makeDeadlineEmail(
        id: 'expired_card_1',
        subject: 'Expired Project Submission',
        deadline: DateTime.now().subtract(const Duration(hours: 12)),
        isUnread: true,
      );

      final futureEmail = _makeDeadlineEmail(
        id: 'future_card_1',
        subject: 'Upcoming Design Review',
        deadline: DateTime.now().add(const Duration(days: 2)),
        isUnread: true,
      );

      final repo = _TestRepo([pastEmail, futureEmail]);
      final controller = _createTestController(repo);

      await controller.loadData();

      await tester.pumpWidget(
        MaterialApp(
          home: DeadlinesScreen(controller: controller),
        ),
      );
      await tester.pumpAndSettle();

      // Should display EXPIRED / OVERDUE section header and CLEAR EXPIRED button
      expect(find.text('EXPIRED / OVERDUE'), findsOneWidget);
      expect(find.text('CLEAR EXPIRED'), findsOneWidget);
      expect(find.text('Expired Project Submission'), findsOneWidget);
      expect(find.text('Upcoming Design Review'), findsOneWidget);

      // Tap CLEAR EXPIRED button to open confirmation dialog
      await tester.tap(find.text('CLEAR EXPIRED'));
      await tester.pumpAndSettle();

      expect(find.text('Clear Expired Deadlines'), findsOneWidget);
      expect(find.text('Clear Expired (1)'), findsOneWidget);

      // Confirm clearing
      await tester.tap(find.text('Clear Expired (1)'));
      await tester.pumpAndSettle();
      await tester.pump(const Duration(milliseconds: 100));
      await tester.pumpAndSettle();

      // Expired item should be cleared from view
      expect(find.text('EXPIRED / OVERDUE'), findsNothing);
      expect(find.text('Expired Project Submission'), findsNothing);
      expect(find.text('Upcoming Design Review'), findsOneWidget);

      controller.dispose();
    });

    testWidgets('DeadlinesScreen hide/show expired toggle works', (tester) async {
      tester.view.physicalSize = const Size(800, 1200);
      tester.view.devicePixelRatio = 1.0;
      addTearDown(() => tester.view.resetPhysicalSize());

      final pastEmail = _makeDeadlineEmail(
        id: 'expired_toggle_1',
        subject: 'Expired Assignment',
        deadline: DateTime.now().subtract(const Duration(days: 3)),
        isUnread: true,
      );

      final repo = _TestRepo([pastEmail]);
      final controller = _createTestController(repo);

      await controller.loadData();

      await tester.pumpWidget(
        MaterialApp(
          home: DeadlinesScreen(controller: controller),
        ),
      );
      await tester.pumpAndSettle();

      expect(find.text('Expired Assignment'), findsOneWidget);

      // Tap toggle icon to hide expired
      final toggleIcon = find.byTooltip('Hide Expired');
      expect(toggleIcon, findsOneWidget);
      await tester.tap(toggleIcon);
      await tester.pumpAndSettle();

      // Now expired should be hidden and message shown
      expect(find.text('Expired Assignment'), findsNothing);
      expect(find.text('All upcoming deadlines clear (expired hidden).'), findsOneWidget);

      // Tap to show again
      await tester.tap(find.text('Show 1 Expired'));
      await tester.pumpAndSettle();

      expect(find.text('Expired Assignment'), findsOneWidget);

      controller.dispose();
    });
  });
}
