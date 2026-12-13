import 'package:flutter/material.dart';
import '../theme/app_theme.dart';

class CountdownTimerView extends StatelessWidget {
  final DateTime deadline;
  final bool isLarge;
  final bool showLabel;

  const CountdownTimerView({
    super.key,
    required this.deadline,
    this.isLarge = false,
    this.showLabel = true,
  });

  @override
  Widget build(BuildContext context) {
    final difference = deadline.difference(DateTime.now());
    final urgency = DeadlineUrgency.fromRemaining(difference);
    final color = urgency.color;

    if (urgency == DeadlineUrgency.expired) {
      return Text(
        urgency.label,
        style: AppTheme.mono(
          fontSize: isLarge ? 14 : 11,
          color: color,
          fontWeight: FontWeight.bold,
        ),
      );
    }

    final hours = difference.inHours;
    final minutes = difference.inMinutes % 60;
    final seconds = difference.inSeconds % 60;

    final formatted =
        '${hours.toString().padLeft(2, '0')}:${minutes.toString().padLeft(2, '0')}:${seconds.toString().padLeft(2, '0')}';

    return DecoratedBox(
      decoration: BoxDecoration(
        color: color.withValues(alpha: 0.12),
        borderRadius: BorderRadius.circular(8),
      ),
      child: Padding(
        padding: const EdgeInsets.symmetric(horizontal: 7, vertical: 4),
        child: Row(
          mainAxisSize: MainAxisSize.min,
          crossAxisAlignment: CrossAxisAlignment.center,
          children: [
            Icon(Icons.timer_outlined, size: isLarge ? 16 : 13, color: color),
            const SizedBox(width: 4),
            // Narrow cards still have room for the icon and time at large text scales.
            Flexible(
              child: Text(
                formatted,
                maxLines: 1,
                overflow: TextOverflow.ellipsis,
                softWrap: false,
                style: AppTheme.countdown(
                  fontSize: isLarge ? 15 : 12,
                  color: color,
                ),
              ),
            ),
            if (showLabel) ...[
              const SizedBox(width: 4),
              Flexible(
                child: Text(
                  urgency.label,
                  maxLines: 1,
                  overflow: TextOverflow.ellipsis,
                  softWrap: false,
                  style: AppTheme.label(
                    fontSize: isLarge ? 12 : 10,
                    color: color,
                    fontWeight: FontWeight.bold,
                  ),
                ),
              ),
            ],
          ],
        ),
      ),
    );
  }
}
