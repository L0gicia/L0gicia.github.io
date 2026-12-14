# Project Handoff

## Current State

- Latest `master`: `2215406926da75c7aeead9dfd8154e00015cea84` (PR #13 merged). Pages deployment `49367856601` succeeded.
- Current branch: `site/teaching-responsive-grid`; PR #14 is open for review and not merged.
- PR #8 remains superseded by PR #9. PR #13 introduced AUDIT-001 fixes and browser regression infrastructure.

## Recent Validation and Outstanding Issue

- Strict Jekyll, content validation, internal-link checking (804 references), and JS bundle consistency passed locally and in the PR #14 quality job. New teaching and shared-collection layout checks passed locally and across the four hosted Playwright projects.
- PR #14 browser run `49372336367`: 46 passed, 2 failed. The failures match the pre-existing master failures below; the new responsive grid checks passed.
- Latest master browser job `49367858033` failed on two existing regression assertions: Firefox measured one masthead target at 43.99998px vs. the 44px threshold; iPhone-sized WebKit Axe reported CV section anchor targets below WCAG 2.2 AA target-size/spacing. Keep AUDIT-001 in Review until corrected and cross-engine CI passes. No real iPhone has been tested.

## Active Tasks

- SITE-012: Teaching now uses width-aware 1–3 column cards and retains the vertical rail on narrow screens. At 1180px, the card container grew from 573px with the profile visible to 889px when hidden; at 1440px it used three columns. Local Chromium checks passed for responsive routes, profile states, Teaching columns, and the other collection grids. Strict build, content, link, and bundle checks passed.
- ARCH-001: prepare a shared academic-data and CV-generation architecture proposal. It is Proposed only. Do not migrate data or generate CV files until the user approves the plan.

The Teaching correction is separate from ARCH-001. Existing collection metadata and `_data/coursework.yml` should be evaluated as possible authoritative sources before proposing duplicate shared records. Preserve all approved academic facts, URLs, publication dates, and PDFs.
