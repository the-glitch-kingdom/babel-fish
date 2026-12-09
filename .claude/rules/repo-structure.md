# babel-fish — Repo Structure

> Written once by babel-fish; yours to edit.

1. **Decide where a file belongs before creating it.** `.claude/structure.toml`, if present, is the
   approved layout, enforced at commit and in CI; change it first to add, move or retire a folder
   (the `structure-bootstrap` skill).
2. **No manifest?** When a change adds a top-level folder or a new kind of file (app, service,
   compose, env, deploy), suggest one: `python .claude/project-map/structure-check.py --detect`, then
   `structure-bootstrap`. Ask before creating it.
3. **Until then, keep the existing layout**, and put what has no place in the default: `src/`
   (monorepo: `apps/<name>/`, `packages/<name>/`), `tests/`, `scripts/`, `migrations/`,
   `infra/compose/`, `infra/docker/<service>/`, `infra/deploy/`, `.github/`. Env files go where the
   secrets rule puts them.
4. **NEVER add a catch-all folder** (`utils/`, `misc/`, `new/`, `temp/`, `old/`); name it for what it holds.
