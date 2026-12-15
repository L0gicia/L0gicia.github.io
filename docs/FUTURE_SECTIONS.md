# Future Academic Sections

Check this registry before creating a new top-level academic page. The goal is to activate sections through one registry entry, one page from the shared template, and canonical records, without new CSS, JavaScript, or page layouts.

## Registry and activation

`_data/academic_sections.yml` is the shared activation and presentation registry. It contains one entry for each existing and potential section. `active: false` entries produce no navigation link or section page. A new section uses the existing `academic_records` collection, which is defined once in `_config.yml`; do not add a collection definition per section.

Activation workflow:

1. Select the matching inactive registry entry or propose a new id if the intended section is not listed. Do not reuse an id for a different subject.
2. Set `active: true`, choose its presentation, and assign an unused `nav_order`. Set `home: true` only when the section belongs on the homepage.
3. Copy `docs/content-templates/future-section.md` into `_pages/`. Set its `section_id`, title, and canonical permalink. Add `navigation_label` only when it should differ from the page title, and `home_eyebrow` if it is selected for homepage cards.
4. Add entries by copying `docs/content-templates/academic-record.md` to `_academic_records/`. Include the section id in `section_ids`; multiple active sections may point to the same canonical record.
5. Use the configured presentation (`card-grid`, `publication-list`, `chronological`, `timeline`, `structured-records`, or `long-form`). Do not add CSS or JavaScript for an ordinary section.
6. Run `npm run validate:content`, CV checks/build, strict Jekyll, internal-link checks, and browser regression tests. Confirm the section appears only when active and no development fixtures enter production.

Navigation takes order and activation from the registry. It gets the actual section title and permalink from the single page carrying that `section_id`; do not repeat URLs in the registry or add links to a second navigation file. The course page continues to use `_data/coursework.yml`; the current portfolio, talks, and teaching collections remain canonical for their existing content.

## Available registry entries

Research, Publications, Mathematical Notes, Teaching Resources, Problem Writing, Software, Blog, and Awards & Honors are represented as inactive options unless they are already part of the current site. Inactive options do not create output. Reuse AcademicPages archive, collection, taxonomy, feed, or talk-map behavior when its semantics fit; do not activate unrelated default functionality solely because it exists.

## Record lifecycle without duplicate works

For new shared academic records, assign a stable `work_id` and add stages to the same canonical record's `lifecycle` list as it evolves from `project` to `preprint` to `publication`. Put stage-specific dates, venues, identifiers, and resources on the stage where they apply; keep the shared title, authors, summary, and work identity in one place. Use `section_ids` to surface that record in more than one active view without copying its facts. Do not create a second record for a new version of the same work. Current collection records remain where they are until a separately approved migration can retain their existing permalinks and detail bodies.

## URL and redirect preservation

- Treat every published permalink as permanent. Do not change spelling, case, trailing-slash convention, or collection path during routine redesign or record lifecycle changes.
- If a URL must change, keep the old route as a permanent redirect using the existing `jekyll-redirect-from` support (`redirect_from` front matter), retain the old PDF where referenced, update internal links, and verify both old and new routes in the generated site.
- Before adding a permalink or redirect, check it against existing pages, collection documents, posts, and redirects. `npm run validate:content` rejects duplicate canonical routes and redirect aliases.
- Never change an old route only because a new content type or section name is preferred. Preserve aliases across hosting changes and make sure deployment configuration serves the same path structure.

## Mathematical notes

Course records may optionally have a `mathematical_topics` list containing any of `Logic`, `Algebra and Number Theory`, and `Analysis`, without duplicates. Add classifications only when verified and approved; the current academic-level view does not use them. A future topic or semester view can group or filter the same canonical course records by this list or `term`, respectively, without copying records. Such a public interface requires a separately reviewed activation and should preserve the default level view, filtering, and accessible controls. `npm run validate:content` validates the optional topic values.

Use the shared math conventions in [MATH_WRITING.md](MATH_WRITING.md) and the `academic-math` component. This setup keeps standard TeX portable and avoids a new build dependency. Pages that need rendered TeX opt into MathJax with `mathjax: true` in front matter; other routes do not request the renderer. Custom macros should be generic, documented, and added centrally only when reused.

## Larger future improvements (not part of activation)

- Generating every page and collection definition directly from the registry would require a custom Jekyll generator or a pre-build generator. That would reduce a page-file activation step but adds hosting portability and reproducibility concerns. Keep the standard Jekyll page plus shared collection approach until there is a concrete need.
- Migrating existing `_portfolio`, `_talks`, `_teaching`, and coursework data into one universal record schema could simplify some cross-section views but risks changing factual ownership, page body handling, dates, or permalinks. Preserve existing sources until separately proposed, tested, and approved.
- Automated DOI, citation, preprint-server, or external metadata synchronization is not enabled. Review external metadata before adding any academic fact.
