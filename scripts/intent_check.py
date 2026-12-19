#!/usr/bin/env python3
"""Check a project's intent docs: stale, broken, reading copies out of date.

The intent docs live in docs/intent/:

    board.md     the work at a glance (v4; v5 projects use the tracker)
    developer/   rules, decisions, questions, recommendations (for AI tools)
    user/        concise, non-technical User Manual for end users
    flows/       user journeys with diagrams

docs/intent/ and each folder can hold a language folder (e.g. fa/) with
generated reading copies; this script never treats those as sources.

Pages that describe code declare it in their front matter, with a fingerprint
of that code taken when an AI tool last verified them:

    ---
    covers:
      - src/billing/
      - web/src/components/Checkout.tsx
    verified: 2026-10-07
    code-hash: 3f2a9c1b7e4d
    ---

`covers` paths are relative to ROOT (the repository root, or the workspace
folder that holds several repos). The fingerprint is a SHA-256 over the path
and content of every tracked or untracked-but-not-ignored file under those
paths, so committing code that was already described does not make a page
stale: only changing the code does. Paths inside a nested git repo are listed
by that repo; paths outside any git repo are walked on disk.

Reading copies: the settings come from ~/.config/intent-system/settings.yml
(installed from the intent-system repo); a project can override them in the
front matter of developer/README.md, and the environment variables
INTENT_TRANSLATE_TO / INTENT_TRANSLATE_WITH override both. With
`translate-to: fa`, every English page should have a copy at
<folder>/fa/<same path> whose `source-hash` matches the English page.
Missing or outdated copies are warnings, never failures: English is the
source of truth. intent_translate.py refreshes them.

Configure ROOT and INTENT_DIR below when copying this script into a project,
or pass --root / --intent-dir.

Usage:
    python3 scripts/intent_check.py                 # full report
    python3 scripts/intent_check.py --brief         # problems and counts only
    python3 scripts/intent_check.py --todos         # open TODOs by revision and phase
    python3 scripts/intent_check.py --opens [TOPIC] # everything open, by topic
    python3 scripts/intent_check.py --stamp billing.md flows/checkout.md
    python3 scripts/intent_check.py --covering src/billing/api.py  # pages that describe this code
    python3 scripts/intent_check.py --next-id T-LEX     # the next free ID with this prefix

Stamp a page only after reading the covered code changes and updating the
page. Exit code is 1 when any page is stale, unstamped, broken, has a
`user`/`approved` label without a person's name, or defines an ID that another
page also defines, so it can run in CI or a git hook.

Standard library only, Python 3.8+.
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import os
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

# --- configure when copying into a project ---------------------------------
ROOT = Path(__file__).resolve().parents[1]  # folder that `covers:` paths are relative to
INTENT_DIR = ROOT / "docs" / "intent"
# ---------------------------------------------------------------------------

DEVELOPER, USER, FLOWS = "developer", "user", "flows"
LAYERS = (DEVELOPER, USER, FLOWS)
BOARD = "board.md"  # at the root of docs/intent/
SETTINGS_FILE = Path.home() / ".config" / "intent-system" / "settings.yml"
SECRET_FILES = (
    Path.home() / ".config" / "intent-system" / "secrets.env",
    Path.home() / ".claude" / "intent-system" / "secrets.env",
)
SETTING_KEYS = ("translate-to", "translate-with")
COPY_DIR_RE = re.compile(r"^[a-z]{2}(?:-[A-Za-z]{2,4})?$")  # fa/, pt-BR/: reading copies

LINK_RE = re.compile(r"\]\(([^)\s]+)\)")
FENCE_RE = re.compile(r"^(```|~~~).*?^\1", re.S | re.M)
INLINE_CODE_RE = re.compile(r"`[^`\n]*`")
UNNAMED_LABEL_RE = re.compile(r"`(?:user|approved)`")  # must be `user:<name>` / `approved:<name>`
LABEL_RE = re.compile(r"`(user|approved|ai)(?::[^`\s]+)?`|`unknown`")
# An entry *defines* an ID when the ID opens a bullet, a TODO checkbox or a heading.
ID_DEF_RE = re.compile(
    r"^\s*(?:- (?:\[[ xX]\] )?\*\*|#{2,4} )([A-Z][A-Z0-9]*(?:-[A-Z0-9]+)*-\d+) ·", re.M
)
TODO_RE = re.compile(r"^(\s*)- \[ \] \*\*(T-[A-Z0-9-]+?-\d+) · (.+?)\*\*")
BACKLOG_RE = re.compile(r"^- \*\*(B-\d+) · (.+?)\*\*")
QUESTION_RE = re.compile(r"^- \*\*(?:(Q-[A-Z0-9-]+?-\d+) · )?(.+?)\*\*")
REC_RE = re.compile(r"^### (R-[A-Z0-9-]+?-\d+) · (.+)$")
ENTRY_RE = re.compile(r"^- \*\*([A-Z][A-Z0-9]*(?:-[A-Z0-9]+)*-\d+[a-z]?) · (.+?)(?:\*\*|$)")
ID_REF_RE = re.compile(r"\b([A-Z][A-Z0-9]*(?:-[A-Z]+)*-\d+)\b")
REVISION_TAG_RE = re.compile(r"`(revision-[a-z]{3}-\d{2})`")
PHASE_TAG_RE = re.compile(r"`phase-(\d+)`")
SKIP_DIRS = {
    ".git",
    "node_modules",
    ".venv",
    "venv",
    "__pycache__",
    ".ruff_cache",
    ".mypy_cache",
    ".pytest_cache",
    ".next",
    "dist",
    "build",
    ".idea",
}
SKIP_FILES = {".DS_Store"}
MAX_LOG_LINES = 8


# --- front matter and settings ------------------------------------------------


def read_front_matter(text: str) -> tuple[dict, list[str], int]:
    """Return (scalar keys, `covers` list, index of the closing '---' line)."""
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return {}, [], -1
    meta: dict[str, str] = {}
    covers: list[str] = []
    current_key = ""
    for i, line in enumerate(lines[1:], start=1):
        stripped = line.strip()
        if stripped == "---":
            return meta, covers, i
        if stripped.startswith("- "):
            if current_key == "covers":
                covers.append(stripped[2:].strip())
        elif ":" in stripped:
            key, value = stripped.split(":", 1)
            current_key = key.strip()
            meta[current_key] = value.strip()
    return {}, [], -1


def write_front_matter(path: Path, values: dict[str, str]) -> bool:
    """Set scalar keys in a file's front matter (creating it if missing)."""
    lines = path.read_text(encoding="utf-8").splitlines()
    _meta, _covers, end = read_front_matter("\n".join(lines))
    if end < 0:
        head, body = [], lines
    else:
        head, body = lines[1:end], lines[end + 1 :]
    head = [line for line in head if line.split(":", 1)[0].strip() not in values]
    head += [f"{key}: {value}" for key, value in values.items()]
    path.write_text("\n".join(["---", *head, "---", *body]) + "\n", encoding="utf-8")
    return end >= 0


def read_settings(path: Path) -> dict[str, str]:
    """`key: value` lines of a settings file; comments and blank lines are skipped."""
    out: dict[str, str] = {}
    if not path.is_file():
        return out
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#") and ":" in line:
            key, value = line.split(":", 1)
            out[key.strip()] = value.strip()
    return out


def secret_env(*names: str) -> str:
    """Read a secret value from the environment or intent-system secrets.env files."""
    for name in names:
        val = os.environ.get(name, "").strip()
        if val:
            return val
    for path in SECRET_FILES:
        if path.is_file():
            for raw in path.read_text(encoding="utf-8").splitlines():
                line = raw.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                k, _, v = line.partition("=")
                if k.strip().removeprefix("export").strip() in names:
                    val = v.strip().strip("'\"")
                    if val:
                        return val
    return ""


def settings() -> dict[str, str]:
    """Translation settings: the global file, then the project's override, then the environment."""
    merged = {k: v for k, v in read_settings(SETTINGS_FILE).items() if k in SETTING_KEYS}
    readme = INTENT_DIR / DEVELOPER / "README.md"
    if readme.is_file():
        meta, _covers, _end = read_front_matter(readme.read_text(encoding="utf-8"))
        merged.update({k: meta[k] for k in SETTING_KEYS if k in meta})
    for key in SETTING_KEYS:
        value = os.environ.get("INTENT_" + key.upper().replace("-", "_"))
        if value is not None:
            merged[key] = value
    return merged


def translation_language() -> str:
    """The reading-copy language code, or "" when copies are off."""
    lang = settings().get("translate-to", "").strip()
    return "" if lang.lower() in ("", "none", "off") else lang


def translators() -> list[str]:
    """The translators to try, in order (`translate-with` is a comma-separated list)."""
    return [t.strip() for t in settings().get("translate-with", "").split(",") if t.strip()]


# --- where pages live ---------------------------------------------------------


def under(path: Path, folder: Path) -> bool:
    try:
        path.relative_to(folder)
        return True
    except ValueError:
        return False


def layer_of(path: Path) -> str:
    """ "developer" or "flows" for a page inside those folders, else ""."""
    resolved = path.resolve()
    for layer in LAYERS:
        if under(resolved, (INTENT_DIR / layer).resolve()):
            return layer
    return ""


def is_copy(path: Path) -> bool:
    """True for a generated reading copy: a page inside a language folder such as fa/."""
    layer = layer_of(path)
    if not layer:
        return bool(COPY_DIR_RE.match(path.parent.name))
    rel = path.resolve().relative_to((INTENT_DIR / layer).resolve())
    return len(rel.parts) > 1 and bool(COPY_DIR_RE.match(rel.parts[0]))


def root_pages() -> list[Path]:
    """English pages at the root of docs/intent/ (board.md)."""
    return sorted(INTENT_DIR.glob("*.md")) if INTENT_DIR.is_dir() else []


def is_english_page(path: Path) -> bool:
    """A source page (in developer/, flows/ or the root), not a reading copy."""
    resolved = path.resolve()
    at_root = resolved.parent == INTENT_DIR.resolve()
    return (
        resolved.suffix == ".md" and not is_copy(resolved) and bool(layer_of(resolved) or at_root)
    )


def pages(*layers: str) -> list[Path]:
    """English pages of the given folders; with none given, every page, board.md included."""
    out: list[Path] = [] if layers else root_pages()
    for layer in layers or LAYERS:
        folder = INTENT_DIR / layer
        if folder.is_dir():
            out += [p for p in folder.rglob("*.md") if not is_copy(p)]
    return sorted(out)


def copy_path(page: Path, lang: str) -> Path:
    """Where the reading copy of an English page lives: <folder>/<lang>/<same path>."""
    layer = layer_of(page)
    if not layer:
        return page.parent / lang / page.name
    base = (INTENT_DIR / layer).resolve()
    return base / lang / page.resolve().relative_to(base)


def shown(path: Path) -> str:
    resolved = path.resolve()
    for folder in (INTENT_DIR.resolve(), ROOT.resolve()):
        if under(resolved, folder):
            return resolved.relative_to(folder).as_posix()
    return str(path)


# --- fingerprints -------------------------------------------------------------


def run_git(repo: Path, *args: str) -> str:
    result = subprocess.run(
        ["git", "-C", str(repo), *args], capture_output=True, text=True, check=False
    )
    return result.stdout


def git_repo_of(path: Path) -> Path | None:
    """The nearest folder at or above `path` that is a git repo (or None)."""
    probe = path
    while not probe.exists() and probe != probe.parent:
        probe = probe.parent
    if probe.is_file():
        probe = probe.parent
    for folder in (probe, *probe.parents):
        if (folder / ".git").exists():
            return folder
    return None


def covered_files(cover: str) -> list[Path]:
    """Absolute paths of the files a `covers:` entry describes, sorted."""
    target = (ROOT / cover).resolve()
    repo = git_repo_of(target)
    files: set[Path] = set()
    if repo is not None:
        rel = os.path.relpath(target, repo)
        listed = run_git(
            repo, "ls-files", "-z", "--cached", "--others", "--exclude-standard", "--", rel
        )
        # Directories here are submodule pointers (gitlinks): their own repo covers them.
        files = {repo / f for f in listed.split("\0") if f and not (repo / f).is_dir()}
    elif target.is_file():
        files = {target}
    elif target.is_dir():
        for dirpath, dirnames, filenames in os.walk(target):
            dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
            files.update(Path(dirpath) / f for f in filenames if f not in SKIP_FILES)
    # Never fingerprint the docs themselves, or stamping would change the stamp.
    docs = INTENT_DIR.resolve()
    return sorted(f for f in files if not under(f.resolve(), docs))


def code_hash(covers: list[str]) -> str:
    digest = hashlib.sha256()
    root = ROOT.resolve()
    for cover in covers:
        for path in covered_files(cover):
            digest.update(f"{Path(os.path.relpath(path, root)).as_posix()}\0".encode())
            try:
                digest.update(path.read_bytes())
            except OSError:  # listed by git but deleted in the working tree
                digest.update(b"<deleted>")
    return digest.hexdigest()[:12]


def text_hash(path: Path) -> str:
    """Fingerprint of an English page, used to tell whether its reading copy is current."""
    return hashlib.sha256(path.read_bytes()).hexdigest()[:12]


def changes_since(covers: list[str], verified: str) -> list[str]:
    """Human hints: commits and uncommitted files touching covered paths."""
    hints: list[str] = []
    for cover in covers:
        target = (ROOT / cover).resolve()
        repo = git_repo_of(target)
        if repo is None:
            hints.append(
                f"{cover}: not in a git repo, so changes can't be listed; compare by reading"
            )
            continue
        rel = os.path.relpath(target, repo)
        log = run_git(
            repo, "log", f"--since={verified}", "--date=short", "--format=%h %ad %s", "--", rel
        )
        commits = [line for line in log.splitlines() if line]
        dirty = [
            line for line in run_git(repo, "status", "--porcelain", "--", rel).splitlines() if line
        ]
        if commits or dirty:
            hints.append(
                f"{cover}: {len(commits)} commit(s) since {verified}, {len(dirty)} uncommitted"
            )
            hints.extend(f"    {c}" for c in commits[:MAX_LOG_LINES])
    return hints


# --- content checks -------------------------------------------------------------


def without_code(text: str) -> str:
    """Drop fenced blocks and inline code, so examples aren't checked as real content."""
    return INLINE_CODE_RE.sub("", FENCE_RE.sub("", text))


def broken_links(path: Path, text: str) -> list[str]:
    missing = []
    for target in LINK_RE.findall(without_code(text)):
        if target.startswith(("http://", "https://", "mailto:", "#")):
            continue
        local = target.split("#", 1)[0]
        if local and not (path.parent / local).exists():
            missing.append(target)
    return missing


def defined_ids(text: str) -> list[str]:
    return ID_DEF_RE.findall(FENCE_RE.sub("", text))


def translation_status(english: list[Path], lang: str) -> list[tuple[Path, str]]:
    """(page, "missing" | "outdated") for every English page whose copy needs refreshing."""
    out = []
    for page in english:
        copy = copy_path(page, lang)
        if not copy.is_file():
            out.append((page, "missing"))
            continue
        meta, _covers, _end = read_front_matter(copy.read_text(encoding="utf-8"))
        if meta.get("source-hash") != text_hash(page):
            out.append((page, "outdated"))
    return out


def orphan_copies(lang: str) -> list[Path]:
    """Reading copies whose English page no longer exists (moved or deleted)."""
    english = {p.resolve() for p in pages()}
    out = []
    for base in [*(INTENT_DIR / layer for layer in LAYERS), INTENT_DIR]:
        folder = base / lang
        if folder.is_dir():
            found = folder.glob("*.md") if base == INTENT_DIR else folder.rglob("*.md")
            for copy in found:
                if (base / copy.relative_to(folder)).resolve() not in english:
                    out.append(copy)
    return sorted(out)


# --- stamp -------------------------------------------------------------------


def resolve_doc(name: str) -> list[Path]:
    """Pages matching a name as the report prints it ("manager/README.md") or a bare file name."""
    given = Path(name)
    for candidate in (given, INTENT_DIR / name):
        if candidate.is_file():
            return [candidate.resolve()]
    in_layers = [INTENT_DIR / layer / name for layer in LAYERS]
    found = [c.resolve() for c in in_layers if c.is_file()]
    return found or [p.resolve() for p in pages() if p.name == given.name]


def stamp(names: list[str]) -> int:
    today = dt.date.today().isoformat()
    status = 0
    for name in names:
        found = resolve_doc(name)
        if len(found) != 1:
            options = ", ".join(shown(p) for p in found)
            print(
                f"skip    {name}: "
                + (f"matches {options}; write the folder too" if found else "file not found")
            )
            status = 1
            continue
        path = found[0]
        _meta, covers, end = read_front_matter(path.read_text(encoding="utf-8"))
        if end < 0:
            print(f"skip    {name}: no front matter")
            continue
        write_front_matter(path, {"verified": today, "code-hash": code_hash(covers)})
        print(f"stamped {shown(path)} ({today})")
    return status


# --- report --------------------------------------------------------------------


def section(text: str, heading: str) -> str:
    """The body of the `## <heading>` section (up to the next `## `), or ""."""
    match = re.search(rf"^## {re.escape(heading)}[^\n]*\n(.*?)(?=^## |\Z)", text, re.M | re.S)
    return match.group(1) if match else ""


def file_problems(
    path: Path, text: str, owners: dict[str, list[Path]], is_developer: bool
) -> tuple[str, list[str]]:
    meta, covers, end = read_front_matter(text)
    statuses: list[str] = []
    notes: list[str] = []
    if end >= 0:
        if not meta.get("code-hash"):
            statuses.append("UNSTAMPED")
        elif code_hash(covers) != meta["code-hash"]:
            statuses.append("STALE")
            hints = changes_since(covers, meta.get("verified", "1970-01-01"))
            notes += hints or ["covered code differs (e.g. another branch is checked out)"]
    missing_covers = [c for c in covers if not (ROOT / c).exists()]
    links = broken_links(path, text)
    unknown: list[str] = []
    if path.name == BOARD:  # what an in-progress item points to must exist
        refs = ID_REF_RE.findall(FENCE_RE.sub("", section(text, "In progress")))
        unknown = sorted({i for i in refs if i not in owners})
    if missing_covers or links or unknown:
        statuses.append("BROKEN")
        notes += [f"covers path not found: {c}" for c in missing_covers]
        notes += [f"link target not found: {t}" for t in links]
        if unknown:
            notes.append(f"In progress names IDs nobody defines: {', '.join(unknown[:8])}")
    if is_developer and (end >= 0 or path.name == BOARD):  # the rules (README) quote examples
        unnamed = len(UNNAMED_LABEL_RE.findall(text))
        if unnamed:
            statuses.append("LABELS")
            notes.append(
                f"{unnamed} label(s) without a name; write `user:<name>` / `approved:<name>`"
            )
        dups = sorted({i for i in defined_ids(text) if len(owners[i]) > 1})
        if dups:
            statuses.append("DUPID")
            for entry_id in dups:
                where = ", ".join(sorted({shown(p) for p in owners[entry_id]}))
                notes.append(f"{entry_id} is defined more than once ({where}); IDs must be unique")
    if layer_of(path) == USER:
        body = "\n".join(text.splitlines()[end + 1 :]) if end >= 0 else text
        words = FENCE_RE.sub("", body).split()
        if len(words) > 800:
            statuses.append("LONG")
            notes.append(
                f"{len(words)} words (over 800); keep user manual pages short and straightforward"
            )
        elif len(words) > 450:
            notes.append("over 450 words; keep user manual pages short and straightforward")
    return "+".join(statuses) or "ok", notes


def counts(texts: dict[Path, str]) -> tuple[Counter, int]:
    """Label mentions by kind, and `needs-review` marks, in developer pages with front matter."""
    labels: Counter = Counter()
    review = 0
    for text in texts.values():
        if read_front_matter(text)[2] < 0:  # the rules, the board and plans quote labels
            continue
        body = FENCE_RE.sub("", text)
        for match in LABEL_RE.finditer(body):
            labels[match.group(1) or "unknown"] += 1
        review += body.count("needs-review")
    return labels, review


def topic_of(path: Path, text: str) -> str:
    """A page's topic: its title without the part in parentheses ("Saving words")."""
    match = re.search(r"^# (.+)$", text, re.M)
    title = match.group(1) if match else path.stem.replace("-", " ").capitalize()
    return re.sub(r"\s*\(.*$", "", title).strip()


def item_block(lines: list[str], i: int) -> str:
    """An item's first line plus its wrapped continuation (not its sub-bullets)."""
    block = [lines[i]]
    for nxt in lines[i + 1 :]:
        if not nxt.strip() or re.match(r"^\s*(- |#)", nxt):
            break
        block.append(nxt)
    return " ".join(block)


def entry_block(lines: list[str], i: int) -> str:
    """An entry with its indented sub-lines (history, notes), up to the next entry."""
    block = [lines[i]]
    for nxt in lines[i + 1 :]:
        if not nxt.strip() or not nxt.startswith((" ", "\t")):
            break
        block.append(nxt)
    return "\n".join(block)


def plain(text: str) -> str:
    """A title as it reads: link targets and bold marks dropped."""
    return re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text).replace("**", "")


def open_todos(texts: dict[Path, str]) -> list[dict]:
    """Open TODO items with status, topic, revision and phase (the board, plus any left in pages)."""
    items = []
    for path, text in texts.items():
        lines = FENCE_RE.sub("", text).splitlines()
        part, topic = "", topic_of(path, text)
        for i, line in enumerate(lines):
            if line.startswith("## "):
                part = line[3:].strip()
            elif line.startswith("### ") and path.name == BOARD:
                topic = line[4:].strip()
            match = TODO_RE.match(line)
            if not match:
                continue
            joined = item_block(lines, i)
            revision = REVISION_TAG_RE.search(joined)
            phase = PHASE_TAG_RE.search(joined)
            in_progress = path.name == BOARD and part.lower().startswith("in progress")
            items.append(
                {
                    "id": match.group(2),
                    "title": match.group(3).rstrip("."),
                    "file": shown(path),
                    "status": "in progress" if in_progress else "to do",
                    "topic": "In progress" if in_progress else topic,
                    "revision": revision.group(1) if revision else "",
                    "phase": int(phase.group(1)) if phase else -1,
                }
            )
    return items


def natural(item_id: str) -> list:
    return [int(p) if p.isdigit() else p for p in re.split(r"(\d+)", item_id)]


def print_todos(texts: dict[Path, str], only: str = "") -> None:
    items = open_todos(texts)
    groups: dict[tuple[str, int], list[dict]] = {}
    for item in items:
        groups.setdefault((item["revision"], item["phase"]), []).append(item)
    for revision, phase in sorted(groups, key=lambda k: (k[0] == "", k[0], k[1])):
        group = groups[(revision, phase)]
        heading = (
            f"{revision} phase-{phase}" if revision and phase >= 0 else (revision or "no revision")
        )
        if only and only not in heading:
            continue
        print(f"\n{heading} — {len(group)} open")
        for item in sorted(group, key=lambda x: natural(x["id"])):
            mark = "▶" if item["status"] == "in progress" else " "
            print(f"{mark} {item['id']:<10} {plain(item['title'])[:90]}  ({item['topic']})")


def open_points(texts: dict[Path, str]) -> list[dict]:
    """Everything still open: in progress, backlog, to do, questions, recommendations, reviews."""
    points = [
        {"topic": t["topic"], "kind": t["status"], "id": t["id"], "title": t["title"]}
        for t in open_todos(texts)
    ]
    for path, text in texts.items():
        clean = FENCE_RE.sub("", text)
        if path.name == BOARD:
            for line in section(clean, "Backlog").splitlines():
                match = BACKLOG_RE.match(line)
                if match:
                    points.append(
                        {
                            "topic": "Backlog",
                            "kind": "backlog",
                            "id": match.group(1),
                            "title": match.group(2),
                        }
                    )
            continue
        if read_front_matter(text)[2] < 0:  # the rules, plans
            continue
        topic = topic_of(path, text)
        for line in section(clean, "Open questions").splitlines():
            match = QUESTION_RE.match(line)
            if match:
                points.append(
                    {
                        "topic": topic,
                        "kind": "question",
                        "id": match.group(1) or "",
                        "title": match.group(2),
                    }
                )
        recs = section(clean, "Recommendations")
        recs = re.split(r"^### Rejected", recs, flags=re.M)[0]
        for chunk in re.split(r"(?=^### R-)", recs, flags=re.M):
            match = REC_RE.match(chunk.strip().splitlines()[0]) if chunk.strip() else None
            if not match:
                continue
            if re.search(r"accepted by|→ T-|\brejected\b", chunk, re.I) and "· open" not in chunk:
                continue
            kind = "recommendation" + (" (later)" if "· later" in chunk else "")
            points.append(
                {"topic": topic, "kind": kind, "id": match.group(1), "title": match.group(2)}
            )
        lines = clean.splitlines()
        for i, line in enumerate(lines):
            match = ENTRY_RE.match(line)
            if match and "needs-review" in without_code(entry_block(lines, i)):
                title = re.sub(r"\*\*", "", match.group(2)).strip()
                points.append(
                    {"topic": topic, "kind": "needs review", "id": match.group(1), "title": title}
                )
    return points


KIND_ORDER = [
    "in progress",
    "backlog",
    "to do",
    "question",
    "needs review",
    "recommendation",
    "recommendation (later)",
]


def print_opens(texts: dict[Path, str], only: str = "") -> None:
    points = open_points(texts)
    if only:
        points = [p for p in points if only.lower() in f"{p['topic']} {p['kind']}".lower()]
    groups: dict[str, list[dict]] = {}
    for point in points:
        groups.setdefault(point["topic"], []).append(point)
    first = {"In progress": 0, "Backlog": 1}
    totals = Counter(p["kind"] for p in points)
    print("open: " + ", ".join(f"{totals[k]} {k}" for k in KIND_ORDER if totals[k]))
    for topic in sorted(groups, key=lambda g: (first.get(g, 2), g)):
        group = sorted(groups[topic], key=lambda p: (KIND_ORDER.index(p["kind"]), natural(p["id"])))
        kinds = Counter(p["kind"] for p in group)
        print(f"\n{topic} — " + ", ".join(f"{kinds[k]} {k}" for k in KIND_ORDER if kinds[k]))
        for p in group:
            print(f"  {p['kind']:<14} {p['id']:<10} {plain(p['title'])[:90]}")


def work_texts() -> dict[Path, str]:
    """The pages that hold work and decisions: board.md and developer/."""
    board = INTENT_DIR / BOARD
    paths = ([board] if board.is_file() else []) + pages(DEVELOPER)
    return {p: p.read_text(encoding="utf-8") for p in paths}


def check(brief: bool) -> int:
    if not (INTENT_DIR / DEVELOPER).is_dir():
        print(f"intent check: {INTENT_DIR / DEVELOPER} not found (set INTENT_DIR or --intent-dir)")
        return 1
    texts = work_texts()
    others = [p for p in pages() if p not in texts]
    owners: dict[str, list[Path]] = {}
    for path, text in texts.items():
        for entry_id in defined_ids(text):
            owners.setdefault(entry_id, []).append(path)

    problems = 0
    print(f"intent check: {len(texts)} board and developer pages, {len(others)} other pages")
    for path in [*texts, *others]:
        text = texts.get(path) or path.read_text(encoding="utf-8")
        status, notes = file_problems(path, text, owners, is_developer=path in texts)
        problems += status != "ok"
        if brief and status == "ok":
            continue
        meta, _covers, _end = read_front_matter(text)
        verified = f" (verified {meta['verified']})" if meta.get("verified") else ""
        print(f"  {status:<9} {shown(path)}{verified}")
        for note in notes:
            print(f"            {note}")

    lang = translation_language()
    if lang:
        stale = translation_status([*texts, *others], lang)
        orphans = orphan_copies(lang)
        if stale or orphans:
            print(
                f"reading copies ({lang}): {len(stale)} to refresh, {len(orphans)} orphaned; "
                f"warning only (run intent_translate.py; translators: "
                f"{', '.join(translators()) or 'not set'})"
            )
            for page, problem in stale:
                print(f"  {problem:<9} {shown(page)}")
            for copy in orphans:
                print(f"  orphaned  {shown(copy)} (its English page is gone)")
        else:
            print(f"reading copies ({lang}): all current")

    labels, review = counts(texts)
    todos = open_todos(texts)
    status_count = Counter(t["status"] for t in todos)
    print(
        "labels: "
        + ", ".join(f"{k} {labels.get(k, 0)}" for k in ("user", "approved", "ai", "unknown"))
        + f"; needs-review {review}"
    )
    print(f"open TODOs: {status_count['in progress']} in progress, {status_count['to do']} to do")
    if brief and not problems:
        print("all docs current")
    return 1 if problems else 0


# --- lookups -------------------------------------------------------------------


def print_covering(paths: list[str]) -> int:
    """Print the pages whose `covers:` include each given file or folder (relative to ROOT or cwd)."""
    targets = []
    for given in paths:
        path = Path(given)
        if not path.is_absolute():
            path = path if path.exists() else ROOT / given
        targets.append(path.resolve())
    found = False
    for page in pages():
        _meta, covers, _end = read_front_matter(page.read_text(encoding="utf-8"))
        hits = []
        for cover in covers:
            folder = (ROOT / cover).resolve()
            if any(under(t, folder) or under(folder, t) for t in targets):
                hits.append(cover)
        if hits:
            found = True
            print(f"{shown(page)}  ({', '.join(hits)})")
    if not found:
        print("no page covers these paths")
    return 0


def next_id(prefix: str) -> int:
    """Print <prefix>-<n> with n one above the highest number any page uses for that prefix."""
    prefix = prefix.rstrip("-")
    number_re = re.compile(rf"\b{re.escape(prefix)}-(\d+)\b")
    texts = [p.read_text(encoding="utf-8") for p in pages()]
    numbers = [int(n) for text in texts for n in number_re.findall(text)]
    print(f"{prefix}-{max(numbers, default=0) + 1}")
    return 0


def configure(root: Path | None, intent_dir: Path | None) -> None:
    """Point the module at another project (used by --root / --intent-dir, here and in intent_translate.py)."""
    global ROOT, INTENT_DIR
    if root:
        ROOT = root.resolve()
        INTENT_DIR = ROOT / "docs" / "intent"
    if intent_dir:
        INTENT_DIR = intent_dir.resolve()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--stamp", nargs="+", metavar="FILE", help="re-stamp these pages")
    parser.add_argument("--brief", action="store_true", help="show only problems and counts")
    parser.add_argument(
        "--todos",
        nargs="?",
        const="",
        metavar="FILTER",
        help="list open TODOs by revision and phase (optional filter, e.g. phase-1)",
    )
    parser.add_argument(
        "--opens",
        nargs="?",
        const="",
        metavar="FILTER",
        help="list everything open by topic (optional filter: a topic or a kind, e.g. lexicon)",
    )
    parser.add_argument(
        "--root", type=Path, help=f"folder `covers:` paths are relative to (default {ROOT})"
    )
    parser.add_argument(
        "--intent-dir", type=Path, help=f"the docs/intent folder (default {INTENT_DIR})"
    )
    parser.add_argument(
        "--covering",
        nargs="+",
        metavar="PATH",
        help="list the pages whose `covers:` include these files or folders",
    )
    parser.add_argument(
        "--next-id", metavar="PREFIX", help="print the next free ID for a prefix, e.g. T-LEX or B"
    )
    args = parser.parse_args()
    configure(args.root, args.intent_dir)
    if args.covering:
        return print_covering(args.covering)
    if args.next_id:
        return next_id(args.next_id)
    if args.stamp:
        return stamp(args.stamp)
    if args.todos is not None:
        print_todos(work_texts(), args.todos)
        return 0
    if args.opens is not None:
        print_opens(work_texts(), args.opens)
        return 0
    return check(args.brief)


if __name__ == "__main__":
    sys.exit(main())
