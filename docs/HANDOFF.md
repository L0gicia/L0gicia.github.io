# Project Handoff

## Current State

- Latest `master`: `6e6433f4a73d74b63c9fe96bd755911783a04f45`.
- Latest merged PR: [#6, Talks and Teaching redesign](https://github.com/L0gicia/L0gicia.github.io/pull/6). [PR #7](https://github.com/L0gicia/L0gicia.github.io/pull/7) remains open for SITE-007 and shared context.
- SITE-008 is implemented on `site-008-compactness` at `aca6d50` and open as [PR #8](https://github.com/L0gicia/L0gicia.github.io/pull/8), stacked on PR #7 because it refines the unmerged academic page redesign. Neither branch is deployed.
- Production remains at the latest master deployment. No PDF CV changes were made.

## SITE-008 Changes and Validation

- Coursework now uses one compact card for each of six categories, with 17 filterable course/study rows. Research cards use inline metadata and resource links; full project pages remain intact. Homepage focus/navigation and web CV entries are more compact. Talks and Teaching retain their layouts with reduced spacing.
- At matching 1180×900 and 375×812 viewports, combined document heights across the homepage, Research & Writing, Coursework, web CV, Talks, and Teaching decreased from 34,868px to 24,121px (30.8%): desktop 32.4%, phone 29.5%. Before/after screenshots and height JSON are in `.github/review-screenshots/site-008/`.
- A strict local Jekyll build passed after the final filter styling fix. The production-config build had passed before that CSS-only fix; a final Docker rerun was blocked when the container's separate Docker storage filled during image setup. Internal-link validation checked 648 links/assets across 28 pages with no errors, and generated documentation exclusions remain effective.
- Playwright checked 11 pages at 9 widths in both themes (198 combinations), with no overflow, content/sidebar overlap, footer overlap, or clipped text. Coursework categories/rows, filter/reset behavior, no-JavaScript visibility, exact publication dates, keyboard controls, profile links, and all four PDF responses passed.

## Outstanding

- SITE-007/OPS-001 await review of PR #7. SITE-008 awaits review on PR #8; its production-config build rerun remains limited by container Docker storage. Do not merge or describe these changes as live until approved.
