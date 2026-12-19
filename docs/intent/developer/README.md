# Intent: what Local Image Studio should do, who decided it, and why

Local Image Studio's project memory lives in `docs/intent/`:

| Where | For | Holds |
| --- | --- | --- |
| The tracker: [Linear project Local Image Studio](https://linear.app/ali-abbasi/project/local-image-studio-1acbc9dfb43f) (team `PRJ`) | Ali first; AI tools | every task: status, type, area, Scope tags, **where it stands**, **next**, its updates and decisions, a Persian summary; changed only through `scripts/intent_tasks.py` (`tracker.toml`, DEV-3) |
| `developer/` (here) | AI tools; Ali, for detail | these rules, decisions with who and why, open questions, recommendations, data, history |
| `user/` | end users | concise, non-technical user manual, updated only when user-visible behaviour changes |
| `flows/` | both | user journeys across features, each with a diagram that marks what changed |

`docs/intent/` and each folder (`developer/`, `flows/`, `user/`) have a `fa/` subfolder: a Persian reading copy
that a cheap model makes (*Reading copies* below). AI tools write all of it;
Ali reads the tracker and `user/`, and `developer/` when he wants detail. "The user" below means the person giving prompts in the current
session. The general working rules (project mode, silent/tell/ask,
questions, the reply header, commits) are in the global `AGENTS.md` from the
`intent-system` repo; this file adds the rules of these docs. Longer designs
and runbooks stay where they are (e.g. `../../<runbook>.md`); intent files link
to them.

## How to read an entry

> - **BIL-2 · A failed payment keeps the account usable for 7 days, then moves
>   it to the free plan.** — grace period `user:sara` 2026-05-10; reminder emails
>   `ai:codex` 2026-05-11 (Why: Stripe's default retry days) · needs-review
>
> Read: *ID · the decision.* Why (if known). — *label* *date* · *status* · *link to code/doc*

| Label | Meaning | Can an AI change it? |
| --- | --- | --- |
| `user:<name>` | That person asked for it (prompt, chat, or doc). | Only after asking (see *Conflicts*). |
| `approved:<name>` | An AI proposed it and that person explicitly agreed to **this** point. | Only after asking. |
| `ai:<tool>/<model>` | An AI chose it while implementing, including points inside a plan someone okayed as a whole without discussing them. | Yes, with a history line. |
| `unknown` | Origin not found (e.g. work from before the saved chat history). | Yes, with a history line; ask first if end users would notice. |

- `<name>` is the person's label in the *People* table of [dev-workflow.md](dev-workflow.md), found by `git config user.name`. Not listed: ask their name and add a row. Never guess.
- `ai` and `unknown` entries are **not** anyone's requirements, however old. Many `ai` entries are normal; nobody has to review them all. If you don't know your exact model, write just the tool (`ai:codex`).
- **Approval is only explicit:** "approve LX-3", or "ok to all of these" right after an AI listed the IDs. Moving on to another feature approves nothing.
- ✳️ marks a part nobody asked for (an AI addition). It is shown the same way in the task and the PR, so Ali can say "remove it".
- An entry can carry a **status** after its label:
  - `needs-review`: an AI asks a person to confirm it (an important and uncertain choice, or a minor change to a `user:*`/`approved:*` entry). Also list it under *Open questions*.
  - `rejected <date> by <name>: <what they want instead>`: that person said no, and the code may still do it. A task builds the replacement; when it is built, record it as `user:<name>` and move the rejected entry to *History*.

## Sections of an area file

1. **Summary**, and for features a **User story**.
2. **Decisions**: what the product does now, and who decided it. Replaced or rejected decisions move to **History** at the bottom, one line each.
3. **Data** (DB tables and key fields) for features that store something.
4. **Notable fixed bugs**: only the ones worth not re-introducing.
5. **Open questions**: decisions not yet made, with what's needed to make them.
6. **Recommendations**: proposals, not decided. Rejected ones stay as one line.

The work is in the tracker (DEV-3), never here: a page links the task, it doesn't
carry its status. v5's page shape (a summary of at most 10 lines, details folded,
a History line per merged PR) is in the `intent` skill's `references/area-files.md`;
a page is reshaped when its area is next worked on.

A feature can set its own project mode with `mode: ai-driven` (or
`user-driven`, `combined`) in its front matter; otherwise the mode in the
project's `AGENTS.md` applies.

## Files

| File | Area | IDs |
| --- | --- | --- |
| [product.md](product.md) | What LIS is, for whom, scope | PRD |
| [dev-workflow.md](dev-workflow.md) | How work is done here | DEV |
| [studio.md](studio.md) | The website: library, edits, close-up, person swap, video | STU |
| [engine.md](engine.md) | The helper, ComfyUI, FLUX.2, SAM 3, LTX video | ENG |
| [install.md](install.md) | Mac, Linux, Windows, Docker, the phone app | INS |

**No revisions** (DEV-3): a big piece of work is a parent task with sub-tasks, each on its own branch.

## Rules for AI tools

### When to read and write

1. **Intake:** every message from Ali becomes tasks or updates tasks (`scripts/intent_tasks.py`: request → Todo, idea → Inbox, a bug in an unmerged branch → that task, his own outside work → Do). Search before creating; reply with where each item went.
2. **Before changing code**, read the task (`intent_tasks.py show <id>`), the area page sections whose `covers:` include the code (`intent_check.py --covering <paths>`), and `product.md` when the product is concerned. If a `rejected` entry touches your task, fix it or mention it.
3. **Work** on the task's own branch (`<type>/<number>-<slug>`) from a fresh `main`, one task at a time; keep its *Where it stands* and *Next* true (`intent_tasks.py edit`). In the same branch, update the docs:
   - **Intent (`developer/`):** Ali's stated requirements as `user:<name>`; your own choices that qualify (*What to record*) as `ai:<tool>/<model>` with a short *Why*; a history line when a decision changes, e.g. `History: 2026-12-16 ai:codex — was "X"`; notable fixed bugs; open questions; recommendations (each also an Inbox task labelled *proposal*).
   - **User manual (`user/`):** concise non-technical steps only when user-visible behaviour changes.
   - **Flows (`flows/`):** the flow pages whose journey changed (*Flows* below).
4. **Hand-off:** `python3 scripts/intent_check.py --stamp <file>` for each page you checked against the code, then `python3 scripts/intent_check.py`; `python3 scripts/intent_translate.py` for changed pages; `python3 scripts/intent_tasks.py sync-docs` when docs change; push branch and open a PR (`.github/pull_request_template.md`); `python3 scripts/intent_tasks.py move <id> "In Review"`.
5. Reply with the header from the global `AGENTS.md`: what changed, how to test, the decisions worth knowing, defaults waiting for an OK; name the tasks in **Tasks:**.

### What to record

The goal: anyone can answer "why does it do that, and who decided?" without
reading code, and nobody is surprised by a button, field or flow. Record,
one line each:

- **Decisions** (choices): what the user stated; and the AI choices of the "tell" and "ask" kinds from the global rules:
  - behaviour a user or the team would notice: a feature, flow, default, limit, timing, wording that matters;
  - a data shape or API contract;
  - an external service, model, or dependency;
  - cost, privacy, security;
  - an env var or config value a person sets: name, role, where it's set, and its value when not secret;
  - anything chosen among real alternatives (name them in the *Why*);
  - anything a user sees that nobody asked for (a button, a field, a section, an admin page), marked ✳️.

Don't record silent-kind changes: refactors, internal naming, invisible
styling, tests. An `ai:*` decision always gets a short *Why*; tag unusual
choices `unusual:` in it.

### Conflicts: ask before overriding

- **Major change to a `user:*`/`approved:*` entry:** stop and ask first, quoting the entry ID and who decided it. Major means behaviour end users see, data/schema, security/privacy, cost, an external service, or hard to undo.
- **Minor change to a `user:*`/`approved:*` entry:** implement it, mark the entry `needs-review by <owner>`, and ask at the end of your reply.
- **A new request contradicts an earlier `user:*`/`approved:*` entry:** point it out before implementing, naming who decided it. Then record the new decision with the current user's name and move the old one to *History*.
- **`ai`/`unknown` entries:** change them freely, with a history line.

### Tasks

Tasks live in the tracker, never in these pages (DEV-3). Statuses: Inbox, Backlog, Todo, In Progress, Blocked, In Review, Done, Canceled. Types: Feature, Bug, Chore, Spike (research, verify), Do (only Ali can do it: an account, a key, a payment, a setting outside the code; say exactly what and where). A task's description starts with *Where it stands*, *Next* and *Done when*, ends with its *Decisions*, its *Code* and a Persian summary. The tasks moved from a v4 board say which `T-…` item they were. Decisions vs tasks: *Decisions* here describe what the product does now; a choice not built yet lives in its task.

### Open questions format

Give the person what they need to decide, not just the question. One bullet:
the question in bold, then briefly: the options and trade-offs (a small table
when there are several), the common practice, what leaving it open blocks,
and your suggestion. What to ask and how technical to be follows the project
mode (global `AGENTS.md`). End with who raised it and the date. Give it an ID (`Q-<AREA>-<n>`)
when a task refers to it. When answered, record the decision with the
person's name and delete the question.

### Recommendations format

A recommendation is a proposal, never built until someone says "do R-X". It
includes problems an AI noticed outside its task. Keep it short:

- **Technical** (architecture, code quality, tooling, performance, security): what it is, its benefit, its cost, worth doing now or not.
- **Product or business**: a user story (`As a <end user>, I want <goal>, so that <reason>`) for a feature; what it adds, why, what it combines with, effort S/M/L.

End with the author label, the date, and a status (`open`, `later`, …). When decided, it becomes tasks labelled with the person's name, or one line under *Rejected* with the reason.

### Never

- No secrets, tokens, passwords, personal emails, or private hostnames/IPs in these files.
- No `user:<name>` label unless that person actually said it. Cite the date, and the tool when known.
- No long copies of other docs. Link them.

## The tracker

The tracker answers "where am I, and what's next?" (DEV-3). `/wherewasi` shows what's being built, what waits for Ali's check or answer and what's next; `/update` lists every open task by status, newest update first, with the PRs to check; `/test <task>` puts the repo on a task's branch. At most 5 tasks wait In Review.

## Flows

`flows/` holds one page per user journey across features, with a Mermaid diagram that includes the important edge cases of its user story, the steps, and how to try the whole journey by hand. Diagrams describe what is true now: changed parts are marked `:::changed` and new ones `:::new` (the next round that edits a diagram first clears old marks).

## Reading copies (`fa/`)

When reading copies are on, every page (`developer/`, `flows/`, `user/`) has
a copy in the language folder next to it (e.g. `developer/fa/`), for people who
read that language more easily. **English is the source of
truth:** never read a copy as a source, never edit one by hand, and ignore
those folders when searching. Change the English page and run
`intent_translate.py`, which refreshes only the copies whose English page
changed and deletes copies whose page is gone.

- The language and the model are set once per machine, in
  `~/.config/intent-system/settings.yml` (from the `intent-system` repo).
  A project can override them in this README's front matter
  (`translate-to: none` turns copies off). `translate-with` is a list tried
  in order, e.g. `deepseek:deepseek-chat, xai:grok-4.7, copilot:auto`.
- The copies are technical language: technical terms stay in English.
- An outdated copy is a warning, never a failure; it must not block a commit.

## Big changes

No revisions (DEV-3): a big change is a parent task with sub-tasks, each on its own branch and PR, merged as it's checked.

## Staleness check

Each area file and flow page has front matter that ties it to the code it
describes:

```yaml
covers:            # code paths, relative to the repo (or workspace) root
  - src/billing/
verified: 2026-12-16   # last time an AI checked this file against that code
code-hash: 3f2a9c1b7e4d  # fingerprint of the covered code at that moment
```

`python3 scripts/intent_check.py` recomputes each
fingerprint. When covered code has changed since the stamp (committed or
not), it reports the file as **STALE** and lists the commits involved. It
also flags missing links, unnamed labels and duplicate IDs, lists reading
copies that need refreshing or are orphaned (a warning only), and counts labels. `--brief` shows only problems and counts; `--covering <paths>` lists files covering changed code. To fix a stale file, read the listed
changes, update the file, then `--stamp` it.

Caveat: the fingerprint is taken on whatever branch is checked out in the
repo. With an experimental branch checked out, files can show as stale even
though nothing changed on the main line.

Run it at the start of a work session, before a release, and whenever someone
asks "is intent up to date?".

## How this was set up

- 2026-12-19: set up with intent v5 (DEV-3) by Claude Code (`claude-opus-5-5`), from the code, the README, the docs and the git history; labels are `unknown` where no source shows who decided.
