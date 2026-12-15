# Long-Term Sustainability and Portability

## Monthly advisory

The `Monthly maintenance advisory` workflow runs on the first of each month at 12:17 UTC and can be started with Actions → workflow → Run workflow. It checks public academic URLs with bounded timeouts and retries, flags potentially stale planned or ongoing terms and missing basic course fields, runs existing content validation, and collects npm audit/outdated, pip outdated and Bundler outdated output. Reports are advisory and retained for 14 days; no academic data is changed or issues opened automatically. A 404 or 410 still needs manual confirmation; access restrictions, rate limits, network errors and server failures are inconclusive. The URL check is capped at 60 links, and scheduled GitHub workflows can be delayed or disabled for inactive repositories. npm audit and version checks are not complete security audits; GitHub security alerts and updates depend on repository settings and permissions. An owner should review available alerts and dependency proposals. The generated report directory is excluded from the site.

## Alternate-origin validation

The CV generator and local-link validator derive the site origin and base path from `_config.yml`; the validator accepts `SITE_CONFIG` for an alternate test configuration. A build using `https://example.org/academic` passed validation of 933 local references, and generated CV links used the alternate origin and subpath. Absolute links to the original domain remain external and should be reviewed when migrating. This validation does not claim that every third-party integration or absolute authored URL is portable.

## Deployment verification

The Pages workflow verifies the published primary routes, canonical links, generated redirect pages, exact SHA-versioned CSS and JavaScript bytes, PDF bytes including the generated CV, and absence of the development styleguide against the artifact from the same run. It retries boundedly for propagation and reports failures or inconclusive network results; a successful build alone is not publication evidence. It checks navigation links but does not replace interactive browser or physical-device review. If another deployment supersedes a run during verification, its SHA or bytes can differ and require checking the newest deployment. Artifacts are short-lived and are not backups.

## Locked build inputs

`Gemfile.lock` records the resolved Bundler graph, including the portable Ruby and x86_64 Linux platforms. The initial lock retains the previously resolved gem versions; adding the Ruby platform adds source variants of native gems. Use `bundle install` with the lock rather than `bundle update` for routine builds. CI currently uses Ruby 3.2, Node 22, Python 3.12, Ubuntu 24.04, pinned npm and Python inputs, and the TeX and Playwright setup in the workflows. TeX packages, operating system packages and hosted runner images may change, so locked dependencies do not establish byte-identical builds. Review dependency and license changes before updating the lock.


## Dependency update proposals

`.github/dependabot.yml` schedules monthly grouped version proposals for Bundler, npm, pip, and GitHub Actions, with a limit of three open version-update PRs per ecosystem. Proposals are not automatically merged: review dependency and license changes and require the usual checks. Dependabot security alerts and security updates depend on repository settings and provider availability; an owner should inspect those settings. The configuration does not enable or change them.

The following historical review and proposals describe `master` at `abee873e154b2aea4eb3d5c4ed4998d398e28764`, after PR #17; they are not a current implementation checklist. GitHub Pages deployment run `49423225537` succeeded. Quality validation run `49423225574` passed its build job; its cross-browser job was still running when this review was prepared. No security settings or privacy practices were changed by that review.

## Current Support and Remaining Gaps

| Area | Already in place | Outstanding improvement |
|---|---|---|
| Permanent URLs and redirects | Pages and collection records set explicit permalinks. `jekyll-redirect-from` is installed. `validate_content.rb` detects duplicate canonical paths, duplicate aliases, and alias/canonical collisions. Existing aliases are stored with the page that owns them. The site-wide URL policy is in `CONTENT_GUIDE.md` and `FUTURE_SECTIONS.md`. | The content validator does not assert that each historical alias is emitted into the generated site or remains reachable after deployment. There is no explicit route-regression check for the current historical aliases. |
| Build inputs and recovery | Source, configs, generated CV source/PDF, npm lockfile, and a pinned PyYAML requirement are tracked. CI uses `npm ci`, strict Jekyll builds, CV generation/checks, and a Pages Actions deploy workflow. The generated static site can be rebuilt from Git. | `Gemfile.lock` is ignored and not tracked; `Gemfile` leaves `github-pages` and Jekyll versions to resolution at build time. Ruby builds can therefore resolve differently over time. `ubuntu-24.04`, `ruby: 3.2`, `node: 22`, `python: 3.12`, TeX packages, and Actions tags allow compatible updates but do not pin a byte-identical build environment. There is no short recovery runbook beyond the build instructions in `AGENTS.md` and `CONTENT_GUIDE.md`. |
| Dependency updates | npm dependencies are lockfile-installed in CI; Playwright and Axe are exact-version development dependencies. Python's CV generator dependency is exact-version pinned. | No `.github/dependabot.yml` exists. There are no automated Bundler, npm, or GitHub Actions update PRs. Repository-level Dependabot alert/security-update settings were not inspected or changed. |
| External links | `validate:links` checks local generated paths, fragments, CSS URLs, and local assets. | It intentionally skips off-site URL health. No scheduled external link monitor exists. External services can rate-limit or intermittently fail, so those results should be advisory rather than blocking a site deployment. |
| Academic record lifecycle | Future `academic_records` use a stable `work_id`, `section_ids`, and a `lifecycle` list with `project`, `preprint`, and `publication` stages. Current portfolio, talk, teaching, and coursework sources remain canonical. | Validation rejects duplicate `work_id` values and unknown lifecycle stages, but does not validate per-stage statuses, required fields, date/identifier combinations, or lifecycle transitions. Existing collections are intentionally not migrated. |
| Mathematical content | `docs/MATH_WRITING.md` documents inline/display TeX, shared MathJax macros, definitions/theorems/lemmas/proofs/remarks, and citation links. Shared `.academic-math` styles and MathJax 4 are used on opted-in pages; the CV has TeX summaries. The generated PDF CV has a tagged structure tree and CI checks its presence. After the MathJax deployment, homepage and portfolio no longer request the 961,702-byte MathJax script; the CV still does. | There are no formal theorem/proof macros or environments beyond semantic HTML classes. Citation style and bibliography field requirements are not standardized, and rendering depends on the jsDelivr MathJax CDN on opted-in pages. Screen-reader reading order and universal screen-reader math support have not been evaluated. |
| Scholarly metadata and discovery | The SEO include emits canonical URLs, Open Graph/Twitter metadata, and generic Person/Organization JSON-LD; sitemap and Atom feed plugins are enabled. Existing AcademicPages citation fields can show a citation and link to supplied PDF, slide, or BibTeX files. | The generic academic-record template does not emit article-specific ScholarlyArticle metadata or generate bibliographic exports. Current new records do not have a formal citation schema. There is no DOI/ORCID synchronization, and no such service is needed for current content. |
| Development preview and visual regression | `_config.styleguide.yml` gates synthetic fixtures; CI builds the showcase and verifies it is absent from production. Browser tests assert functional/accessibility behavior across Chromium, WebKit, Firefox, and iPhone-sized WebKit. CI retains the same-run browser-test site for one day and the HTML browser report and failure evidence for seven days. | There is no reviewable static preview, success-screenshot matrix, or pixel-diff baseline suite. Short-lived artifacts are review aids, not backups. |
| Hosting portability and custom domains | Jekyll produces static files; most links use `relative_url`; `url` and `baseurl` are configured centrally. GitHub Pages Actions creates a static artifact that another static host could serve. | The deployment job, `github-pages` gem, and Pages configuration are GitHub-specific. `scripts/generate_cv.py` hard-codes `https://l0gicia.github.io`, and the internal-link checker uses that origin. `_config.yml` also repeats the current origin in `author.uri`. No `CNAME` file or custom domain is configured. |

## Prioritized Plan For Approval

### P1: Make build inputs and URL preservation more reproducible

1. Review the currently resolved Ruby dependency graph and decide to track a generated `Gemfile.lock`; remove the ignore rule only as part of that reviewed change. Do not bundle unrelated gem upgrades into the initial lock.
2. Add a small recovery procedure: restore a fresh checkout, install the locked Ruby/npm/Python inputs, generate and verify the CV, run strict Jekyll, then dispatch/re-run the existing Pages workflow. Keep Git as the authoritative backup; do not treat expiring Actions artifacts as the only copy.
3. Add a generated-output assertion that every declared `redirect_from` alias exists and points to its canonical page. Keep the front matter aliases as the historical route list; do not add a second manually maintained route registry. Verify representative legacy paths after deployment when a route changes.

### P1: Add reviewed dependency update automation

Add a minimal Dependabot configuration for Bundler, npm, and GitHub Actions, on a monthly schedule with grouped routine updates where useful. Keep security updates separate, require normal CI and human review, and do not enable auto-merge. Dependabot can open version PRs from repository configuration; repository-level alert/security-update settings may still need an administrator to inspect or enable.

### P2: Monitor external links without making deployments fragile

Add a weekly, manually runnable workflow using a small first-party script or an already-approved checker. Limit request rate and timeout, retry transient failures, skip known login-only or intentionally unstable destinations, and report failures in the run summary/artifact. Do not fail production deployment for a third-party outage; local broken links remain a blocking quality check.

### P2: Keep preview reviewable and visual checks proportionate

Upload short-lived PR artifacts for the development showcase and selected page screenshots in light and dark themes. Keep existing functional, accessibility, layout, and cross-engine assertions as blocking checks. Start with human-reviewed screenshots rather than cross-engine pixel thresholds; add a small Chromium visual baseline only if repeated regressions justify the baseline maintenance.

### P2: Tighten lifecycle and citation metadata only as content needs it

Before more lifecycle records are added, agree on a small status vocabulary and which metadata is required for each stage (for example, an identifier or venue only when verified). Extend the existing validator and templates rather than migrating current collections. Prefer human-reviewed source facts and local static exports over DOI harvesting or citation services.

### P3: Extend scholarly metadata and mathematical conventions selectively

If a reviewed publication is added, extend existing record metadata to emit verified canonical citation fields and appropriate JSON-LD, and provide a simple BibTeX/RIS export only if there is a real use case. Keep the existing SEO, sitemap, and feed support. For mathematical notes, continue semantic HTML plus shared macros; add a reusable theorem include only when a real article needs it. Avoid a citation framework, custom generator, or extra math dependency unless requirements exceed the existing model.

### P3: Prepare, but do not configure, a custom domain

If a domain is chosen, first make the CV generator and link checks derive their origin from site configuration, then preserve all route paths and verify canonical/redirect behavior. Only after domain ownership and DNS are ready should an approved PR add the domain file/config and update GitHub Pages settings.

## Personal Involvement and Authorization

- **No new paid service or external account is recommended** for the P1–P2 work. Dependabot configuration, a first-party scheduled monitor, and short-lived GitHub Actions artifacts use the existing repository/Actions setup.
- **Repository administrator involvement may be needed** to confirm Dependabot alerts/security updates are enabled. This review did not inspect or change repository security settings.
- **A custom domain requires your choice and access** to a registrar/DNS provider and the GitHub Pages custom-domain/HTTPS settings. A domain typically has a recurring registrar fee; cost depends on the chosen name/provider. Do not buy, configure, or redirect to a domain without your explicit direction.
- **Approval is needed before implementation** of dependency baseline changes, new scheduled workflows, changes to external integrations or privacy disclosures, new scholarly factual metadata, domain settings, or any public URL changes. Existing GA4, MathJax, and Academicons integrations remain unchanged in this review.

## External Services and Privacy Note

The current Terms and Privacy page describes GA4, local storage, GitHub Pages, and currently disabled comments/advertising. The site requests MathJax assets from jsDelivr only on opted-in pages such as the CV; ordinary homepage and portfolio routes do not request MathJax. Social profile icons are rendered with local inline SVG and do not depend on the Academicons CDN. These opted-in third-party asset requests contact external hosts. No analytics, cookies, or local-storage behavior is changed by this implementation.
