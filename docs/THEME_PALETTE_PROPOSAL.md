# SITE-015 Theme and Coursework Review

This is a review proposal, not an approved visual baseline. The approved references in [`VISUAL_BASELINE.md`](VISUAL_BASELINE.md) are unchanged. Please review these paired captures at identical dimensions before adopting the palette permanently.

## Palette proposal

The light theme separates a cool, lightly tinted canvas (`#f2f5f6`) from white cards (`#ffffff`), pale blue-gray grouped records (`#e8eef0`), near-white controls (`#f8fafb`), and a slightly deeper footer (`#e7edef`). Borders use `#c8d2d7` with `#96a6ae` for stronger edges. The teal link color is slightly deeper (`#2a7488`) to retain AA text contrast over the tinted canvas.

The dark theme uses a blue-charcoal canvas (`#202a30`), raised cards (`#2d3a43`), grouped records (`#26343c`), and darker controls/footer (`#1b252b`). Borders use `#4a5d67` and `#6b7d86`. Existing teal/cyan links and accents remain. These values live in the canonical theme palettes and semantic token bridge.

## Screenshots

All captures are 1440px desktop or 390px mobile, with the same routes, theme, and sidebar state before and after. These documentation artifacts are excluded from production output.

| View | Before | Proposed after |
|---|---|---|
| Homepage, desktop, light | ![Before: homepage light](visual-candidates/SITE-015/before/home-desktop-light.png) | ![Proposed: homepage light](visual-candidates/SITE-015/after/home-desktop-light.png) |
| Homepage, desktop, dark | ![Before: homepage dark](visual-candidates/SITE-015/before/home-desktop-dark.png) | ![Proposed: homepage dark](visual-candidates/SITE-015/after/home-desktop-dark.png) |
| Coursework, desktop, light, profile shown | ![Before: coursework light](visual-candidates/SITE-015/before/coursework-desktop-light.png) | ![Proposed: coursework light](visual-candidates/SITE-015/after/coursework-desktop-light-profile-shown.png) |
| Coursework, desktop, dark, profile shown | ![Before: coursework dark](visual-candidates/SITE-015/before/coursework-desktop-dark.png) | ![Proposed: coursework dark](visual-candidates/SITE-015/after/coursework-desktop-dark-profile-shown.png) |
| Coursework, mobile, light | ![Before: coursework mobile light](visual-candidates/SITE-015/before/coursework-mobile-light.png) | ![Proposed: coursework mobile light](visual-candidates/SITE-015/after/coursework-mobile-light.png) |
| Coursework, mobile, dark | ![Before: coursework mobile dark](visual-candidates/SITE-015/before/coursework-mobile-dark.png) | ![Proposed: coursework mobile dark](visual-candidates/SITE-015/after/coursework-mobile-dark.png) |

Additional after captures cover the Coursework desktop with the profile hidden, showing how the page header and filters use the wider content area.

## Coursework composition

The Coursework page uses the reusable `.academic-page-header.academic-page-header--controls` composition. The title, short curation description, and dynamic counts sit beside the existing filters when the collection container is at least 48rem wide; they stack below that width. The filter labels, reset action, live result count, no-JavaScript fallback, and course groups are retained.

The approved shared homepage title is now “Mathematics and STEM Education”; existing mathematical interests are unchanged.

## Review status

- Candidate palette implemented through canonical theme variables and semantic design tokens.
- Review captures recorded; the approved screenshot baseline was not replaced.
- Permanent curation, privacy, academic-accuracy, and approval requirements are recorded in `AGENTS.md` and `CONTENT_GUIDE.md`.
- The palette remains provisional until the user approves it.
