# babel-fish — CI Pipelines

> Written once by babel-fish; yours to edit.

Every check runs once, over only what it needs. NEVER trade coverage for speed: no dropping,
skipping or `continue-on-error` on a check to shorten a run.

## Checks

1. **Extend before adding**: read the whole pipeline; if a job already runs that tool, suite or scan,
   add the path, rule or flag there.
2. **NEVER run the same scan, build, install or test twice**, across jobs, workflows or matrix
   entries: build once and pass the artifact on, cache dependencies by lockfile hash, and use a
   matrix only for real differences (runtime versions, OS).
3. **Scan what changed** (path filters, changed-files or affected-only modes), with one full run on
   `main` or a schedule.
4. **Fail fast**: cheap checks (lint, types) before slow tests, independent jobs in parallel,
   dependent ones chained (`needs:`), superseded PR runs cancelled (`concurrency:` with
   `cancel-in-progress: true`).
5. **A PR that changes CI** says which jobs merged, what each still covers, and the run time before and after.

## Security scanning

1. **One tool per kind of scan** (secrets, dependencies, SAST, container images, IaC), counting
   built-ins like Dependabot and GitHub secret scanning.
2. **Each scan once, where it is cheapest**: secrets and code on the PR diff, dependencies when a
   lockfile changes, the image that ships once after it is built, plus a scheduled full scan for new
   CVEs and history.
3. **New high or critical findings fail the build**; existing ones go in the tool's baseline, each
   suppression with a reason and an expiry. NEVER `continue-on-error`, `|| true` or a lowered
   threshold to get a scan green.

## Deployments

1. **Build once, promote the same artifact** (image digest, package version) through every
   environment; NEVER rebuild per environment. Config comes from variables and the secret manager.
2. **Deploy jobs gate on checks that already passed** (`needs:`), never rerun them, and deploy only
   from `main` or a release tag.
3. **One deploy workflow, parameterized by environment**; production behind required reviewers.
4. **Deploys queue, never cancel midway**: a `concurrency:` group per environment with
   `cancel-in-progress: false`.
5. **Every deploy ends with a health check and has a rollback** (redeploy the previous artifact),
   as a pointer record under Deploy Procedures in the operational runbook.
