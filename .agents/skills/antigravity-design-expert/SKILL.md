---
name: antigravity-design-expert
description: >-
  Weightless, glassmorphic, spatial UI and tactile micro-animations for Flutter & web.
  Use when crafting floating glass cards, ambient radial glows, physics-based springs,
  interactive hover/press tactile animations, and futuristic, premium high-end aesthetics.
---

# Antigravity Design Expert - Spatial & Weightless UI

`antigravity-design-expert` specializes in futuristic, floating, weightless UI design patterns with physical spatial depth, frosted glassmorphism, luminous accent lighting, and delightful micro-interactions.

---

## 1. The Weightless Spatial Aesthetic

Traditional UI is flat and boxy. Antigravity UI feels suspended in space:
- **Floating Elevation**: Cards float gently above the surface with wide-spread ambient shadows rather than harsh drop shadows.
- **Glass & Frosting (Glassmorphism)**: Frosted blur (`sigma: 8–16`) with semi-transparent surfaces (`rgba(255, 255, 255, 0.04)` to `0.08`) letting ambient canvas colors peek through.
- **Luminous Specular Borders**: Gradient borders that catch light from the top-left (e.g. `LinearGradient(begin: Alignment.topLeft, end: Alignment.bottomRight, colors: [Colors.white.withOpacity(0.18), Colors.white.withOpacity(0.02)])`).
- **Ambient Radial Backlight**: Subtle glowing radial blurs positioned behind key widgets or actions to create an electric halo.

---

## 2. Flutter Implementation Recipes

### A. The Antigravity Glass Card
```dart
Widget buildGlassCard({required Widget child, Color? glowColor, VoidCallback? onTap}) {
  return ClipRRect(
    borderRadius: BorderRadius.circular(18),
    child: BackdropFilter(
      filter: ImageFilter.blur(sigmaX: 12, sigmaY: 12),
      child: Container(
        decoration: BoxDecoration(
          color: const Color(0xFF1B364B).withOpacity(0.55),
          borderRadius: BorderRadius.circular(18),
          border: Border.all(
            color: (glowColor ?? const Color(0xFF456882)).withOpacity(0.35),
            width: 1.2,
          ),
          boxShadow: [
            BoxShadow(
              color: (glowColor ?? Colors.black).withOpacity(0.2),
              blurRadius: 18,
              offset: const Offset(0, 6),
            ),
          ],
        ),
        child: child,
      ),
    ),
  );
}
```

### B. Tactile Interactive Springs (Bouncy Tap)
Instead of standard ink splashes, use smooth scale compression:
- Press down: Scales down to `0.97` with `Duration(milliseconds: 100)`.
- Release: Springs back to `1.0` with `Curves.easeOutBack`.

### C. Ambient AI Breathing Indicator
Use a recurring sine-wave pulse on scale (`1.0` -> `1.15`) and opacity (`0.4` -> `0.85`) to convey real-time agent consciousness and live monitoring.

---

## 3. Classy & Premium Curation Rules

1. **Restraint over Garishness**: Neon glows must be ambient and soft (low opacity: 10%–25%), never solid opaque neon.
2. **Tabular Precision**: Metrics, timers, countdowns, and token counts must use monospaced fonts (`JetBrains Mono`, `Geist Mono`) for rock-solid layout stability.
3. **Smooth Staggers**: List items and dashboard cards should cascade into view with a 30–50ms stagger per item (`Interval(0.1, 0.6, curve: Curves.easeOutCubic)`).
