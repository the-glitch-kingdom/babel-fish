---
title: A path-scoped rule does not load when a shell command edits the file
tier: fact
domains:
  - standards
status: active
last_updated: 2027-01-01
id: path-scoped-rules-skip-shell-edits
confidence: high
last_verified: 2027-01-01
purpose: Why did Claude change a CI workflow or test without following the CI or test rule?
symptoms:
  - "a file was changed with sed -i or a heredoc and the matching .claude/rules file was never applied"
verify_command: |
  cd "$(git rev-parse --show-toplevel)" && grep -q 'Before changing CI or tests' .claude/templates/git-workflow.md.template
provenance:
  - issue #53; Claude Code memory docs, https://code.claude.com/docs/en/memory, read 2027-01-01
sources:
  - .claude/templates/git-workflow.md.template
  - .claude/templates/ci-pipelines.md.template
  - .claude/templates/test-strategy.md.template
tags:
  - gotcha
  - rules
invalidated_by:
  - Claude Code starts loading path-scoped rules for shell edits
---

# A path-scoped rule does not load when a shell command edits the file

## Claim
A `.claude/rules/*.md` file with `paths:` frontmatter loads when Claude uses
Read, Write or Edit on a matching file, or reads one with `cat` or `head`. When a
shell command such as `sed -i` changes the file, the rule does not load, so its
instructions never apply to that change.

## Instead
Keep a one-line pointer in a rule that loads every session. babel-fish's
`git-workflow.md` rule 7 tells Claude to read the CI and test rules before
changing CI or tests. Name the rules in words, not as a `→` pointer: the
installer may skip those files, and context-check would then block on a
dangling pointer.

## How to verify
The verify command checks that the git-workflow template still carries the
pointer. The loading behaviour itself is Claude Code's and is documented, not
testable here.
