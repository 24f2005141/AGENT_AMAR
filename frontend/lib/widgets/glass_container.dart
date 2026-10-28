import 'package:flutter/material.dart';
import '../theme/app_theme.dart';

/// A weightless, spatial glass container with layered gradients, specular borders,
/// and optional ambient radial backlights.
class GlassContainer extends StatelessWidget {
  final Widget child;
  final EdgeInsetsGeometry? padding;
  final EdgeInsetsGeometry? margin;
  final BorderRadius? borderRadius;
  final Color? backgroundColor;
  final Color? borderColor;
  final double borderWidth;
  final Color? glowColor;
  final double glowBlur;
  final bool enableGlow;
  final Gradient? gradient;

  const GlassContainer({
    super.key,
    required this.child,
    this.padding,
    this.margin,
    this.borderRadius,
    this.backgroundColor,
    this.borderColor,
    this.borderWidth = 1.0,
    this.glowColor,
    this.glowBlur = 18.0,
    this.enableGlow = false,
    this.gradient,
  });

  @override
  Widget build(BuildContext context) {
    final effectiveRadius = borderRadius ?? BorderRadius.circular(16);
    final effectiveBorderColor = borderColor ?? AppColors.border;
    final baseColor = backgroundColor ?? AppColors.surfaceCard;

    final List<BoxShadow> shadows = [];
    if (enableGlow && glowColor != null) {
      shadows.add(
        BoxShadow(
          color: glowColor!.withValues(alpha: 0.22),
          blurRadius: glowBlur,
          spreadRadius: -1,
          offset: const Offset(0, 4),
        ),
      );
    }
    // Ambient soft drop shadow for elevation
    shadows.add(
      BoxShadow(
        color: Colors.black.withValues(alpha: 0.28),
        blurRadius: 14,
        offset: const Offset(0, 4),
      ),
    );

    return Container(
      margin: margin,
      decoration: BoxDecoration(
        color: gradient == null ? baseColor : null,
        gradient: gradient,
        borderRadius: effectiveRadius,
        border: Border.all(
          color: effectiveBorderColor,
          width: borderWidth,
        ),
        boxShadow: shadows,
      ),
      child: ClipRRect(
        borderRadius: effectiveRadius,
        child: Padding(
          padding: padding ?? EdgeInsets.zero,
          child: child,
        ),
      ),
    );
  }
}
