# CalTeach minor completion — deferred content update

**Status:** Dormant. Not an active task. No implementation, publication, or merge authorization is granted by this file.

## Activation condition

Only activate after the owner explicitly confirms that the CalTeach minor has been completed and approves the corresponding public content update. Do not infer completion from a proposed schedule, elapsed semester, or individual course statuses. Recheck the current academic data and confirmed completion facts before starting a scoped PR.

## Approved future direction

The aim is to emphasize the mathematics background on both CVs while retaining the existing STEM education and teaching record.

- **Homepage:** Replace the in-progress minor wording with completed-minor wording (for example, “minor in CalTeach”). Review any related progress statements for accuracy and obtain approval for changes.
- **Web and PDF CVs:** Present the completed CalTeach minor once under the UC Berkeley Education entry (for example, “Minor in CalTeach (completed)”). Remove the individual CalTeach/STEM Education course list from the CV, rather than repeating it alongside the qualification. Keep the mathematics and teaching-experience sections intact.
- **Coursework page:** Rename the existing CalTeach-related STEM Education grouping to “CalTeach Minor” and retain the underlying course records, with the group collapsible and collapsed by default. Preserve any unrelated records and avoid changing their academic classification without approval.
- **Teaching page:** Preserve actual teaching and fieldwork experience, as distinguished from coursework or a teaching credential. A completed minor does not imply teacher licensure.

## Implementation checkpoints for the future agent

- Inspect `_data/academic.yml`, `_data/coursework.yml`, the existing CV selection/generation pipeline and coursework disclosure configuration against then-current master. Use canonical data and existing components rather than duplicate facts.
- Confirm the web CV and regenerated PDF CV agree, including the education entry and absence of redundant CalTeach coursework. Preserve the approved CV typography, unrelated courses and records, URLs, and source PDFs.
- Check that the Coursework page still exposes the CalTeach records on expansion, the collapsed group works without JavaScript, and the teaching content remains intact.
- Run the relevant content, synchronization, PDF, strict Jekyll, link and browser checks in `docs/TESTING.md`; visually inspect the updated PDF. Follow the existing protected PR workflow and obtain explicit merge authorization.
- Record the activation and verification in `docs/TASKS.md` and `docs/HANDOFF.md` when implementation is authorized.

Until then, leave the public website, CV files, and academic data unchanged. This plan is repository documentation only, excluded from the generated website.
