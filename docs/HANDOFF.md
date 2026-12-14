# Project Handoff

## Current State

- Latest `master`: `c3ed0b1c48fee8072043cefebe6f6a8b368074f9`; PR #16 merged. Its deployment run `49411872864` and validation run `49411872883` succeeded.
- Current task: DESIGN-001, site-wide academic design system and reusable section architecture. PR #17 is open from `site/design-system-migration`; head `522ce4e`; base is the latest approved master.

## Recently Completed

- STAB-002 resolved first-paint instability and deterministic navigation. CI passed 64 browser tests across Chromium, WebKit, Firefox, and iPhone-sized WebKit. Navigation and controls are stable before JavaScript measurements; reduced-motion-aware transitions remain user-triggered.
- ARCH-001 remains complete: `_data/academic.yml` and `_data/coursework.yml` store shared facts; collection front matter owns research, talks, and teaching records; the generated LaTeX/PDF CV is synchronized in CI and Pages Actions.

## Current Implementation and Validation

- DESIGN-001 adds semantic design tokens, composable academic layouts and presentation includes, a single active/future section registry that also drives navigation and homepage cards, shared math-writing conventions, section/record templates, and a development-only synthetic component showcase. The showcase demonstrates a representative configured Publications section through the shared dispatcher.
- Production strict Jekyll, style-guide overlay build, production fixture exclusion, content/CV synchronization, JavaScript bundle consistency, generated PDF consistency, 933 internal links, and Chromium 17/17 browser tests passed locally. Desktop/mobile screenshots were inspected in light and dark themes.
- PR #17 checks passed: quality job and 68 browser tests across Chromium, WebKit, Firefox, and iPhone-sized WebKit (run `49420140899`). Local WebKit and Firefox execution remains unavailable because this workspace lacks their system libraries; real iPhone testing remains a separate limitation. PR #17 awaits user review and is not merged.

## Outstanding

- Open the DESIGN-001 PR and review its Chromium, WebKit, Firefox, quality, and deployment-independent checks. Do not merge without approval.
- Keep the current registry/template workflow portable Jekyll; future full generator/CV schema migrations and citation automation remain deferred in `docs/FUTURE_SECTIONS.md`.
