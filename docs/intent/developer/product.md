---
covers: []
verified: 2026-12-19
code-hash: e3b0c44298fc
---
# Product (what Local Image Studio is)

## Summary

LIS · Local Image Studio makes and edits images with AI on your own computer,
from a browser or a phone, with no cloud, account or subscription. It runs on
Apple Silicon Macs and on NVIDIA PCs with Linux or Windows. You describe an
image or a change in plain words: create from text, edit with words, edit only an
area, close-up, person swap, and optionally photo to video. It is built on
FLUX.2 Klein 9B, SAM 3 and ComfyUI. The repo is public (Apache 2.0) since
2026-11-03. Ali uses it himself; it has no outside users yet (Ali, 2026-12-19).
The full feature list and guides are in the [README](../../../README.md).

## User story

> As someone who edits photos, I want to describe a change in plain words and get
> it on my own computer, so that my photos never leave my home network. —
> `unknown` (from the README)

## Decisions

- **PRD-1 · Local only: photos and prompts never leave the home network; no
  external services or CDNs.** — `unknown` (from the README and docs/architecture.md)
- **PRD-2 · Public and open source under Apache 2.0; each model keeps its own
  licence ([models-and-licenses.md](../../models-and-licenses.md)).** — `unknown` 2026-11-03
- **PRD-3 · Platforms: Apple Silicon Macs (MLX) and NVIDIA GPUs on Linux or
  Windows (Docker Desktop and WSL 2).** — `unknown` 2026-10-30 and 2026-11-05
- **PRD-4 · The repo is public; tasks live in Linear (private).** — `user:ali`
  2026-12-19 (set up intent here, with public docs and private tasks)

## Watch out

- Everything in this repo, these pages included, is public: no private hostnames,
  IPs, tokens or personal photos.

## History

- 2026-12-19 · Intent v5 set up ([Set up intent v5 for Local Image Studio](https://linear.app/ali-abbasi/issue/PRJ-191)).
- 2026-11-05 · Windows setup with Docker Desktop and WSL 2.
- 2026-11-03 · Prepared for public release.
