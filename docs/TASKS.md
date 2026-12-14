# Task Tracker

| Task ID | Status | Requested change | Acceptance criteria | Related PR or commit | Remaining issues |
|---|---|---|---|---|---|
| SITE-004 | Done | Add explicit Research & Writing publication dates and Pacific Time configuration. | Listing and project pages display December 13, 2026; August 20, 2026; and August 29, 2026. | PR #4; merge `56b6271` | None recorded. |
| SITE-005 | Done | Fix footer/content and sidebar/content overlap. | Flow footer and responsive sidebar/content grid; no overlap in viewport checks. | PR #5; merge `ce85f4d` | None recorded. |
| SITE-006 | Done | Redesign Talks and Teaching pages. | Year-grouped talk cards and teaching timeline use collection data; detail metadata and resources remain available. | PR #6; merge `6e6433f` | Post-deployment live visual check not confirmed. |
| OPS-001 | Review | Establish shared ChatGPT–Codex repository context. | Create `AGENTS.md`, `docs/TASKS.md`, and `docs/HANDOFF.md`; exclude them from Jekyll output. | PR #7; setup commit `917c22e` | Awaiting review before merge. |
| SITE-007 | Review | Extend the Talks and Teaching visual system to Research & Writing, Coursework, homepage, and web CV; add AI disclosure and correct study/course classifications. | Preserve approved facts, dates, URLs, and PDFs; strict build, link, 198 responsive/theme combinations, keyboard, filters, and PDF checks pass. | PR #7; `61efdf0` | Awaiting user review; not merged or deployed. |
| SITE-008 | In Progress | Compact the site-wide academic pages while retaining the existing design system. | Group coursework by category; condense research cards, homepage navigation, and web CV; tighten Talks/Teaching spacing; preserve facts, filters, links, accessibility, and PDF; demonstrate 25–35% lower total document height at matched viewports. | `site-008-compactness`, stacked on PR #7 | Final comparison, checks, and PR #8 pending. |
