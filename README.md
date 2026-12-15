# David Ni — Academic website

Personal academic website of David Ni, undergraduate mathematics student at UC Berkeley.

**Website:** https://l0gicia.github.io/

Built with Jekyll and the [AcademicPages](https://github.com/academicpages/academicpages.github.io) template.

## Updating content

- `_pages/about.md`: homepage.
- `_pages/cv.md` and `files/cv.pdf`: web and downloadable CV.
- `_data/coursework.yml`: coursework and independent study.
- `_portfolio/`: research and expository writing. Add `project_order` to each entry; smaller values appear first.
- `_talks/` and `_teaching/`: talks and teaching experiences.
- `_data/academic_sections.yml`: active section registry; page front matter supplies canonical routes and titles.
- `_data/academic.yml`: shared profile, education, homepage, honors, service, skills, and CV configuration.
- `files/`: PDF documents linked from pages.

## Local development

With Ruby and Bundler installed, run `bundle install`, then `bundle exec jekyll serve` from the repository root. For the authoritative field-by-field workflow, approval rules, lifecycle examples, CV/PDF rules, and recovery steps, read [CONTENT_GUIDE.md](CONTENT_GUIDE.md). GitHub Pages handles deployment; protected workflows validate and compare generated output to production.

Template attribution and license are retained in `LICENSE`.
