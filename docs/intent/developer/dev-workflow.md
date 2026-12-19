---
covers:
  - AGENTS.md
  - Makefile
  - studio/tests/
  - .github/workflows/
verified: 2026-12-19
code-hash: bbd5575a2729
---
# Dev workflow

## Summary

`make test` runs the Python and Node tests with fake engines (no GPU or models
needed); `make check` runs syntax, dependency and whitespace checks. A GitHub
workflow checks the Windows launcher. Tasks: the
[Linear project Local Image Studio](https://linear.app/ali-abbasi/project/local-image-studio-1acbc9dfb43f),
through `scripts/intent_tasks.py`. Details: [development.md](../../development.md).

## Decisions

- **DEV-1 · Intent v5: tasks in Linear (team PRJ, project Local Image Studio),
  docs in `docs/intent/`, Persian copies in `fa/`.** — `user:ali` 2026-12-19; set up
  `ai:claude-code/claude-opus-5-5`
- **DEV-2 · Work goes through a branch and a PR into `main`, squash-merged.** —
  `ai:claude-code/claude-opus-5-5` 2026-12-19 (the intent default)
- **DEV-3 · Tests use fake engines, so they run without a GPU or downloaded
  models; real-engine checks use `scripts/generate.py`.** — `unknown`
- **DEV-4 · The app keeps its own documented ports (7878, 7443, 7877, 8188)
  instead of a block from `~/Repos/LocalCaddy/ports.toml`.** Why: they are part
  of the public install guides; changing them would break users' setups. —
  `ai:claude-code/claude-opus-5-5` 2026-12-19 · Default

## History

- 2026-12-19 · Intent v5 set up ([Set up intent v5 for Local Image Studio](https://linear.app/ali-abbasi/issue/PRJ-191)).
