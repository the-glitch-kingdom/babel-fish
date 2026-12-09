---
paths:
  - "**/*compose*.{yml,yaml}"
  - "**/Dockerfile*"
  - "**/.dockerignore"
  - "infra/{compose,docker}/**"
---

# babel-fish — Docker Volumes

> Written once by babel-fish; yours to edit.

1. **ALWAYS a named volume** for anything a container stores or shares (databases, caches, uploads,
   queues), declared under the top-level `volumes:` key: `pgdata:/var/lib/postgresql/data`. NEVER an
   anonymous one (`- /var/lib/postgresql/data`): the next `up` after `docker compose down` orphans its data.
2. **A bind mount only when a host path is required** (entrypoint or init script, host config or
   certs, dev live reload, a host socket or device, output the host reads), with a comment saying
   which, and `:ro` unless the container writes. Prefer `COPY` into the image.
3. **Files live under `infra/`** unless `.claude/structure.toml` says otherwise: compose files in
   `infra/compose/`, a container's host files in `infra/docker/<service>/`, mounted relative to the
   compose file (`../docker/db/init.sql:/docker-entrypoint-initdb.d/init.sql:ro`).
4. **NEVER run `docker compose down -v`, `docker volume rm` or `docker volume prune`** without
   explicit permission: they delete the data.
