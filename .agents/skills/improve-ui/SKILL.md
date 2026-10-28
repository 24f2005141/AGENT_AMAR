---
name: improve-ui
description: >-
  Audits user interfaces for layout flaws, inconsistent spacing, low contrast,
  visual clutter, and unrefined styling. Provides actionable fixes to transform
  plain, boring UIs into high-polish, premium, and visually engaging products.
---

# Improve UI - Interface Polish & Quality Auditor

`improve-ui` audits application interfaces to eradicate dull, flat, and disjointed designs, elevating them with visual balance, clarity, and tactile luxury.

---

## 1. UI Audit Checklist

When reviewing any screen or layout, systematically inspect:
1. **Visual Hierarchy**:
   - Is there a clear focal point?
   - Do the user's eyes naturally flow from primary insight -> actionable choices -> secondary context?
2. **Surface Depth & Contrast**:
   - Are cards distinguishable from the background?
   - Do borders have sufficient definition without being stark or jarring?
   - Are text colors WCAG AA compliant against their underlying backgrounds?
3. **Spacing & Alignment**:
   - Are margins and paddings mathematically consistent (4/8/12/16/24/32)?
   - Are vertical elements aligned along consistent baseline axes?
4. **State Feedback**:
   - Are loading, empty, and error states visually engaging with customized illustrations, badges, or helpful copy?
   - Do buttons have distinct pressed, hovered, and disabled visuals?

---

## 2. Elevating Boring Interfaces into Premium Experiences

- **Swap Boring Borders for Subtle Highlights**: Instead of dull gray outlines, use multi-stop gradients or translucent glass edges (`0x20FFFFFF`).
- **Introduce Floating Micro-Badges**: Turn plain status text into pill badges with soft colored backgrounds (`withOpacity(0.15)`) and bold colored text.
- **Add Subtle Mesh / Glow Gradients**: Inject ambient radial gradients behind key hero cards to create warmth and depth.
- **Enrich Empty States**: Replace "No items" with informative, stylish visual cards explaining system activity or next steps.
