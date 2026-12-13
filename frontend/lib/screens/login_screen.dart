import 'package:flutter/material.dart';

import '../widgets/sorted_sticker.dart';

import '../state/auth_controller.dart';
import '../theme/app_theme.dart';

/// Shown whenever there is no valid application session.
class LoginScreen extends StatelessWidget {
  final AuthController authController;

  const LoginScreen({super.key, required this.authController});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: Stack(
        fit: StackFit.expand,
        children: [
          const DecoratedBox(
            decoration: BoxDecoration(
              gradient: RadialGradient(
                center: Alignment(0.0, -0.65),
                radius: 0.95,
                colors: [Color(0xFF35294E), AppColors.background],
              ),
            ),
          ),
          SafeArea(
            child: ListenableBuilder(
              listenable: authController,
              builder: (context, _) {
                final busy = authController.state == AuthState.authenticating;
                final error = authController.errorMessage;
                return LayoutBuilder(
                  builder: (context, constraints) => SingleChildScrollView(
                    child: ConstrainedBox(
                      constraints: BoxConstraints(minHeight: constraints.maxHeight),
                      child: Center(
                        child: ConstrainedBox(
                          constraints: const BoxConstraints(maxWidth: 440),
                          child: Padding(
                            padding: const EdgeInsets.all(28),
                            child: Column(
                              mainAxisSize: MainAxisSize.min,
                              crossAxisAlignment: CrossAxisAlignment.stretch,
                              children: [
                                const Align(
                                  alignment: Alignment.centerLeft,
                                  child: SortedSticker(StickerArt.inbox, size: 116),
                                ),
                                const SizedBox(height: 20),
                                Text('Sorted', style: AppTheme.brandTitle(fontSize: 48)),
                                const SizedBox(height: 10),
                                Text(
                                  'Important mail and deadlines in one place.',
                                  style: AppTheme.body(
                                    fontSize: 16,
                                    height: 1.5,
                                    color: AppColors.textSecondary,
                                  ),
                                ),
                                const SizedBox(height: 28),
                                if (error != null) ...[
                                  Container(
                                    padding: const EdgeInsets.all(14),
                                    decoration: BoxDecoration(
                                      color: AppColors.critical.withValues(alpha: 0.12),
                                      borderRadius: BorderRadius.circular(12),
                                    ),
                                    child: Text(error, style: AppTheme.body(fontSize: 13)),
                                  ),
                                  const SizedBox(height: 14),
                                ],
                                FilledButton.icon(
                                  onPressed: busy ? null : authController.startGoogleLogin,
                                  style: FilledButton.styleFrom(
                                    padding: const EdgeInsets.symmetric(horizontal: 18, vertical: 16),
                                    shape: RoundedRectangleBorder(
                                      borderRadius: BorderRadius.circular(14),
                                    ),
                                  ),
                                  icon: busy
                                      ? const SizedBox.square(
                                          dimension: 18,
                                          child: CircularProgressIndicator(strokeWidth: 2),
                                        )
                                      : const Icon(Icons.arrow_forward_rounded, size: 20),
                                  label: Text(busy ? 'Signing in…' : 'Continue with Google'),
                                ),
                                if (busy) ...[
                                  const SizedBox(height: 14),
                                  Text(
                                    'Complete sign-in in your browser to return to Sorted.',
                                    style: AppTheme.body(fontSize: 13, color: AppColors.textMuted),
                                  ),
                                ],
                              ],
                            ),
                          ),
                        ),
                      ),
                    ),
                  ),
                );
              },
            ),
          ),
        ],
      ),
    );
  }
}
