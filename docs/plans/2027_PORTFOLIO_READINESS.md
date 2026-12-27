# 2027 Academic Portfolio Readiness

Status: active assessment, proposed implementation through protected PRs. Baseline: master `bd3b8fc3a5dc166acc1d1765d6bcf7990b7f4507`, assessed 2026-12-23. The owner authorized a bounded readiness initiative, not unrestricted academic edits, external account changes, or merges. Return to feature freeze at closeout.

## A. Search discoverability (highest priority)

- Baseline: public web search for the owner's name plus university, mathematical interests, notes, and exact site URL did not surface a direct homepage result in the sampled results. A LinkedIn result linked to the site. This is a limited search sample, not Google rank or index evidence.
- Direct fetch from the assessment environment was unsuccessful (local DNS unavailable; web retrieval also unavailable). The existing [Pages run](https://github.com/L0gicia/L0gicia.github.io/actions/runs/51260850801) passed live byte/route/assets/PDF verification and Chromium smoke on the baseline. Do not infer a site outage from local retrieval failures.
- Audit generated homepage, CV, Research & Writing, Coursework, Math Notes, and representative note/project details: HTTP status, unique title/description, canonical URL, crawl/index directives, sitemap membership, genuine HTML links, Person/work structured metadata, mobile rendering. Keep Basement noindex and excluded; do not expose creative accounts or add tracking.
- On 2026-12-27, live HTTPS requests from the saved site environment returned HTTP 200 for `/`, `/cv/`, `/portfolio/`, `/coursework/`, `/mathematical-notes/`, and `/portfolio/lie-algebras-decompositions/`. Each sample had a route-specific title and description, matching absolute canonical URL, no `noindex` directive, and ordinary HTML anchors. `/robots.txt` returned 200 and declares the sitemap; `/sitemap.xml` returned 200 and contains all six sampled routes. This verifies crawlability signals, not Google's indexed state. Broad Google search queries for the site and CV returned no results in the search tool; that remains a bounded public-search sample and not proof of exclusion. Search Console data is unavailable to this task.
- Verify sitemap discovery and URL Inspection in the existing Search Console property (owner access if needed). Record sitemap status, canonical/index status and reason for each representative route. Request indexing for a small number of eligible important URLs only with owner-authorized access. Record impressions, queries and clicks only in private owner review, not public GitHub. Never use public search absence as proof of no indexing. See Google's [site operator guidance](https://developers.google.com/search/docs/monitor-debug/search-operators/all-search-site), [recrawl guidance](https://developers.google.com/search/docs/crawling-indexing/ask-google-to-recrawl), and [Search Console overview](https://developers.google.com/search/docs/monitor-debug/search-console-start).
- Repeat the same public query sample approximately 2–4 weeks after any indexing fixes, with date and caveats. Consider genuine links from existing approved academic profiles only; no artificial link building, keyword stuffing, new account creation, or external profile edits.
- Acceptance: evidence of technical indexability for intended public routes, recorded Search Console status or explicit owner-access blocker; no search-rank guarantee.

## B. Academic presentation for Summer 2027 applications

- Evaluate the homepage, CV, Research & Writing, coursework and mathematical notes from an academic reviewer's perspective. Confirm clear name and affiliation, interests, accurate status of work, readily available CV, substantive projects, direct downloads, and separation of student projects from publications.
- Compare the canonical web/PDF CV with the owner's approved application CV in a private review; preserve deliberate differences between a full academic CV and a condensed application version. Do not commit private documents. Propose factual or content edits for owner review; do not silently replace the canonical CV.
- The authorized private comparison used Library `David_Ni_CV_Condensed.pdf` (`libfile_f0a962028ba88191b50eeaf534f99e18`, 245,152 bytes). The existing public `/files/cv.pdf` download is generated from approved canonical records plus explicit condensed-presentation settings in `_data/academic.yml`; detailed canonical records remain available on the web CV. The regression checks the actual public artifact is a tagged, single US Letter page, retains links and rendered tensor-product math, excludes internal planned-course records, and is the target of both public download buttons. The private reference is not committed.
- Consider a more descriptive homepage search title and route-specific description using already-approved facts, without changing the approved visible headline. Check whether Math Notes deserves a homepage link using existing registry/home navigation. Any proposed academic/visual change is subject to owner approval and regression checks.
- Review an understated share-card concept for approval; no portrait or new assets assumed. Keep future publications, software, problem-writing, teaching resources and other registry entries inactive until substantive, approved content exists.
- Acceptance: dated findings with specific, bounded proposals or justified no-op; no invented credentials or unpublished material.

## C. Maintenance and accessibility

- Reconcile stale task status and handoff entries against exact merged PRs and successful runs. Preserve historical evidence; distinguish current verified status from historical pending status.
- Confirm existing monthly advisory rather than adding duplicate schedules. Review backup and restore procedure, owner-managed independent backup if absent, account-security/permissions only with owner authorization. No paid services or new dependencies.
- Physical iPhone/VoiceOver check requires actual device access; document checklist and distinguish emulation from physical testing. Prioritize confirmed regressions, not speculative changes.
- Acceptance: exact commit and run links, no duplicate automation, clearly identified owner-only follow-ups.

## Execution

1. Audit and evidence (read-only plus documentation reconciliation).
2. Targeted fixes only for confirmed issues and approved content/visual scope. Use existing templates, registry, semantic tokens and validation scripts, with separate reviewable PRs if needed.
3. Run required hosted build, content, link, bundle and all browser checks, plus CodeQL where applicable; no disabled checks, no direct master pushes. Merge only after explicit applicable authorization and exact-head checks. Verify deployed artifact and live behavior after authorized merges.
4. Report remaining owner decisions and search-indexing follow-up; stop when independently actionable scoped work is complete. No competing implementation sessions.

Track status in docs/TASKS.md and evidence in docs/HANDOFF.md. This plan does not activate deferred sections or grant permanent execution authority.
