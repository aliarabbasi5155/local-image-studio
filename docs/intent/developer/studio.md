---
covers:
  - studio/server.py
  - studio/engine.py
  - studio/masking.py
  - studio/automask.py
  - studio/closeup.py
  - studio/identity.py
  - studio/video.py
  - studio/projects.py
  - studio/storage.py
  - studio/media.py
  - studio/sizing.py
  - studio/static/
verified: 2026-12-19
code-hash: f084c6d41580
---
# Studio (the website)

## Summary

A small aiohttp server with a plain HTML/JS front end, no external services. It
owns the library in `studio-data/`: SQLite for projects, jobs and recipes, plus the
image files. It turns each request into a ComfyUI workflow and post-processes the
result: blending area edits back into the original, colour matching, close-up
compositing, thumbnails. The viewer shows a full-screen photo with its tools on
the same screen. Every edit joins its project; press and hold compares with the
parent or the original. The [user guide](../../user-guide.md) has the steps.

## Decisions

- **STU-1 · Edits keep the photo's exact size; the original is never changed;
  outside a painted or SAM-selected area every pixel stays.** — `unknown` (from the README)
- **STU-2 · Every image keeps a recipe (prompt, seed, settings, model versions).**
  — `unknown`
- **STU-3 · New uploads and results are saved as JPEG, not PNG.** — `unknown` 2026-10-29
- **STU-4 · Projects hold their clips; each project shows its newest image; an
  image list view exists.** — `unknown` 2026-10-29
- **STU-5 · The browser and the phone reach it with a PIN; HTTPS on 7443, HTTP on
  7878.** — `unknown` ([architecture.md](../../architecture.md))

## History

- 2026-10-29 · Close-up lifecycle, replay and comparisons finished; viewer redesigned.
