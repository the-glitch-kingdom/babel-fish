#!/usr/bin/env python3
"""
context-check.py — Babel Fish
Keeps the files Claude Code auto-loads at session start small and pointing at
things that exist (#20).

`CLAUDE.md` and every `.claude/rules/*.md` without `paths:` frontmatter load into
every session (a rule with `paths:` loads only once Claude touches a matching file). Past the
harness limit (150k chars) rules stop binding and nothing reports it; before
that, growth is one paragraph at a time and nobody sees the total. Three checks:

1. BUDGET    — total chars under --budget (default 40k, well under the limit).
               Path-scoped rules are listed but left out of the total. So are
               files loaded from outside the project (parent folders, ~/.claude):
               they differ per machine, so they are listed, never counted (#53).
               A file over 200 lines gets a WARN, never a FAIL.
2. POINTERS  — every `→ `path``, backticked `.documentation/…md` path and
               relative markdown link names a file that exists. hewtd link-checks
               only INSIDE `.documentation/`, so archiving or renaming a doc a
               rule points at breaks the pointer silently.
3. RULE LINES (--map-style only) — in a rules file every bullet is
               `- ALWAYS|NEVER <rule> — <why> → `doc``; in CLAUDE.md every
               bullet with a pointer is. Opt-in: it is one repo's convention, and
               this runs from the pre-commit hook of every babel-fish install.

Deliberately NOT part of generate.py: the hook runs generate.py only when code
is staged, `.claude/` is outside the watch set, and the hook discards its
errors — a failure there could never block a commit.

Usage:
    python context-check.py [--budget N] [--map-style] [--descriptive a.md,b.md]
                            [--warn-only] [--project-root PATH]
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.parent.parent

HARNESS_LIMIT = 150_000
DEFAULT_BUDGET = 40_000
# Anthropic's guidance: "target under 200 lines per CLAUDE.md file". A warning only.
LINE_WARN = 200
# Managed policy files, loaded for every user on the machine.
MANAGED = (Path("/etc/claude-code/CLAUDE.md"), Path("/Library/Application Support/ClaudeCode/CLAUDE.md"))
# Maps whose lines describe (tools, traps, vocabulary) rather than rule — exempt
# from the ALWAYS/NEVER form. project-vocabulary.md is babel-fish's own output.
DEFAULT_DESCRIPTIVE = {"operational-runbook.md", "project-vocabulary.md", "tool-registry.md"}

ARROW_RE = re.compile(r"→ `([^`\s*]+?\.md)(?:#[^`]*)?`")
DOC_PATH_RE = re.compile(r"`(\.documentation/[^`\s*]+?\.md)(?:#[^`]*)?`")
MD_LINK_RE = re.compile(r"\]\(([^)\s]+)\)")
FENCE_RE = re.compile(r"^```.*?^```", re.MULTILINE | re.DOTALL)
RULE_RE = re.compile(r"- (ALWAYS|NEVER)\b")
FRONTMATTER_RE = re.compile(r"\A---\r?\n(.*?)\r?\n---\r?\n", re.DOTALL)


def configure_paths(project_root: Path) -> None:
    """Read root. Nothing here writes, but match the sibling scripts (#18)."""
    global PROJECT_ROOT
    PROJECT_ROOT = project_root


def loaded() -> dict[str, str]:
    """-> {relpath: text} for every file Claude Code may auto-load, path-scoped rules included."""
    paths = [PROJECT_ROOT / n for n in ("CLAUDE.md", "CLAUDE.local.md", ".claude/CLAUDE.md")]
    paths += sorted((PROJECT_ROOT / ".claude" / "rules").rglob("*.md"))
    return {p.relative_to(PROJECT_ROOT).as_posix(): p.read_text(encoding="utf-8", errors="replace")
            for p in paths if p.is_file()}


def also_loaded(own: dict[str, str]) -> dict[str, str]:
    """-> {display path: text} Claude Code loads from outside the project at launch.

    CLAUDE.md and CLAUDE.local.md in every parent folder (the filesystem root is
    skipped), ~/.claude/CLAUDE.md, ~/.claude/rules/ without `paths:`, and the
    managed policy file. A file reachable twice (a symlink) is listed once.
    """
    seen = {(PROJECT_ROOT / k).resolve() for k in own}
    home = Path.home() / ".claude"
    # Claude Code's order, broadest first, so a file reached twice shows under its first name.
    try:
        user_rules = sorted((home / "rules").rglob("*.md"))
    except OSError:
        user_rules = []
    paths = [*MANAGED, home / "CLAUDE.md", *user_rules]
    paths += [d / n for d in reversed(PROJECT_ROOT.resolve().parents) if d != d.parent
              for n in ("CLAUDE.md", "CLAUDE.local.md")]
    out = {}
    for p in paths:
        # A file the project doesn't own must never block its commit: unreadable means skipped.
        try:
            if not p.is_file() or p.resolve() in seen:
                continue
            seen.add(p.resolve())
            text = p.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        if p.parent != home and home in p.parents and path_scoped(text):
            continue
        shown = p.as_posix().replace(Path.home().as_posix(), "~", 1)
        out[shown] = text
    return out


def path_scoped(text: str) -> bool:
    """A rule with `paths:` frontmatter loads only when Claude touches a matching file."""
    # shortcut: a `paths:` key counts even if the YAML around it is broken (Claude Code
    # then loads the rule at launch); parse it properly if a repo ever hits that.
    m = FRONTMATTER_RE.match(text)
    return bool(m and re.search(r"^paths:", m.group(1), re.MULTILINE))


def bullets(text: str) -> list[str]:
    return [ln for ln in text.split("\n") if ln.startswith("- ")]


def bad_rule_lines(text: str) -> list[str]:
    """-> bullets that are not `- ALWAYS|NEVER … → `path``."""
    return [ln for ln in bullets(text) if not RULE_RE.match(ln) or not ARROW_RE.search(ln)]


def unresolved(text: str, file_dir: Path) -> list[str]:
    """-> every pointer in `text` naming a path that does not exist.

    `→` pointers and backticked `.documentation/` paths are root-relative (that is
    how the map convention writes them); markdown links resolve relative to the file or
    to the root. Code fences are skipped — examples are not pointers.
    """
    text = FENCE_RE.sub("", text)
    missing = [p for p in set(ARROW_RE.findall(text)) | set(DOC_PATH_RE.findall(text))
               if not (PROJECT_ROOT / p).exists()]
    for link in MD_LINK_RE.findall(text):
        target = link.split("#", 1)[0]
        if not target or re.match(r"[a-z][a-z0-9+.-]*:", target, re.I):  # anchor-only, http:, mailto:
            continue
        target = target.lstrip("/")
        # File-relative is markdown; root-relative is how Claude reads a path, and
        # what the installer's own .claude/CLAUDE.md pointer uses. Either counts.
        if not ((file_dir / target).exists() or (PROJECT_ROOT / target).exists()):
            missing.append(link)
    return sorted(set(missing))


def run(budget: int, map_style: bool, descriptive: set[str]) -> int:
    """Print the report; return the number of failed checks."""
    fails = 0

    def check(name: str, ok: bool, detail: str = "") -> None:
        nonlocal fails
        print(f"  {'PASS' if ok else 'FAIL'}  {name}" + (f"  -- {detail}" if detail and not ok else ""))
        fails += not ok

    files = loaded()
    scoped = {k for k, t in files.items() if k.startswith(".claude/rules/") and path_scoped(t)}
    total = sum(len(t) for k, t in files.items() if k not in scoped)

    print("\nthe budget")
    check(f"auto-loaded context is under {budget:,} chars", total <= budget,
          f"{total:,} -- move detail into .documentation/ and leave one line pointing at it")
    ranked = sorted(files.items(), key=lambda kv: -len(kv[1]))
    for k, t in ranked:
        if k not in scoped:
            print(f"        {len(t):>7,}  {k}")
    print(f"        {total:>7,}  total ({total / HARNESS_LIMIT:.0%} of the {HARNESS_LIMIT:,} harness limit)")
    if scoped:
        print("      path-scoped -- load only with matching files, not in the total:")
        for k, t in ranked:
            if k in scoped:
                print(f"        {len(t):>7,}  {k}")
    outside = also_loaded(files)
    if outside:
        print("      also loaded from this machine -- not in the total (differs per machine):")
        for k, t in sorted(outside.items(), key=lambda kv: -len(kv[1])):
            print(f"        {len(t):>7,}  {k}")
        print(f"        {total + sum(map(len, outside.values())):>7,}  with the project's files")
    print("      not counted at all: plugin hook output, skill descriptions, MCP server instructions")
    for k, t in ranked:
        n = t.count("\n") + 1
        if k not in scoped and n > LINE_WARN:
            print(f"  WARN  {k}: {n} lines -- Anthropic suggests under {LINE_WARN} per file")

    print("\nevery pointer resolves")
    for k, t in files.items():
        miss = unresolved(t, (PROJECT_ROOT / k).parent)
        check(f"{k}: all pointers exist", not miss, ", ".join(miss[:3]))

    if map_style:
        print("\nrule lines are ALWAYS/NEVER, with a pointer")
        for k, t in files.items():
            if Path(k).name in descriptive:
                continue
            if k.startswith(".claude/rules/"):
                bad = bad_rule_lines(t)
                check(f"{k}: every bullet is ALWAYS|NEVER → doc", not bad, bad[0][:80] if bad else "")
            else:  # CLAUDE.md: tool lines may go unpointed; a pointed bullet is a rule
                bad = [ln for ln in bad_rule_lines(t) if "→" in ln]
                check(f"{k}: every pointed bullet is ALWAYS|NEVER", not bad, bad[0][:80] if bad else "")

    print(f"\n{'OK' if not fails else f'{fails} FAILED'}")
    return fails


def main() -> None:
    ap = argparse.ArgumentParser(description="Check the context Claude Code auto-loads (#20).")
    ap.add_argument("--budget", type=int, default=DEFAULT_BUDGET,
                    help=f"max total chars (default {DEFAULT_BUDGET:,}; harness limit {HARNESS_LIMIT:,})")
    ap.add_argument("--map-style", action="store_true",
                    help="also require rule bullets to be `- ALWAYS|NEVER … → `doc``")
    ap.add_argument("--descriptive", default=",".join(sorted(DEFAULT_DESCRIPTIVE)),
                    help="comma-separated filenames exempt from --map-style (default: %(default)s)")
    ap.add_argument("--warn-only", action="store_true", help="report, but always exit 0")
    ap.add_argument("--project-root", type=Path, default=None)
    args = ap.parse_args()
    if args.project_root:
        configure_paths(args.project_root.resolve())
    fails = run(args.budget, args.map_style, {n.strip() for n in args.descriptive.split(",") if n.strip()})
    sys.exit(1 if fails and not args.warn_only else 0)


if __name__ == "__main__":
    main()
