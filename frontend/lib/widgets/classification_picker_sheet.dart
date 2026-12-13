import 'package:flutter/material.dart';

import '../models/agent_analysis.dart';
import '../models/email.dart';
import '../theme/app_theme.dart';

/// Bottom sheet to manually correct an email's primary classification.
///
/// Returns the chosen [PrimaryCategory] on Save, or `null` if dismissed. The
/// four options are the canonical mutually-exclusive buckets — nothing else.
class ClassificationPickerSheet extends StatefulWidget {
  final PrimaryCategory current;

  const ClassificationPickerSheet({super.key, required this.current});

  static Future<PrimaryCategory?> show(
    BuildContext context, {
    required PrimaryCategory current,
  }) {
    return showModalBottomSheet<PrimaryCategory>(
      context: context,
      isScrollControlled: true,
      backgroundColor: AppColors.surface,
      shape: const RoundedRectangleBorder(
        borderRadius: BorderRadius.vertical(top: Radius.circular(20)),
      ),
      builder: (_) => ClassificationPickerSheet(current: current),
    );
  }

  @override
  State<ClassificationPickerSheet> createState() =>
      _ClassificationPickerSheetState();
}

class _ClassificationPickerSheetState extends State<ClassificationPickerSheet> {
  late PrimaryCategory _selected = widget.current;

  static const _order = [
    PrimaryCategory.replyRequired,
    PrimaryCategory.actionRequired,
    PrimaryCategory.important,
    PrimaryCategory.lowPriority,
  ];

  static String label(PrimaryCategory c) {
    switch (c) {
      case PrimaryCategory.replyRequired:
        return 'Reply Required';
      case PrimaryCategory.actionRequired:
        return 'Action Required';
      case PrimaryCategory.important:
        return 'Important';
      case PrimaryCategory.lowPriority:
        return 'Low Priority';
    }
  }

  @override
  Widget build(BuildContext context) {
    return Align(
      alignment: Alignment.bottomCenter,
      child: ConstrainedBox(
        constraints: BoxConstraints(
          maxWidth: 540,
          maxHeight: MediaQuery.of(context).size.height * 0.85,
        ),
        child: SafeArea(
          top: false,
          child: SingleChildScrollView(
            padding: const EdgeInsets.fromLTRB(16, 12, 16, 16),
            child: Column(
              mainAxisSize: MainAxisSize.min,
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [
            Center(
              child: Container(
                width: 36,
                height: 4,
                decoration: BoxDecoration(
                  color: AppColors.border,
                  borderRadius: BorderRadius.circular(2),
                ),
              ),
            ),
            const SizedBox(height: 14),
            Text('What’s the correct classification?',
                style: AppTheme.heading(fontSize: 18)),
            const SizedBox(height: 4),
            Text(
              'Choose where this email belongs. Sorted can use your correction for recurring mail.',
              style: AppTheme.body(fontSize: 11, color: AppColors.textMuted),
            ),
            const SizedBox(height: 12),
            for (final c in _order)
              InkWell(
                onTap: () => setState(() => _selected = c),
                borderRadius: BorderRadius.circular(10),
                child: Padding(
                  padding: const EdgeInsets.symmetric(vertical: 10, horizontal: 4),
                  child: Row(
                    children: [
                      Icon(
                        _selected == c
                            ? Icons.radio_button_checked
                            : Icons.radio_button_unchecked,
                        size: 20,
                        color: primaryCategoryColor(c),
                      ),
                      const SizedBox(width: 12),
                      Text(label(c),
                          style: AppTheme.bodyMedium(
                              fontSize: 13, color: primaryCategoryColor(c))),
                      if (c == widget.current) ...[
                        const SizedBox(width: 8),
                        Text('· current',
                            style: AppTheme.label(fontSize: 10, color: AppColors.textMuted)),
                      ],
                    ],
                  ),
                ),
              ),
            const SizedBox(height: 8),
            Row(
              children: [
                TextButton(
                  onPressed: () => Navigator.pop(context),
                  child: Text('Cancel',
                      style: AppTheme.label(fontSize: 12, color: AppColors.textMuted)),
                ),
                const Spacer(),
                ElevatedButton(
                  onPressed: _selected == widget.current
                      ? null
                      : () => Navigator.pop(context, _selected),
                  style: ElevatedButton.styleFrom(
                    backgroundColor: AppColors.warmBeige,
                    foregroundColor: AppColors.textDark,
                    disabledBackgroundColor: AppColors.warmBeige.withValues(alpha: 0.4),
                    padding: const EdgeInsets.symmetric(horizontal: 22, vertical: 10),
                    shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)),
                  ),
                  child: Text('Save',
                      style: AppTheme.heading(fontSize: 13, color: AppColors.textDark)),
                ),
              ],
            ),
              ],
            ),
          ),
        ),
      ),
    );
  }
}

/// User-facing label for a [PrimaryCategory] (shared with the detail screen).
String primaryCategoryLabel(PrimaryCategory c) =>
    _ClassificationPickerSheetState.label(c);

Color primaryCategoryColor(PrimaryCategory category) => switch (category) {
  PrimaryCategory.replyRequired => AppColors.info,
  PrimaryCategory.actionRequired => AppColors.high,
  PrimaryCategory.important => AppColors.warmBeige,
  PrimaryCategory.lowPriority => AppColors.textMuted,
};

class ClassificationBadge extends StatelessWidget {
  const ClassificationBadge({super.key, required this.category, this.onCorrect});

  final PrimaryCategory category;
  final VoidCallback? onCorrect;

  @override
  Widget build(BuildContext context) {
    final color = primaryCategoryColor(category);
    return Chip(
      label: Text(primaryCategoryLabel(category),
          style: AppTheme.label(color: color, letterSpacing: 0)),
      backgroundColor: color.withValues(alpha: 0.14),
      side: BorderSide(color: color.withValues(alpha: 0.32)),
      deleteIcon: Icon(Icons.close_rounded, color: color, size: 16),
      deleteButtonTooltipMessage: 'Correct classification',
      onDeleted: onCorrect,
      materialTapTargetSize: MaterialTapTargetSize.padded,
    );
  }
}

Future<void> correctEmailClassification(
  BuildContext context,
  Email email,
  Future<Email> Function(String, PrimaryCategory) save,
) async {
  final picked = await ClassificationPickerSheet.show(context, current: email.primaryCategory);
  if (picked == null || !context.mounted) return;
  final messenger = ScaffoldMessenger.of(context);
  try {
    final updated = await save(email.id, picked);
    if (messenger.mounted) {
      messenger.showSnackBar(SnackBar(
        content: Text('Moved to ${primaryCategoryLabel(updated.primaryCategory)}.'),
      ));
    }
  } catch (_) {
    if (messenger.mounted) {
      messenger.showSnackBar(
        const SnackBar(content: Text('Could not save classification. Try again.')),
      );
    }
  }
}
