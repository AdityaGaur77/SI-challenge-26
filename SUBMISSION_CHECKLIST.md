# Outage Ahead — submission checklist (verified on orise.orau.gov and whitehouse.gov, Nov 2026)

Every URL below was fetched and returned content. Save this page where you will see it the week of Dec 14–19.

## Three rules that decide whether the entry counts (re-checked 2026-12-01 against `.work/RULES_DIGEST.md`)

| Rule | What to do | Source (named in RULES_DIGEST) |
|---|---|---|
| One-student team | A team with one student must have a **teacher from the same school** as Team Leader. A parent or club leader is not enough. The Team Leader registers, collects the signed forms, uploads the project and submits. | RULES_DIGEST section 2; RAW:complete_the_challenge_rules IV (High School); RAW:resources_faq ("Can I do the challenge individually?") |
| Disclose all AI tools | Name every SI/AI tool used (code assistants, writing aids, models) in Learning Achievements and References, say how its output was checked, and keep a tool log. Not disclosing is a stated disqualifier ("academic dishonesty"). | RULES_DIGEST sections 5 and 9; RAW:resources_faq; RAW:complete_the_challenge_requirements; GB p.17-18 |
| No edits after the deadline | Do not change the PDF, the video or anything linked from them after **Dec 23, 2026, 5:00 pm ET**. Editing components after the deadline is a stated disqualifier. Freeze the video link and a repo tag before submitting. Registration closes **Dec 18, 5:00 pm ET** and a late team cannot submit. | RULES_DIGEST sections 1 and 8; RAW:resources_faq; RAW:about_timeline; GB p.16 |

## Before you register

| Step | Item | Where | Status |
|---|---|---|---|
| 1 | Confirm student eligibility: grade 9–12, US citizen / US national / LPR | https://orise.orau.gov/si-challenge/complete-the-challenge/rules.html (High School Student Category) | |
| 2 | Team of 1–4 students + Team Leader (21+ AND full-time teacher *or* approved club leader / eligible NSF PI). For a one-student team the Team Leader must be a teacher from the same school (see the table above) | same page | |
| 3 | Decide Team Leader: a teacher from the student's school (one-student team). Community-group teams need at least two students from different households, which does not apply here | same page; RAW:resources_faq | |
| 4 | Get signed forms: `Parental and Legal Guardian Consent and Media Release for Youth Participants` for every student (one each) | downloaded 2026-11-13, 216 KB PDF | |
| 5 | Get signed form: `Adult Consent and Media Release for Educators, Team Leaders, and Volunteers` for you/Team Leader | downloaded 2026-11-13, 147 KB PDF | |
| 6 | Prepare Team Leader school email (full-time teacher) or affiliation proof | rules page VII (Registration) | |
| 7 | Prepare student data: name, school name, grade level, school city, school state for each student | rules page VII | |
| 8 | Prepare Team Leader data: name, email, cell, affiliation, city, state, confirmation of 21+ | rules page VII | |

## Register

Registration opens Sept 15, 2026 — still open. Closes **December 18, 2026, 5:00 pm ET** (set a local alarm).

| Step | Item | Where / Notes |
|---|---|---|
| 1 | Go to registration portal | https://wdts.orau.gov/sichallenge/Account/Login |
| 2 | Create / log into team account | required before submitting |
| 3 | Fill in Team Leader + student fields | from your checklist above |
| 4 | Upload every student form + the adult form | `.PDF` only |
| 5 | Do NOT submit yet; log out and set a calendar reminder for weekly office hours | |

## Build the video

| Step | Item | Where / Notes |
|---|---|---|
| 1 | Script (agent prepares Story-variant script after Part C) | |
| 2 | Target 3:50 of hard time (judges watch only the first 4 minutes) | rules page Videos |
| 3 | Record HORIZONTALLY on phone (required) or computer | rules page Videos |
| 4 | ≤300 MB file; no password; any platform (YouTube, Vimeo, Google Drive?) | rules page Videos; upload must BE before submitting | container per official upload instructions |
| 5 | Test the link in private mode, on a phone, on a second computer | rules page Videos |
| 6 | Video must be uploaded so uploading finishes before submission completes | rules page Videos |

## Submit

Submit **December 23, 2026, 5:00 pm ET** (2:00 pm Pacific). Set the alarm **24 hours early** — submission lets you re-upload while the clock runs, not after.

| Step | Item | Where / Notes |
|---|---|---|
| 1 | Final PDF rebuilt from `src/build_pdf.py` | runs clean on `.venv` — see current `final_check.py` pass |
| 2 | Verify pages ≤ 11 total (title + 10 content) | rule V/IV.I; font ≥ 12 pt (we comply ≥ 12 pt) |
| 3 | Verify file ≤ 30 MB (currently well under 1 MB) | run `python src/final_check.py` |
| 4 | Verify the exact headings and content match the rules list (Summary / Objective / Solution / Safety / Learning Achievements / Next Steps / References and Acknowledgements) | rules page IX → see final PDF |
| 5 | Video link (no password) pasted on title page | after upload confirmed |
| 6 | Upload the PDF in the portal | reference the link template |
| 7 | Do NOT submit until Team Leader has read every page end-to-end (judge will) | |

## Judge the Video properly

- Judges only view the first 4 minutes. The pitch must stand alone in those 4 minutes without the PDF.
- 3:50 hard target; 300 MB cap; no password; recorded by a team member (subject/content from team; editor may be a third party but face will be yours).
- An upload platform like YouTube/Vimeo/etc. is allowed; a Google Drive link handy. Copy link to private/incognito tab on phone + second computer.

## Right after submission

- Save the portal confirmation email and its timestamp.
- Do not share the entry online without the user (and the Region's competition) approving it later.
