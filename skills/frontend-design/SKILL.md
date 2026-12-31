---
name: frontend-design
description: Design accessible workflow UIs, shared controls, and dense scientific workbenches; use for frontend layout and interaction reviews.
---

# Frontend design

- Respect the project's visual system. For EXP-style workbenches use compact dark surfaces, consistent control tokens, clear contrast and visible focus. Use React/TypeScript/Vite where appropriate; use Dockview only when users need dockable and resizable panels. Persist versioned layout as a preference, not authoritative state; offer reset.
- Reuse a semantic native button wrapper for actions. Use existing accessible primitives (EXP uses Radix adapters for selects and sliders) and keep toolkit details behind shared controls. Provide keyboard and pointer parity, useful names, focus restoration, and contextual help on hover and focus.
- Test narrow panes, long labels, resize, keyboard-only operation, and reloading a saved layout. Avoid accidental viewport overflow or inaccessible hidden content.
- Keep raw high-rate data out of ordinary React state. For dense plots, use profiled Canvas, workers, virtualization and bounded multiresolution reads where needed. Invalidate stale tiles/results. Do not trade scientific correctness for rendering speed.
- Poll a read-only diagnostics panel only while visible, with pause/follow and a bounded tail. Treat interactive verbosity and issue history as separate proposals. If adding issue submission, show the destination and exact content for approval; never attach logs automatically.
