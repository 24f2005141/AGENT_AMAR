import 'package:flutter/material.dart';

import '../widgets/sorted_sticker.dart';
import '../models/email.dart';
import '../state/inbox_controller.dart';
import '../theme/app_theme.dart';
import '../widgets/classification_picker_sheet.dart';
import '../theme/responsive.dart';
import '../widgets/bouncy_tap.dart';
import '../widgets/deadline_card.dart';
import 'email_detail_screen.dart';

class DeadlinesScreen extends StatefulWidget {
  final InboxController controller;

  const DeadlinesScreen({
    super.key,
    required this.controller,
  });

  @override
  State<DeadlinesScreen> createState() => _DeadlinesScreenState();
}

class _DeadlinesScreenState extends State<DeadlinesScreen> {
  bool _hideExpired = false;

  Future<void> _confirmClearExpired(BuildContext context, int count) async {
    final confirmed = await showDialog<bool>(
      context: context,
      builder: (ctx) => AlertDialog(
        backgroundColor: AppColors.surface,
        title: Row(
          children: [
            const Icon(Icons.auto_delete_outlined, color: AppColors.critical, size: 22),
            const SizedBox(width: 8),
            Text(
              'Clear Expired Deadlines',
              style: AppTheme.heading(fontSize: 16),
            ),
          ],
        ),
        content: Text(
          'Remove $count expired deadline${count == 1 ? '' : 's'} from your active timeline?\n\n'
          'This resolves them even if they are unread, so they no longer clutter your commitments monitor.\n\n'
          'Your Gmail emails are never deleted.',
          style: AppTheme.body(fontSize: 13, color: AppColors.textSecondary),
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(ctx, false),
            child: Text('Cancel', style: AppTheme.body(color: AppColors.textMuted)),
          ),
          FilledButton(
            onPressed: () => Navigator.pop(ctx, true),
            style: FilledButton.styleFrom(
              backgroundColor: AppColors.critical,
              foregroundColor: AppColors.textPrimary,
            ),
            child: Text('Clear Expired ($count)'),
          ),
        ],
      ),
    );

    if (confirmed == true && mounted) {
      final cleared = await widget.controller.clearExpiredDeadlines(evenIfUnread: true);
      if (context.mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            content: Text(
              cleared > 0
                  ? 'Cleared $cleared expired deadline${cleared == 1 ? '' : 's'}.'
                  : 'No expired deadlines to clear.',
            ),
          ),
        );
      }
    }
  }

  @override
  Widget build(BuildContext context) {
    return ListenableBuilder(
      listenable: widget.controller,
      builder: (context, _) {
        final now = DateTime.now();
        final todayEnd = DateTime(now.year, now.month, now.day, 23, 59, 59);
        final tomorrowEnd = DateTime(now.year, now.month, now.day + 1, 23, 59, 59);
        final weekEnd = now.add(const Duration(days: 7));

        final allDeadlines = widget.controller.deadlineEmails;

        // Correct temporal partitioning: expired items are strictly before now
        final expiredItems = allDeadlines.where((e) {
          final d = e.analysis.deadline!;
          return d.isBefore(now);
        }).toList();

        final todayItems = allDeadlines.where((e) {
          final d = e.analysis.deadline!;
          return !d.isBefore(now) && d.isBefore(todayEnd);
        }).toList();

        final tomorrowItems = allDeadlines.where((e) {
          final d = e.analysis.deadline!;
          return d.isAfter(todayEnd) && d.isBefore(tomorrowEnd);
        }).toList();

        final thisWeekItems = allDeadlines.where((e) {
          final d = e.analysis.deadline!;
          return d.isAfter(tomorrowEnd) && d.isBefore(weekEnd);
        }).toList();

        final laterItems = allDeadlines.where((e) {
          final d = e.analysis.deadline!;
          return d.isAfter(weekEnd);
        }).toList();

        final visibleDeadlinesCount = _hideExpired
            ? allDeadlines.length - expiredItems.length
            : allDeadlines.length;

        return Scaffold(
          appBar: AppBar(
            backgroundColor: AppColors.tintedSurface(AppColors.success),
            title: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  'DEADLINES',
                  style: AppTheme.brandTitle(fontSize: 18, fontWeight: FontWeight.bold),
                ),
                Text(
                  'Chronological commitment monitor',
                  style: AppTheme.label(fontSize: 10, color: AppColors.textMuted),
                ),
              ],
            ),
            actions: [
              if (expiredItems.isNotEmpty) ...[
                IconButton(
                  onPressed: () => _confirmClearExpired(context, expiredItems.length),
                  icon: const Icon(Icons.auto_delete_outlined, color: AppColors.critical),
                  tooltip: 'Clear Expired Deadlines (${expiredItems.length})',
                ),
                IconButton(
                  onPressed: () {
                    setState(() {
                      _hideExpired = !_hideExpired;
                    });
                  },
                  icon: Icon(
                    _hideExpired ? Icons.visibility_off_outlined : Icons.visibility_outlined,
                    color: AppColors.textSecondary,
                  ),
                  tooltip: _hideExpired ? 'Show Expired' : 'Hide Expired',
                ),
              ],
            ],
          ),
          body: SafeArea(
            top: false,
            child: RefreshIndicator(
              onRefresh: widget.controller.loadData,
              color: AppColors.warmBeige,
              backgroundColor: AppColors.surface,
              child: ReadableWidth(
                maxWidth: 760,
                child: visibleDeadlinesCount == 0
                    ? Center(
                        child: SingleChildScrollView(
                          padding: const EdgeInsets.all(24),
                          child: Column(
                            mainAxisSize: MainAxisSize.min,
                            children: [
                              const SortedSticker(StickerArt.deadline, size: 136),
                              const SizedBox(height: 12),
                              Text(
                                _hideExpired && expiredItems.isNotEmpty
                                    ? 'All upcoming deadlines clear (expired hidden).'
                                    : 'No active deadlines detected in inbox.',
                                style: AppTheme.body(fontSize: 14, color: AppColors.textMuted),
                                textAlign: TextAlign.center,
                              ),
                              if (expiredItems.isNotEmpty && _hideExpired) ...[
                                const SizedBox(height: 12),
                                TextButton.icon(
                                  onPressed: () => setState(() => _hideExpired = false),
                                  icon: const Icon(Icons.visibility_outlined, size: 16),
                                  label: Text('Show ${expiredItems.length} Expired'),
                                  style: TextButton.styleFrom(foregroundColor: AppColors.warmBeige),
                                ),
                              ],
                            ],
                          ),
                        ),
                      )
                    : ListView(
                        padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 12),
                        children: [
                          if (expiredItems.isNotEmpty && !_hideExpired) ...[
                            _buildExpiredSectionHeader(context, expiredItems.length),
                            const SizedBox(height: 8),
                            ...expiredItems.map((e) => DeadlineCard(
                                  email: e,
                                  onCorrectClassification: () => correctEmailClassification(
                                    context, e, widget.controller.submitClassificationFeedback,
                                  ),
                                  onOpen: () => _openEmail(context, e),
                                  onMarkDone: () => widget.controller.markComplete(e.id),
                                  onDismissDeadline: () => _dismissDeadline(context, e),
                                )),
                            const SizedBox(height: 20),
                          ],
                          if (todayItems.isNotEmpty) ...[
                            _buildSectionHeader('TODAY', todayItems.length, color: DeadlineUrgency.today.color),
                            const SizedBox(height: 8),
                            ...todayItems.map((e) => DeadlineCard(
                                  email: e,
                                  onCorrectClassification: () => correctEmailClassification(
                                    context, e, widget.controller.submitClassificationFeedback,
                                  ),
                                  onOpen: () => _openEmail(context, e),
                                  onMarkDone: () => widget.controller.markComplete(e.id),
                                  onDismissDeadline: () => _dismissDeadline(context, e),
                                )),
                            const SizedBox(height: 16),
                          ],
                          if (tomorrowItems.isNotEmpty) ...[
                            _buildSectionHeader('TOMORROW', tomorrowItems.length, color: DeadlineUrgency.upcoming.color),
                            const SizedBox(height: 8),
                            ...tomorrowItems.map((e) => DeadlineCard(
                                  email: e,
                                  onCorrectClassification: () => correctEmailClassification(
                                    context, e, widget.controller.submitClassificationFeedback,
                                  ),
                                  onOpen: () => _openEmail(context, e),
                                  onMarkDone: () => widget.controller.markComplete(e.id),
                                  onDismissDeadline: () => _dismissDeadline(context, e),
                                )),
                            const SizedBox(height: 16),
                          ],
                          if (thisWeekItems.isNotEmpty) ...[
                            _buildSectionHeader('THIS WEEK', thisWeekItems.length, color: DeadlineUrgency.upcoming.color),
                            const SizedBox(height: 8),
                            ...thisWeekItems.map((e) => DeadlineCard(
                                  email: e,
                                  onCorrectClassification: () => correctEmailClassification(
                                    context, e, widget.controller.submitClassificationFeedback,
                                  ),
                                  onOpen: () => _openEmail(context, e),
                                  onMarkDone: () => widget.controller.markComplete(e.id),
                                  onDismissDeadline: () => _dismissDeadline(context, e),
                                )),
                            const SizedBox(height: 16),
                          ],
                          if (laterItems.isNotEmpty) ...[
                            _buildSectionHeader('LATER', laterItems.length),
                            const SizedBox(height: 8),
                            ...laterItems.map((e) => DeadlineCard(
                                  email: e,
                                  onCorrectClassification: () => correctEmailClassification(
                                    context, e, widget.controller.submitClassificationFeedback,
                                  ),
                                  onOpen: () => _openEmail(context, e),
                                  onMarkDone: () => widget.controller.markComplete(e.id),
                                  onDismissDeadline: () => _dismissDeadline(context, e),
                                )),
                            const SizedBox(height: 16),
                          ],
                        ],
                      ),
              ),
            ),
          ),
        );
      },
    );
  }

  Widget _buildExpiredSectionHeader(BuildContext context, int count) {
    return Row(
      mainAxisAlignment: MainAxisAlignment.spaceBetween,
      children: [
        Row(
          mainAxisSize: MainAxisSize.min,
          children: [
            Container(
              width: 8,
              height: 8,
              margin: const EdgeInsets.only(right: 6),
              decoration: const BoxDecoration(
                color: AppColors.critical,
                shape: BoxShape.circle,
              ),
            ),
            Text(
              'EXPIRED / OVERDUE',
              style: AppTheme.heading(
                fontSize: 13,
                fontWeight: FontWeight.bold,
                color: AppColors.critical,
              ),
            ),
            const SizedBox(width: 6),
            Container(
              padding: const EdgeInsets.symmetric(horizontal: 6, vertical: 1),
              decoration: BoxDecoration(
                color: AppColors.critical.withValues(alpha: 0.2),
                borderRadius: BorderRadius.circular(4),
              ),
              child: Text(
                '$count',
                style: AppTheme.mono(
                  fontSize: 10,
                  fontWeight: FontWeight.bold,
                  color: AppColors.critical,
                ),
              ),
            ),
          ],
        ),
        BouncyTap(
          onTap: () => _confirmClearExpired(context, count),
          child: Container(
            padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 4),
            decoration: BoxDecoration(
              color: AppColors.critical.withValues(alpha: 0.15),
              borderRadius: BorderRadius.circular(6),
              border: Border.all(color: AppColors.critical.withValues(alpha: 0.4)),
            ),
            child: Row(
              mainAxisSize: MainAxisSize.min,
              children: [
                const Icon(Icons.clear_all, size: 14, color: AppColors.critical),
                const SizedBox(width: 4),
                Text(
                  'CLEAR EXPIRED',
                  style: AppTheme.mono(
                    fontSize: 9,
                    fontWeight: FontWeight.bold,
                    color: AppColors.critical,
                  ),
                ),
              ],
            ),
          ),
        ),
      ],
    );
  }

  Widget _buildSectionHeader(String title, int count, {Color color = AppColors.textMuted}) {
    return Row(
      children: [
        Container(
          width: 8,
          height: 8,
          margin: const EdgeInsets.only(right: 6),
          decoration: BoxDecoration(
            color: color,
            shape: BoxShape.circle,
          ),
        ),
        Flexible(
          child: Text(
            title,
            maxLines: 1,
            overflow: TextOverflow.ellipsis,
            style: AppTheme.heading(
              fontSize: 13,
              fontWeight: FontWeight.bold,
              color: color,
            ),
          ),
        ),
        const SizedBox(width: 6),
        Container(
          padding: const EdgeInsets.symmetric(horizontal: 5, vertical: 1),
          decoration: BoxDecoration(
            color: color.withValues(alpha: 0.14),
            borderRadius: BorderRadius.circular(4),
          ),
          child: Text(
            '$count',
            style: AppTheme.mono(
              fontSize: 10,
              fontWeight: FontWeight.bold,
              color: color,
            ),
          ),
        ),
      ],
    );
  }

  Future<void> _dismissDeadline(BuildContext context, Email email) async {
    final success = await widget.controller.dismissDeadline(email.id);
    if (!context.mounted) return;
    if (success) {
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(
          content: Text('Crossed out deadline for "${email.subject}"'),
          behavior: SnackBarBehavior.floating,
        ),
      );
    }
  }

  void _openEmail(BuildContext context, Email email) {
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
  }
}
