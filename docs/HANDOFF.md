# Project Handoff

## Current State

- Latest `master`: `d48a94c8004d158c6b4c65e0b0361a55b50f5803`; PR #19 merged. Pages deployment run `49433851662` succeeded. Validation run `49433851710` passed quality and Chromium/WebKit/Firefox browser jobs.
- Current task: SITE-014, targeted typography/layout/first-paint polish. PR #20 (`d272810`) is open against latest master `d48a94c`; hosted checks are pending.

## Recently Completed

- DESIGN-001 is complete in PR #17. It established semantic tokens and reusable components, a registry-backed section workflow, math-writing conventions, and a development-only showcase. Its hosted checks passed 68 browser tests across Chromium, WebKit, Firefox, and iPhone-sized WebKit.
- STAB-002 is complete in PR #16; first-paint stability, deterministic navigation, and reduced-motion-aware user transitions passed hosted cross-browser checks.
- ARCH-001 remains complete: `_data/academic.yml`, `_data/coursework.yml`, collection front matter, and the generated LaTeX/PDF CV workflow are the approved sources and outputs.

## Recently Completed Validation

- SUST-001 is complete in PR #18: `docs/SUSTAINABILITY.md` distinguishes existing support from gaps and proposes a staged maintenance plan. No services, privacy practices, security settings, or domain configuration changed.
- SITE-013 is complete in PR #19: 15 supplied Berkeley schedule destinations were verified; Spring 2027 HISTORY 100B/HISTORY 100ST is the shared LEC 002 offering; the record retains `HIST 100ST` and all expanded details.
- The SITE-014 comparison found that CSS custom-property interpolation dropped quotes from the system font stack, causing the browser to fall back to Times New Roman. The approved pre-PR #17 sans-serif stack and 1.5 line-height are documented in `docs/VISUAL_BASELINE.md` with representative screenshot captures.
- SITE-014 introduces a shared container-width panel pair for homepage and CV lead content, reserves avatar/footer icon dimensions, removes page-load entrance animations and broad transitions, and restores the exact `Special Topics in European History (CalTeach)` title.
- Local `npm run validate:content`, `npm run check:cv`, strict production Jekyll build, `npm run validate:links` (933 references), `npm run check:js`, and 18 Chromium tests passed on the SITE-013 merged master.
- SITE-014 strict test-config and production Jekyll builds passed. The final local Chromium run passed 19/19 tests, including typography, compact panels, sidebar reflow, mobile navigation, WCAG checks, and cold/warm first-paint geometry. Local content validation passed (21 permalinks, 4 local PDFs, synchronized CV metadata); CV consistency passed; 933 internal references passed; the compiled JavaScript bundle matches source. The initial 17/19 run exposed two stale assertions; the final assertions were corrected to recognize the designed two-column Explore panel and actual coursework row markup.
- Before/after captures were compared at identical 390px and 1440px widths, in both themes and sidebar states, for the homepage and CV. Captures are review artifacts; no visual screenshot comparison dependency was added.
- Local Chromium validation is complete. Local Firefox/WebKit remain unavailable because browser system libraries cannot be installed in this environment. PR #20's required GitHub Actions cross-browser workflow will provide current-branch Firefox/WebKit verification. Do not merge before user review.
