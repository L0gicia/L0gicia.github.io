# Phase 1–3 Implementation Handoff

Updated 2026-12-15. The complete authorized plan is [PHASES_1_3_IMPLEMENTATION.md](PHASES_1_3_IMPLEMENTATION.md). Continue until the plan’s acceptance criteria are implemented, tested, merged through required protections, deployed and documented. The user explicitly authorized in-scope sequential PR merges; do not wait for routine approvals. Preserve privacy, dependency-review and repository-protection safeguards.

## Current master and deployments

- `master` is `983d37306fcd27dc7ef3018e6f288f581c14bb46` (PR #30). Its Pages deployment run `49513856087` completed the production build, published the artifact, and passed the post-deployment route, asset and PDF verification job.
- PR #36 (`058d7d8`) is merged. Pages run `49511278750` deployed it and passed post-deployment verification. PR #35 deployment and verification also passed (`49509099971`).
- PR #33’s deployment and artifact verification passed (`49502784292`, validation `49502784387`).

## Merged scope

| PR | Result |
| --- | --- |
| #22 | Approved Phase 1–3 plan, `c06fb60` |
| #23, #24 | Optional biography and course-topic corrections, `5ba4514`, `903f03f` |
| #25 | Monthly grouped Dependabot proposal configuration, `0b0d375`; no automatic merges |
| #27 | Coursework disclosures, columns and compact cards, `9d509de` |
| #29 | Locked build inputs, `b7ab0ec` |
| #33 | SHA-versioned assets and post-deployment verification, `d4a160e` |
| #35 | Stable inline profile/social icons, `919fcfd` |
| #36 | Surface separators and theme treatment, `058d7d8` |
| #30 | Configured-origin and base-path handling, `983d373`; alternate-origin validation covered 933 internal references |

## Open implementation PRs

| PR | Latest checkpoint | Required work |
| --- | --- | --- |
| #28 navigation | Head `e458f5e`; build passed, hosted browser run `49514247686` is running. Previous run exposed a 60/90-frame assertion mismatch, now aligned at 60; local Chromium passed the full 90-frame test. | Await all hosted engines; mark ready/merge after required checks, then deploy-verify. |
| #37 page-scoped MathJax | Head `1977cc6`; hosted run `49514652312` is running. Earlier hosted tests exposed that the suite-wide third-party blocker also blocked the CDN render check; the current test blocks CDN on the fallback pass and explicitly allows only MathJax assets on the render pass. | Confirm actual rendering in Chromium, WebKit, Firefox and iPhone-sized WebKit; fix from request-failure diagnostics if needed. Then merge and verify the deployment. |
| #26 redirect validation | Head `d7fa7d2`; build passed, browser run `49514124386` is running. | Complete checks, then merge and verify generated aliases on the deployment. |
| #32 monthly advisory | Head `df68e89`; build passed, browser run `49513964859` is running. | Complete checks, merge, manually dispatch the workflow on master and verify its report artifact. |
| #34 CI artifact reuse | Head `c9c78dd`; build passed, browser run `49514021334` is running with the stable two-worker setting. | Complete checks and measure hosted job durations against baseline; retain the change only with evidence and no coverage reduction. |
| #42 tagged CV PDF | Head `1db6409`; build passed and verified `Tagged: yes`; browser run `49511220874` failed one first-paint geometry assertion on Chromium (95 other checks passed). | Update from latest master and the corrected first-paint test after PR #28; rerun hosted checks before merge. Tagged PDF source and two-page output preserve normalized text and layout. Screen-reader structure/order remains untested. |
| #31 recovery and handoff docs | Branch has been refreshed through PR #30; this handoff is being updated. | Finish the acceptance matrix, current CI/deployment evidence, performance results and remaining owner/device limitations; then validate and merge. |

## Preserved safeguards and remaining limits

- Dependabot PRs #38, #40 and #41 passed their checks; #39 failed its build. They are dependency proposals outside this implementation sequence and remain for human review; do not auto-merge them.
- Repository security-alert/settings API reads returned 403 `Resource not accessible by integration`. An owner must inspect those repository settings; no setting was changed.
- The live site still loads MathJax on ordinary routes until #37 is merged and deployed. Afterward, measure the deployed request list and sizes and update the performance record. Current prior measurement was 961,702 bytes for the MathJax 4 script.
- Hosted CI supplies Firefox and WebKit verification because local system libraries are unavailable. Local Chromium is available. Real iPhone hardware and screen-reader operation have not been tested.
- Do not alter GA4, local-storage/cookie behavior, academic facts or third-party services as part of these remaining tasks. Keep visual screenshots as review candidates rather than pixel-diff gates.

## Next steps

1. Finish the running checks for #28, #26, #32, #34 and #37. Merge eligible changes under branch protection and verify every Pages deployment against its artifact.
2. Refresh and validate #42 after the navigation/test fix; merge it only with required checks passing.
3. Run the monthly advisory from master after #32 merges and record its artifact outcome.
4. Record final workflow timing and deployed payload measurements; update this handoff and sustainability/recovery docs.
5. Complete the plan acceptance matrix. If repository settings remain inaccessible, record that exact owner-only blocker rather than claiming completion.
