---
paths:
  - "**/{migrations,migrate,alembic,db,database,prisma,drizzle,supabase}/**"
  - "**/*.sql"
  - "**/{schema.prisma,schema.rb,structure.sql,alembic.ini,knexfile.*,drizzle.config.*}"
  - "**/{models,entities}/**"
  - "**/{models,entities,schema}.{py,ts,js,rb,go}"
---

# babel-fish — Database Schema

> Written once by babel-fish; yours to edit.

1. **Every schema change is a migration**, one per logical change in the repo's tool and naming;
   never a hand edit to a live database. NEVER edit a migration that has run anywhere but your
   machine: fix it with a new one.
2. **Every migration is idempotent and reversible.** Guard structure changes (`IF NOT EXISTS`,
   `IF EXISTS`, or the tool's check); write data changes as upserts or updates that skip rows already
   changed, never a blind insert. Prove it: run it twice on a scratch database, then down and up. If it
   can't be reversed, say why in a comment.
3. **Change in steps that never break the running app**: add the new column or table, backfill,
   switch the code, then remove the old one in a later migration. NEVER rename or drop what the
   deployed code still uses.
4. **Constraints and indexes live in the database**: primary and foreign keys, `NOT NULL`, unique and
   check constraints; index foreign keys and the columns you filter or join on.
5. **Data changes get their own migration**, apart from structure changes, batched on large tables.
6. **NEVER run a destructive migration** (dropping or truncating a table or column, deleting data)
   without explicit permission and a confirmed backup.
7. **Follow the existing naming**: table and column case, plural or singular, timestamp and
   soft-delete columns.
