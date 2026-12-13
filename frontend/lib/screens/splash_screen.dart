import 'package:flutter/material.dart';

import '../theme/app_theme.dart';
import '../widgets/sorted_loading_indicator.dart';
import '../widgets/sorted_sticker.dart';

/// Shown while AuthGate checks the stored session.
class SplashScreen extends StatelessWidget {
  const SplashScreen({super.key});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: DecoratedBox(
        decoration: const BoxDecoration(
          gradient: RadialGradient(
            center: Alignment(0.1, -0.28),
            radius: 0.85,
            colors: [
              Color(0xFF372452),
              Color(0xFF211B37),
              AppColors.background,
            ],
          ),
        ),
        child: SafeArea(
          child: Center(
            child: SingleChildScrollView(
              padding: const EdgeInsets.symmetric(horizontal: 20, vertical: 18),
              child: Column(
                mainAxisSize: MainAxisSize.min,
                children: [
                  ExcludeSemantics(
                    child: SizedBox(
                      width: 278,
                      height: 228,
                      child: Stack(
                        alignment: Alignment.center,
                        children: [
                          Image.asset(
                            'assets/branding/sorted_loading.png',
                            width: 224,
                            height: 224,
                            cacheWidth: 660,
                            fit: BoxFit.contain,
                            errorBuilder: (_, _, _) => const SortedSticker(
                              StickerArt.inbox,
                              size: 200,
                            ),
                          ),
                          const Positioned(
                            left: 0,
                            bottom: 5,
                            child: SortedSticker(StickerArt.caughtUp, size: 66),
                          ),
                          const Positioned(
                            right: 0,
                            top: 8,
                            child: SortedSticker(StickerArt.reminder, size: 64),
                          ),
                        ],
                      ),
                    ),
                  ),
                  const SizedBox(height: 12),
                  Text('Sorted', style: AppTheme.brandTitle(fontSize: 48)),
                  const SizedBox(height: 24),
                  const SortedLoadingIndicator(label: 'Getting Sorted ready…'),
                ],
              ),
            ),
          ),
        ),
      ),
    );
  }
}
