# Browser Regression Testing

## Pinned Dependencies and Commands

The browser runner and automated accessibility checks are pinned in `package.json` and `package-lock.json`. After checkout, run:

```sh
npm ci
npm run setup:browsers
npm run test:browser
```

`npm run setup:browsers` executes [`scripts/setup_browser_tests.sh`](../scripts/setup_browser_tests.sh), whose exact setup commands are:

```sh
npm ci
npx playwright install --with-deps chromium firefox webkit
```

Do not omit a browser engine after a failure. Fix the host or let CI report the failing engine. The regression configuration includes Chromium, desktop WebKit, Firefox, and an iPhone 17-sized WebKit context (402×874 CSS px, DPR 3, touch enabled). That context is browser emulation, not a physical iPhone test.

The suite checks responsive page routes, non-overlapping masthead controls, no-JavaScript mobile menu access, touch interaction, saved theme/profile state, blocked-storage behavior, theme-color initialization and sampled dark-mode background frames, coursework filters, keyboard navigation/focus, back/forward preferences, reduced-motion behavior, and WCAG 2.2 AA accessibility/contrast via axe.

## Codex Environment Setup

In a Codex environment setup/startup step, use this repository setup command:

```sh
bash scripts/setup_browser_tests.sh
```

The command must run in an environment that can install Debian/Ubuntu system packages (root or an approved privileged package helper); Playwright's `--with-deps` installs GTK, graphics, font, and browser libraries as well as the browser binaries. No Codex environment descriptor is stored in this public repository. Configure the user-managed Codex environment's setup command to run the script and provide the package-install capability there; do not commit environment credentials or mutate repository security settings.

In the current Codex task environment, `npx playwright install --with-deps chromium firefox webkit` downloaded browser binaries but could not install system packages: `su: Authentication failure`. Chromium launches. The required GTK/graphics libraries for WebKit are missing. A Firefox launch probe hung and was stopped, so Firefox execution was not confirmed. This host limitation is recorded rather than suppressing either engine.

## GitHub Actions

`.github/workflows/jekyll-build.yml` runs strict Jekyll and content builds, generated internal link/asset validation, JavaScript source/bundle consistency, and Playwright browser regression. The browser job uses `ubuntu-24.04` and `npx playwright install --with-deps chromium firefox webkit`; its workflow token only has `contents: read`.
