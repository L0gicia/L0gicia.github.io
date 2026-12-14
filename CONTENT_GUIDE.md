# Content Update Guide

Use the templates in [docs/content-templates](docs/content-templates/) and edit the matching Markdown or YAML file. Ordinary additions should not require changes to Liquid, HTML, SCSS, JavaScript, or layout files.

## Add a Research Paper or Project

1. Copy `docs/content-templates/portfolio-entry.md` into `_portfolio/` with a descriptive filename.
2. Fill in factual metadata, including the original online publication date, project completion term, summary, tags, and local PDF path. Keep publication and completion dates distinct.
3. Add the PDF under `files/` and link it with `paperurl`.
4. Preserve the current display order. The listing sorts by `project_order`; add the next unused number without renumbering existing entries.
5. Run `npm run validate:content` and the strict Jekyll build.

### Ordering evaluation

The current display order is Lie Algebras, Effects of Group Dynamics on Student Conjectures, then Collatz. Sorting by original online publication date would put Collatz before Effects of Group Dynamics, changing the approved order. Completion terms are not precise, consistently structured dates, and only the Lie Algebras entry has an exact `completed_on` value. Therefore, automatic chronological sorting cannot safely preserve the present order from existing facts. Keep `project_order` until exact completion dates for every project are verified. Then propose sorting by completion date and verify that it preserves the desired order before removing the explicit order metadata.

## Add a Talk

1. Copy `docs/content-templates/talk.md` into `_talks/`.
2. Supply the actual talk date, title, talk type, venue, summary, and local or external resource URLs.
3. Keep the existing public permalink convention unless a URL change is explicitly requested.
4. Run the content validator and strict Jekyll build.

## Add Teaching Experience

1. Copy `docs/content-templates/teaching.md` into `_teaching/`.
2. Fill in the real role, course code, term, institution, date, summary, and mentor if applicable.
3. Add detail in the Markdown body when the experience needs more than the card summary.
4. Run the content validator and strict Jekyll build.

## Add Coursework

1. Edit `_data/coursework.yml`; do not create a page for an ordinary course addition.
2. Add the course under the matching category and level. Set the category block's status to `completed`, `ongoing`, or `planned`.
3. Preserve official course titles, codes, terms, and status. Keep directed reading and independent study in their existing blocks and include their detail links when applicable.
4. Update the web and PDF CV coursework only when the course is part of the selected CV record; keep course codes synchronized in both.
5. Run `npm run validate:content` and the strict Jekyll build.

## Update CV Information

1. Edit the web CV in `_pages/cv.md` and the source CV in `files/cv.tex`, preserving their independent presentation.
2. Recompile `files/cv.pdf` using the established LaTeX workflow whenever its content changes.
3. Visually inspect the compiled PDF and confirm the web and PDF CV agree on facts and course codes.
4. Run `npm run validate:content`, the strict Jekyll build, and the PDF visual check.

The coursework page already reads from `_data/coursework.yml`; the web CV and LaTeX CV currently repeat selected course codes and other entries. The lightweight validator catches course-code set differences between the two CVs but cannot prove all prose is synchronized. A larger optional proposal would add a shared academic-data schema and generate separate web and LaTeX presentation fragments from it. This migration is not part of the current workflow and requires approval before implementation.

## Validate and Review

Run:

```sh
npm run validate:content
JEKYLL_ENV=production bundle exec jekyll build --strict_front_matter
```

The validator checks required collection metadata, duplicate permalinks, local PDF files, supported coursework statuses, and CV course-code consistency. Inspect the Git diff to ensure academic facts, URLs, publication dates, and PDFs remain correct.
