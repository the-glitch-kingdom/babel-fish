# babel-fish — Git Workflow

> Written once by babel-fish; yours to edit.

1. **Start every change, however small, on a new branch from an up-to-date `main`**
   (and sync at session start): `git checkout main && git fetch origin main && git merge --ff-only origin/main`,
   then `git checkout -b <type>/<short-description> main` (`feat/`, `fix/`, `docs/`,
   `chore/`). Never branch from a feature branch unless the user asks.
2. **Branch → commit → push → PR → report the link → stop and wait.** NEVER push or
   merge to `main`, or merge your own PR, without explicit permission: "commit" or
   "open a PR" is not permission to merge.
3. **NEVER bypass hooks** (`--no-verify`, `-n`) unless the user authorizes that commit. Fix the
   violation, or ask about debt that predates your change.
4. **NEVER force-push a shared branch** or rewrite history others may have pulled.
5. **Conventional commits** (`feat:`, `fix:`, `docs:`, `refactor:`, `test:`, `chore:`), one logical
   change each, the body says why. Stage files by name, never `git add -A`. A PR says what changed,
   why, and how it was tested, with real output.
6. **After a merge, sync (rule 1), then delete the branch locally and on the remote**:
   `git branch -d <branch> && git push origin --delete <branch> && git fetch --prune`. Use `-d`,
   never `-D`, except after a squash merge you have confirmed.
7. **Before changing CI or tests**, even by shell command, read the CI and test rules in
   `.claude/rules/`: they load on their own only when Claude opens a matching file.
