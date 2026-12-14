# Project Handoff

## Current State

- Latest `master`: `b23fbbea9c771d46b2b5fe76ad2b0f5fd083423f`; PR #15 (ARCH-001) is merged. PR #14 remains open for SITE-012 and is being updated from this master. PR #8 remains superseded by PR #9.
- Pages is configured for GitHub Actions. Deployment workflow run `49385292793` succeeded, including CV generation, Jekyll build, and Pages artifact publication. The live `/cv/` and `/files/cv.pdf` are reachable; the live PDF is the generated two-page CV. Live HTML references deployment-versioned CSS/JS assets.
- PR #14 previously passed its quality job but failed two browser accessibility assertions: Firefox touch-target width rounded to `43.9999847px`; WebKit Axe flagged undersized CV section links. Both are being fixed with larger actual CSS hit areas; no test thresholds or accessibility rules are being relaxed.

## Shared Academic Data and Content Workflow

- ARCH-001 is complete in PR #15. `_data/academic.yml` and `_data/coursework.yml` hold shared profile/course facts; collection front matter remains canonical for research, talks, and teaching. Inclusion flags select homepage/CV entries.
- `CONTENT_GUIDE.md` and `docs/content-templates/` show ordinary record additions. Routine academic updates use front matter, YAML data, and the provided templates; no HTML, SCSS, JavaScript, or layout edits are needed.
- `npm run build:cv` regenerates LaTeX/PDF; `npm run check:cv` checks generated-file and text consistency. Pages Actions regenerates the CV before building the site.

## Validation and Remaining Work

- PR #15 quality checks and Pages deployment succeeded. Live PDF and versioned assets were retrieved after the Pages source switch.
- Current PR #14 branch merges latest master. This environment has Node/npm and GitHub CLI, but no Ruby, Bundler, or Jekyll; rerun strict build and content/link/browser/CV checks in the configured CI environment.
- Finish the Firefox and WebKit target-size fixes, push PR #14, and confirm exact required status checks pass. Real iPhone Safari/Chrome testing remains outstanding; iPhone-sized WebKit emulation is not a physical-device test.
