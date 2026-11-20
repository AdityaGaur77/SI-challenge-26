# Hosted demo plan — Outage Ahead (prepare only; nothing is published yet)

Prepared 2026-11-11 for the user to decide (WIN_PLAN §10 decisions are the
user's). Nothing below is live; this is a plan on paper.

## Option A — Streamlit Community Cloud (free tier), recommended

- **Where:** a public Streamlit Cloud app; the app is dependency-light and the
  frozen pipeline (metrics.json, replay packs, briefing template) ships in the
  repo, so the demo needs zero retraining on load.
- **What visitors see:** the replay tab (Alameda default; 4 counties × 2
  hold-out years), the ZIP priorities tab, and the demo-mode toggle ticked by
  default so no network calls happen from the demo instance (the live weather
  pull would also fail gracefully with a banner).
- **What must be true first:**
  1. Repo decision: public (recommended for a contest submission that says
     "github/Outage-Ahead") or private with the README's repo reference reworded.
  2. The replay packs and model.pkl are already committed (they are — `src/`),
     so the demo has no data-download step.
  3. The hosted instance must call Open-Meteo at most a few times (weather-only
     live tab). Free tier terms allow this; keep demo mode ticked by default.
  4. Secrets: none needed. No tokens anywhere in the repo (verified).
- **Honest limits to print on the demo page:** static hold-out numbers; archive
  ends 2025-12-31 (weather-only live mode, says so); not an emergency alert.

## Option B — static PDF + screenshots + recorded video (no hosting)

- The competition itself likely does not require a hosted URL; a no-password
  ≤4-minute video + the submission PDF carry the demo. The demo mode toggle
  in the app supports exactly this (judges run it locally).

## Option C — local-only (current state)

- `streamlit run src\app.py` runs the full app offline for the author; outreach
  drafts ask for 5-minute walkthroughs instead of a public URL.

## What the demo proves

- The county picker works end-to-end (4 counties × 2 hold-out years, zero
  retraining on load), the honesty panels name every limit on one screen, and
  demo mode makes it playable with no internet at all.

## Not in the plan

- No live data feeds beyond Open-Meteo's free tier; no personal data
  collection; no user accounts; no analytics; no background jobs.
