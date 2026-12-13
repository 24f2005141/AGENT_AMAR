import 'package:flutter/material.dart';

import '../widgets/sorted_sticker.dart';
import '../models/agent_analysis.dart';
import '../services/local_schedule_service.dart';
import '../state/inbox_controller.dart';
import '../theme/app_theme.dart';
import '../widgets/classification_picker_sheet.dart';
import '../theme/responsive.dart';
import '../widgets/attention_email_card.dart';
import '../widgets/bouncy_tap.dart';
import '../widgets/reminder_bottom_sheet.dart';
import '../widgets/snooze_bottom_sheet.dart';
import 'email_detail_screen.dart';

class NeedsAttentionScreen extends StatefulWidget {
  final InboxController controller;

  const NeedsAttentionScreen({
    super.key,
    required this.controller,
  });

  @override
  State<NeedsAttentionScreen> createState() => _NeedsAttentionScreenState();
}

class _NeedsAttentionScreenState extends State<NeedsAttentionScreen> {
  bool _showCompleted = false;

  @override
  void initState() {
    super.initState();
    // History for the "COMPLETED" tab — resolved emails live off the active feed.
    widget.controller.loadResolvedEmails();
  }

  @override
  Widget build(BuildContext context) {
    // Canonical backend bucket — a Reply Required email has an action too, but
    // its primary category is REPLY_REQUIRED, so it does NOT appear here.
    // Pending = the live attention feed; completed = the resolved-history list.
    final pendingItems = widget.controller.allEmails
        .where((e) =>
            e.primaryCategory == PrimaryCategory.actionRequired &&
            !e.userState.isCompleted)
        .toList();
    final completedItems = widget.controller.resolvedEmails
        .where((e) =>
            e.primaryCategory == PrimaryCategory.actionRequired &&
            e.userState.isCompleted)
        .toList();

    final displayList = _showCompleted ? completedItems : pendingItems;

    return Scaffold(
      appBar: AppBar(
        backgroundColor: AppColors.tintedSurface(AppColors.high),
        title: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(
              'NEEDS ATTENTION',
              style: AppTheme.brandTitle(fontSize: 18, fontWeight: FontWeight.bold),
            ),
            Text(
              'Autonomous action triage by Sorted',
              style: AppTheme.label(fontSize: 10, color: AppColors.textMuted),
            ),
          ],
        ),
      ),
      body: SafeArea(
        top: false,
        child: ReadableWidth(
          maxWidth: 760,
          child: RefreshIndicator(
            onRefresh: widget.controller.loadData,
            color: AppColors.warmBeige,
            backgroundColor: AppColors.surface,
            child: Column(
              children: [
                // Filter Toggle: Pending vs Completed
                Padding(
                  padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 8),
                  child: Row(
                    children: [
                      Expanded(
                        child: BouncyTap(
                          onTap: () => setState(() => _showCompleted = false),
                          scaleLowerBound: 0.96,
                          child: Container(
                            padding: const EdgeInsets.symmetric(vertical: 8),
                            decoration: BoxDecoration(
                              color: !_showCompleted
                                  ? AppColors.warmBeige
                                  : AppColors.surfaceCard,
                              borderRadius: BorderRadius.circular(10),
                              border: Border.all(
                                color: !_showCompleted ? AppColors.warmBeige : AppColors.border,
                              ),
                            ),
                            child: Center(
                              child: Text(
                                'PENDING (${pendingItems.length})',
                                maxLines: 1,
                                overflow: TextOverflow.ellipsis,
                                style: AppTheme.label(
                                  fontSize: 11,
                                  fontWeight: FontWeight.bold,
                                  color: !_showCompleted ? AppColors.textDark : AppColors.textSecondary,
                                ),
                              ),
                            ),
                          ),
                        ),
                      ),
                      const SizedBox(width: 8),
                      Expanded(
                        child: BouncyTap(
                          onTap: () {
                            setState(() => _showCompleted = true);
                            widget.controller.loadResolvedEmails();
                          },
                          scaleLowerBound: 0.96,
                          child: Container(
                            padding: const EdgeInsets.symmetric(vertical: 8),
                            decoration: BoxDecoration(
                              color: _showCompleted
                                  ? AppColors.secondarySurface
                                  : AppColors.surfaceCard,
                              borderRadius: BorderRadius.circular(10),
                              border: Border.all(
                                color: _showCompleted ? AppColors.warmBeige : AppColors.border,
                              ),
                            ),
                            child: Center(
                              child: Text(
                                'COMPLETED (${completedItems.length})',
                                maxLines: 1,
                                overflow: TextOverflow.ellipsis,
                                style: AppTheme.label(
                                  fontSize: 11,
                                  fontWeight: FontWeight.bold,
                                  color: _showCompleted ? AppColors.textPrimary : AppColors.textSecondary,
                                ),
                              ),
                            ),
                          ),
                        ),
                      ),
                    ],
                  ),
                ),

                // List of Action Items
                Expanded(
                  child: displayList.isEmpty
                      ? Center(
                          child: SingleChildScrollView(
                            physics: const AlwaysScrollableScrollPhysics(),
                            padding: const EdgeInsets.all(24),
                            child: Column(
                              mainAxisAlignment: MainAxisAlignment.center,
                              children: [
                                const SortedSticker(StickerArt.caughtUp, size: 132),
                                const SizedBox(height: 12),
                                Text(
                                  _showCompleted
                                      ? 'No completed tasks yet.'
                                      : 'All caught up! No urgent tasks pending.',
                                  textAlign: TextAlign.center,
                                  style: AppTheme.heading(fontSize: 15, color: AppColors.textSecondary),
                                ),
                                const SizedBox(height: 6),
                                Text(
                                  'Sorted is actively monitoring incoming mail for deadlines.',
                                  textAlign: TextAlign.center,
                                  style: AppTheme.body(fontSize: 12, color: AppColors.textMuted),
                                ),
                              ],
                            ),
                          ),
                        )
                      : ListView.builder(
                          padding: const EdgeInsets.all(16),
                          itemCount: displayList.length,
                          itemBuilder: (context, index) {
                            final email = displayList[index];
                            return AttentionEmailCard(
                              email: email,
                              onCorrectClassification: () => correctEmailClassification(
                                context, email, widget.controller.submitClassificationFeedback,
                              ),
                              isFeatured: email.isCritical && !_showCompleted,
                              onOpen: () {
                                widget.controller.markViewed(email.id);
                                Navigator.push(
                                  context,
                                  MaterialPageRoute(
                                    builder: (_) => EmailDetailScreen(
                                      email: email,
                                      controller: widget.controller,
                                    ),
                                  ),
                                );
                              },
                              onMarkComplete: () => widget.controller.markComplete(email.id),
                              onRemindMe: () => ReminderBottomSheet.show(
                                context,
                                email: email,
                                onSetReminder: (time, note) => LocalScheduleService().createReminder(
                                  emailId: email.id,
                                  label: note?.trim().isNotEmpty == true ? note!.trim() : email.subject,
                                  scheduledAt: time,
                                ),
                              ),
                              onSnooze: () => SnoozeBottomSheet.show(
                                context,
                                email: email,
                                onSnooze: (until) => widget.controller.snoozeEmail(email.id, until),
                              ),
                            );
                          },
                        ),
                ),
              ],
            ),
          ),
        ),
      ),
    );
  }
}
