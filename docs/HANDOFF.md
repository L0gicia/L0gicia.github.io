# Project Handoff

## Current State

- Latest `master`: `510fecbd32ac48dd95799247ee182d9fd9f57591`, merging PR #11. PR #9, #10, and #11 are merged; PR #8 remains superseded by PR #9.
- Current branch: `audit/site-stability-accessibility`, PR #12 open as draft from latest master. GitHub Jekyll build run `49347690991` and Pages deployment run `49347689426` succeeded for `510fecb`.
- Live CSS/JS URLs carry the deployment SHA. Retrieved assets match the production build and tracked JavaScript bundle; live CV PDF returns HTTP 200.

## Maintenance and SITE-011

- `CONTENT_GUIDE.md`, reusable templates, and `npm run validate:content` support routine additions. Shared academic-data generation remains a proposal requiring approval.
- PR #11 versions CSS/JS by deployment SHA, initializes theme synchronously, and applies reduced-motion behavior. Live source assets and deployment were verified against merged master.

## Current Audit

- `docs/AUDIT.md` records confirmed contrast failures, storage-error behavior, JavaScript-disabled mobile navigation clipping, stale privacy copy, and missing CI regression coverage, with potential PDF/theme-color/content-maintenance risks.
- Local Chromium responsive checks covered 10 routes and 11 widths; theme/profile persistence, back/forward navigation, filters, reduced motion, and keyboard focus were exercised. These checks do not establish iPhone/WebKit compatibility.
- Playwright WebKit could not launch because host GTK/graphics libraries are missing. Actual iPhone use, browser zoom, a screen-reader session, and production Web Vitals were unavailable. No website implementation changes have been made; findings await user prioritization.

## Outstanding

- Review and prioritize `AUDIT-001`; no corrections are approved yet.
- Verify WebKit on an environment with required libraries or a real iPhone before claiming iOS compatibility.
