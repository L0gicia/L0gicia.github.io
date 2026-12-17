# Content Update Guide

This is the owner-facing operating manual for approved academic content changes. A public repository is not a secure place for private biography or unpublished records. A registry flag does not create a new presentation by itself; ordinary records must use the supported schema and templates below.

The footer's date is the site build date from `site.time`; it does not claim that academic content changed on that day.

For a fresh checkout, deployment recovery, rollback, and static-hosting considerations, see [docs/RECOVERY.md](docs/RECOVERY.md).

To make a coursework category collapsible, set `disclosure: true` on its first category block. Set `disclosure_open: true` to expand it initially; omit or set it to false for a closed default. Repeated blocks of the same category share that first block's configuration. The heading and visible course count remain available when closed, and native disclosure works without JavaScript.

Course `instructor_bio` is retained in canonical data but omitted from rendered HTML by default. Set `show_instructor_bio: true` on an individual course only when its public display is approved. Data in this public repository is not private.

Use the templates in [docs/content-templates](docs/content-templates/) and edit the matching Markdown or YAML file. Ordinary additions should not require changes to Liquid, HTML, SCSS, JavaScript, or layout files. Read [DESIGN_SYSTEM.md](docs/DESIGN_SYSTEM.md) for shared components, [FUTURE_SECTIONS.md](docs/FUTURE_SECTIONS.md) before creating a section, and [SUSTAINABILITY.md](docs/SUSTAINABILITY.md) before changing dependency, citation, external-service, hosting, or URL policies. Collection records are the source of truth for their own academic facts; `coursework.yml` owns course facts; `academic.yml` owns shared profile, education, interests, honors, service, skills, and homepage copy.

Course status defaults to its category block (`planned`, `ongoing`, or `completed`); a course-level `status` may override it when an approved record needs an individual lifecycle. Its `term` remains the source for the term shown in coursework and the web/PDF CV. The CV selects only `cv: true` courses, using `academic.yml`'s configured status/level groups while the `level_status` mode is active. Group headings describe status and level; semester names are derived from each selected course, never pinned in a heading. Repeated course codes in distinct terms are legitimate records and remain distinct.

Optional `primary_mathematical_topic` accepts only an explicitly approved `Logic`, `Algebra and Number Theory`, or `Analysis` value and controls placement in the configurable subject view. `mathematical_topics` is a list of distinct approved secondary associations; do not repeat the primary value there. The subject view is configured in `_data/academic.yml` and remains inactive (`enabled: false` and `coursework_mode: level_status`) until separately approved. It provides Algebra and Number Theory, Mathematical Logic, and Analysis sections, uses graduate-first ordering, lists each record under only its primary topic, and displays secondary associations without another listing. Selected records without an approved primary topic are placed in an explicit “Topic not assigned; review required” group. Unsupported/unapproved topic values fail strict validation; no topic is inferred from a course title. Do not assign topics to existing courses without owner approval.

## Capability status

| Status | Capabilities | Owner action |
| --- | --- | --- |
| Active | Homepage, portfolio, talks, teaching, coursework, web/PDF CV, mathematical notes; current level/status filters; six academic-record presentations; page-scoped MathJax; local social icons | Add only approved facts through canonical records and templates. |
| Configurable but inactive | Publications, teaching resources, problem writing, software, blog, awards/honors sections; `homepage` and `cv` record selection | Explicitly approve activation and content, then follow [FUTURE_SECTIONS.md](docs/FUTURE_SECTIONS.md). |
| Schema-only | Course `term` and `mathematical_topics` metadata; academic-record lifecycle stage metadata | No term/topic browsing UI or DOI/citation synchronization is implied. Do not promise or publish a feature from metadata alone. |
| Needs implementation and review | New presentation types, new collection sources, new site behavior, additional public asset/service | Propose a scoped implementation, document schema/template/accessibility behavior, add positive and negative tests, use protected PR checks. |
| Deferred | CMS/database, universal migration of existing collections, automated academic metadata sync, speculative paid/external services | No work in this initiative; request a separate plan if a concrete need arises. |

The active section registry is `_data/academic_sections.yml`; page front matter owns titles and permanent permalinks. Strict validation rejects duplicate YAML keys, unknown fields, unsupported types/statuses, duplicate course attempts, duplicate routes/aliases, broken section references, and missing or unsafe local resources. For future academic records, keep a stable `work_id` across `project`, `preprint`, and `publication` lifecycle stages; use one canonical record with multiple `section_ids` when the same work appears in several active views. Each active section needs one page and a unique navigation order, supported source and presentation. Keep inactive sections without production pages. `show_instructor_bio: true` is the explicit per-course public-display switch and requires owner approval; omit it or set false by default. Only verified approved biography belongs in this public repository.

Source academic PDFs are protected by the non-published `scripts/pdf-integrity.json` manifest. Do not replace an existing source PDF or update its hash to make validation pass without explicit owner approval. `files/cv.pdf` is generated from canonical data and `files/cv.tex`; its text order and hyperlink structure are checked by the PDF pipeline.

## Academic Curation, Approval, and Privacy

- Treat the website as a curated academic portfolio, not an exhaustive coursework archive. Favor relevance, quality, originality, and meaningful contributions over the number of entries.
- A completed course does not automatically merit a public entry. Distinguish coursework from research, publications, teaching experience, and instructional materials.
- Avoid redundant talks, supplements, or assignments that add little value to an existing academic record.
- Obtain the user's approval before adding academic content. Do not activate future sections or publish lesson plans, coursework posters, or other instructional materials without separate approval.
- Before preparing academic documents for publication, check privacy, participant consent, confidential information, and redistribution rights. Never commit confidential or unapproved academic documents to the public repository.

## Add a Research Paper or Project

1. Copy `docs/content-templates/portfolio-entry.md` into `_portfolio/` with a descriptive filename.
2. Fill in factual metadata, including the original online publication date, project completion term, summary, tags, and local PDF path. Keep publication and completion dates distinct.
3. Add the PDF under `files/` and link it with `paperurl`.
4. Add `cv: true` and/or `homepage: true` only when the record should appear in those selected sections. For projects, provide `cv_title` and `cv_summary` only when the CV presentation should differ from the collection title and excerpt.
5. Preserve the current display order. The listing sorts by `project_order`; add the next unused number without renumbering existing entries.
6. Run `npm run validate:content`, `npm run build:cv`, and the strict Jekyll build.
7. Run `npm run test:future-content` for schema, route, template, or CV pipeline changes. It adds synthetic content only in a disposable copy and checks that those fixtures do not enter production output.

### Ordering evaluation

The current display order is Lie Algebras, Effects of Group Dynamics on Student Conjectures, then Collatz. Sorting by original online publication date would put Collatz before Effects of Group Dynamics, changing the approved order. Completion terms are not precise, consistently structured dates, and only the Lie Algebras entry has an exact `completed_on` value. Therefore, automatic chronological sorting cannot safely preserve the present order from existing facts. Keep `project_order` until exact completion dates for every project are verified. Then propose sorting by completion date and verify that it preserves the desired order before removing the explicit order metadata.

## Add a Talk

1. Copy `docs/content-templates/talk.md` into `_talks/`.
2. Supply the actual talk date, title, talk type, venue, summary, and local or external resource URLs.
3. Keep the existing public permalink convention unless a URL change is explicitly requested.
4. Add `cv: true` only if the talk should appear on the CV. Its date, venue, title, summary, and permalink are reused automatically.
5. Run the content validator, `npm run build:cv`, and strict Jekyll build.

## Add Teaching Experience

1. Copy `docs/content-templates/teaching.md` into `_teaching/`.
2. Fill in the real role, course code, term, institution, date, summary, and mentor if applicable.
3. Add detail in the Markdown body when the experience needs more than the card summary.
4. Add `cv: true` only if the experience should appear on the CV. The web and PDF CV reuse the collection's role, course, mentor, venue, term, permalink, and summary.
5. Run the content validator, `npm run build:cv`, and strict Jekyll build.

## Add Coursework

1. Edit `_data/coursework.yml`; do not create a page for an ordinary course addition.
2. Add the course under the matching category and level. Set the category block's status to `completed`, `ongoing`, or `planned`.
3. Preserve the official course code, semester-specific title, term, and status. Verify schedule details on the matching Berkeley Class Schedule page; use the exact semester listing rather than a general catalog entry. Add `schedule_url`, `section`, and verified `instructor` values when available. Titles link directly to the class listing.
4. Preserve approved wording verbatim, including parenthetical course qualifiers such as `Special Topics in European History (CalTeach)`. Do not replace it with a shortened catalog title without authorization.
5. Use `subtitle` for a verified topic subtitle. Use `schedule_note` only to explain a confirmed shared or cross-listed schedule; retain the actual enrolled course code and identify when the linked schedule is for a cross-listed offering. Do not represent a related listing as an exact course schedule when cross-listing cannot be verified.
6. Add longer `description` and `instructor_bio` text as separate fields; the shared coursework component renders them in native accessible expandable details. Keep study/project links in `url`; do not use that field for class schedules.
7. Keep directed reading and independent study in their existing blocks and include their detail links when applicable.
8. Set `cv: true` on selected courses that belong on the CV. The web and PDF CV use that same flag, course name, and code; descriptions, biographies, sections, and schedule notes are not copied to the CV.
9. Run `npm run validate:content`, `npm run build:cv`, and the strict Jekyll build. Verify schedule links against the actual semester-specific listing before publication.

## Activate or Add an Academic Section

1. Check `docs/FUTURE_SECTIONS.md` and choose an inactive registry id from `_data/academic_sections.yml`. Reuse the shared `academic_records` collection; do not define a collection, stylesheet, script, or layout for the section.
2. Set its registry entry to `active: true`, choose one of the documented presentation variants, and assign an unused `nav_order`. Mark `home: true` only when a homepage card is appropriate.
3. Copy `docs/content-templates/future-section.md` to `_pages/`. Give the page a unique `section_id`, its approved `title`, and the permanent public `permalink`. Page front matter supplies the title and URL; the registry controls activation/presentation/order, so do not repeat the URL in navigation data.
4. Copy `docs/content-templates/academic-record.md` for each new record. Use one stable `work_id` for a work that may develop from project to preprint to publication; add new stages to its `lifecycle` instead of copying its canonical facts into another record. `section_ids` can show the same record in multiple active views.
5. Use existing include APIs and variants documented in `docs/DESIGN_SYSTEM.md`. For a mathematical article, set `mathematical: true` and follow `docs/MATH_WRITING.md`.
6. Run content/CV validation, a strict production build, internal-link validation, and browser tests. Confirm inactive sections and the dev style guide are absent from production output.
7. Obtain explicit owner approval before activating a public section or adding any academic fact. This manual documents the process; it does not authorize new biography, coursework, honors, research, or instructional material.

## Reuse the Academic Design System

1. Read [DESIGN_SYSTEM.md](docs/DESIGN_SYSTEM.md) and [FUTURE_SECTIONS.md](docs/FUTURE_SECTIONS.md) before adding a component or section.
2. Choose the closest supported presentation and compose its documented includes for page headers, record metadata, tags, resource links, empty states, or mathematical text.
3. Keep content in front matter or structured data and use semantic design tokens. Routine entries must not need section-specific HTML, SCSS, JavaScript, or a new layout.
4. Add a new component or variant only when the existing interfaces cannot express the content structure; document its arguments, variants, accessibility behavior, and example in the design guide and add synthetic coverage to the development showcase.

## URL Preservation

Treat all published page and PDF URLs as permanent. Preserve paths, capitalization, and trailing-slash conventions. If a URL must change, retain its old URL with the existing `jekyll-redirect-from` plugin's `redirect_from` front matter, update internal links, and verify both routes in the generated and deployed site. The content validator checks duplicate routes and redirect aliases. See `docs/FUTURE_SECTIONS.md` for the full policy.

## Update CV Information

1. Edit the canonical record in `_data/academic.yml`, `_data/coursework.yml`, or its collection front matter. Use inclusion flags to choose homepage/CV entries.
2. Keep web presentation in `_pages/cv.md` and PDF presentation in `scripts/templates/cv.tex.template`; do not copy facts into the presentation templates.
3. Run `npm run build:cv`. This generates `files/cv.tex` and recompiles `files/cv.pdf` from canonical data.
4. Visually inspect the PDF and run `npm run check:cv` to compare its extracted text with a fresh compilation. Preserve the distinct web/PDF formatting.
5. Run the content validator, strict Jekyll build, internal-link validator, and browser regression suite when presentation changes.

## Shared Academic Data and Generation

- `_portfolio/`, `_talks/`, and `_teaching/` remain the authoritative records for project, talk, and teaching facts. Collection permalinks, dates, ordering, PDFs, and detail-page bodies stay there.
- `_data/coursework.yml` remains the only course list. Add `cv: true` to a course to select it for both CV presentations. The groupings and labels for CV coursework are presentation settings in `_data/academic.yml`.
- `_data/academic.yml` owns the noncollection facts reused across the homepage and CV: education, mathematical interests, honors, service, skills, homepage copy, and CV presentation labels.
- `homepage: true` selects collection records for homepage previews. `cv: true` selects records for the web and PDF CV. Selection flags do not change collection listings or detail URLs.
- The web CV is rendered by Liquid in `_pages/cv.md`. The separate LaTeX template is `scripts/templates/cv.tex.template`; `scripts/generate_cv.py` renders it into `files/cv.tex`, and `scripts/build_cv_pdf.py` compiles `files/cv.pdf`.
- Prose in the LaTeX source is escaped automatically. Explicit math in shared text may use balanced `$...$` or `\\(...\\)` delimiters; those expressions are preserved as TeX. Never add untrusted TeX commands to content fields.
- `npm run validate:content` checks structured records and selection flags. `npm run check:cv` verifies generated LaTeX and checks the committed PDF text against a fresh compilation. Install the pinned Python YAML dependency with `python3 -m pip install -r requirements-cv.txt`; local PDF checks also require `pdflatex` and `pdftotext`. On Ubuntu, use `sudo apt-get install --no-install-recommends lmodern texlive-latex-base texlive-latex-recommended texlive-latex-extra texlive-fonts-recommended poppler-utils`. GitHub Actions installs these tools for the checks.
- Semester transition: ask the owner to verify planned/ongoing/completed statuses, official term and schedule links, CV selection, and optional topics; preserve distinct attempts by course code plus term. Run content, CV/PDF, strict build, links, isolated synthetic growth, and all protected browser checks. Never infer course completion from calendar dates.
- Quick request examples: “Add this approved talk using its template and verify CV output”; “Move these verified courses to completed and check counts, filters, and CV”; “Add this approved publication to the active publications section, preserve `work_id` and old URLs, then run protected checks.”
- Troubleshooting: schema errors identify invalid fields and source paths; route errors need a unique permalink and active registry page; resource errors require an existing local file or valid HTTP(S) URL; CV source mismatches require regeneration before PDF checks. When local Ruby, PDF or browser dependencies are absent, use hosted CI. Never bypass failed checks. Follow [RECOVERY.md](docs/RECOVERY.md) for failed deployment and rollback steps.
- The development style guide is enabled only with `_config.styleguide.yml`; never add synthetic fixtures to a production collection. CI verifies the showcase test build and scans production output for fixture routes/text.
- The production workflow regenerates the PDF before the strict Jekyll build and deploys the resulting site artifact through GitHub Pages Actions. The Pages source must be switched from legacy branch publishing to GitHub Actions after the deployment workflow is merged and before relying on its production deployment.

## Validate and Review

Run:

```sh
npm run validate:content
npm run check:cv
python3 -m unittest discover -s tests/python -p 'test_*.py'
python3 scripts/validate_documentation.py
JEKYLL_ENV=production bundle exec jekyll build --strict_front_matter
npm run validate:links
```

The validator checks required collection metadata, duplicate permalinks, local PDF files, supported coursework statuses, and CV course-code consistency. Inspect the Git diff to ensure academic facts, URLs, publication dates, and PDFs remain correct.
