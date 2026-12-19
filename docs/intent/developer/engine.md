---
covers:
  - scripts/sam3_service.py
  - studio/backends.py
  - studio/native.py
  - studio/downloads.py
  - config/
  - workflows/
  - patches/
verified: 2026-12-19
code-hash: bcbce97388a1
---
# Engine and models

## Summary

Only the image engine uses the GPU, and only while there is work. A helper
(`scripts/sam3_service.py`, a login service or the engine container) starts a
pinned ComfyUI when a job arrives and stops it after 10 idle minutes. It also
runs SAM 3 (automatic selection) and the video worker, each as its own process
that exits when done, so memory is freed. On a Mac, FLUX.2 Klein runs through
MFLUX/MLX on the Apple GPU; on NVIDIA, through ComfyUI-GGUF with low-VRAM
offloading. Details: [architecture.md](../../architecture.md),
[performance.md](../../performance.md).

## Decisions

- **ENG-1 · The engine starts on demand and stops after 10 idle minutes, never
  while ComfyUI's queue has work.** — `unknown`
- **ENG-2 · SAM 3 and the video worker run as separate short-lived processes.**
  Why: their memory is freed when they finish. — `unknown`
- **ENG-3 · Mac patches release the text encoder after encoding and the
  transformer before VAE decoding (1024 × 1024 at 8-bit: 184 s → 76 s, identical
  pixels).** — `unknown`
- **ENG-4 · On NVIDIA, one retry when the GPU runs out of memory.** — `unknown` 2026-10-30
- **ENG-5 · The helper and engine listen on 127.0.0.1 only and the helper needs a
  token readable only by the user (`runtime/sam3-token.txt`).** — `unknown`
- **ENG-6 · Jobs survive restarts: each ComfyUI prompt ID is saved before
  submitting, so a restart reconnects instead of running the job twice.** — `unknown`

## Watch out

- Model licences differ from the app's: [models-and-licenses.md](../../models-and-licenses.md).
- `runtime/` holds tokens, certificates and logs: never commit it.

## History

- 2026-10-30 · CUDA memory recovery; Ubuntu CUDA deployment.
- 2026-10-29 · A restarted Mac helper takes back the engine it started.
