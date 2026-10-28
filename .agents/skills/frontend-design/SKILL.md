---
name: frontend-design
description: >-
  Production-grade frontend component architecture, responsive design patterns,
  and pixel-perfect styling for Flutter, web, and mobile frameworks.
---

# Frontend Design - Production-Grade UI Architecture

`frontend-design` guides the development of maintainable, responsive, and aesthetically refined frontend code, emphasizing component reuse, declarative state, and fluid adaptability.

---

## 1. Principles of Modern Frontend Design

- **Separation of Concerns**: Keep presentation logic distinct from domain business logic. Widgets should be composable and focused.
- **Responsive Adaptability**:
  - Seamless adaptation across Compact (phones < 600dp), Medium (foldables/tablets 600–840dp), and Expanded (desktops/large tablets > 840dp).
  - Use flexible grids, layout builders, and responsive utility wrappers rather than hardcoded dimensions.
- **Semantic Component Layering**:
  - **Atoms**: Badges, icons, typography styles, button labels.
  - **Molecules**: Email header chips, countdown timer pills, action buttons.
  - **Organisms**: Email intelligence card, timeline view, bottom action sheet.

---

## 2. Flutter UI Engineering Guidelines

- **Stateless by Default**: Maximize use of `StatelessWidget` and hoist state cleanly.
- **Const Correctness**: Utilize `const` constructors aggressively to minimize element re-renders.
- **Safe Area & Insets**: Always wrap scrollable views with `SafeArea` and dynamic bottom keyboard insets.
- **Design Tokens**: Never hardcode colors, padding values, or font sizes inline. Reference central design tokens (`AppTheme`, `AppColors`, `AppSpacing`).
