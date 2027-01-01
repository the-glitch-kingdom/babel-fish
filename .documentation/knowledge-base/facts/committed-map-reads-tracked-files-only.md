---
title: A committed map file must be built from tracked files only
tier: fact
domains:
  - architecture
status: active
last_updated: 2027-01-01
id: committed-map-reads-tracked-files-only
confidence: high
last_verified: 2027-01-01
purpose: Why does a commit from a worktree or a fresh clone shrink the project map, or a commit carry words from my chats?
symptoms:
  - "a commit from a git worktree removes entries from sections/01-vocabulary.md, 03-environment.md or 10-tools-commands.md"
  - "glossary.json entry_count drops after a commit from another checkout"
  - "main is dirty after a session start: learned-vocabulary.json modified"
verify_command: |
  cd "$(git rev-parse --show-toplevel)" && python3 .claude/project-map/test_generate.py | grep -q 'ok   test_worktree_and_main_checkout_give_the_same_map'
provenance:
  - issues #31 and #52, reproduced and fixed 2027-01-01
sources:
  - .claude/project-map/generate.py
  - .claude/project-map/mine-sessions.py
  - .githooks/pre-commit
tags:
  - gotcha
  - project-map
  - git-hooks
invalidated_by:
  - the map stops being committed
---

# A committed map file must be built from tracked files only

## Claim
The pre-commit hook regenerates the map and stages it, so every input of a
committed map file reaches the commit. An input that exists in only one checkout
(an untracked file, the real `.env`, a skill symlinked into `node_modules`, the
vocabulary mined from that person's sessions) makes the same commit differ per
checkout: a worktree or fresh clone writes a smaller map, and mined words from
private chats get published.

## Instead
Read files through `repo_files()` or `tracked()` in `generate.py`, never by
globbing or `exists()` on the tree. Data that is per machine goes into a local,
gitignored output (sections 17 and 18), listed in `LOCAL_SECTIONS`, in the
installer's `LOCAL_FILES` and in the hook's `:!` excludes. Vocabulary and cursor
stay together in the main checkout (`main_checkout()`).

## How to verify
The verify command runs the regression test that generates the map in a main
checkout and in a linked worktree, with local-only inputs present, and compares
the committed files.
