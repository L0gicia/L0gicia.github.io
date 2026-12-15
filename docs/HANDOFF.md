# Project Handoff

## Phase 1–3 continuation checkpoint

Master `5ba4514` includes PR #23 and #24; their Pages deployment workflows succeeded. Live coursework displays the requested note and label and omits the biography. Artifact download returned HTTP 403, so deployed asset and CV parity remain unverified. Drafts #25–#33 contain pending changes; inspect their current heads and checks before merging. The historical notes below predate these changes.

For `5ba4514`, the exact live versioned CSS and JS URLs were retrieved and their bytes matched a local build of the same unchanged assets. The live CV PDF differs in bytes from the committed PDF, while `pdftotext -layout` output matches; the deployment artifact was inaccessible, so this is not artifact parity. Live asset query versions used a timestamp, not the deployment SHA; draft #33 addresses that defect.

Phase 1 acceptance remains incomplete. Initial evidence and current work: P1-01 header geometry remains to be verified; P1-02 stable icons remain to be implemented and frame-tested; P1-03 draft #28 changes home selection, with focused Chromium coverage but full responsive/theme review pending; P1-04 surface and separator review pending; P1-05 canonical title and a prior browser assertion exist but full gate evidence remains pending; P1-06 and P1-07 merged in #23 with hosted checks and a live content check; full deployment artifact parity remains unverified; P1-08 draft #27 adds disclosures with focused Chromium and no-JS checks, with visual and cross-browser review pending; P1-09 merged in #24 with hosted checks and an invalid-topic check, but deployment/acceptance documentation should be completed; P1-10 compact layout geometry remains unverified; P1-11 curation needs a publication and fixture audit. No new visual baseline has been approved.

Phase 2 checkpoints: #25 dependency proposals; #26 generated redirect validation; #29 Ruby lock with a clean-archive build and CV check; #30 origin and base-path portability; #31 recovery guide; #32 monthly advisory. PR #33 corrects deployment asset versions, which currently use a timestamp rather than a commit SHA. They are drafts and not production evidence. Phase 3 remains outstanding. Next: inspect hosted checks, update behind branches without history rewriting, perform each PR's specific acceptance review, merge eligible PRs sequentially and verify deployment. Continue independent work while checks run.

## Historical state before Phase 1–3

- Latest `master`: `0c9cad0dcae9e80fffa5b80d0dcdb89c1c6c4124`; PR #20 is merged. GitHub Pages deployment run `49446868852` and validation run `49446868854` both succeeded, including Chromium, WebKit, and Firefox.
- Current task: SITE-015, proposed palette refinement, responsive Coursework header, and homepage-title update. PR #21 is open from `site/theme-coursework-refinement`, based on latest master `0c9cad0`; the latest code fix is `ad80931`. Palette screenshots are review candidates; do not replace the approved visual baseline before user approval.

## Recently Completed

- DESIGN-001 is complete in PR #17. It established semantic tokens and reusable components, a registry-backed section workflow, math-writing conventions, and a development-only showcase. Its hosted checks passed 68 browser tests across Chromium, WebKit, Firefox, and iPhone-sized WebKit.
- STAB-002 is complete in PR #16; first-paint stability, deterministic navigation, and reduced-motion-aware user transitions passed hosted cross-browser checks.
- ARCH-001 remains complete: `_data/academic.yml`, `_data/coursework.yml`, collection front matter, and the generated LaTeX/PDF CV workflow are the approved sources and outputs.

## Recently Completed Validation

- SUST-001 is complete in PR #18: `docs/SUSTAINABILITY.md` distinguishes existing support from gaps and proposes a staged maintenance plan. No services, privacy practices, security settings, or domain configuration changed.
- SITE-013 is complete in PR #19: 15 supplied Berkeley schedule destinations were verified; Spring 2027 HISTORY 100B/HISTORY 100ST is the shared LEC 002 offering; the record retains `HIST 100ST` and all expanded details.
- SITE-014 completed in PR #20 (`0c9cad0`); deployment and cross-browser validation passed.
- The SITE-014 comparison found that CSS custom-property interpolation dropped quotes from the system font stack, causing the browser to fall back to Times New Roman. The approved pre-PR #17 sans-serif stack and 1.5 line-height are documented in `docs/VISUAL_BASELINE.md` with representative screenshot captures.
- SITE-014 introduces a shared container-width panel pair for homepage and CV lead content, reserves avatar/footer icon dimensions, removes page-load entrance animations and broad transitions, and restores the exact `Special Topics in European History (CalTeach)` title.
- Local `npm run validate:content`, `npm run check:cv`, strict production Jekyll build, `npm run validate:links` (933 references), `npm run check:js`, and 18 Chromium tests passed on the SITE-013 merged master.
- SITE-014 strict test-config and production Jekyll builds passed. Local content validation passed (21 unique permalinks, 4 local PDFs, synchronized CV metadata); CV consistency passed; 933 internal references passed; the compiled JavaScript bundle matches source. The test now resets persistent sidebar state at each route/viewport so it is independent of prior browser storage. Hosted run `49442934954` passed build/content/link/JS/CV checks and all 76 browser checks across Chromium, WebKit, Firefox, and iPhone-sized WebKit. Local rerun was unavailable because this environment has no Playwright browser executable.
- Before/after captures were compared at identical 390px and 1440px widths, in both themes and sidebar states, for the homepage and CV. Captures are review artifacts; no visual screenshot comparison dependency was added.
- SITE-015 local checks passed: strict production and styleguide Jekyll builds; content/course synchronization (21 unique permalinks, 4 PDFs); CV generation/artifact consistency; 933 internal references; compiled JavaScript consistency; and all 20 Chromium browser tests. Axe WCAG 2.2 AA checks passed on primary pages in both themes. Responsive/theme screenshots are in `docs/visual-candidates/SITE-015/`, with the comparison documented in `docs/THEME_PALETTE_PROPOSAL.md`.
- Hosted run `49455136106` passed its build job and 79/80 browser checks; iPhone-sized WebKit found the Talks 2025 year heading at 4.37:1 on the light canvas. The heading now uses the full-opacity shared muted-text token in commit `ad80931`. Strict production build and the focused local Chromium WCAG check pass; rerun hosted checks after this update.
- Local Firefox/WebKit remain unavailable because browser system libraries cannot be installed in this environment. The palette remains unapproved, and no live deployment is expected before review and merge.
