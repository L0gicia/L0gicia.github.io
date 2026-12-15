# Phase 1–3 Implementation Handoff

Updated 2026-12-15. The complete authorized plan is [PHASES_1_3_IMPLEMENTATION.md](PHASES_1_3_IMPLEMENTATION.md). Continue until its feasible acceptance criteria are implemented, tested, merged through required protections, deployed and documented. The user explicitly authorized in-scope sequential PR merges; do not wait for routine approvals. Preserve privacy, dependency-review and repository-protection safeguards.

## Current master and deployments

- `master` is `3283b4e814871976c277fe8c26c4049589b22f2a` (PR #44). Pages deployment run `49524604720` passed site generation, publishing and artifact verification.
- PR #32 monthly advisory (`c235587`) passed hosted checks and its Pages deployment `49522158955` verified. The initial advisory run exposed an empty Ruby outdated-gem report; PR #44 corrects Bundler's deployment-mode setting. The post-fix run and artifact are recorded below.
- PR #28 navigation (`7ebb92f`) deployment `49520450154`, PR #34 (`0bbf6c1`) deployment `49517970225`, and PR #26 (`2a8926d`) deployment `49515905120` passed post-publish artifact verification.
- Earlier verified Pages deployments: PR #30 run `49513856087`; PR #36 run `49511278750`; PR #35 run `49509099971`; PR #33 run `49502784292` (validation `49502784387`).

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
| #26 | Redirect input validation, `2a8926d`; deployment verification passed |
| #34 | Same-run browser-test-site artifact reuse, `0bbf6c1`; checks and deployment verification passed. Hosted total was 9m22s versus a 9m16s baseline, so no wall-time gain was demonstrated. |
| #28 | Corrected homepage navigation state, `7ebb92f`; hosted checks and deployment verification passed. |
| #32 | Monthly maintenance advisory workflow, `c235587`; hosted checks, deployment verification and advisory report generation passed. |
| #44 | Fixed monthly Ruby outdated-gem reporting, `3283b4e`; hosted checks and deployment verification passed. |

## Monthly advisory results

The initial master run `49522182304` checked 16 external URLs (all HTTP 200), passed content validation for 21 unique permalinks, four local PDFs, coursework statuses and synchronized CV course codes, and found two moderate npm audit issues with no high or critical issues. `bundle outdated` was blocked by deployment mode, so its Ruby report was incomplete.

After PR #44, run `49524637766` succeeded and uploaded `monthly-maintenance-report` (artifact ID `16871086104`, 2,968 bytes). Its `bundler-outdated.txt` now contains the current/latest gem table. The advisory remains informational; do not update dependencies automatically. Repository security alerts still depend on settings/access.

## Open implementation PRs and current checks

| PR | Latest checkpoint | Next action |
| --- | --- | --- |
| #37 page-scoped MathJax | Head `5bfff2a`, current through #44. Run `49524949429` build passed; browser regression is in progress. Previous-base hosted run `49522999555` passed. Tests use pinned MathJax 4.0.0 and matching NewCM font package as local-only fixtures for the opted-in render pass; the blocked-CDN fallback still runs first. Local targeted Chromium test passed in 4.3s. | Complete current checks, mark ready, merge under protections, deploy, then measure route requests and bytes. |
| #42 tagged CV PDF | Head `1405460`, current through #44. Run `49524738347` build passed; browser regression is in progress. Prior-base hosted run `49523018151` passed. An earlier hosted build verified `Tagged: yes`; normalized text/layout comparisons passed. Screen-reader structure/order remains untested. | Complete current checks, mark ready, merge under protections and verify the PDF deployment artifact. |
| #31 recovery and handoff docs | Branch includes #44 and this checkpoint update. Its prior run `49524173526` passed before the latest doc/base update. | Complete refreshed checks, mark ready and merge under protections. Update final deployed measurements and owner/device limits before merge if later code work changes them. |

## Preserved safeguards and remaining limits

- Dependabot PRs #38, #40 and #41 are proposals outside this implementation sequence; #39 previously failed. Do not merge these proposals automatically.
- Repository security-alert/settings API reads returned 403 `Resource not accessible by integration`. An owner must inspect those repository settings; no setting was changed.
- Until #37 deploys, the live site still loads MathJax on ordinary routes. Baseline fetches on the current deployment: homepage HTML 20,149 bytes, portfolio HTML 19,256 bytes, CV HTML 23,268 bytes; the MathJax script is 961,702 bytes and the shared main JavaScript bundle is 103,977 bytes. All three routes currently request MathJax. Repeat after #37 deployment and compare route request lists and payload sizes.
- Hosted CI supplies Firefox and WebKit verification because local system libraries are unavailable. Local Chromium is available. Real iPhone hardware and screen-reader operation have not been tested.
- Do not alter GA4, local-storage/cookie behavior, academic facts or third-party services outside the plan. Keep visual screenshots as review candidates rather than pixel-diff gates.

## Next steps

1. Finish #37 and #42 hosted checks, merging under required protections and updating each branch after every master merge.
2. Verify each resulting Pages deployment and measure MathJax script requests/bytes on ordinary and opted-in routes.
3. Update sustainability/recovery documentation with final payload and workflow evidence; complete the plan acceptance matrix.
4. Keep security-settings inspection as an explicit owner-only blocker if access remains unavailable. Do not mark the initiative complete while other feasible work remains.
