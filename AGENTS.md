# Local Image Studio (folder: LocalImageModels)

General rules for every project are in the global `AGENTS.md`
(`~/.claude/CLAUDE.md`, `~/.codex/AGENTS.md`, `~/.copilot/copilot-instructions.md`,
from the `intent-system` repo).
This file adds this project's specifics.

- **What:** LIS · Local Image Studio: create and edit images (and optional clips) with AI on your own computer, from a browser or an installed phone app; FLUX.2 Klein 9B, SAM 3 and ComfyUI on Apple Silicon or NVIDIA. Public, Apache 2.0; no outside users yet.
- **Mode:** `combined` (the global default).
- **Repos / layout:** one public repo (`aliarabbasi5155/local-image-studio`), default branch `main`. `studio/` the website and its tests, `scripts/` the helper and tools, `config/` and `workflows/` the engine setup, `patches/` the Mac speed patches, `docs/` the public guides. `runtime/`, `studio-data/`, `models/` and `output/` are local only.
- **Docs** in `docs/intent/`: `developer/` holds the rules (follow its `README.md`), decisions and questions. English is the source of truth; every `fa/` folder is a generated copy: never read it as a source, never edit it. The public guides in `docs/*.md` stay the place for users; intent pages link them.
- **Tasks** (intent v5, DEV-1): in the tracker, [Linear project Local Image Studio](https://linear.app/ali-abbasi/project/local-image-studio-1acbc9dfb43f) (team `PRJ`), changed only through `python3 scripts/intent_tasks.py`. Branch names: `<type>/<number>-<slug>` from `main`; one PR each, squash-merged.
- **Checks before a commit:** `make test` and `make check`; docs: `python3 scripts/intent_check.py`, then `python3 scripts/intent_translate.py` (only changed pages; slow, so in the background).
- **Local addresses:** https://<computer>.local:7443 and http://127.0.0.1:7878 (the app's own documented ports, DEV-4).
- **Careful:** the repo is public: no private hostnames, IPs, tokens, PINs, certificates or personal photos in code, docs or tasks; never commit `runtime/`, `studio-data/`, `models/` or `output/`.
