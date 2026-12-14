# Stability, Accessibility, Performance, and Maintainability Audit

**Audit date:** 2026-12-14  
**Production source:** `master` at `510fecbd32ac48dd95799247ee182d9fd9f57591` (PR #11 merged)  
**Live site:** [https://l0gicia.github.io/](https://l0gicia.github.io/)  
**Scope:** Initial inspection followed by user-authorized targeted corrections. The changes below preserve privacy practices, analytics settings, academic content, the PDF CV, and the current site design.

## Confirmed Defects

| Severity | Finding and evidence |
|---|---|
| High | **Text contrast fails WCAG 2.2 AA in common UI.** Computed-color samples from live light mode measured footer text/disclosure at 1.63:1 on its background, navigation card links at 2.57:1 on white, and tag metadata at 1.81:1. Dark-mode accent links measured 3.06:1 against the body background. These are below the 4.5:1 normal-text criterion (WCAG 1.4.3). This is a set of representative samples, not full-site certification. |
| Medium | **Keyboard focus indicator contrast is weak.** The visible 2px focus outline on a masthead control uses the same cyan as the sampled 2.57:1 link color on white. It is below the 3:1 non-text contrast threshold used by WCAG 1.4.11 / 2.4.11. Focus is visible and keyboard operation worked, but the sampled indicator contrast is insufficient. |
| Medium | **Storage exceptions break main JavaScript initialization.** With `localStorage` deliberately made to throw `SecurityError`, the early theme script in `_includes/head.html` catches it, but `setTheme()` in `assets/js/_main.js` reads storage without a guard from the document-ready callback. Chromium reported a page error and the remainder of that callback did not attach theme/profile/follow handlers. This is a simulated restricted-storage case, not an observed iPhone failure. |
| Medium | **Primary navigation is incomplete without JavaScript on mobile.** With JavaScript disabled in local production output, at 320px the visible navigation list had 160px client width and 475px scroll width, while the menu toggle was hidden and dropdown had no destinations. At 375px the visible list was also clipped. Desktop navigation fitted at 1440px. |
| Medium | **Privacy page statements do not match current configuration.** `_pages/terms.md` is dated 2016-06-06 and describes Disqus comment cookies and third-party advertising. `_config.yml` has no comments provider configured and no ad provider is configured, while it enables Google Analytics 4 (`G-RH2RTHY6RD`). The page also makes broad claims about log data and identification that this audit did not independently substantiate. This is a confirmed stale-content mismatch; legal adequacy was not evaluated. |
| Medium | **Automated regression coverage omits key maintained checks.** `.github/workflows/jekyll-build.yml` only runs strict Jekyll build. It does not run `npm run validate:content`, compare minified JavaScript to sources, validate internal links, or run browser accessibility/navigation regression checks. The source bundle is currently consistent, but the workflow will not catch future drift. |

## Potential Risks

| Severity | Finding and evidence |
|---|---|
| Medium | **The PDF CV is not tagged.** `pdfinfo` reports `Tagged: no` for the live 166,421-byte `files/cv.pdf`. A tagged structure tree helps assistive technology navigate headings and reading order. The extent of impact was not evaluated with a PDF screen reader. |
| Low | **Theme-color metadata uses a CSS custom-property expression.** `_includes/head/custom.html` emits `<meta name="theme-color" content="var(--global-bg-color)">`. Cross-browser resolution of `var()` in this metadata field was not verified; browser chrome may not match selected theme in some user agents. |
| Low–Medium | **Academic facts remain represented in several authored sources.** Coursework is structured in `_data/coursework.yml`, while the web CV, LaTeX/PDF CV, home highlights, and collection front matter repeat related facts. `npm run validate:content` checks selected code/status/permalink/PDF consistency, not all titles, terms, instructors, prose, and statuses. `CONTENT_GUIDE.md` documents shared data generation as a proposal requiring approval; no migration is recommended by this audit. |
| Low | **External dependencies add availability and transfer-size exposure.** MathJax is loaded site-wide (4.0 script; 961,702 bytes in the direct response checked) and Google Analytics is enabled. External font/icon resources were reachable during direct HTTP checks, but remain outside deployment control. Whether every page needs MathJax was not established. |
| Unverified | **Real-device WebKit/iOS behavior remains unverified.** Playwright WebKit could not launch because the environment lacks GTK/graphics dependencies (`libgtk-4.so.1`, `libgraphene-1.0.so.0`, `libmanette-0.2.so.0`, among others). The cloud browser inspection was desktop Chrome, not Chrome on iPhone 17 or Safari. Chromium mobile emulation does not close this gap. |

## Optional Improvements

- Add CI for the existing content validator, generated internal-link check, and JavaScript bundle consistency; consider a browser regression suite after selecting supported runners.
- Consider making MathJax page-scoped if content requirements confirm it is unnecessary on some routes. Avoid dependency changes without approval.
- Evaluate PDF tagging during the next authorized CV/PDF update, keeping approved content and independent formatting intact.
- Reconcile the privacy page against actual hosting, analytics, and any comment/ad services before changing privacy practices or integrations. Such changes require explicit approval under `AGENTS.md`.

## Validation and Evidence

- GitHub `master` is `510fecbd32ac48dd95799247ee182d9fd9f57591`, merge PR #11. Jekyll build run `49347690991` and Pages deployment run `49347689426` succeeded for this SHA. Live HTML returned HTTP 200.
- Live CSS and JavaScript URLs include `?v=510fecbd32ac48dd95799247ee182d9fd9f57591`. Retrieved live CSS (77,713 bytes, SHA-256 `08e4248685cca49578165e521563b4f275f78859571cb25320d72da248a994ad`) matched strict local production output. Live JS (104,729 bytes, SHA-256 `c36986ce997c10af028b0f6089c5be603c1daa4aa7b6d6584e50d24cf3f1f643`) matched tracked and locally generated bundle. The live CV PDF returned HTTP 200.
- Internal-link scan covered 28 generated HTML pages: zero missing local targets or fragments after accounting for Jekyll extensionless `.html` routes. Direct HTTP checks found live CSS, JS, PDF, fonts, MathJax, Academicons, and Google tag URLs returned success.
- Local Playwright Chromium checked 10 routes at widths 320, 375, 390, 430, 768, 925, 1024, 1180, 1280, 1440, and 1920px. No horizontal overflow, duplicate IDs, or missing image alt attributes were found. Mobile masthead buttons measured 44×44 CSS px. Focus indication, coursework filtering, saved theme/profile settings, back/forward navigation, system theme changes, and reduced-motion CSS were exercised locally.
- Local layout-shift sample was CLS 0.0177 and LCP 676ms in the test environment; these are not production or real-device performance metrics. Browser zoom, screen-reader operation, actual iPhone touch, and throttled-network frame recording were not verified in this audit. The cloud browser showed no site-origin console errors; extension-injected errors were excluded. Direct shell-browser remote requests encountered local certificate-authority errors, so direct HTTP retrieval was used for external-resource reachability.

## Approval Boundary

The user authorized targeted corrections to the six confirmed defects and theme-color metadata, pinned test tooling, and quality/browser CI. Deferred items remain outside this task: PDF tagging, shared academic-data migration, production dependency optimization, architectural refactoring, and changes to privacy practices, analytics, external integrations, or academic/CV facts.

## Authorized Correction Status (2026-12-14)

Implementation is prepared on PR #13 for review and has not been merged. Light/dark text and focus colors now use higher contrast tokens; keyboard focus is more prominent; localStorage reads and writes are guarded; native `<details>` provides a no-JavaScript mobile navigation fallback; privacy copy now describes the configured Google Analytics 4 and GitHub Pages behavior without enabling, disabling, or otherwise changing services; theme-color metadata uses valid literal values and follows the selected theme. A pinned Playwright/Axe browser suite and GitHub Actions quality/browser jobs cover content validation, generated internal links, compiled JavaScript consistency, strict Jekyll builds, responsive controls, filters, keyboard operation, theme initialization, storage exceptions, reduced motion, and WCAG 2.2 AA checks.

Local verification on this Codex host: strict production Jekyll build passed; content validation passed (21 unique permalinks, 4 local PDFs, coursework status and CV course-code checks); JavaScript bundle consistency passed; generated link validation found 804 valid local references across 28 pages; Chromium Playwright passed 10 tests including responsive routes/widths, JavaScript-disabled navigation, localStorage failure handling, theme/back-forward behavior, filters, reduced motion, keyboard focus, and Axe WCAG 2.2 AA checks. `npx playwright install --with-deps chromium firefox webkit` could not install Linux system packages because this task environment cannot authenticate as root (`su: Authentication failure`). Chromium runs locally. WebKit lacks GTK/graphics libraries; Firefox launch was not confirmed after a hung launch probe. Hosted cross-engine CI and real iPhone testing remain outstanding; emulation is not a real-device result.
