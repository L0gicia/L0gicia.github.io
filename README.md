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
- `_data/navigation.yml`: top navigation.
- `files/`: PDF documents linked from pages.

## Local development

With Ruby and Bundler installed, run `bundle install`, then `bundle exec jekyll serve` from the repository root. GitHub Pages handles site deployment; the Jekyll build-check workflow is a separate validation step.

Template attribution and license are retained in `LICENSE`.
