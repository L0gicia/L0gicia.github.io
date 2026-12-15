# Content Update Guide

For a fresh checkout, deployment recovery, rollback, and static-hosting considerations, see [docs/RECOVERY.md](docs/RECOVERY.md).

To make a coursework category collapsible, set `disclosure: true` on its first category block. Set `disclosure_open: true` to expand it initially; omit or set it to false for a closed default. Repeated blocks of the same category share that first block's configuration. The heading and visible course count remain available when closed, and native disclosure works without JavaScript.

Course `instructor_bio` is retained in canonical data but omitted from rendered HTML by default. Set `show_instructor_bio: true` on an individual course only when its public display is approved. Data in this public repository is not private.

Use the templates in [docs/content-templates](docs/content-templates/) and edit the matching Markdown or YAML file. Ordinary additions should not require changes to Liquid, HTML, SCSS, JavaScript, or layout files. Read [DESIGN_SYSTEM.md](docs/DESIGN_SYSTEM.md) for shared components, [FUTURE_SECTIONS.md](docs/FUTURE_SECTIONS.md) before creating a section, and [SUSTAINABILITY.md](docs/SUSTAINABILITY.md) before changing dependency, citation, external-service, hosting, or URL policies. Collection records are the source of truth for their own academic facts; `coursework.yml` owns course facts; `academic.yml` owns shared profile, education, interests, honors, service, skills, and homepage copy.

Optional coursework `mathematical_topics` accepts only `Logic`, `Algebra and Number Theory`, and `Analysis`; it may contain multiple verified, approved topics. Do not assign topics to existing courses without approval. The current level/status interface remains the default. Future grouping by `term` or topic must reuse the canonical course records and preserve existing filters, counts, reset and no-JavaScript access; public activation requires separate review. See [FUTURE_SECTIONS.md](docs/FUTURE_SECTIONS.md).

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
- The development style guide is enabled only with `_config.styleguide.yml`; never add synthetic fixtures to a production collection. CI verifies the showcase test build and scans production output for fixture routes/text.
- The production workflow regenerates the PDF before the strict Jekyll build and deploys the resulting site artifact through GitHub Pages Actions. The Pages source must be switched from legacy branch publishing to GitHub Actions after the deployment workflow is merged and before relying on its production deployment.

## Validate and Review

Run:

```sh
npm run validate:content
npm run check:cv
JEKYLL_ENV=production bundle exec jekyll build --strict_front_matter
npm run validate:links
```

The validator checks required collection metadata, duplicate permalinks, local PDF files, supported coursework statuses, and CV course-code consistency. Inspect the Git diff to ensure academic facts, URLs, publication dates, and PDFs remain correct.
