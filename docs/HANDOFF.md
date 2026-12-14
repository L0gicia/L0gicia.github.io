# Project Handoff

## Current State

- Latest `master`: `0aab0d80003851a5e537199acd56a5310151773e`, merging PR #10. PR #9 and PR #10 are merged. PR #8 is closed without merging and superseded by PR #9.
- Current branch: `site-011-mobile-regression-content-guide`. PR #11 is for review and must remain unmerged pending user approval.
- The live site’s CSS and JavaScript were fetched and byte-compared with a strict local build of current master; both matched. The live files have no version query and report `Cache-Control: max-age=600`. This supports stale client cache as a cause, but the cache state on the user’s iPhone was not observable.
- PR #11 is not deployed. Verify its exact versioned assets and behavior on production after an approved merge.

## Maintenance and SITE-011

- Added `CONTENT_GUIDE.md`, four reusable templates, and a standard-library Ruby validator. Existing portfolio display order remains explicit because publication-date ordering would reorder Effects of Group Dynamics and Collatz; exact completion dates for all projects are not available. Shared data generation is documented as a future proposal requiring approval.
- Local CSS/JavaScript URLs use GitHub Pages’ deployment revision, with an automatic build-time fallback for local builds. Two simulated revision builds generated distinct URLs.
- Saved/system theme is initialized synchronously before styles; root/body backgrounds match; initial entrance animations are suppressed and global reduced-motion rules apply.
- `npm run validate:content` passed and correctly rejected test cases for invalid statuses, missing PDFs, duplicate permalinks, and CV course-code mismatches. Strict production and local Jekyll builds passed; collaboration/content tooling is excluded from output.
- Playwright Chromium touch runs used iPhone 17-sized 402×874 CSS metrics, DPR 3, and 300–400 ms CSS/JS delays. Six local widths (320–430) passed in light and dark modes; at 402px, all five primary destinations were tapped in both themes on local and live baselines. Profile and theme toggles, saved themes, titles, and root/body colors were checked.
- Frame sampling showed no bright frames after initial load in the local dark-mode navigation recording (maximum luma 81 after 0.8s); the deployed baseline recording contained repeated bright frames (luma 255). WebKit was downloaded but could not launch: host GTK/graphics libraries are missing and the environment has no package index/helper. Chromium results do not establish full iPhone compatibility.

## Outstanding

- Review PR #11; do not merge without explicit approval.
- After approval and deployment, verify versioned asset URLs and contents from the live site. WebKit/iPhone verification remains blocked by missing host libraries.
