# Project Handoff

## Current State

- Latest `master`: `762eb1b701bcfd3cbc4b18e8c3f19bf28a0e0b3c`, merge of PR #7. GitHub reports PR #7 merged and its deployment build passed. This corrects the older handoff state.
- SITE-009 is implemented on `site-009-modular-layout-sidebar`, based on that master commit. It carries forward the SITE-008 compactness changes and is ready for review. It has not been deployed.
- The PDF CV is unchanged. The existing AI disclosure, academic content, project dates, links, and filtering remain.

## Validation

- Strict production Jekyll build and strict local-URL build passed; internal link, asset, and fragment scan found 0 errors across 28 generated pages and 124 local references.
- Playwright checked 468 combinations across 13 routes, nine widths (375–1920px), light/dark themes, and expanded/collapsed sidebar states. No horizontal overflow or sidebar/content overlap. Keyboard Enter/Space, persistent preference, mobile Follow menu, filters, no-JavaScript course visibility, and exact Research & Writing dates passed.
- Compared six primary page heights at matched widths against the SITE-008 pre-compaction baseline. With sidebar visible, combined heights decreased 25.4% at 1180px and 18.8% at 375px; collapsed, 36.4% and 33.2%. Comparative captures and height JSON are in `.github/review-screenshots/site-009/`.
- JS bundle rebuilt; `git diff --check` passed. Local checks are not live-site checks.

## Outstanding

- Open a SITE-009 pull request for design review; wait for approval before merging. PR #8 remains open and has compactness changes overlapping the combined SITE-009 work.
- Once approved and merged, verify deployment and repeat checks on the live site.
