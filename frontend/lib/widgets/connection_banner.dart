import 'package:flutter/material.dart';

import '../theme/app_theme.dart';

/// A one-line status strip above the inbox.
///
/// Used for the two states where the app keeps working on what the device
/// already stored, but the user needs to know that what they are looking at is
/// not live: the backend is unreachable, or it has rejected this session.
/// Neither signs the user out — see [AuthController.onSessionExpired] — so the
/// banner is the only thing that tells them, and it has to say what still
/// works, not just what broke.
class ConnectionBanner extends StatelessWidget {
  final IconData icon;
  final Color accent;
  final String title;
  final String message;

  /// Optional call to action, e.g. "Sign in".
  final String? actionLabel;
  final VoidCallback? onAction;

  const ConnectionBanner({
    super.key,
    required this.icon,
    required this.accent,
    required this.title,
    required this.message,
    this.actionLabel,
    this.onAction,
  });

  /// The backend could not be reached. The inbox below is the device's own
  /// copy, which is why this is informational rather than an error state.
  factory ConnectionBanner.offline() => const ConnectionBanner(
        icon: Icons.cloud_off_outlined,
        accent: AppColors.low,
        title: 'Offline — showing saved mail',
        message:
            "Can't reach the server. Your saved emails are below; anything "
            'that needs the server will say so.',
      );

  /// The backend rejected the stored session. Signing out is the user's call,
  /// so this offers the action instead of taking it.
  factory ConnectionBanner.sessionExpired({required VoidCallback onSignIn}) =>
      ConnectionBanner(
        icon: Icons.lock_clock_outlined,
        accent: AppColors.high,
        title: 'Session needs a refresh',
        message:
            'The server no longer recognises this sign-in. Your saved mail is '
            'still here, but new mail needs you to sign in again.',
        actionLabel: 'Sign in',
        onAction: onSignIn,
      );

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.all(14),
      margin: const EdgeInsets.only(bottom: 12),
      decoration: BoxDecoration(
        color: accent.withValues(alpha: 0.15),
        borderRadius: BorderRadius.circular(14),
        border: Border.all(color: accent.withValues(alpha: 0.4)),
      ),
      child: Row(
        children: [
          Icon(icon, color: accent, size: 22),
          const SizedBox(width: 12),
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  title,
                  style: AppTheme.heading(fontSize: 13, color: accent),
                ),
                const SizedBox(height: 2),
                Text(
                  message,
                  style: AppTheme.body(
                    fontSize: 11,
                    color: AppColors.textSecondary,
                  ),
                ),
              ],
            ),
          ),
          if (actionLabel != null) ...[
            const SizedBox(width: 8),
            ElevatedButton(
              onPressed: onAction,
              style: ElevatedButton.styleFrom(
                backgroundColor: accent,
                foregroundColor: AppColors.textDark,
                padding: const EdgeInsets.symmetric(horizontal: 14),
              ),
              child: Text(actionLabel!),
            ),
          ],
        ],
      ),
    );
  }
}
