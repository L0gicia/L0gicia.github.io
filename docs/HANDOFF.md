# Project Handoff

## Current State

- Latest `master`: `2215406926da75c7aeead9dfd8154e00015cea84` (PR #13 merged). Latest confirmed deployment run `49367856601` succeeded.
- PR #14 (`site/teaching-responsive-grid`) remains open for SITE-012. Its hosted run passed 46 checks and failed two pre-existing browser assertions; do not merge until the review is resolved and the user approves.
- ARCH-001 is in review on PR #15 (`maintenance/academic-data-cv-generator`), branched from current `master`. This work is separate from PR #14 and is not deployed.
- GitHub Pages currently reports `build_type: legacy` with `master` as source. The new Actions publisher is under review; switch the Pages source to GitHub Actions after approval and merge before expecting it to publish.

## ARCH-001 Work

- Added `_data/academic.yml` for shared profile, education, interests, honors, service, skills, and homepage facts. Existing collection front matter and `_data/coursework.yml` remain the sources of truth for projects, talks, teaching, and courses.
- Homepage and web CV now render selected records from canonical data. `homepage` and `cv` flags provide selective inclusion without changing collection URLs or ordering.
- Added a pinned PyYAML CV generator, separate LaTeX template, PDF compiler/text comparison, and a Pages Actions workflow with permissions scoped to the build/deploy jobs. `CONTENT_GUIDE.md` and `AGENTS.md` describe the workflow.

## Validation

- Generated LaTeX consistency, shared-data checks, LaTeX compilation, PDF text parity, and `npm run check:js` passed locally. The two-page PDF was rendered and visually inspected.
- Hosted quality job passed `npm run validate:content`, JavaScript bundle check, LaTeX/PDF consistency, strict Jekyll build, and internal-link validation in run `49382996496`.
- The last completed Chromium/WebKit/Firefox suite (run `49381556026`, same website code) completed 38/40 tests. The two failures are the existing Firefox 44px touch-target rounding assertion (`43.9999847px`) and iPhone-sized WebKit Axe `target-size` findings on the CV section navigation. These do not overlap the shared-data changes; do not weaken or skip either check. A docs-only branch update has started a new CI run. Local Ruby/Jekyll validation could not run because this environment has no Ruby, Bundler, or Jekyll executable.
- Real iPhone testing remains outstanding. PR #14’s hosted Firefox/WebKit failures and environment limitations remain tracked under AUDIT-001/SITE-012.

## Next Step

Review PR #15 and account for the two existing browser-test failures before merging. Wait for user approval; do not change the Pages publishing source while the PR is under review.
