import 'package:flutter/material.dart';

import '../widgets/sorted_loading_indicator.dart';
import '../widgets/sorted_sticker.dart';
import '../models/email.dart';
import '../services/api_error.dart';
import '../services/local_schedule_service.dart';
import '../state/auth_controller.dart';
import '../state/inbox_controller.dart';
import '../theme/app_theme.dart';
import '../widgets/classification_picker_sheet.dart';
import '../theme/responsive.dart';
import 'profile_screen.dart';
import '../widgets/attention_email_card.dart';
import '../widgets/bouncy_tap.dart';
import '../widgets/connection_banner.dart';
import '../widgets/countdown_timer_view.dart';
import '../widgets/email_list_card.dart';
import '../widgets/glass_container.dart';
import '../widgets/reminder_bottom_sheet.dart';
import '../widgets/snooze_bottom_sheet.dart';
import 'email_detail_screen.dart';

class _InboxOverview extends StatelessWidget {
  final int attentionCount;
  final int deadlineCount;
  final ValueChanged<int>? onNavigateTab;

  const _InboxOverview({
    required this.attentionCount,
    required this.deadlineCount,
    required this.onNavigateTab,
  });

  @override
  Widget build(BuildContext context) {
    return Container(
      margin: const EdgeInsets.only(bottom: 20),
      decoration: BoxDecoration(
        gradient: AppGradients.featuredCard,
        borderRadius: BorderRadius.circular(24),
        border: Border.all(color: AppColors.borderHighlight),
      ),
      clipBehavior: Clip.antiAlias,
      child: Stack(
        children: [
          Padding(
            padding: const EdgeInsets.all(20),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Row(
                  children: [
                    Expanded(child: Text('Your inbox', style: AppTheme.brandTitle(fontSize: 30))),
                    const SortedSticker(StickerArt.inbox, size: 84),
                  ],
                ),
                const SizedBox(height: 8),
                Wrap(
                  spacing: 10,
                  runSpacing: 10,
                  children: [
                    _overviewLink(Icons.check_circle_outline, '$attentionCount to review', AppColors.warmBeige, 1),                    _overviewLink(Icons.event_outlined, '$deadlineCount upcoming', DeadlineUrgency.upcoming.color, 2),                  ],
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }

  Widget _overviewLink(IconData icon, String label, Color color, int tab) {    final navigate = onNavigateTab;
    return ActionChip(
      avatar: Icon(icon, size: 17, color: color),      label: Text(label, style: AppTheme.label(letterSpacing: 0, color: color)),      onPressed: navigate == null ? null : () => navigate(tab),
      backgroundColor: color.withValues(alpha: 0.12),      side: BorderSide(color: color.withValues(alpha: 0.35)),      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)),
    );
  }
}

class HomeInboxScreen extends StatelessWidget {
  final InboxController controller;
  final AuthController? authController;
  final Function(int tabIndex)? onNavigateTab;

  const HomeInboxScreen({
    super.key,
    required this.controller,
    this.authController,
    this.onNavigateTab,
  });

  Future<void> _reconnectGmail(BuildContext context) async {
    final auth = authController;
    if (auth == null) return;
    await auth.reconnectGmail();
    await controller.checkGmailStatus();
    if (context.mounted && auth.errorMessage != null) {
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text(auth.errorMessage!)),
      );
    }
  }

  Future<void> _resetMail(BuildContext context) async {
    final confirmed = await showDialog<bool>(
      context: context,
      builder: (context) => AlertDialog(
        title: const Text('Reset Sorted mail?'),
        content: const Text(
          'This deletes all Sorted mail, including unseen and resolved items, '
          'along with their actions, deadlines, and classification corrections. '
          'Gmail messages will stay in Gmail. Sorted will then check for new mail.',
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(context, false),
            child: const Text('Cancel'),
          ),
          FilledButton(
            style: FilledButton.styleFrom(
              backgroundColor: AppColors.critical,
              foregroundColor: AppColors.textDark,
            ),
            onPressed: () => Navigator.pop(context, true),
            child: const Text('Reset Sorted mail'),
          ),
        ],
      ),
    );
    if (confirmed != true || !context.mounted) return;
    final messenger = ScaffoldMessenger.of(context);
    try {
      final result = await controller.resetMailAndCheck();
      if (result == null || !messenger.mounted) return;
      messenger.showSnackBar(SnackBar(content: Text(
        result.checked
            ? 'Cleared ${result.deleted} Sorted emails. New-mail check complete.'
            : 'Cleared ${result.deleted} Sorted emails. The new-mail check is incomplete.',
      )));
    } on ApiException catch (error) {
      if (!messenger.mounted) return;
      messenger.showSnackBar(SnackBar(content: Text(error.message)));
    } catch (_) {
      if (!messenger.mounted) return;
      messenger.showSnackBar(const SnackBar(
        content: Text('Could not finish resetting Sorted mail. Try again.'),
      ));
    }
  }

  Future<void> _clearResolved(BuildContext context) async {
    final messenger = ScaffoldMessenger.of(context);
    final expiredCount = controller.expiredDeadlineEmails.length;
    final confirmed = await showDialog<bool>(
      context: context,
      builder: (ctx) => AlertDialog(
        title: const Text('Clear Resolved'),
        content: Text(
          'This removes completed and acknowledged items from your Sorted '
          'inbox. Your Gmail emails are not deleted.\n\n'
          '${expiredCount > 0 ? "Also removes $expiredCount expired deadline${expiredCount == 1 ? '' : 's'} even if unread.\n\n" : ""}'
          'Unresolved Action Required and Reply Required items with future deadlines are kept.',
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(ctx, false),
            child: const Text('Cancel'),
          ),
          FilledButton(
            onPressed: () => Navigator.pop(ctx, true),
            child: const Text('Clear'),
          ),
        ],
      ),
    );
    if (confirmed != true) return;
    final n = await controller.clearAcknowledged();
    var expiredCleared = 0;
    if (expiredCount > 0) {
      expiredCleared = await controller.clearExpiredDeadlines(evenIfUnread: true);
    }
    final total = n + expiredCleared;
    messenger.showSnackBar(SnackBar(
      content: Text(total > 0
          ? 'Cleared $total item${total == 1 ? '' : 's'}${expiredCleared > 0 ? ' (including $expiredCleared expired deadline${expiredCleared == 1 ? '' : 's'})' : ''} from your dashboard.'
          : 'Nothing to clear — your dashboard is already tidy.'),
    ));
  }

  void _openProfile(BuildContext context) {
    final auth = authController;
    if (auth == null) return;
    Navigator.push(
      context,
      MaterialPageRoute(
        builder: (_) => ProfileScreen(
          authController: auth,
          inboxController: controller,
        ),
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    final attentionList = controller.needsAttentionEmails;
    final deadlineList = controller.deadlineEmails;
    final upcomingDeadlineList = controller.upcomingDeadlineEmails;
    final expiredDeadlineList = controller.expiredDeadlineEmails;
    final recentList = controller.emails;
    final showInitialLoading = controller.isLoading &&
        recentList.isEmpty && attentionList.isEmpty && deadlineList.isEmpty;

    // The homepage is an attention dashboard, not an inbox: when nothing needs
    // the user right now, show one clean "all caught up" state instead of a
    // column of empty section cards.
    final allCaughtUp = !controller.isLoading &&
        controller.isGmailConnected &&
        controller.currentFilter == 'all' &&
        attentionList.isEmpty &&
        deadlineList.isEmpty &&
        recentList.isEmpty;

    return Scaffold(
      appBar: AppBar(
        title: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(
              'Sorted',
              style: AppTheme.brandTitle(
                fontSize: 22,
                fontWeight: FontWeight.w900,
              ),
            ),
            Text(
              controller.connectedAccountEmail != null
                  ? controller.connectedAccountEmail!
                  : 'Inbox overview',
              maxLines: 1,
              overflow: TextOverflow.ellipsis,
              softWrap: false,
              style: AppTheme.label(fontSize: 11, color: AppColors.textMuted),
            ),
          ],
        ),
        actions: [
          // Clear Resolved — tidy the Sorted dashboard (never touches Gmail).
          IconButton(
            onPressed: () => _clearResolved(context),
            icon: const Icon(Icons.playlist_add_check, color: AppColors.textSecondary),
            tooltip: 'Clear Resolved',
          ),
          PopupMenuButton<String>(
            tooltip: 'Inbox options',
            enabled: !controller.isResettingMail && !controller.isRefreshing,
            onSelected: (_) => _resetMail(context),
            itemBuilder: (_) => const [
              PopupMenuItem(
                value: 'reset',
                child: ListTile(
                  contentPadding: EdgeInsets.zero,
                  leading: Icon(Icons.delete_sweep_outlined, color: AppColors.critical),
                  title: Text('Reset Sorted mail'),
                ),
              ),
            ],
          ),

          if (authController != null)
            IconButton(
              onPressed: () => _openProfile(context),
              icon: const Icon(Icons.account_circle_outlined, color: AppColors.textSecondary),
              tooltip: 'Account',
            ),
        ],
      ),
      body: SafeArea(
        top: false,
        child: RefreshIndicator(
          onRefresh: controller.refreshInbox,
          color: AppColors.warmBeige,
          backgroundColor: AppColors.surface,
          child: ReadableWidth(
            maxWidth: 800,
            child: ListView(
              padding: const EdgeInsets.symmetric(horizontal: 20, vertical: 12),
              children: [
            // The session survives a dead link and a rejected token alike
            // (only an explicit sign-out ends it), so these banners are what
            // tell the user the inbox below is the device's own copy.
            if (authController?.sessionExpired ?? false)
              ConnectionBanner.sessionExpired(
                // Signing out is the user's decision, so it happens here, on a
                // tap, and never automatically.
                onSignIn: () => authController!.logout(),
              )
            else if (authController?.isOffline ?? false)
              ConnectionBanner.offline(),

            // Gmail Connection Warning Banner if not connected
            if (!controller.isGmailConnected) ...[
              Container(
                padding: const EdgeInsets.all(14),
                margin: const EdgeInsets.only(bottom: 12),
                decoration: BoxDecoration(
                  color: AppColors.high.withValues(alpha: 0.15),
                  borderRadius: BorderRadius.circular(14),
                  border: Border.all(color: AppColors.high.withValues(alpha: 0.4)),
                ),
                child: Row(
                  children: [
                    const Icon(Icons.mark_email_unread_outlined, color: AppColors.high, size: 22),
                    const SizedBox(width: 12),
                    Expanded(
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Text(
                            'Gmail Not Connected',
                            style: AppTheme.heading(fontSize: 13, color: AppColors.high),
                          ),
                          const SizedBox(height: 2),
                          Text(
                            'Connect your Google account to let Sorted ingest and triage incoming emails.',
                            style: AppTheme.body(fontSize: 11, color: AppColors.textSecondary),
                          ),
                        ],
                      ),
                    ),
                    const SizedBox(width: 8),
                    ElevatedButton(
                      onPressed: () => _reconnectGmail(context),
                      style: ElevatedButton.styleFrom(
                        backgroundColor: AppColors.high,
                        foregroundColor: AppColors.textDark,
                        padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 6),
                        minimumSize: Size.zero,
                        tapTargetSize: MaterialTapTargetSize.shrinkWrap,
                        shape: RoundedRectangleBorder(
                          borderRadius: BorderRadius.circular(8),
                        ),
                      ),
                      child: Text(
                        'RECONNECT',
                        style: AppTheme.label(fontSize: 10, fontWeight: FontWeight.bold, color: AppColors.textDark),
                      ),
                    ),
                  ],
                ),
              ),
            ],

            // Backend Error Banner if error occurred
            if (controller.errorMessage != null) ...[
              Container(
                padding: const EdgeInsets.all(12),
                margin: const EdgeInsets.only(bottom: 12),
                decoration: BoxDecoration(
                  color: AppColors.critical.withValues(alpha: 0.15),
                  borderRadius: BorderRadius.circular(12),
                  border: Border.all(color: AppColors.critical.withValues(alpha: 0.4)),
                ),
                child: Row(
                  children: [
                    const Icon(Icons.error_outline, color: AppColors.critical, size: 20),
                    const SizedBox(width: 10),
                    Expanded(
                      child: Text(
                        controller.errorMessage!,
                        style: AppTheme.body(fontSize: 12, color: AppColors.textPrimary),
                      ),
                    ),
                    TextButton(
                      onPressed: controller.loadData,
                      style: TextButton.styleFrom(
                        foregroundColor: AppColors.warmBeige,
                        padding: const EdgeInsets.symmetric(horizontal: 8),
                      ),
                      child: const Text('RETRY'),
                    ),
                  ],
                ),
              ),
            ],

            if (controller.isGmailConnected && !controller.isLoading)
              _InboxOverview(
                attentionCount: attentionList.length,
                deadlineCount: upcomingDeadlineList.length,
                onNavigateTab: onNavigateTab,
              ),

            // Filter Chips Bar
            _buildFilterChips(),
            const SizedBox(height: 16),

            if (showInitialLoading) _buildLoadingCard(),
            if (allCaughtUp) _buildCaughtUpState(),

            // SECTION 1: NEEDS ATTENTION
            if (!showInitialLoading && !allCaughtUp &&
                (controller.currentFilter == 'all' ||
                    controller.currentFilter == 'action_required')) ...[
              _buildSectionHeader(
                title: 'Needs attention',
                countBadge: '${attentionList.length} Tasks',
                onSeeAll: () => onNavigateTab?.call(1),
                badgeColor: AppColors.critical,
              ),
              const SizedBox(height: 8),

              if (attentionList.isEmpty && !controller.isLoading)
                _buildEmptyCard('No pending action items right now. Inbox clear!')
              else
                ...attentionList.take(2).map(
                      (email) => AttentionEmailCard(
                        email: email,
                        onCorrectClassification: () => correctEmailClassification(
                          context, email, controller.submitClassificationFeedback,
                        ),
                        isFeatured: email.isCritical,
                        onOpen: () => _openEmailDetail(context, email),
                        onMarkComplete: () => controller.markComplete(email.id),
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
                          onSnooze: (until) => controller.snoozeEmail(email.id, until),
                        ),
                      ),
                    ),
              const SizedBox(height: 20),
            ],

            // EXPIRED DEADLINES ALERT BANNER
            if (expiredDeadlineList.isNotEmpty && controller.currentFilter == 'all') ...[
              GlassContainer(
                margin: const EdgeInsets.only(bottom: 12),
                padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 10),
                borderRadius: BorderRadius.circular(12),
                borderColor: AppColors.critical.withValues(alpha: 0.35),
                gradient: AppGradients.criticalCard,
                child: Row(
                  children: [
                    const Icon(Icons.warning_amber_rounded, color: AppColors.critical, size: 20),
                    const SizedBox(width: 10),
                    Expanded(
                      child: Text(
                        '${expiredDeadlineList.length} expired deadline${expiredDeadlineList.length == 1 ? '' : 's'} in timeline',
                        style: AppTheme.bodyMedium(fontSize: 12, color: AppColors.textPrimary),
                      ),
                    ),
                    BouncyTap(
                      onTap: () async {
                        final n = await controller.clearExpiredDeadlines(evenIfUnread: true);
                        if (context.mounted) {
                          ScaffoldMessenger.of(context).showSnackBar(
                            SnackBar(
                              content: Text('Cleared $n expired deadline${n == 1 ? '' : 's'} from your dashboard.'),
                            ),
                          );
                        }
                      },
                      child: Container(
                        padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 4),
                        decoration: BoxDecoration(
                          color: AppColors.critical.withValues(alpha: 0.25),
                          borderRadius: BorderRadius.circular(6),
                          border: Border.all(color: AppColors.critical.withValues(alpha: 0.5)),
                        ),
                        child: Text(
                          'CLEAR',
                          style: AppTheme.mono(fontSize: 10, fontWeight: FontWeight.bold, color: AppColors.critical),
                        ),
                      ),
                    ),
                  ],
                ),
              ),
            ],

            // SECTION 2: UPCOMING DEADLINES
            if (!showInitialLoading && !allCaughtUp && controller.currentFilter == 'all') ...[
              _buildSectionHeader(
                title: 'Upcoming deadlines',
                countBadge: '${upcomingDeadlineList.length} Upcoming',
                onSeeAll: () => onNavigateTab?.call(2),
                badgeColor: AppColors.warmBeige,
              ),
              const SizedBox(height: 8),

              if (upcomingDeadlineList.isEmpty && !controller.isLoading)
                _buildEmptyCard('No upcoming deadlines detected.')
              else
                ...upcomingDeadlineList.take(2).map(
                      (email) {
                        final deadline = email.analysis.deadline;
                        final urgency = deadline == null ? null : DeadlineUrgency.fromRemaining(
                          deadline.difference(DateTime.now()),
                        );
                        final color = urgency?.color ?? AppColors.textMuted;
                        return BouncyTap(
                          onTap: () => _openEmailDetail(context, email),
                          scaleLowerBound: 0.985,
                          child: GlassContainer(
                            margin: const EdgeInsets.only(bottom: 8),
                            padding: const EdgeInsets.all(12),
                            borderRadius: BorderRadius.circular(14),
                            borderColor: color.withValues(alpha: 0.45),
                            backgroundColor: urgency?.surface,
                            child: Row(
                              children: [
                                Container(
                                  padding: const EdgeInsets.all(8),
                                  decoration: BoxDecoration(
                                    color: color.withValues(alpha: 0.15),
                                    shape: BoxShape.circle,
                                    border: Border.all(color: color.withValues(alpha: 0.25)),
                                  ),
                                  child: Icon(Icons.event, color: color, size: 16),
                                ),
                                const SizedBox(width: 12),
                                Expanded(
                                  child: Column(
                                    crossAxisAlignment: CrossAxisAlignment.start,
                                    children: [
                                      Text(
                                        email.subject,
                                        maxLines: 1,
                                        overflow: TextOverflow.ellipsis,
                                        style: AppTheme.heading(fontSize: 13),
                                      ),
                                      const SizedBox(height: 2),
                                      Text(
                                        email.senderName,
                                        style: AppTheme.bodyMedium(fontSize: 11, color: AppColors.textMuted),
                                      ),
                                    ],
                                  ),
                                ),
                                const SizedBox(width: 8),
                                if (deadline != null)
                                  Flexible(child: CountdownTimerView(deadline: deadline)),
                              ],
                            ),
                          ),
                      );
                      },
                    ),

              const SizedBox(height: 20),
            ],

            // SECTION 3: ACTIVE MAIL — everything still awaiting attention that
            // isn't already a task or a deadline above (mutually exclusive).
            if (!showInitialLoading && !allCaughtUp) ...[
            _buildSectionHeader(
              title: controller.currentFilter == 'all' ? 'ACTIVE INBOX' : 'FILTERED EMAILS',
              countBadge: '${recentList.length} Active',
              badgeColor: AppColors.mutedSlate,
            ),
            const SizedBox(height: 8),

            if (recentList.isEmpty && !controller.isLoading)
              _buildEmptyCard("You're all caught up — nothing needs your attention here.")
            else
              ...recentList.map(
                (email) => EmailListCard(
                  email: email,
                  onCorrectClassification: () => correctEmailClassification(
                    context, email, controller.submitClassificationFeedback,
                  ),
                  onTap: () => _openEmailDetail(context, email),
                ),
              ),
            ],

            const SizedBox(height: 24),
          ],
        ),
      ),
    ),
  ),
);
  }

  Widget _buildFilterChips() {
    final filters = [
      {'id': 'all', 'label': 'All'},
      {'id': 'action_required', 'label': 'Action Required'},
      {'id': 'reply_needed', 'label': 'Reply Needed'},
      {'id': 'important', 'label': 'Important'},
      {'id': 'low_priority', 'label': 'Low Priority'},
    ];

    return SingleChildScrollView(
      scrollDirection: Axis.horizontal,
      child: Row(
        children: filters.map((f) {
          final isSelected = controller.currentFilter == f['id'];
          final color = switch (f['id']) {
            'action_required' => AppColors.high,
            'reply_needed' => AppColors.info,
            'important' => AppColors.warmBeige,
            'low_priority' => AppColors.textMuted,
            _ => AppColors.success,
          };
          return Padding(
            padding: const EdgeInsets.only(right: 8),
            child: BouncyTap(
              onTap: () => controller.setFilter(f['id']!),
              scaleLowerBound: 0.96,
              child: ChoiceChip(
                label: Text(f['label']!),
                selected: isSelected,
                onSelected: (_) => controller.setFilter(f['id']!),
                selectedColor: color,
                backgroundColor: color.withValues(alpha: 0.09),
                labelStyle: AppTheme.label(
                  fontSize: 11,
                  color: isSelected ? AppColors.textDark : color,
                  fontWeight: isSelected ? FontWeight.bold : FontWeight.w500,
                ),
                shape: RoundedRectangleBorder(
                  borderRadius: BorderRadius.circular(18),
                  side: BorderSide(
                    color: color.withValues(alpha: isSelected ? 1 : 0.32),
                  ),
                ),
              ),
            ),
          );
        }).toList(),
      ),
    );
  }

  Widget _buildSectionHeader({
    required String title,
    required String countBadge,
    VoidCallback? onSeeAll,
    required Color badgeColor,
  }) {
    return Row(
      mainAxisAlignment: MainAxisAlignment.spaceBetween,
      children: [
        Expanded(
          child: Row(
            mainAxisSize: MainAxisSize.min,
            children: [
              Flexible(
                child: Text(
                  title,
                  maxLines: 1,
                  overflow: TextOverflow.ellipsis,
                  style: AppTheme.heading(
                    fontSize: 13,
                    fontWeight: FontWeight.bold,
                    color: AppColors.textSecondary,
                  ),
                ),
              ),
              const SizedBox(width: 8),
              Container(
                padding: const EdgeInsets.symmetric(horizontal: 6, vertical: 2),
                decoration: BoxDecoration(
                  color: badgeColor.withValues(alpha: 0.18),
                  borderRadius: BorderRadius.circular(6),
                ),
                child: Text(
                  countBadge,
                  style: AppTheme.mono(fontSize: 9, color: badgeColor, fontWeight: FontWeight.bold),
                ),
              ),
            ],
          ),
        ),
        if (onSeeAll != null) ...[
          const SizedBox(width: 8),
          BouncyTap(
            onTap: onSeeAll,
            child: Padding(
              padding: const EdgeInsets.symmetric(horizontal: 4, vertical: 2),
              child: Row(
                mainAxisSize: MainAxisSize.min,
                children: [
                  Text(
                    'VIEW ALL',
                    style: AppTheme.label(fontSize: 10, color: AppColors.warmBeige),
                  ),
                  const Icon(Icons.chevron_right, size: 14, color: AppColors.warmBeige),
                ],
              ),
            ),
          ),
        ],
      ],
    );
  }

  Widget _buildCaughtUpState() {
    return GlassContainer(
      margin: const EdgeInsets.only(top: 24),
      padding: const EdgeInsets.symmetric(horizontal: 24, vertical: 36),
      borderRadius: BorderRadius.circular(20),
      gradient: AppGradients.featuredCard,
      enableGlow: true,
      glowColor: AppColors.success,
      glowBlur: 20,
      borderColor: AppColors.success.withValues(alpha: 0.35),
      child: Column(
        children: [
          const SortedSticker(StickerArt.caughtUp, size: 132),
          const SizedBox(height: 16),
          Text(
            "You're all caught up.",
            style: AppTheme.brandTitle(fontSize: 18, color: AppColors.textPrimary),
          ),
          const SizedBox(height: 8),
          Text(
            'Nothing needs your attention right now. New mail and reminders '
            'will appear here automatically.',
            textAlign: TextAlign.center,
            style: AppTheme.body(fontSize: 13, color: AppColors.textSecondary, height: 1.4),
          ),
        ],
      ),
    );
  }

  Widget _buildLoadingCard() => GlassContainer(
    padding: const EdgeInsets.fromLTRB(20, 12, 20, 24),
    borderRadius: BorderRadius.circular(20),
    gradient: AppGradients.featuredCard,
    child: const Column(
      mainAxisSize: MainAxisSize.min,
      children: [
        SortedSticker(StickerArt.inbox, size: 108),
        SortedLoadingIndicator(label: 'Loading your inbox...'),
      ],
    ),
  );

  Widget _buildEmptyCard(String message) {
    return GlassContainer(
      padding: const EdgeInsets.all(16),
      borderRadius: BorderRadius.circular(12),
      borderColor: AppColors.borderLight,
      child: Center(
        child: Text(
          message,
          style: AppTheme.body(fontSize: 12, color: AppColors.textMuted),
        ),
      ),
    );
  }

  void _openEmailDetail(BuildContext context, Email email) {
    controller.markViewed(email.id);
    Navigator.push(
      context,
      MaterialPageRoute(
        builder: (_) => EmailDetailScreen(
          email: email,
          controller: controller,
        ),
      ),
    );
  }
}
