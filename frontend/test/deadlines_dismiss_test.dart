import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:shared_preferences/shared_preferences.dart';

import 'package:agent_amar/models/agent_analysis.dart';
import 'package:agent_amar/models/email.dart';
import 'package:agent_amar/models/scheduled_event.dart';
import 'package:agent_amar/models/user_state.dart';
import 'package:agent_amar/screens/deadlines_screen.dart';
import 'package:agent_amar/services/email_repository.dart';
import 'package:agent_amar/services/local_schedule_service.dart';
import 'package:agent_amar/state/inbox_controller.dart';
import 'package:agent_amar/widgets/deadline_card.dart';

Email _email(String id, String subject, DateTime deadline) => Email(
      id: id,
      senderName: 'Sender',
      senderEmail: 'sender@example.com',
      subject: subject,
      body: 'body',
      snippet: 'snippet',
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
  }) async =>
      List<Email>.from(emails);

  @override
  Future<Email> dismissDeadline(String emailId) async {
    final idx = emails.indexWhere((e) => e.id == emailId);
    if (idx != -1) {
      emails[idx] = emails[idx].copyWith(
        analysis: emails[idx].analysis.copyWith(clearDeadline: true),
      );
      return emails[idx];
    }
    throw Exception('not found');
  }
}

void main() {
  setUp(() {
    SharedPreferences.setMockInitialValues({});
    LocalScheduleService.resetAppInstanceForTest();
  });

  testWidgets('Cross out button is present on DeadlineCard and dismisses the deadline',
      (tester) async {
    final deadline = DateTime.now().add(const Duration(days: 2));
    final email = _email('dl_1', 'AI Hackathon Submission', deadline);
    final repo = _Repo([email]);
    final controller = InboxController(repository: repo, enableCountdownTimer: false);
    await controller.loadData();

    await LocalScheduleService().syncDeadlines([
      DeadlineTarget(
        emailId: email.id,
        deadlineAt: deadline,
        subject: email.subject,
      ),
    ]);

    expect(controller.deadlineEmails, hasLength(1));
    expect(LocalScheduleService().pendingDeadlineEvents, hasLength(3));

    await tester.pumpWidget(MaterialApp(home: DeadlinesScreen(controller: controller)));
    await tester.pumpAndSettle();

    // Verify card is rendered with Cross out button
    expect(find.byType(DeadlineCard), findsOneWidget);
    expect(find.text('Cross out'), findsOneWidget);

    // Tap Cross out
    await tester.tap(find.text('Cross out'));
    await tester.pumpAndSettle();

    // The email's deadline should now be unassigned / cleared
    expect(controller.deadlineEmails, isEmpty);

    // All device alarms for this email should be cancelled
    expect(LocalScheduleService().pendingDeadlineEvents, isEmpty);

    // SnackBar should confirm the cross-out
    expect(find.text('Crossed out deadline for "AI Hackathon Submission"'), findsOneWidget);

    controller.dispose();
  });
}
