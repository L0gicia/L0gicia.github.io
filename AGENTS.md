# Project Instructions

## Project

- Repository: `L0gicia/L0gicia.github.io`
- Framework: AcademicPages / Jekyll
- Production branch: `master`
- Website: [https://l0gicia.github.io/](https://l0gicia.github.io/)

## Design Preferences

- Use a professional, understated academic aesthetic.
- Use consistent Title Case section headings.
- Maintain clear visual hierarchy and generous but efficient spacing.
- Support responsive desktop and mobile layouts, plus consistent light and dark modes.
- Preserve AcademicPages unless a targeted modification is justified.
- Prevent sidebar, footer, and content overlap.

## Academic Accuracy

- Never invent credentials, awards, publications, research, or teaching experience.
- Distinguish planned, ongoing, and completed coursework.
- Preserve official course titles and codes.
- Use `MATH 128A`, not `MATH W128A`.
- Use `MATH 236: Metamathematics of Set Theory`.
- Record Putnam participation in 2025 and 2026.
- Preserve original website publication dates independently of build dates.
- Use Pacific Time (`America/Los_Angeles`) for website dates.
- Do not change approved academic facts without authorization.

## CV

- Keep `_pages/cv.md`, `files/cv.tex`, and `files/cv.pdf` synchronized.
- Recompile the PDF whenever CV content changes.
- Visually inspect the compiled PDF.
- Prioritize readability over an arbitrary page limit.

## AI Assistance Disclosure

- Preserve this exact disclosure in the website footer: “This website is developed and maintained with assistance from OpenAI's ChatGPT and Codex. All academic information and website content are reviewed and approved by me.”
- Preserve the AcademicPages attribution alongside the disclosure.

## Implementation

- Make targeted changes instead of unnecessary rewrites.
- Preserve existing URLs and original academic PDFs.
- Prefer reusable Liquid templates, structured YAML metadata, and scoped SCSS.
- Do not modify unrelated content.
- Use Git diffs to minimize context usage.

## Validation

- Run the strict Jekyll build.
- Run internal-link validation.
- For visual changes, test appropriate desktop and mobile viewports.
- Verify the specific requested outcomes, not just successful compilation.
- Never claim a test passed unless it was performed.
- Clearly distinguish local testing from live website testing.

## Deployment

- Work from the latest `master` branch.
- Use pull requests for substantial changes.
- Obtain approval before merging major visual redesigns.
- Merge smaller corrections when explicitly authorized.
- Verify deployment status after merging.

## Communication and Token Efficiency

- At the beginning of relevant tasks, read `AGENTS.md`, `docs/TASKS.md`, and `docs/HANDOFF.md`.
- Read only additional files needed for the current task.
- Do not repeatedly summarize permanent instructions.
- Keep implementation reports concise.
- Record changes and test outcomes in `docs/HANDOFF.md`.
- Use commit SHAs and PR numbers instead of duplicating code or lengthy reports.
- Never treat a design suggestion as an approved task unless the user authorizes it.
- Preserve the approved AI assistance disclosure in the footer and the AcademicPages attribution; see “AI Assistance Disclosure” above.
