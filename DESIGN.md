# Design System: 离线会议纪要工作台 (Apple Minimalist Paper Edition)

## 1. Visual Theme & Atmosphere
An Apple / iPhone-inspired minimalist desktop workspace blended with tactile warm-paper calm (reminiscent of macOS Sequoia, iOS 18 Notes, Voice Memos, and Craft). Generous breathing room, crisp typographic hierarchy, and zero visual clutter. Designed for long hours of reading financial meeting summaries, transcripts, and operational manuals without eye fatigue.
- **Density:** Daily App Balanced (5/10) — spacious row heights, generous padding, comfortable hit targets.
- **Variance:** Clean Structured Asymmetric (4/10) — persistent 256px frosted sidebar paired with an expansive 1120px reading/workspace canvas.
- **Motion:** Fluid Restrained CSS (4/10) — subtle spring-like transitions (`cubic-bezier(0.22, 1, 0.36, 1)`), zero gimmicky bounces or neon glows.

## 2. Color Palette & Roles
- **Canvas Warm Gray** (`#F5F5F7`) — Primary app backdrop and outer shell surface.
- **Frosted Sidebar** (`#EFEFF2`) — Left navigation sidebar background with subtle translucency.
- **Pure Surface** (`#FFFFFF`) — Elevated reading cards, list rows, segmented controls, and modals.
- **Warm Paper Notes** (`#FAF8F3`) — Tactile cream-paper surface dedicated to personal meeting notes.
- **Charcoal Ink** (`#1D1D1F`) — Primary headings, document titles, and body copy (never pure `#000000`).
- **Secondary Graphite** (`#6E6E73`) — Metadata, timestamps, secondary labels, and subtitles.
- **Muted Pebble** (`#86868B`) — Placeholders and subtle hints.
- **Hairline Border** (`rgba(0, 0, 0, 0.06)`) — Whisper-quiet 1px structural dividers.
- **Warm Sage Pine** (`#2E6F5E`) — Singular calm accent for active badges, focus rings, progress bars, and highlights (soft tint `#EAF2EF`, zero harsh blue/purple).
- **Recording Crimson** (`#FF3B30`) — Reserved exclusively for live recording indicators and the primary record button.

## 3. Typography Rules
- **Display & Headings:** `SF Pro Display`, `PingFang SC`, `-apple-system`, sans-serif — tight tracking (`-0.02em`), weight-driven hierarchy (`600`–`700`). Page hero titles at `24px`, section headers at `17px`.
- **Body & List Titles:** `SF Pro Text`, `PingFang SC`, `-apple-system`, sans-serif — comfortable `15px` base size (eliminating tiny sub-12px text), `1.75` line-height for summaries and transcripts, `13.5px` for buttons and controls, `12.5px` minimum for metadata.
- **Monospace / Numerals:** `SF Mono`, `JetBrains Mono`, monospace with `tabular-nums` for audio timers (`00:12:45`), counts, and timestamps.
- **Banned:** `Inter`, generic serif fonts (`Times New Roman`, `Georgia`), and microscopic `<12px` labels.

## 4. Component Stylings
- **Buttons & Segmented Controls:** Apple-style squircle corners (`12px` for standard buttons, `999px` for pills and segmented controls). Flat fills with subtle tactile active press (`scale(0.985)`). No outer neon glows.
- **Cards & List Rows:** Generous squircle radii (`18px` for main cards, `14px` for compact list rows). Whisper-soft diffused shadows (`0 2px 10px rgba(0, 0, 0, 0.03)`). Subtle `#F8F9FB` hover state with `#0071E3` border accent on focus.
- **Audio Player Bar:** iOS Voice Memos inspired floating capsule with circular play/pause button, `15s` skip controls, crisp scrubber track, speed pill (`1.0x`), and re-transcribe action.
- **Inputs & Search:** Pill-shaped global search (`999px`) and clean `12px` rounded inputs with `#2E6F5E` focus ring.
- **Tables & Action Checklists:** Clean horizontal hairline dividers, soft `#F5F5F7` header row, interactive checkboxes with smooth strike-through on completed items.

## 5. Layout Principles
- **Generous Desktop Proportions:** `256px` left sidebar (collapsed single-line category folders, zero truncated sub-trees), `1120px` max-width centered home canvas, and spacious 2-column detail workspace (`1fr` reading pane + `360px` collapsible AI copilot).
- **Clear Spatial Separation:** Every element occupies its own clean zone with `16px`–`24px` outer gutters and `12px`–`16px` internal card padding. No overlapping badges or cramped controls.

## 6. Anti-Patterns (Never Do)
- No AI purple/blue neon gradients or glowing shadows.
- No pure `#000000` black.
- No emoji clutter in serious UI chrome (use clean SF-style vector icons).
- No fabricated metrics, fake SLA percentages, or placeholder "John Doe" names.
- No microscopic `10px`–`11px` text that strains readability.
