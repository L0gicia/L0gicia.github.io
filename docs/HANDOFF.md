# Project Handoff

## Current State

- Latest `master`: `d4ee91ae87318219b536c0b3beac55e23f73a531`; PR #14 merged (SITE-012 and STAB-001). PR #8 remains superseded by PR #9.
- GitHub Pages uses Actions. Deployment after PR #14, run `49392251860`, succeeded. Quality and browser workflow `49392251895` succeeded; it ran 52 tests across Chromium, WebKit, Firefox, and iPhone-sized WebKit.
- Current task in review: STAB-002, first-paint stability and deterministic navigation, PR #16 (`fix/first-paint-layout-motion`); implementation `89baafc`, handoff update `cdeb07a`; not merged.

## Shared Academic Data and Content Workflow

- ARCH-001 is complete in PR #15. `_data/academic.yml` and `_data/coursework.yml` hold shared profile/course facts; collection front matter remains canonical for research, talks, and teaching. Inclusion flags select homepage/CV entries.
- `CONTENT_GUIDE.md` and `docs/content-templates/` show ordinary record additions. Routine updates use front matter or YAML and do not require HTML, SCSS, JavaScript, or layout edits.
- `npm run build:cv` regenerates LaTeX/PDF; `npm run check:cv` validates generated-file and text consistency. Pages Actions regenerates the CV before the site build.

## Validation and Outstanding Work

- PR #14's latest recorded quality and browser checks passed; live deployment followed successfully. Real iPhone Safari/Chrome testing remains outstanding; WebKit emulation is not a physical-device test.
- STAB-002 replaces measured JS body padding and greedy width-based link movement with CSS-reserved masthead space and a stable responsive breakpoint. Theme/profile state is initialized synchronously; frame-sampled first-paint checks cover throttled cold/warm assets. Sidebar and card transitions are short and reduced-motion aware.
- PR #16's quality job passed on `cdeb07a`: strict Jekyll, academic content, internal links, compiled JavaScript, and generated LaTeX/PDF consistency. Browser job `49406692084` passed all 64 tests across Chromium, WebKit, Firefox, and iPhone-sized WebKit. Coverage includes cold/warm delayed assets, first-paint geometry and control state, all navigation destinations, repeated page changes, history, resize, zoom shortcut, orientation, no-JS fallback, accessibility, and reduced motion.
- Navigation no longer moves links based on measured widths. A CSS breakpoint keeps all destinations in generated HTML and chooses inline navigation or the accessible disclosure menu; the native details fallback serves when JavaScript is disabled. PR #16 is open and awaits user review; it has not been deployed.
- Local environment has Node/npm but no Ruby, Bundler, Jekyll, or Playwright browser binaries. Local `node --check`, `npm run check:js`, and `git diff --check` pass; strict site/browser validation is hosted in CI.
