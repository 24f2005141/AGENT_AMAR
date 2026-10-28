---
name: improve-animations
description: >-
  Motion design, micro-interactions, spring curves, and physics-based fluid transitions
  for Flutter and mobile apps. Replaces rigid cuts with expressive, silky 60fps animations.
---

# Improve Animations - Fluid Motion & Delightful Micro-Interactions

`improve-animations` brings apps to life with fluid, physics-based motion, smooth state morphing, and tactile feedback.

---

## 1. Core Principles of Motion Design

1. **Purposeful, Not Distracting**: Motion must orient the user, clarify spatial relationships, and confirm actions. Avoid motion for motion's sake.
2. **Natural Physics & Spring Dynamics**:
   - Use natural overshoot curves like `Curves.easeOutBack` or `Curves.easeOutCubic`.
   - Never use linear curves for UI elements moving on screen.
3. **Snappy Timing**:
   - Micro-interactions (taps, icon toggles): **100–180ms**.
   - Transitions (sheet presentation, card expands): **250–350ms**.
   - Complex full-screen transitions: **350–450ms**.

---

## 2. Flutter Animation Patterns

### A. Spring Press Interaction
Wrap interactive cards or buttons with an `AnimatedScale`:
```dart
class BouncyCard extends StatefulWidget {
  final Widget child;
  final VoidCallback? onTap;
  const BouncyCard({super.key, required this.child, this.onTap});

  @override
  State<BouncyCard> createState() => _BouncyCardState();
}

class _BouncyCardState extends State<BouncyCard> {
  bool _pressed = false;

  @override
  Widget build(BuildContext context) {
    return GestureDetector(
      onTapDown: (_) => setState(() => _pressed = true),
      onTapUp: (_) => setState(() => _pressed = false),
      onTapCancel: () => setState(() => _pressed = false),
      onTap: widget.onTap,
      child: AnimatedScale(
        scale: _pressed ? 0.97 : 1.0,
        duration: const Duration(milliseconds: 120),
        curve: Curves.easeOutCubic,
        child: widget.child,
      ),
    );
  }
}
```

### B. Staggered List Entrance
Animate list items sequentially using `AnimationController` and `SlideTransition` / `FadeTransition` with fractional intervals.
