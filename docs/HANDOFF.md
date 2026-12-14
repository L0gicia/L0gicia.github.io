# Project Handoff

## Current State

- Latest `master`: `762eb1b701bcfd3cbc4b18e8c3f19bf28a0e0b3c`, merge of PR #7. GitHub reports PR #7 merged and its deployment build passed. This corrects the older handoff state.
- Latest relevant PR: [#9, SITE-009 responsive modular layout and collapsible sidebar](https://github.com/L0gicia/L0gicia.github.io/pull/9), open from `site-009-modular-layout-sidebar` at `1615ebc`. It carries forward SITE-008 compactness changes and is awaiting design review. It has not been merged or deployed.
- PR #8 remains open with overlapping compactness changes; those changes are included in PR #9. The PDF CV is unchanged.

## Validation

- Strict production Jekyll build and strict local-URL build passed; internal link, asset, and fragment scan found 0 errors across 28 generated pages and 124 local references.
- Playwright checked 468 combinations across 13 routes, nine widths (375–1920px), light/dark themes, and expanded/collapsed sidebar states. No horizontal overflow or sidebar/content overlap. Keyboard Enter/Space, persistent preference, mobile Follow menu, filters, no-JavaScript course visibility, and exact Research & Writing dates passed. The main layout reaches the 1600px maximum at a 1920px viewport.
- Matched before/after screenshots and heights are in `.github/review-screenshots/site-009/`. Against the SITE-008 pre-compaction baseline, six primary pages with the sidebar visible are 25.4% shorter at 1180px and 18.8% at 375px; collapsed, 36.4% and 33.2%. The prior baseline captures and heights are in `.github/review-screenshots/site-008/before/`.
- JS bundle rebuilt; `git diff --check` passed. Local checks are not live-site checks.

## Outstanding

- Review PR #9 before merge. After approval and merge, verify deployment and repeat checks on the live site.
