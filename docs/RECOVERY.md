# Recovery and deployment

Git history plus an independent, periodically tested backup of the repository and its original academic assets are the recovery source. GitHub Actions artifacts expire and are not backups. Keep private credentials and unpublished materials outside the public repository and its backups according to their own handling requirements.

## Owner-managed independent backup

Choose an owner-controlled offline or otherwise independent storage location first. Replace `/path/on/independent/storage` below with that location; these commands do not create or verify such storage themselves.

```sh
git bundle create /path/on/independent/storage/L0gicia.github.io.bundle --all
git archive --format=tar HEAD files/ images/ | gzip > /path/on/independent/storage/L0gicia-original-assets.tar.gz
git bundle verify /path/on/independent/storage/L0gicia.github.io.bundle
```

Repeat after meaningful repository changes and periodically restore into a fresh temporary directory. Validate that the bundle contains history, restore the tracked asset archive, then run the documented clean-checkout build/CV/content checks below. Record the backup date and restoration result in owner-controlled notes. Do not store credentials, unpublished academic work or excluded personal material in this public repository backup. Keep those materials in their approved private storage, encrypted as appropriate, with access restricted to their owner. No independent backup is claimed until the owner creates and validates one.

Example restoration check, performed only after the owner has placed the bundle and archive in independent storage:

```sh
mkdir -p /tmp/l0gicia-restore-check
git clone /path/on/independent/storage/L0gicia.github.io.bundle /tmp/l0gicia-restore-check/repository
git -C /tmp/l0gicia-restore-check/repository checkout master
tar -xzf /path/on/independent/storage/L0gicia-original-assets.tar.gz -C /tmp/l0gicia-restore-check
git -C /tmp/l0gicia-restore-check/repository log -1 --oneline
```

Then run the clean validation commands below from the restored repository; keep the restored asset copy outside the public checkout unless the owner is intentionally replacing a file from version control.

## Restore and validate

Clone the repository and check out the desired reviewed commit. The hosted workflows currently use Ubuntu 24.04, Ruby 3.2, Node 22 and Python 3.12. On Ubuntu, install Bundler, `lmodern`, `texlive-latex-base`, `texlive-latex-recommended`, `texlive-latex-extra`, `texlive-fonts-recommended`, and `poppler-utils`, then from the repository root run:

```sh
bundle install
npm ci
python3 -m pip install -r requirements-cv.txt
npm run check:cv
npm run validate:content
npm run check:js
JEKYLL_ENV=production bundle exec jekyll build --strict_front_matter
npm run validate:links
python3 scripts/validate_styleguide.py production
```

If a tracked `Gemfile.lock` is present, `bundle install` uses its resolved graph; without one Ruby dependency resolution is not reproducible. These commands do not guarantee byte-identical builds, because operating-system, TeX and runner versions may vary. To regenerate after an approved CV content change, run `npm run build:cv`, inspect the PDF visually, and rerun `npm run check:cv` and content validation. Preserve the canonical academic sources and original PDFs.

For full browser validation, install the pinned Playwright browsers and system libraries with `npm run setup:browsers`, then build with `JEKYLL_ENV=production bundle exec jekyll build --strict_front_matter --config _config.yml,_config.browser-tests.yml,_config.styleguide.yml` and run `npm run test:browser`. All configured projects, including iPhone-sized WebKit, must pass. If a local engine or system library cannot be installed, report it and use the required hosted checks; emulation does not replace physical-device review. Rebuild production output before publishing: the browser configuration contains development fixtures.

## Deploy and recover

Changes go through a reviewed PR and the required checks on `master`; never push directly or bypass protections. The `Build and deploy generated site` workflow builds the CV and site and publishes a Pages artifact after a master push. It may also be dispatched manually from Actions for the intended master commit. Confirm the workflow's source SHA and deployment result, then independently check the live primary routes, historical aliases, versioned CSS and JavaScript, PDF availability and generated CV parity with the deployment artifact. A successful build or merge alone is not proof of publication. Allow bounded time for propagation and record pending or inconclusive checks honestly.

For rollback, prepare a corrective or revert PR against current master, preserve later unrelated changes, run required checks, merge under the normal authorization and protections, and verify the new deployment. Do not force-push or rewrite published history.

## Alternative static hosting

The production build produces static files in `_site`; a compatible host must serve the same paths, assets, trailing-slash and historical redirect behavior. Test a copy with the intended origin and base path before migration, including CV links and PDFs, and verify routes and assets on the target. Changing hosting, domain, DNS or repository settings requires separate authorization. No additional paid service or AI subscription is required for the documented build and recovery workflow; provider policies and free quotas can change.
