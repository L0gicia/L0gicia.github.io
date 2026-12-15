# Phase 1–3 Implementation Handoff

Updated 2026-12-15. The complete authorized plan is [PHASES_1_3_IMPLEMENTATION.md](PHASES_1_3_IMPLEMENTATION.md). Continue until its feasible acceptance criteria are implemented, tested, merged through required protections, deployed and documented. The user explicitly authorized in-scope sequential PR merges; do not wait for routine approvals. Preserve privacy, dependency-review and repository-protection safeguards.

## Current master and deployments

- `master` is `0bbf6c18ba196b69c2702d0895cf25cff7a27371` (PR #34). Pages run `49517970225` completed site generation, publishing and “Verify published site against artifact”. PR #26 redirect validation is also merged (`2a8926d`), deployed and verified in run `49515905120`.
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

## Open implementation PRs and current checks

| PR | Latest checkpoint | Next action |
| --- | --- | --- |
| #28 navigation | Head `e74d4ce`, current after #34. Run `49518761945` build passed and browser regression is in progress. The assertion and sample window now agree at 60 frames; earlier head `d0f78c3` passed browser checks. | Wait for refreshed browser result, then merge under protection and verify deployment. |
| #37 page-scoped MathJax | Head `833697b`, current after #34. Run `49518702181` build passed and browser regression is in progress. Previous hosted run `49514652312` failed because jsDelivr was blocked in every hosted browser. Test now uses pinned MathJax 4.0.0 and matching NewCM font package as local-only fixtures for the opt-in render pass; the blocked-CDN fallback still runs first. Local targeted Chromium test passed in 4.3s. | Verify refreshed hosted Chromium, WebKit and Firefox results; update to latest master after merges, then merge/deploy and measure deployed route requests. |
| #32 monthly advisory | Head `4c9d3e1`, current after #34. Run `49518779564` is in progress. Draft was marked ready. | Complete checks, merge under protection, manually run the advisory from master, and inspect its report artifact. |
| #42 tagged CV PDF | Head `f816d25`, current after #34 and includes the accepted first-paint threshold correction from #28. Run `49518995014` is in progress. Its earlier build verified `Tagged: yes`; its earlier browser run had one cold first-paint assertion failure. | Complete refreshed hosted checks, update to latest master after merges, then merge/deploy and verify the PDF artifact. Normalized text/layout were preserved in earlier comparisons; screen-reader structure/order remains untested. |
| #31 recovery and handoff docs | Branch includes #34 and this checkpoint update; previous hosted checks passed on older base. | Refresh after remaining implementation merges, finish acceptance/deployment evidence and owner-only limits, rerun checks, then merge. |

## Preserved safeguards and remaining limits

- Dependabot PRs #38, #40 and #41 are proposals outside this implementation sequence; #39 previously failed. Do not merge these proposals automatically.
- Repository security-alert/settings API reads returned 403 `Resource not accessible by integration`. An owner must inspect those repository settings; no setting was changed.
- Until #37 deploys, the live site still loads MathJax on ordinary routes. Previous script measurement was 961,702 bytes. After deployment, measure actual requests and sizes on opted-in and ordinary routes and update the sustainability record.
- Hosted CI supplies Firefox and WebKit verification because local system libraries are unavailable. Local Chromium is available. Real iPhone hardware and screen-reader operation have not been tested.
- Do not alter GA4, local-storage/cookie behavior, academic facts or third-party services outside the plan. Keep visual screenshots as review candidates rather than pixel-diff gates.

## Next steps

1. Finish refreshed checks on #28, #32, #37 and #42. Because protections require a current base, update and rerun eligible branches after each sequential merge; never bypass required checks.
2. Verify each resulting Pages deployment against its artifact.
3. Run the monthly advisory from master after #32 merges and record the report artifact.
4. Measure deployed route payloads, update sustainability/recovery documentation and complete the plan acceptance matrix.
5. Keep the security-settings inspection as an explicit owner-only blocker if access remains unavailable; do not mark the initiative complete while other feasible work remains.
