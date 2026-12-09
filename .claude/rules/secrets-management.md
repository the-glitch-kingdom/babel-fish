# babel-fish — Secrets & Configuration

> Written once by babel-fish; yours to edit.

1. **NEVER hardcode a secret or environment-specific value** (passwords, API keys, tokens, private
   keys, connection strings, service URLs, hosts, ports, account IDs) in code, tests, scripts, docs
   or config, not even "temporarily". Read it from an environment variable.
2. **One `.env`, with a committed `.env.example` beside it**: at the root, or where `env_file` in
   `.claude/structure.toml` or an existing `.env.example` puts them. Never start a second env file.
   Staging and production values come from the secret manager or CI, never from repo files.
3. **NEVER commit the real `.env`** (`git check-ignore .env` must print it). `chmod 600 .env` when you
   create it; a container gets it through Compose `env_file:`, never a bind mount.
4. **Reuse a variable before adding one, as often as possible**: search `.env.example` and use the
   one that holds the value, even under a broader name. One value, one variable: derive in code (one `API_BASE_URL`, never a variable per endpoint). A
   prefixed copy (`VITE_`, `NEXT_PUBLIC_`) is set from the original (`VITE_API_URL=${API_URL}`) where
   the env loader expands variables; otherwise keep both and comment that they must match.
5. **A new variable goes in `.env` and `.env.example` (placeholder + one-line comment) in the same
   change.** Code fails loudly when it is missing, never falls back to a default that works.
6. **NEVER print, log or echo a secret**, in errors, test output, PR text or chat; name the variable.
7. **A secret found in code**: move it to `.env`, tell the user, and have it **rotated** (git history
   keeps it).
