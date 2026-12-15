# Project Handoff

## Phase 1–3 implementation checkpoint

- Planning PR #22 contains the authorized plan at `e45f7cd`; its required browser check was pending when this checkpoint was written. Merge only after both required checks pass and GitHub permits it.
- Branch `implementation/phases-1-3` starts at master `6ff20d4`. Initial scoped work changes the HIST 100ST public note, defaults instructor biographies to hidden in HTML, and changes schedule-link labels. Canonical biography and course metadata remain in source. Focused browser coverage was updated; acceptance remains unverified.
- Local content validation, strict Jekyll build, internal-link validation, and the focused Chromium test passed. Browser binaries were installed under `/workspace/.playwright-browsers`; WebKit lacks system libraries and `sudo` is unavailable. The multi-engine focused run was interrupted while Firefox was launching. Required hosted checks and deployment verification remain outstanding.
- Independent checkpoints: draft PR #24, branch `implementation/course-topics` (`a4a0a80`), validates optional topic lists; branch `implementation/dependency-maintenance` (`2bc783e`) proposes monthly Dependabot updates but has not been opened as a PR or hosted-tested. Neither is merged.
- Next: check #22's required browser run and merge only after required checks succeed; update implementation branches from the resulting master without rewriting published history. Complete focused cross-browser and hosted validation before merging #23 or #24, and finish the Phase 1 acceptance matrix and remaining corrections. All other P1 items and all P2/P3 items remain unverified, and no candidate visual baseline has been approved.

## Current State

- Latest `master`: `0c9cad0dcae9e80fffa5b80d0dcdb89c1c6c4124`; PR #20 is merged. GitHub Pages deployment run `49446868852` and validation run `49446868854` both succeeded, including Chromium, WebKit, and Firefox.
- Current task: SITE-015, proposed palette refinement, responsive Coursework header, and homepage-title update. PR #21 is open from `site/theme-coursework-refinement`, based on latest master `0c9cad0`; the latest code fix is `ad80931`. Palette screenshots are review candidates; do not replace the approved visual baseline before user approval.

## Recently Completed

- DESIGN-001 is complete in PR #17. It established semantic tokens and reusable components, a registry-backed section workflow, math-writing conventions, and a development-only showcase. Its hosted checks passed 68 browser tests across Chromium, WebKit, Firefox, and iPhone-sized WebKit.
- STAB-002 is complete in PR #16; first-paint stability, deterministic navigation, and reduced-motion-aware user transitions passed hosted cross-browser checks.
- ARCH-001 remains complete: `_data/academic.yml`, `_data/coursework.yml`, collection front matter, and the generated LaTeX/PDF CV workflow are the approved sources and outputs.

## Recently Completed Validation

- SUST-001 is complete in PR #18: `docs/SUSTAINABILITY.md` distinguishes existing support from gaps and proposes a staged maintenance plan. No services, privacy practices, security settings, or domain configuration changed.
- SITE-013 is complete in PR #19: 15 supplied Berkeley schedule destinations were verified; Spring 2027 HISTORY 100B/HISTORY 100ST is the shared LEC 002 offering; the record retains `HIST 100ST` and all expanded details.
- SITE-014 completed in PR #20 (`0c9cad0`); deployment and cross-browser validation passed.
- The SITE-014 comparison found that CSS custom-property interpolation dropped quotes from the system font stack, causing the browser to fall back to Times New Roman. The approved pre-PR #17 sans-serif stack and 1.5 line-height are documented in `docs/VISUAL_BASELINE.md` with representative screenshot captures.
- SITE-014 introduces a shared container-width panel pair for homepage and CV lead content, reserves avatar/footer icon dimensions, removes page-load entrance animations and broad transitions, and restores the exact `Special Topics in European History (CalTeach)` title.
- Local `npm run validate:content`, `npm run check:cv`, strict production Jekyll build, `npm run validate:links` (933 references), `npm run check:js`, and 18 Chromium tests passed on the SITE-013 merged master.
- SITE-014 strict test-config and production Jekyll builds passed. Local content validation passed (21 unique permalinks, 4 local PDFs, synchronized CV metadata); CV consistency passed; 933 internal references passed; the compiled JavaScript bundle matches source. The test now resets persistent sidebar state at each route/viewport so it is independent of prior browser storage. Hosted run `49442934954` passed build/content/link/JS/CV checks and all 76 browser checks across Chromium, WebKit, Firefox, and iPhone-sized WebKit. Local rerun was unavailable because this environment has no Playwright browser executable.
- Before/after captures were compared at identical 390px and 1440px widths, in both themes and sidebar states, for the homepage and CV. Captures are review artifacts; no visual screenshot comparison dependency was added.
- SITE-015 local checks passed: strict production and styleguide Jekyll builds; content/course synchronization (21 unique permalinks, 4 PDFs); CV generation/artifact consistency; 933 internal references; compiled JavaScript consistency; and all 20 Chromium browser tests. Axe WCAG 2.2 AA checks passed on primary pages in both themes. Responsive/theme screenshots are in `docs/visual-candidates/SITE-015/`, with the comparison documented in `docs/THEME_PALETTE_PROPOSAL.md`.
- Hosted run `49455136106` passed its build job and 79/80 browser checks; iPhone-sized WebKit found the Talks 2025 year heading at 4.37:1 on the light canvas. The heading now uses the full-opacity shared muted-text token in commit `ad80931`. Strict production build and the focused local Chromium WCAG check pass; rerun hosted checks after this update.
- Local Firefox/WebKit remain unavailable because browser system libraries cannot be installed in this environment. The palette remains unapproved, and no live deployment is expected before review and merge.
