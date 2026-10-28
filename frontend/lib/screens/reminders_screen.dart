import 'package:flutter/material.dart';
import 'package:intl/intl.dart';
import '../models/scheduled_event.dart';
import '../services/local_schedule_service.dart';
import '../state/inbox_controller.dart';
import '../theme/app_theme.dart';
import '../theme/responsive.dart';
import '../widgets/add_reminder_sheet.dart';
import '../widgets/bouncy_tap.dart';
import '../widgets/glass_container.dart';
import 'email_detail_screen.dart';

/// Grouped deadline alarms for a single email to eliminate duplicate cards.
class _GroupedDeadline {
  final String emailId;
  final String title;
  final List<ScheduledEvent> events;

  _GroupedDeadline({
    required this.emailId,
    required this.title,
    required this.events,
  });

  ScheduledEvent get nextEvent => events.first;
  DateTime get deadlineAt => events.last.scheduledAt;
}

/// Device-local reminders and deadline alarms screen.
/// Provides a clean separation between user-created reminders and
/// automated deadline alarms, eliminating visual clutter and duplicate cards.
class RemindersScreen extends StatefulWidget {
  final InboxController controller;

  const RemindersScreen({
    super.key,
    required this.controller,
  });

  @override
  State<RemindersScreen> createState() => _RemindersScreenState();
}

class _RemindersScreenState extends State<RemindersScreen> {
  int _selectedTab = 0; // 0 = My Reminders, 1 = Deadline Alarms

  @override
  Widget build(BuildContext context) {
    return ListenableBuilder(
      listenable: LocalScheduleService(),
      builder: (context, _) {
        final reminders = LocalScheduleService().reminders;
        final pending = reminders.where((r) => r.isPending).toList();
        final past = reminders.where((r) => !r.isPending).toList();

        // Deadline warnings/alarms grouped by email to eliminate duplicates
        final deadlineAlarms = LocalScheduleService().pendingDeadlineEvents;
        final groupedDeadlines = _groupDeadlineAlarms(deadlineAlarms);

        return Scaffold(
          appBar: AppBar(
            title: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  'REMINDERS',
                  style: AppTheme.brandTitle(fontSize: 18, fontWeight: FontWeight.bold),
                ),
                Text(
                  'Scheduled on this device',
                  style: AppTheme.label(fontSize: 10, color: AppColors.textMuted),
                ),
              ],
            ),
          ),
          floatingActionButton: FloatingActionButton.extended(
            onPressed: () => AddReminderSheet.show(context, controller: widget.controller),
            backgroundColor: AppColors.warmBeige,
            foregroundColor: AppColors.textDark,
            icon: const Icon(Icons.add_alarm),
            label: Text(
              'ADD REMINDER',
              style: AppTheme.label(fontSize: 11, fontWeight: FontWeight.bold, color: AppColors.textDark),
            ),
          ),
          body: SafeArea(
            top: false,
            child: ReadableWidth(
              maxWidth: 760,
              child: Column(
                children: [
                  // Sleek Segmented Pill Selector (Separates User Reminders from Deadline Alarms)
                  Padding(
                    padding: const EdgeInsets.fromLTRB(16, 8, 16, 12),
                    child: Row(
                      children: [
                        Expanded(
                          child: _buildTabPill(
                            title: 'MY REMINDERS',
                            count: pending.length,
                            isSelected: _selectedTab == 0,
                            activeColor: AppColors.warmBeige,
                            onTap: () => setState(() => _selectedTab = 0),
                          ),
                        ),
                        const SizedBox(width: 10),
                        Expanded(
                          child: _buildTabPill(
                            title: 'DEADLINE ALARMS',
                            count: groupedDeadlines.length,
                            isSelected: _selectedTab == 1,
                            activeColor: AppColors.high,
                            onTap: () => setState(() => _selectedTab = 1),
                          ),
                        ),
                      ],
                    ),
                  ),

                  // Tab Content
                  Expanded(
                    child: _selectedTab == 0
                        ? _buildUserRemindersView(context, pending, past, groupedDeadlines.length)
                        : _buildDeadlineAlarmsView(context, groupedDeadlines),
                  ),
                ],
              ),
            ),
          ),
        );
      },
    );
  }

  /// Groups flattened deadline scheduled events by email to eliminate repeated cards.
  List<_GroupedDeadline> _groupDeadlineAlarms(List<ScheduledEvent> events) {
    final Map<String, List<ScheduledEvent>> byEmail = {};
    for (final e in events) {
      final key = e.emailId ?? e.body;
      byEmail.putIfAbsent(key, () => []).add(e);
    }

    final result = byEmail.entries.map((entry) {
      final sortedEvents = List<ScheduledEvent>.from(entry.value)
        ..sort((a, b) => a.scheduledAt.compareTo(b.scheduledAt));
      return _GroupedDeadline(
        emailId: sortedEvents.first.emailId ?? '',
        title: sortedEvents.first.body,
        events: sortedEvents,
      );
    }).toList();

    // Sort by soonest upcoming alarm trigger
    result.sort((a, b) => a.nextEvent.scheduledAt.compareTo(b.nextEvent.scheduledAt));
    return result;
  }

  Widget _buildTabPill({
    required String title,
    required int count,
    required bool isSelected,
    required Color activeColor,
    required VoidCallback onTap,
  }) {
    return BouncyTap(
      onTap: onTap,
      scaleLowerBound: 0.97,
      child: Container(
        padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 10),
        decoration: BoxDecoration(
          color: isSelected
              ? activeColor.withValues(alpha: 0.16)
              : AppColors.surfaceCard.withValues(alpha: 0.45),
          borderRadius: BorderRadius.circular(12),
          border: Border.all(
            color: isSelected ? activeColor.withValues(alpha: 0.7) : AppColors.borderLight,
            width: isSelected ? 1.2 : 0.9,
          ),
          boxShadow: isSelected
              ? [
                  BoxShadow(
                    color: activeColor.withValues(alpha: 0.18),
                    blurRadius: 10,
                    offset: const Offset(0, 2),
                  ),
                ]
              : null,
        ),
        child: Row(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            Flexible(
              child: Text(
                title,
                maxLines: 1,
                overflow: TextOverflow.ellipsis,
                style: AppTheme.heading(
                  fontSize: 11,
                  fontWeight: isSelected ? FontWeight.bold : FontWeight.w600,
                  color: isSelected ? activeColor : AppColors.textMuted,
                ),
              ),
            ),
            const SizedBox(width: 6),
            Container(
              padding: const EdgeInsets.symmetric(horizontal: 6, vertical: 2),
              decoration: BoxDecoration(
                color: isSelected
                    ? activeColor.withValues(alpha: 0.25)
                    : AppColors.mutedSlate.withValues(alpha: 0.2),
                borderRadius: BorderRadius.circular(6),
              ),
              child: Text(
                '$count',
                style: AppTheme.mono(
                  fontSize: 10,
                  fontWeight: FontWeight.bold,
                  color: isSelected ? activeColor : AppColors.textSecondary,
                ),
              ),
            ),
          ],
        ),
      ),
    );
  }

  /// View for User-created reminders.
  Widget _buildUserRemindersView(
    BuildContext context,
    List<ScheduledEvent> pending,
    List<ScheduledEvent> past,
    int autoAlarmsCount,
  ) {
    if (pending.isEmpty && past.isEmpty) {
      return _buildEmptyReminders(context, autoAlarmsCount);
    }

    return ListView(
      // Padding with 96 bottom inset so content is never hidden behind the FAB
      padding: const EdgeInsets.fromLTRB(16, 4, 16, 96),
      children: [
        if (pending.isNotEmpty) ...[
          _buildSectionHeader('UPCOMING', pending.length, AppColors.warmBeige),
          const SizedBox(height: 8),
          ...pending.map((r) => _buildReminderCard(context, r)),
          const SizedBox(height: 18),
        ],
        if (past.isNotEmpty) ...[
          _buildSectionHeader('PAST', past.length, AppColors.mutedSlate),
          const SizedBox(height: 8),
          ...past.map((r) => _buildReminderCard(context, r)),
        ],
      ],
    );
  }

  /// Empty state for User Reminders.
  Widget _buildEmptyReminders(BuildContext context, int autoAlarmsCount) {
    return Center(
      child: SingleChildScrollView(
        padding: const EdgeInsets.fromLTRB(24, 16, 24, 96),
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            Container(
              padding: const EdgeInsets.all(20),
              decoration: BoxDecoration(
                color: AppColors.warmBeige.withValues(alpha: 0.1),
                shape: BoxShape.circle,
                border: Border.all(
                  color: AppColors.warmBeige.withValues(alpha: 0.25),
                  width: 1.5,
                ),
              ),
              child: const Icon(Icons.alarm_add_outlined, size: 38, color: AppColors.warmBeige),
            ),
            const SizedBox(height: 16),
            Text(
              'No Custom Reminders Set',
              style: AppTheme.heading(fontSize: 16, fontWeight: FontWeight.bold),
            ),
            const SizedBox(height: 8),
            Text(
              'Create personal reminders for any email or follow-up note to stay on track.',
              textAlign: TextAlign.center,
              style: AppTheme.body(fontSize: 13, color: AppColors.textMuted),
            ),
            const SizedBox(height: 20),
            ElevatedButton.icon(
              onPressed: () => AddReminderSheet.show(context, controller: widget.controller),
              icon: const Icon(Icons.add_alarm, size: 16),
              label: const Text('SCHEDULE A REMINDER'),
              style: ElevatedButton.styleFrom(
                backgroundColor: AppColors.warmBeige,
                foregroundColor: AppColors.textDark,
                padding: const EdgeInsets.symmetric(horizontal: 20, vertical: 12),
                shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)),
              ),
            ),
            if (autoAlarmsCount > 0) ...[
              const SizedBox(height: 28),
              BouncyTap(
                onTap: () => setState(() => _selectedTab = 1),
                child: Container(
                  padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 10),
                  decoration: BoxDecoration(
                    color: AppColors.surfaceCard.withValues(alpha: 0.6),
                    borderRadius: BorderRadius.circular(12),
                    border: Border.all(color: AppColors.high.withValues(alpha: 0.3)),
                  ),
                  child: Row(
                    mainAxisSize: MainAxisSize.min,
                    children: [
                      const Icon(Icons.alarm_on, size: 16, color: AppColors.high),
                      const SizedBox(width: 8),
                      Text(
                        '$autoAlarmsCount Automated Deadline Alarm${autoAlarmsCount == 1 ? '' : 's'} Active',
                        style: AppTheme.label(fontSize: 11, color: AppColors.high, fontWeight: FontWeight.bold),
                      ),
                      const SizedBox(width: 6),
                      const Icon(Icons.arrow_forward_ios, size: 10, color: AppColors.high),
                    ],
                  ),
                ),
              ),
            ],
          ],
        ),
      ),
    );
  }

  /// View for Automated Deadline Alarms (each email unified into one clean card).
  Widget _buildDeadlineAlarmsView(
    BuildContext context,
    List<_GroupedDeadline> groupedDeadlines,
  ) {
    if (groupedDeadlines.isEmpty) {
      return Center(
        child: SingleChildScrollView(
          padding: const EdgeInsets.all(24),
          child: Column(
            mainAxisAlignment: MainAxisAlignment.center,
            children: [
              const Icon(Icons.check_circle_outline, size: 48, color: AppColors.success),
              const SizedBox(height: 12),
              Text(
                'No Active Deadline Alarms',
                style: AppTheme.heading(fontSize: 15, color: AppColors.textSecondary),
              ),
              const SizedBox(height: 6),
              Text(
                'Alarms are automatically scheduled for emails with deadlines. All commitments are currently clear.',
                textAlign: TextAlign.center,
                style: AppTheme.body(fontSize: 12, color: AppColors.textMuted),
              ),
            ],
          ),
        ),
      );
    }

    return ListView(
      // Padding with 96 bottom inset so content is never hidden behind the FAB
      padding: const EdgeInsets.fromLTRB(16, 4, 16, 96),
      children: [
        Row(
          mainAxisAlignment: MainAxisAlignment.spaceBetween,
          children: [
            _buildSectionHeader(
              'ACTIVE COMMITMENT ALARMS',
              groupedDeadlines.length,
              AppColors.high,
            ),
            Text(
              'Synced with deadlines',
              style: AppTheme.label(fontSize: 10, color: AppColors.textMuted),
            ),
          ],
        ),
        const SizedBox(height: 10),
        ...groupedDeadlines.map((g) => _buildGroupedDeadlineCard(context, g)),
      ],
    );
  }

  Widget _buildSectionHeader(String title, int count, Color color) {
    return Row(
      mainAxisSize: MainAxisSize.min,
      children: [
        Flexible(
          child: Text(
            title,
            maxLines: 1,
            overflow: TextOverflow.ellipsis,
            style: AppTheme.heading(
              fontSize: 12,
              fontWeight: FontWeight.bold,
              color: AppColors.textSecondary,
            ),
          ),
        ),
        const SizedBox(width: 8),
        Container(
          padding: const EdgeInsets.symmetric(horizontal: 6, vertical: 1),
          decoration: BoxDecoration(
            color: color.withValues(alpha: 0.18),
            borderRadius: BorderRadius.circular(6),
          ),
          child: Text(
            '$count',
            style: AppTheme.mono(fontSize: 10, color: color, fontWeight: FontWeight.bold),
          ),
        ),
      ],
    );
  }

  /// Single unified card for an email's deadline alarms.
  /// Eliminates the duplicate cards by showing one card with clean timeline stage pills.
  Widget _buildGroupedDeadlineCard(BuildContext context, _GroupedDeadline grouped) {
    final nextEvent = grouped.nextEvent;
    final deadline = grouped.deadlineAt;
    final localDeadline = deadline.toLocal();
    final now = DateTime.now();
    final diff = nextEvent.scheduledAt.difference(now);

    String timeUntilNext;
    if (diff.isNegative) {
      timeUntilNext = 'Due now';
    } else if (diff.inDays > 0) {
      timeUntilNext = 'Next in ${diff.inDays}d ${diff.inHours % 24}h';
    } else if (diff.inHours > 0) {
      timeUntilNext = 'Next in ${diff.inHours}h ${diff.inMinutes % 60}m';
    } else {
      timeUntilNext = 'Next in ${diff.inMinutes}m';
    }

    return BouncyTap(
      onTap: () {
        if (grouped.emailId.isNotEmpty) {
          _openEmail(context, grouped.emailId);
        }
      },
      scaleLowerBound: 0.985,
      child: GlassContainer(
        margin: const EdgeInsets.only(bottom: 12),
        borderRadius: BorderRadius.circular(16),
        borderColor: AppColors.high.withValues(alpha: 0.45),
        gradient: AppGradients.criticalCard,
        enableGlow: true,
        glowColor: AppColors.high,
        glowBlur: 14,
        padding: const EdgeInsets.all(14),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            // Top Row: Armed Status Badge & Countdown to Next Alert
            Row(
              mainAxisAlignment: MainAxisAlignment.spaceBetween,
              children: [
                Container(
                  padding: const EdgeInsets.symmetric(horizontal: 7, vertical: 3),
                  decoration: BoxDecoration(
                    color: AppColors.high.withValues(alpha: 0.18),
                    borderRadius: BorderRadius.circular(6),
                    border: Border.all(
                      color: AppColors.high.withValues(alpha: 0.4),
                      width: 0.8,
                    ),
                  ),
                  child: Row(
                    mainAxisSize: MainAxisSize.min,
                    children: [
                      const Icon(Icons.alarm_on, size: 12, color: AppColors.high),
                      const SizedBox(width: 4),
                      Text(
                        'ALARM ARMED',
                        style: AppTheme.mono(
                          fontSize: 9,
                          fontWeight: FontWeight.bold,
                          color: AppColors.high,
                        ),
                      ),
                    ],
                  ),
                ),
                const SizedBox(width: 8),
                Flexible(
                  child: Text(
                    timeUntilNext,
                    maxLines: 1,
                    overflow: TextOverflow.ellipsis,
                    style: AppTheme.mono(
                      fontSize: 11,
                      color: AppColors.warmBeige,
                      fontWeight: FontWeight.bold,
                    ),
                  ),
                ),
              ],
            ),
            const SizedBox(height: 10),
            // Subject title
            Text(
              grouped.title,
              maxLines: 2,
              overflow: TextOverflow.ellipsis,
              style: AppTheme.heading(fontSize: 14, fontWeight: FontWeight.w600),
            ),
            const SizedBox(height: 8),
            // Final Deadline
            Row(
              children: [
                const Icon(Icons.event_outlined, size: 13, color: AppColors.textMuted),
                const SizedBox(width: 5),
                Text(
                  'Final Deadline: ',
                  style: AppTheme.body(fontSize: 11, color: AppColors.textMuted),
                ),
                Expanded(
                  child: Text(
                    DateFormat('EEE, MMM d · hh:mm a').format(localDeadline),
                    maxLines: 1,
                    overflow: TextOverflow.ellipsis,
                    style: AppTheme.mono(
                      fontSize: 11,
                      fontWeight: FontWeight.bold,
                      color: AppColors.textPrimary,
                    ),
                  ),
                ),
              ],
            ),
            const SizedBox(height: 12),
            // Timeline of Trigger Stages
            Container(
              padding: const EdgeInsets.all(8),
              decoration: BoxDecoration(
                color: AppColors.surface.withValues(alpha: 0.6),
                borderRadius: BorderRadius.circular(10),
                border: Border.all(color: AppColors.borderLight.withValues(alpha: 0.5)),
              ),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(
                    'ARMED TRIGGER STAGES',
                    style: AppTheme.label(
                      fontSize: 9,
                      color: AppColors.textMuted,
                      fontWeight: FontWeight.bold,
                    ),
                  ),
                  const SizedBox(height: 6),
                  Wrap(
                    spacing: 6,
                    runSpacing: 6,
                    children: grouped.events.map((e) {
                      final isNext = e.id == nextEvent.id;
                      final localTime = e.scheduledAt.toLocal();
                      String stageLabel;
                      if (e.type == ScheduledEventType.deadlineDue) {
                        stageLabel = 'At Deadline';
                      } else if (e.title.toLowerCase().contains('1d') ||
                          e.title.toLowerCase().contains('24h')) {
                        stageLabel = '1d Before';
                      } else if (e.title.toLowerCase().contains('1h')) {
                        stageLabel = '1h Before';
                      } else {
                        stageLabel = e.title;
                      }

                      return Container(
                        padding: const EdgeInsets.symmetric(horizontal: 7, vertical: 3),
                        decoration: BoxDecoration(
                          color: isNext
                              ? AppColors.high.withValues(alpha: 0.22)
                              : AppColors.surfaceCard,
                          borderRadius: BorderRadius.circular(6),
                          border: Border.all(
                            color: isNext ? AppColors.high : AppColors.borderLight,
                            width: isNext ? 1.0 : 0.8,
                          ),
                        ),
                        child: Row(
                          mainAxisSize: MainAxisSize.min,
                          children: [
                            Icon(
                              isNext ? Icons.notifications_active : Icons.schedule,
                              size: 11,
                              color: isNext ? AppColors.high : AppColors.textMuted,
                            ),
                            const SizedBox(width: 4),
                            Text(
                              '$stageLabel (${DateFormat('MMM d, h:mm a').format(localTime)})',
                              style: AppTheme.mono(
                                fontSize: 9,
                                fontWeight: isNext ? FontWeight.bold : FontWeight.normal,
                                color: isNext ? AppColors.textPrimary : AppColors.textMuted,
                              ),
                            ),
                          ],
                        ),
                      );
                    }).toList(),
                  ),
                ],
              ),
            ),
            const SizedBox(height: 10),
            const Divider(color: AppColors.borderLight, height: 1),
            const SizedBox(height: 4),
            // Card Footer
            Row(
              mainAxisAlignment: MainAxisAlignment.spaceBetween,
              children: [
                if (grouped.emailId.isNotEmpty)
                  TextButton.icon(
                    onPressed: () => _dismissDeadline(context, grouped.emailId),
                    icon: const Icon(Icons.strikethrough_s, size: 13, color: AppColors.critical),
                    label: const Text('Cross out deadline'),
                    style: TextButton.styleFrom(
                      foregroundColor: AppColors.critical,
                      padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 2),
                      visualDensity: VisualDensity.compact,
                    ),
                  )
                else
                  Text(
                    'Auto-clears when email is resolved',
                    style: AppTheme.label(fontSize: 10, color: AppColors.textMuted),
                  ),
                if (grouped.emailId.isNotEmpty)
                  TextButton.icon(
                    onPressed: () => _openEmail(context, grouped.emailId),
                    icon: const Icon(Icons.open_in_new, size: 13),
                    label: const Text('Open Email'),
                    style: TextButton.styleFrom(
                      foregroundColor: AppColors.warmBeige,
                      padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 2),
                      visualDensity: VisualDensity.compact,
                    ),
                  ),
              ],
            ),
          ],
        ),
      ),
    );
  }

  /// Card for user-created reminders.
  Widget _buildReminderCard(BuildContext context, ScheduledEvent reminder) {
    final isPending = reminder.isPending;
    final local = reminder.scheduledAt.toLocal();
    const accent = AppColors.warmBeige;

    return GlassContainer(
      margin: const EdgeInsets.only(bottom: 10),
      borderRadius: BorderRadius.circular(14),
      borderColor: isPending ? accent.withValues(alpha: 0.5) : AppColors.border,
      gradient: AppGradients.card,
      enableGlow: isPending,
      glowColor: accent,
      glowBlur: 14,
      padding: const EdgeInsets.all(14),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            mainAxisAlignment: MainAxisAlignment.spaceBetween,
            children: [
              Expanded(
                child: Row(
                  children: [
                    Icon(
                      !isPending ? Icons.history : Icons.alarm,
                      size: 14,
                      color: isPending ? accent : AppColors.mutedSlate,
                    ),
                    const SizedBox(width: 6),
                    Expanded(
                      child: Text(
                        reminder.status.name.toUpperCase(),
                        maxLines: 1,
                        overflow: TextOverflow.ellipsis,
                        style: AppTheme.mono(
                          fontSize: 9,
                          fontWeight: FontWeight.bold,
                          color: isPending ? accent : AppColors.mutedSlate,
                        ),
                      ),
                    ),
                  ],
                ),
              ),
              const SizedBox(width: 8),
              Flexible(
                child: Text(
                  DateFormat('EEE, MMM d · hh:mm a').format(local),
                  maxLines: 1,
                  overflow: TextOverflow.ellipsis,
                  softWrap: false,
                  style: AppTheme.mono(
                    fontSize: 11,
                    color: AppColors.textPrimary,
                    fontWeight: FontWeight.bold,
                  ),
                ),
              ),
            ],
          ),
          const SizedBox(height: 8),
          Text(
            reminder.body,
            style: AppTheme.heading(fontSize: 14),
          ),
          if (isPending) ...[
            const SizedBox(height: 10),
            const Divider(color: AppColors.borderLight, height: 1),
            const SizedBox(height: 6),
            Wrap(
              alignment: WrapAlignment.spaceBetween,
              spacing: 8,
              runSpacing: 4,
              crossAxisAlignment: WrapCrossAlignment.center,
              children: [
                if (reminder.emailId != null)
                  TextButton.icon(
                    onPressed: () => _openEmail(context, reminder.emailId!),
                    icon: const Icon(Icons.open_in_new, size: 14),
                    label: const Text('Open Email'),
                    style: TextButton.styleFrom(
                      foregroundColor: AppColors.warmBeige,
                      padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 4),
                      visualDensity: VisualDensity.compact,
                    ),
                  ),
                Wrap(
                  spacing: 4,
                  runSpacing: 4,
                  crossAxisAlignment: WrapCrossAlignment.center,
                  children: [
                    TextButton.icon(
                      onPressed: () => _reschedule(context, reminder),
                      icon: const Icon(Icons.edit_calendar_outlined, size: 14),
                      label: const Text('Reschedule'),
                      style: TextButton.styleFrom(
                        foregroundColor: AppColors.textSecondary,
                        padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 4),
                        visualDensity: VisualDensity.compact,
                      ),
                    ),
                    TextButton.icon(
                      onPressed: () => LocalScheduleService().cancel(reminder.id),
                      icon: const Icon(Icons.close, size: 14),
                      label: const Text('Cancel'),
                      style: TextButton.styleFrom(
                        foregroundColor: AppColors.critical,
                        padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 4),
                        visualDensity: VisualDensity.compact,
                      ),
                    ),
                  ],
                ),
              ],
            ),
          ],
        ],
      ),
    );
  }

  Future<void> _dismissDeadline(BuildContext context, String emailId) async {
    final success = await widget.controller.dismissDeadline(emailId);
    if (!context.mounted) return;
    if (success) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(
          content: Text('Crossed out deadline and cancelled automated alarms.'),
          behavior: SnackBarBehavior.floating,
        ),
      );
    }
  }

  void _openEmail(BuildContext context, String emailId) {
    final email = widget.controller.allEmails.where((e) => e.id == emailId).firstOrNull ??
        widget.controller.resolvedEmails.where((e) => e.id == emailId).firstOrNull;
    if (email != null) {
      Navigator.push(
        context,
        MaterialPageRoute(
          builder: (_) => EmailDetailScreen(email: email, controller: widget.controller),
        ),
      );
    } else {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('That email is no longer in the current inbox.')),
      );
    }
  }

  Future<void> _reschedule(BuildContext context, ScheduledEvent reminder) async {
    final now = DateTime.now();
    final date = await showDatePicker(
      context: context,
      initialDate: reminder.scheduledAt.toLocal().isAfter(now) ? reminder.scheduledAt.toLocal() : now,
      firstDate: now,
      lastDate: now.add(const Duration(days: 60)),
      builder: (context, child) => Theme(
        data: ThemeData.dark().copyWith(
          colorScheme: const ColorScheme.dark(
            primary: AppColors.warmBeige,
            onPrimary: AppColors.textDark,
            surface: AppColors.surface,
            onSurface: AppColors.textPrimary,
          ),
        ),
        child: child!,
      ),
    );
    if (date == null || !context.mounted) return;

    final time = await showTimePicker(
      context: context,
      initialTime: TimeOfDay.fromDateTime(now.add(const Duration(hours: 1))),
      builder: (context, child) => Theme(
        data: ThemeData.dark().copyWith(
          colorScheme: const ColorScheme.dark(
            primary: AppColors.warmBeige,
            onPrimary: AppColors.textDark,
            surface: AppColors.surface,
            onSurface: AppColors.textPrimary,
          ),
        ),
        child: child!,
      ),
    );
    if (time == null || !context.mounted) return;

    final picked = DateTime(date.year, date.month, date.day, time.hour, time.minute);
    if (picked.isBefore(DateTime.now())) {
      ScaffoldMessenger.of(context)
          .showSnackBar(const SnackBar(content: Text('Please choose a future time')));
      return;
    }
    await LocalScheduleService().reschedule(reminder.id, picked);
  }
}
