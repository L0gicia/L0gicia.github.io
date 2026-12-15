# Approved Visual Baseline

## Reference

Use merge commit `c3ed0b1c48fee8072043cefebe6f6a8b368074f9` (PR #16, before PR #17) as the approved typography reference. The site used the AcademicPages system sans-serif stack, 16px root size below 768px and 18px at desktop, with 1.5 body line-height. The separate LaTeX/PDF CV keeps its own typesetting.

Representative homepage and web-CV screenshots are checked in under [`visual-baseline/pre-pr-17/`](visual-baseline/pre-pr-17/). The capture matrix covers 390px and 1440px, light and dark themes, and saved sidebar visibility states. These captures are reference artifacts, not production website content.

Examples: [homepage, desktop/light/profile shown](visual-baseline/pre-pr-17/home-1440-light-sidebar-shown.png), [homepage, phone/dark/profile hidden](visual-baseline/pre-pr-17/home-390-dark-sidebar-hidden.png), [CV, desktop/dark/profile hidden](visual-baseline/pre-pr-17/cv-1440-dark-sidebar-hidden.png), and [CV, phone/light/profile shown](visual-baseline/pre-pr-17/cv-390-light-sidebar-shown.png).

## Comparison and Acceptance

- Preserve the existing understated teal/neutral appearance, type hierarchy, font stack, and information density unless the user approves a visual change.
- For targeted visual work, compare screenshots at identical viewport sizes, themes, and sidebar states. Include at least a phone-width and a desktop-width capture.
- Review computed body and heading fonts, font sizes, weights, and line heights as well as visual captures. Confirm `--font-body` and `--font-heading` remain valid CSS font-family lists with quoted multiword/platform names.
- Compare panel and page geometry against available container width. Collapsing the profile sidebar must allow responsive compositions to use the additional content width.
- Keep first-paint frame checks for header, navigation, sidebar/avatar, page content, footer, and social icons under cold/warm caches and delayed style/script/icon resources.
- Do not silently replace these reference captures. If the user approves an intentional visual update, retain the approved reference and record the new baseline commit and reason in a separate dated directory.
- Development showcase screenshots and this documentation remain excluded from the production Jekyll output.

## SITE-014 Review Capture

The current polish pass compares commit `d48a94c8004d158c6b4c65e0b0361a55b50f5803` with its proposed result at 390px and 1440px in both themes and sidebar states on the homepage and web CV. Before/after captures were compared at identical dimensions. At 1440px with the profile visible, homepage lead panels now occupy approximately 649px/418px of a 1081px content area; hiding the profile expands the pair to approximately 845px/545px in a 1404px area. The CV download and navigation cards now share the same row. On narrow screens both pairs stack.

The current-master-before screenshot rendered the body as `"Times New Roman"` with a 27.9px desktop line-height. The corrected CSS resolves the approved system sans-serif family list and 27px line-height (18px text × 1.5). This is a token serialization regression fix, not a change to the approved typography.

## Pinned Comparison Harness

`npm run test:visual` uses pinned Playwright Chromium with fixed viewport/device scale and blocks third-party requests. It compares four stable synthetic component views (academic cards, long titles, empty/many states, coursework controls, navigation/sidebar shells and CV links) across mobile/desktop, light/dark and sidebar states. The ephemeral same-run reference uses the deployed CSS only after confirming its asset SHA equals the exact protected PR base commit; the candidate uses its own CSS under the same runner. Thus ordinary additions or edits to live academic text and record counts do not alter the visual baseline, while style changes to shared components still fail closed. The changed-color fixture remains and proves intentional visual changes are detected. Real-page route, text, responsive geometry, navigation, touch/focus and accessibility behavior remains covered by the cross-engine browser suite. The optional hosted `capture_review_matrix` run retains real-page screenshots for review; these captures are evidence and require owner review for intentional design changes. Historical owner-approved screenshots and prior technical full-page candidates remain unchanged and are not silently promoted. A missing or stale deployed reference fails instead of skipping comparison.
