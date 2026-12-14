# Content Update Guide

Use the templates in [docs/content-templates](docs/content-templates/) and edit the matching Markdown or YAML file. Ordinary additions should not require changes to Liquid, HTML, SCSS, JavaScript, or layout files. Collection records are the source of truth for their own academic facts; `coursework.yml` owns course facts; `academic.yml` owns shared profile, education, interests, honors, service, skills, and homepage copy.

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
3. Preserve official course titles, codes, terms, and status. Keep directed reading and independent study in their existing blocks and include their detail links when applicable.
4. Set `cv: true` on selected courses that belong on the CV. The web and PDF CV use that same flag, course name, and code; no manual CV edits are needed.
5. Run `npm run validate:content`, `npm run build:cv`, and the strict Jekyll build.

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
