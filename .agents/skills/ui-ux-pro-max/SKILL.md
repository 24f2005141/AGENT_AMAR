---
name: ui-ux-pro-max
description: >-
  Advanced UI/UX design systems, modern color palettes, typography pairings,
  responsive layouts, and component hierarchies for web and mobile (Flutter/React).
  Use when designing or revamping UI, choosing cohesive color schemes, setting up
  design tokens, or creating polished, production-grade design systems.
---

# UI/UX Pro Max - Structured Design System Engine

`ui-ux-pro-max` provides structured, high-end design systems, intelligent color harmony algorithms, curated typography scales, and component guidelines tailored for modern mobile and web interfaces.

---

## 1. Visual Hierarchy & 60-30-10 Color Rule

- **60% Dominant Canvas / Backdrop**:
  - Sets tone, contrast, and eye comfort.
  - In dark mode: Cosmic midnight navy (`#0B1118`, `#0E1721`), deep obsidian slate (`#131E29`).
  - Avoid pure black `#000000` to prevent harsh visual clipping; use layered deep tinted grays/blues.
- **30% Secondary Structure / Cards / Surfaces**:
  - Surface cards, navigational headers, sidebars, dividers, and modal sheets.
  - Distinct depth separation: `Surface Level 1` (Elevated card: `#182635`), `Surface Level 2` (Floating pill/overlay: `#223547`).
- **10% Intentional Accent / Signature Glow**:
  - Call to actions, active indicator badges, key countdowns, AI reasoning markers.
  - High emotional resonance: Warm sand/champagne gold (`#D2C1B6`, `#F6E27A`), electric cyan (`#00F2FE`), mint emerald (`#38D39F`), or radiant coral (`#FF5C5C`).

---

## 2. Dynamic Typography Hierarchy & Pairings

### Pairing Strategy
| Role | Recommended Fonts | Attributes | Use Case |
| :--- | :--- | :--- | :--- |
| **Hero / Headline** | `Bricolage Grotesque`, `Outfit`, `Plus Jakarta Sans` | Weights 700–900, tight tracking (`-0.5px`) | Brand titles, screen headings, high-impact numbers |
| **Body / Content** | `Inter`, `Geist`, `Plus Jakarta Sans` | Weights 400–500, relaxed line height (1.4–1.6) | Email snippets, descriptions, conversational text |
| **Technical / Monospace** | `JetBrains Mono`, `Geist Mono` | Weights 500–700, tabular figures | Timers, countdowns, timestamps, AI tokens, tags |

### Scale System (Mobile Baseline 390px)
- **Display 1**: 32pt / 38pt height, ExtraBold (Hero metrics / greetings)
- **Title 1**: 22pt / 28pt height, Bold (Screen titles, modal headers)
- **Title 2**: 17pt / 22pt height, SemiBold (Section headers, card titles)
- **Body Regular**: 14pt / 20pt height, Regular (List preview, email snippet)
- **Body Small**: 12pt / 16pt height, Medium (Sender metadata, category chips)
- **Caption / Mono**: 11pt / 14pt height, SemiBold (Deadlines, status tags)

---

## 3. Spatial System & Touch Ergonomics

- **8-Point Spatial Grid**: Spacing tokens must strictly adhere to 4, 8, 12, 16, 20, 24, 32, 48px increments.
- **Finger-Friendly Touch Targets**:
  - Interactive targets must have an effective minimum bounding box of **48 × 48 px**.
  - Small pills or icon buttons should use `hitTestBehavior: HitTestBehavior.opaque` with generous padding.
- **Content Density & Breathing Room**:
  - Horizontal gutters: minimum 16px (mobile) / 24px (tablet).
  - Vertical card gaps: 10–14px to maintain grouped chunking without visual claustrophobia.

---

## 4. Layered Surface Architecture

Instead of plain flat rectangles, apply 3-dimensional optical depth:
1. **Base Layer**: Deep matte background.
2. **Card Layer**: Layer with 12–16px corner radius, 1px subtle luminous border (`rgba(255, 255, 255, 0.08)` or accent tint), and soft multi-stop drop shadow (`blur: 16px, y: 6px, color: rgba(0,0,0,0.3)`).
3. **Accent Glow**: Dynamic radial glow behind high-priority items (e.g. urgent deadlines or AI highlights).
4. **Overlay / Sheet**: Frosted glass with subtle blur (`sigmaX: 12, sigmaY: 12`) and specular edge highlights.
