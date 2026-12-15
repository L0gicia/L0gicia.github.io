# Browser and Accessibility Testing

Install the exact lockfile dependencies with `npm ci`, then use `npm run setup:browsers` on a Linux host with package-install privileges. The setup installs pinned Chromium, Firefox and WebKit browser binaries and required operating-system libraries. GitHub Actions runs the same engines on Ubuntu 24.04. If a local host lacks Ruby or browser libraries, record the limitation and use the hosted required checks; never omit an engine to obtain a passing result.

## Required automated coverage

`playwright.config.js` defines Chromium, desktop WebKit, Firefox, and iPhone 17-sized WebKit at 402×874 CSS pixels, DPR 3, with touch enabled. The browser regression job covers active routes, responsive overflow and primary-destination reachability; first-paint geometry and cold/warm delayed resources; theme initialization and bright-frame sampling; sidebar/profile state; pointer/touch and keyboard controls; no-JavaScript navigation; storage exceptions; history, resize, zoom and orientation; coursework filters/disclosures/counts/reset; reduced motion; MathJax opt-in/fallback; and WCAG 2.2 AA axe/contrast checks.

The development-only styleguide contains synthetic single, multiple, long, empty, presentation, math and control examples. Build it only into `_site-browser`; production validation checks that the showcase is absent from `_site`. Screenshots generated from these fixtures are review artifacts and must not enter public production pages.

## Manual owner review checklist

These checks remain pending until the owner or a qualified reviewer performs them and records the result:

- On a physical iPhone, browse the home, coursework, portfolio and CV pages in portrait and landscape; test visible navigation destinations, sidebar/profile controls, filters, disclosure summaries, zoom/text enlargement and browser back/forward.
- With VoiceOver on iOS, follow heading/landmark order, hear link/control labels and current-page state, operate filter and disclosure controls, and confirm focus/reading order after navigation.
- With a desktop screen reader (for example VoiceOver or NVDA) and keyboard only, repeat the primary-page navigation, focus order, labels, hidden biography behavior, filters/disclosures, resource links, math fallback and PDF CV reading order/link activation.
- Review the tagged PDF with text extraction and a screen reader/PDF viewer. Automated tag presence, PDF text comparison and extracted link annotations do not establish that a screen reader announces the content usefully.
- Review the full candidate screenshot matrix in both themes, widths and sidebar states. The pinned comparison suite protects 12 technical candidate route states; neither those snapshots nor the capture matrix imply owner visual approval. Keep the older approved baseline intact.

Browser emulation, axe, static semantics and a tagged PDF are useful automated evidence, not a substitute for these real-device and assistive-technology checks. No current report should claim they were completed unless the owner records that they were.
