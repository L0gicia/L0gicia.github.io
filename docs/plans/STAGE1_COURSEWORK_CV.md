# Stage 1 — Coursework and CV Sustainability

Status: complete on PR #63 (`91d8579d164436d26a5c16cf63193c62de4cf20f`); deployment verified in Pages run #49705328925. Scope: Stage 1 only.

Baseline: `da6736586c933a61935083f23b05cf9cf65a75a0` (fresh `origin/master`, 2026-12-16).

## Contract

- Coursework YAML remains the canonical source for course name, term, category level, and lifecycle status. A per-course status may override its category status; otherwise the category status applies.
- CV selection remains explicit (`cv: true`) and uses the configured status/level groups while `coursework_mode: level_status` is active. Group labels describe status and level, not a pinned semester. Both web CV and generated LaTeX/PDF show each selected course's actual term and resolved status.
- Distinct terms keep legitimate same-code retakes distinct. Unsupported statuses and topic values fail strict validation.
- Subject mode is configurable but inactive in production. Its primary topic determines one placement among Algebra and Number Theory, Mathematical Logic (`Logic`), and Analysis; secondary `mathematical_topics` are associations shown with the primary listing. Graduate-level records precede upper-division and lower-division records. A selected record without an approved primary topic appears under “Topic not assigned; review required”; an unsupported primary topic is rejected rather than guessed.
- No existing course topic is assigned or reclassified. Fixture records are created only in a disposable copy and excluded from production output.

## Acceptance evidence

- Exercise planned, ongoing, and completed records, changing terms, and same-code records in distinct terms; assert no selected record is missing or duplicated.
- Build and inspect the user-facing `/cv/` HTML and generated tagged PDF for the same course status/term/selection contract.
- Exercise configured subject mode in an isolated Jekyll copy with graduate-first order, primary placement, secondary associations, and unassigned-topic handling; confirm fixture codes do not occur in production output.
- Preserve public routes, existing approved academic facts and grouping mode, PDF link annotations/tags, and the repository's two required hosted checks.

Implementation PR [#63](https://github.com/L0gicia/L0gicia.github.io/pull/63) merged as `91d8579d164436d26a5c16cf63193c62de4cf20f`. Required checks and CodeQL passed on PR head `120f1fd55d506bacb926ce67dc9490df137ccebd`; Pages run [#49705328925](https://github.com/L0gicia/L0gicia.github.io/actions/runs/49705328925) verified the published artifact and live Chromium smoke. Full evidence is recorded in `docs/HANDOFF.md`.
