# Project Handoff

## Current State

- Latest `master`: `b23fbbea9c771d46b2b5fe76ad2b0f5fd083423f`; PR #15 (ARCH-001) is merged. PR #14 remains open for SITE-012, updated from this master; current head is `21c3200`. PR #8 remains superseded by PR #9.
- Pages is configured for GitHub Actions. Deployment workflow run `49385292793` succeeded, including CV generation, Jekyll build, and Pages artifact publication. The live `/cv/` and `/files/cv.pdf` are reachable; the live PDF is the generated two-page CV. Live HTML references deployment-versioned CSS/JS assets.
- PR #14 resolved the Firefox subpixel rounding and WebKit Axe CV target-size failures by increasing real rendered hit areas. The assertions and Axe rules remain unchanged.

## Shared Academic Data and Content Workflow

- ARCH-001 is complete in PR #15. `_data/academic.yml` and `_data/coursework.yml` hold shared profile/course facts; collection front matter remains canonical for research, talks, and teaching. Inclusion flags select homepage/CV entries.
- `CONTENT_GUIDE.md` and `docs/content-templates/` show ordinary record additions. Routine academic updates use front matter, YAML data, and the provided templates; no HTML, SCSS, JavaScript, or layout edits are needed.
- `npm run build:cv` regenerates LaTeX/PDF; `npm run check:cv` checks generated-file and text consistency. Pages Actions regenerates the CV before building the site.

## Validation and Remaining Work

- PR #15 quality checks and Pages deployment succeeded. Pages API reports `build_type: workflow`; run `49385292793` succeeded. Live CV page and the two-page PDF returned HTTP 200; PDF text includes David Ni, MATH 236, Putnam 2025/2026, and December 2026. Live HTML references versioned CSS/JS URLs.
- PR #14 run `49387749163` passed at code head `086e883`: quality and all browser projects passed, with 52 tests including Chromium, WebKit, Firefox, iPhone-sized WebKit, touch targets, Axe, and responsive checks. Local JS bundle and CV consistency checks also passed. Strict build and the full suite ran in hosted CI because this environment has no Ruby/Bundler/Jekyll. A documentation-only follow-up is running on head `21c3200`.
- Exact CodexRules checks to require: `Build, content, links, and bundle` and `Browser regression (Chromium, WebKit, Firefox)`. PR #14 remains open for review. Real iPhone Safari/Chrome testing remains outstanding; emulation is not a physical-device test.
