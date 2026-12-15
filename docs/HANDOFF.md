# Project Handoff

## Current State

- Latest `master`: `abee873e154b2aea4eb3d5c4ed4998d398e28764`; PR #17 merged. Pages Actions deploy run `49423225537` succeeded. Master validation run `49423225574` passed its quality job; browser regression status should be checked before relying on that run.
- Current task: SUST-001, sustainability/portability review. PR #18 (`50442fb`) is open for review. It contains a documentation-only assessment and prioritized plan; no site runtime, external service, security setting, or privacy practice changed.

## Recently Completed

- DESIGN-001 is complete in PR #17. It established semantic tokens and reusable components, a registry-backed section workflow, math-writing conventions, and a development-only showcase. Its hosted checks passed 68 browser tests across Chromium, WebKit, Firefox, and iPhone-sized WebKit.
- STAB-002 is complete in PR #16; first-paint stability, deterministic navigation, and reduced-motion-aware user transitions passed hosted cross-browser checks.
- ARCH-001 remains complete: `_data/academic.yml`, `_data/coursework.yml`, collection front matter, and the generated LaTeX/PDF CV workflow are the approved sources and outputs.

## Sustainability Review

- `docs/SUSTAINABILITY.md` distinguishes current support from gaps, prioritizes future work, and lists personal involvement, repository-setting, payment, and authorization requirements. `git diff --check` passed; no site/browser tests were run for this documentation-only change.
- Existing route/redirect collision checks, SEO canonical tags, sitemap/feed, lifecycle template, MathJax macros, production fixture exclusion, and static Pages artifact are in place.
- Key gaps documented for approval: ignored/untracked `Gemfile.lock` and unlocked Ruby resolution; no Dependabot config; no generated-output test for old redirect aliases; no scheduled external link check; no retained visual-review artifacts; and a hard-coded current site origin in the CV generator.
- Master run `49423225574`: quality/build job passed; the Chromium/WebKit/Firefox browser job remained in progress at handoff. No external-link, privacy, domain, or security setting was changed. Physical-device testing remains outstanding.
