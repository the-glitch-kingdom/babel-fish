---
paths:
  - "**/tests/**"
  - "**/test/**"
  - "**/__tests__/**"
  - "**/e2e/**"
  - "**/*.test.*"
  - "**/*.spec.*"
  - "**/test_*.py"
  - "**/*_test.py"
  - "**/*_test.go"
  - "**/conftest.py"
  - "**/pytest.ini"
  - "**/{jest,vitest,playwright}.config.*"
---
# babel-fish — Test Strategy

> Written once by babel-fish; yours to edit.

The most confidence for the least compute.

1. **Test each behavior once, at the lowest level that proves it**: mostly unit tests, integration
   tests where real parts meet (database, API, queue), a few end-to-end journeys. Cover edge cases,
   failure paths and each fixed bug; NEVER the language or framework, private helpers or a repeat,
   and never mock the code under test.
2. **Prove every new test can fail**: run it before the fix, or against deliberately broken code
   (revert the change, flip the condition), watch it fail for the right reason, then restore the
   code. A test that can't fail is fixed or deleted.
3. **Consolidate and stay fast**: extend a test or parametrize it before adding one; share expensive
   setup (database, server, build) per run. Wait on a condition, never `sleep`; fake the network and
   clock; keep tests independent so they run in parallel. A flaky test is fixed or deleted, never
   retried until green. Speed up the slowest, or move them down a level.
4. **Tests live in the test folder** (`tests/`, or where `.claude/structure.toml` puts them), never in
   `src/` or the root, named for what they cover, and run in the suite. Delete tests of removed code, duplicates, skipped
   tests nobody will fix and unused fixtures. Fix a failing test; never skip it to go green.
