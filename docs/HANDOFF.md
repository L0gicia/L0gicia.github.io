# Project Handoff

## Current State

- Latest `master`: `d4ee91ae87318219b536c0b3beac55e23f73a531`; PR #14 merged (SITE-012 and STAB-001). PR #8 remains superseded by PR #9.
- GitHub Pages uses Actions. Deployment after PR #14, run `49392251860`, succeeded. Quality and browser workflow `49392251895` succeeded; it ran 52 tests across Chromium, WebKit, Firefox, and iPhone-sized WebKit.
- Current approved task: STAB-002, first-paint stability and deterministic navigation, on PR #16 (`fix/first-paint-layout-motion`); not merged.

## Shared Academic Data and Content Workflow

- ARCH-001 is complete in PR #15. `_data/academic.yml` and `_data/coursework.yml` hold shared profile/course facts; collection front matter remains canonical for research, talks, and teaching. Inclusion flags select homepage/CV entries.
- `CONTENT_GUIDE.md` and `docs/content-templates/` show ordinary record additions. Routine updates use front matter or YAML and do not require HTML, SCSS, JavaScript, or layout edits.
- `npm run build:cv` regenerates LaTeX/PDF; `npm run check:cv` validates generated-file and text consistency. Pages Actions regenerates the CV before the site build.

## Validation and Outstanding Work

- PR #14's latest recorded quality and browser checks passed; live deployment followed successfully. Real iPhone Safari/Chrome testing remains outstanding; WebKit emulation is not a physical-device test.
- STAB-002 replaces measured JS body padding and greedy width-based link movement with CSS-reserved masthead space and a stable responsive breakpoint. Theme/profile state is initialized synchronously; frame-sampled first-paint checks cover throttled cold/warm assets. Sidebar and card transitions are short and reduced-motion aware.
- PR #16's first CI build/content/CV/link check passed; its browser run found a Firefox timeout, a 36px collapsed sidebar box, and an iPhone-WebKit frame-recorder issue. Those were corrected. On `934e973`, the strict job passed and 60 browser tests passed across Chromium, WebKit, Firefox, and iPhone-sized WebKit; the four failures were the new zoom shortcut using an unsupported Playwright key name. The key was corrected to `Control+Shift+Equal`/`Control+Digit0`; rerun the browser matrix before review is complete.
- Local environment has Node/npm but no Ruby, Bundler, Jekyll, or Playwright browser binaries. Local `node --check`, `npm run check:js`, and `git diff --check` pass; strict site/browser validation is hosted in CI.
