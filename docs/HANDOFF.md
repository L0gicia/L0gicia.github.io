# Phase 1–3 Implementation Handoff

Updated 2026-12-15. The complete authorized plan is [PHASES_1_3_IMPLEMENTATION.md](PHASES_1_3_IMPLEMENTATION.md). Continue until its feasible acceptance criteria are implemented, tested, merged through required protections, deployed and documented. The user explicitly authorized in-scope sequential PR merges; do not wait for routine approvals. Preserve privacy, dependency-review and repository-protection safeguards.

## Current master and deployments

- `master` is `c23558715bfea36e082a51481b7ab11541ad42b1` (PR #32). Pages deployment run `49522158955` completed site generation, publishing and artifact verification. Monthly advisory run `49522182304` succeeded and uploaded artifact `monthly-maintenance-report` (artifact ID `16869811140`, 2,540 bytes).
- PR #28 navigation (`7ebb92f`) passed hosted checks and deployment run `49520450154`, including post-publish artifact verification. PR #34 (`0bbf6c1`) passed checks and deployment verification in `49517970225`. PR #26 (`2a8926d`) deployment verification passed in `49515905120`.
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
| #32 | Monthly maintenance advisory workflow, `c235587`; hosted checks, deployment verification and report-artifact upload passed. Report review details below. |

## Monthly advisory result

Run `49522182304` checked 16 external URLs; all returned HTTP 200. Content validation passed for 21 unique permalinks, four local PDFs, coursework statuses and synchronized CV course codes. The npm audit report contained two moderate findings and no high or critical findings. npm and Python outdated-package reports were generated. The report artifact's Bundler section did not contain outdated gems because `bundle outdated` was blocked by deployment mode. PR #44 adds `bundle config unset deployment --local` before that command; the correction was locally verified and its hosted checks are running. Do not automatically update dependencies from this advisory.

## Open implementation PRs and current checks

| PR | Latest checkpoint | Next action |
| --- | --- | --- |
| #37 page-scoped MathJax | Head `95ebb89`, includes #32. Run `49522999555` build passed; browser regression is in progress. Prior run `49520779669` passed on the base before #32. Tests use pinned MathJax 4.0.0 and matching NewCM font package as local-only fixtures for the opted-in render pass; the blocked-CDN fallback still runs first. Local targeted Chromium test passed in 4.3s. | Complete checks, then merge when current with protections. Deploy and measure actual route requests and bytes. |
| #42 tagged CV PDF | Head `9370735`, includes #32. Run `49523018151` build passed; browser regression is in progress. Prior run `49520797673` passed on the base before #32; an earlier build verified `Tagged: yes`. | Complete checks, merge only when current with protections, then verify the PDF deployment artifact. Earlier normalized text/layout comparisons passed; screen-reader structure/order remains untested. |
| #44 Ruby advisory report | Head `e918dd5`; build passed and hosted browser regression is in progress. It unsets Bundler deployment mode before collecting outdated gems. | Complete checks, merge under protections, rerun the monthly advisory from master and confirm outdated gem data is present in the new report. |
| #31 recovery and handoff docs | Branch includes #32 and this checkpoint update; prior run on head `808e04b` passed. | Refresh this handoff with final evidence, update through final master, rerun checks, then merge. |

## Preserved safeguards and remaining limits

- Dependabot PRs #38, #40 and #41 are proposals outside this implementation sequence; #39 previously failed. Do not merge these proposals automatically.
- Repository security-alert/settings API reads returned 403 `Resource not accessible by integration`. An owner must inspect those repository settings; no setting was changed.
- Until #37 deploys, the live site still loads MathJax on ordinary routes. Previous script measurement was 961,702 bytes. After deployment, measure actual requests and sizes on opted-in and ordinary routes and update the sustainability record.
- Hosted CI supplies Firefox and WebKit verification because local system libraries are unavailable. Local Chromium is available. Real iPhone hardware and screen-reader operation have not been tested.
- Do not alter GA4, local-storage/cookie behavior, academic facts or third-party services outside the plan. Keep visual screenshots as review candidates rather than pixel-diff gates.

## Next steps

1. Finish #37, #42 and #44 hosted checks; update any stale heads after each sequential merge and preserve required branch protection.
2. Verify each resulting Pages deployment; rerun the monthly advisory after #44 merges and inspect the updated artifact.
3. Measure deployed route payloads, update sustainability/recovery documentation and complete the plan acceptance matrix.
4. Keep security-settings inspection as an explicit owner-only blocker if access remains unavailable. Do not mark the initiative complete while other feasible work remains.
