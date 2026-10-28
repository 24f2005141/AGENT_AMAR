import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:shared_preferences/shared_preferences.dart';

import 'package:agent_amar/models/agent_analysis.dart';
import 'package:agent_amar/models/email.dart';
import 'package:agent_amar/models/scheduled_event.dart';
import 'package:agent_amar/models/user_state.dart';
import 'package:agent_amar/screens/reminders_screen.dart';
import 'package:agent_amar/services/email_repository.dart';
import 'package:agent_amar/services/local_schedule_service.dart';
import 'package:agent_amar/state/inbox_controller.dart';

Email _email(String id, String subject, String sender, {DateTime? deadline}) => Email(
      id: id,
      senderName: sender,
      senderEmail: '$sender@example.com',
      subject: subject,
      body: 'preview body',
      snippet: 'preview snippet',
      receivedAt: DateTime(2026, 9, 1),
      primaryCategory: PrimaryCategory.important,
      analysis: AgentAnalysis(
        category: 'Cat',
        priority: PriorityLevel.high,
        actionRequired: true,
        reasoningSummary: 'r',
        deadline: deadline,
      ),
      userState: const UserState(isViewed: true),
    );

class _Repo extends MockEmailRepository {
  List<Email> emails;
  _Repo(this.emails);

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
    return List<Email>.from(emails);
  }
}

void main() {
  setUp(() {
    SharedPreferences.setMockInitialValues({});
    LocalScheduleService.resetAppInstanceForTest();
  });

  testWidgets('renders cleanly with segmented tabs for Reminders and Deadline Alarms',
      (tester) async {
    final repo = _Repo([_email('a', 'Assignment due', 'Prof Rao')]);
    final c = InboxController(repository: repo, enableCountdownTimer: false);
    await c.loadData();
    await tester.pumpWidget(MaterialApp(home: RemindersScreen(controller: c)));
    await tester.pump(const Duration(milliseconds: 100));

    expect(find.text('REMINDERS'), findsOneWidget);
    expect(find.text('MY REMINDERS'), findsOneWidget);
    expect(find.text('DEADLINE ALARMS'), findsOneWidget);
    expect(find.text('ADD REMINDER'), findsOneWidget);
    expect(find.text('No Custom Reminders Set'), findsOneWidget);
    c.dispose();
  });

  testWidgets(
      'groups 3 duplicate deadline alarm events for the same email into ONE single card',
      (tester) async {
    final deadlineTime = DateTime.now().add(const Duration(days: 3));
    final email = _email('email_1', 'Your next build: AR for SPECS', 'Organizer', deadline: deadlineTime);
    final repo = _Repo([email]);
    final c = InboxController(repository: repo, enableCountdownTimer: false);
    await c.loadData();

    // Sync deadlines into LocalScheduleService: schedules 3 events (24h, 1h, due)
    await LocalScheduleService().syncDeadlines([
      DeadlineTarget(
        emailId: email.id,
        deadlineAt: deadlineTime,
        subject: email.subject,
        isCompleted: false,
      ),
    ]);

    // Verify LocalScheduleService has 3 separate events
    expect(LocalScheduleService().pendingDeadlineEvents, hasLength(3));

    await tester.pumpWidget(MaterialApp(home: RemindersScreen(controller: c)));
    await tester.pump(const Duration(milliseconds: 100));

    // Initially on My Reminders tab: shows the discovery shortcut to active deadline alarms
    expect(find.text('1 Automated Deadline Alarm Active'), findsOneWidget);

    // Switch to DEADLINE ALARMS tab
    await tester.tap(find.text('DEADLINE ALARMS'));
    await tester.pumpAndSettle();

    // In DEADLINE ALARMS: The email title should appear EXACTLY ONCE, not 3 times!
    expect(find.text('Your next build: AR for SPECS'), findsOneWidget);
    expect(find.text('ALARM ARMED'), findsOneWidget);
    expect(find.text('ARMED TRIGGER STAGES'), findsOneWidget);
    expect(find.textContaining('1d Before'), findsOneWidget);
    expect(find.textContaining('1h Before'), findsOneWidget);
    expect(find.textContaining('At Deadline'), findsOneWidget);

    c.dispose();
  });

  testWidgets('user reminder is rendered under My Reminders tab', (tester) async {
    final repo = _Repo([_email('a', 'Assignment due', 'Prof Rao')]);
    final c = InboxController(repository: repo, enableCountdownTimer: false);
    await c.loadData();

    // Create a user reminder
    await LocalScheduleService().createReminder(
      label: 'Submit draft chapter',
      scheduledAt: DateTime.now().add(const Duration(hours: 2)),
      emailId: 'a',
    );

    await tester.pumpWidget(MaterialApp(home: RemindersScreen(controller: c)));
    await tester.pump(const Duration(milliseconds: 100));

    expect(find.text('UPCOMING'), findsOneWidget);
    expect(find.text('Submit draft chapter'), findsOneWidget);
    expect(find.text('Reschedule'), findsOneWidget);
    expect(find.text('Cancel'), findsOneWidget);
    c.dispose();
  });
}
