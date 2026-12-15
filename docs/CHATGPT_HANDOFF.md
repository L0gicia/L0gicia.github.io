# ChatGPT Project Handoff

## Repository and roles

- Repository: <https://github.com/L0gicia/L0gicia.github.io>; production URL: <https://l0gicia.github.io/>; primary branch: `master`.
- GitHub is the durable shared project source of truth. ChatGPT plans, specifies and independently reviews repository/CI/deployment state. Codex implements, tests and deploys through protected pull requests.
- Before planning from remembered context, inspect current master, open pull requests, required checks and recent deployment. Read `AGENTS.md`, `docs/TASKS.md` and `docs/HANDOFF.md` first.

## Useful entry points

- Canonical site and academic data: `_data/`, `_pages/`, `_portfolio/`, `_talks/`, `_teaching/`, `_academic_records/`; active section registry: `_data/academic_sections.yml`.
- Shared layouts/includes/styles: `_layouts/`, `_includes/`, `_sass/design-system/`, `_sass/theme/`.
- Content/build checks: `scripts/`, `package.json`, `Gemfile.lock`, `requirements-cv.txt`; Playwright suite: `tests/browser/site.spec.js` and `playwright.config.js`.
- Build/deploy workflows: `.github/workflows/jekyll-build.yml`, `pages-deploy.yml`, and `monthly-maintenance.yml`.
- Current tasks and checkpoints: `docs/TASKS.md` and `docs/HANDOFF.md`. Permanent project rules: `AGENTS.md`. Recovery, testing, sustainability and visual references are in `docs/RECOVERY.md`, `docs/TESTING.md`, `docs/SUSTAINABILITY.md` and `docs/VISUAL_BASELINE.md`.

## Review constraints

- Required checks are exactly `Build, content, links, and bundle` and `Browser regression (Chromium, WebKit, Firefox)`; the latter covers Chromium, Firefox, desktop WebKit and 402×874 iPhone-sized WebKit emulation.
- Preserve approved facts, current URLs/PDFs, AcademicPages attribution, the exact footer AI disclosure, approved sans-serif typography/palettes and historical visual references. Do not infer that automated tests approve visual changes or establish physical-device/assistive-technology compatibility.
- Preserve no-JS, storage-failure, reduced-motion, focus/touch, stable-first-paint and production-fixture protections. Do not automatically merge Dependabot proposals, change repository settings or bypass required checks.
- The owner reported current appearance acceptance on 2026-12-15; this is not approval of a particular automated screenshot. An owner-provided Advanced Security export reported dependency alerts/version updates, secret scanning/push protection, and auto-triage enabled; API-level settings verification remains unavailable to this integration. Physical iPhone, VoiceOver/other assistive-technology operation, and independent backup remain unverified unless a later handoff records new evidence.

## Workflow preferences

- For substantial work, inspect first, then write a scoped Markdown specification on a dedicated `docs/plans/` branch. The owner explicitly authorizes the implementation in Codex (Goal mode when supported); a plan file alone grants no authority.
- Use the economical model/settings the owner selected. Escalate only for a specific blocker; do not switch models or purchase usage. Work in small, reversible PRs, continue independent work during hosted CI, and leave exact resumable checkpoints.
- Use GitHub history, hosted checks, deployment runs and artifacts as evidence. Separate local, hosted and live results; use bounded retries; do not report unperformed checks or approvals.
- Temporary authorization expires at the scope and time stated by the owner. Never store secrets, private personal data, temporary permissions or unsupported claims of persistent memory in repository files.
