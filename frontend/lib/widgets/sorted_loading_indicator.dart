import 'package:flutter/material.dart';

import '../theme/app_theme.dart';

class SortedLoadingIndicator extends StatelessWidget {
  const SortedLoadingIndicator({super.key, required this.label});

  final String label;

  @override
  Widget build(BuildContext context) {
    return Column(
      mainAxisSize: MainAxisSize.min,
      children: [
        ExcludeSemantics(
          child: SizedBox(
            width: 132,
            height: 5,
            child: ShaderMask(
              shaderCallback: const LinearGradient(
                colors: [
                  AppColors.warmBeige,
                  AppColors.info,
                  AppColors.success,
                  AppColors.medium,
                ],
              ).createShader,
              child: MediaQuery.disableAnimationsOf(context)
                  ? const Center(
                      child: Row(
                        mainAxisSize: MainAxisSize.min,
                        children: [
                          Icon(Icons.circle, size: 5, color: Colors.white),
                          SizedBox(width: 6),
                          Icon(Icons.circle, size: 5, color: Colors.white),
                          SizedBox(width: 6),
                          Icon(Icons.circle, size: 5, color: Colors.white),
                        ],
                      ),
                    )
                  : LinearProgressIndicator(
                      color: Colors.white,
                      backgroundColor: AppColors.borderLight,
                      borderRadius: BorderRadius.circular(8),
                    ),
            ),
          ),
        ),
        const SizedBox(height: 12),
        Semantics(
          liveRegion: true,
          child: Text(
            label,
            textAlign: TextAlign.center,
            style: AppTheme.bodyMedium(),
          ),
        ),
      ],
    );
  }
}
