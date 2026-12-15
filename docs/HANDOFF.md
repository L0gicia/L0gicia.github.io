# Project Handoff

## Current State

- Latest `master`: `c5750ae733dd449e4562f4c82298b6e166e8d9c9`; PR #18 merged. Pages deployment run `49427116573` succeeded. Validation run `49427116545` passed the quality and Chromium/WebKit/Firefox browser jobs.
- Current task: SITE-013, verified coursework schedule metadata and expanded HIST 100ST record. Work is isolated on `content/coursework-metadata`, based on current master; PR review pending.

## Recently Completed

- DESIGN-001 is complete in PR #17. It established semantic tokens and reusable components, a registry-backed section workflow, math-writing conventions, and a development-only showcase. Its hosted checks passed 68 browser tests across Chromium, WebKit, Firefox, and iPhone-sized WebKit.
- STAB-002 is complete in PR #16; first-paint stability, deterministic navigation, and reduced-motion-aware user transitions passed hosted cross-browser checks.
- ARCH-001 remains complete: `_data/academic.yml`, `_data/coursework.yml`, collection front matter, and the generated LaTeX/PDF CV workflow are the approved sources and outputs.

## Recently Completed Validation

- SUST-001 is complete in PR #18: `docs/SUSTAINABILITY.md` distinguishes existing support from gaps and proposes a staged maintenance plan. No services, privacy practices, security settings, or domain configuration changed.
- SITE-013 verified all 15 supplied Berkeley schedule destinations; the Spring 2027 class page identifies HISTORY 100B/HISTORY 100ST as the shared LEC 002 offering. The coursework record keeps `HIST 100ST`.
- Local `npm run validate:content`, `npm run check:cv`, strict production Jekyll build, `npm run validate:links` (933 references), `npm run check:js`, and all 18 Chromium browser tests passed. The suite includes the new schedule/details test at 375px and 1440px. The site data leaves course descriptions and instructor biographies out of both CV presentations.
- Local Firefox/WebKit validation remains unavailable: Playwright browser files were downloaded, but the environment lacks required libraries and cannot install them without root authentication. GitHub Actions cross-browser validation on current master passed; current branch checks will run through its PR.
