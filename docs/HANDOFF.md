# Project Handoff

## Current State

- Latest `master`: `d4ee91ae87318219b536c0b3beac55e23f73a531`; PR #14 merged (SITE-012 and STAB-001). PR #8 remains superseded by PR #9.
- GitHub Pages uses Actions. Deployment after PR #14, run `49392251860`, succeeded. Quality and browser workflow `49392251895` succeeded; it ran 52 tests across Chromium, WebKit, Firefox, and iPhone-sized WebKit.
- Current approved task: STAB-002, first-paint layout stability and deliberate UI transitions, on `fix/first-paint-layout-motion`.

## Shared Academic Data and Content Workflow

- ARCH-001 is complete in PR #15. `_data/academic.yml` and `_data/coursework.yml` hold shared profile/course facts; collection front matter remains canonical for research, talks, and teaching. Inclusion flags select homepage/CV entries.
- `CONTENT_GUIDE.md` and `docs/content-templates/` show ordinary record additions. Routine updates use front matter or YAML and do not require HTML, SCSS, JavaScript, or layout edits.
- `npm run build:cv` regenerates LaTeX/PDF; `npm run check:cv` validates generated-file and text consistency. Pages Actions regenerates the CV before the site build.

## Validation and Outstanding Work

- PR #14's latest recorded quality and browser checks passed; live deployment followed successfully. Real iPhone Safari/Chrome testing remains outstanding; WebKit emulation is not a physical-device test.
- STAB-002 replaces measured JS body padding with CSS-reserved masthead space, stabilizes mobile nav and synchronous theme/profile state, and adds frame-sampled first-paint tests with throttled cold/warm assets. It adds short sidebar/card transitions with reduced-motion handling.
- Local environment has Node/npm but no Ruby, Bundler, or Jekyll. Run strict build and the Chromium/WebKit/Firefox suite in hosted CI before opening the STAB-002 review PR.
