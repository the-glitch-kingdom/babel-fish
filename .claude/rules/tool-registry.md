# babel-fish — Tool Registry

> Loaded every session, so it holds pointers, not detail. Written once by babel-fish; yours to edit.

## Adding a tool

Every CLI, MCP server, SDK, credential or integration this repo uses gets one **pointer record**:
what it is for, the one trap that would mislead you (if any), and the doc with the detail (install,
version, auth, flags, examples).

```
- **`<tool>`**: <what it is for; the trap, if any>. → `<path to the doc>`
```

With hit-em-with-the-docs (a `.documentation/` folder), the doc goes in its domain folder (CLIs and
integrations usually `devops/`) and a trap is a fact under `.documentation/knowledge-base/facts/`
tagged `gotcha`; then run `hewtd maintain`. Otherwise use the repo's docs folder. Update the record
and its doc in the same change as the tool. NEVER write a secret here: name the variable, profile or
secret manager that holds it.

## Tools

- **`python3`** (3.11+): runs every project-map script; below 3.11 `structure-check.py` warns and passes. → `.documentation/troubleshooting/structure-check-failures.md`
- **`node`** + `@theglitchking/claude-plugin-runtime`: the `babel-fish` CLI (`init`, `update`, `status`); npm and plugin installs update differently. → `.documentation/knowledge-base/facts/update-and-status-differ-by-install-kind.md`
- **`npm`**: `npm test` runs all suites; publishing needs a token with 2FA bypass. → `.documentation/knowledge-base/facts/npm-publish-token-needs-2fa-bypass.md`
- **`hewtd`** (hit-em-with-the-docs): manages `.documentation/`; run `hewtd maintain` after adding or editing a doc. → `.documentation/README.md`
