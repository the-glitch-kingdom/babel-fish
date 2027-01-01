---
paths:
  - ".github/workflows/**"
  - ".github/actions/**"
  - ".gitlab-ci.yml"
  - ".gitlab/ci/**"
  - ".circleci/**"
  - ".buildkite/**"
  - "azure-pipelines.yml"
  - "bitbucket-pipelines.yml"
  - "Jenkinsfile"
  - "infra/deploy/**"
---
# babel-fish — CI Pipelines

> Written once by babel-fish; yours to edit.

Every check runs once, over only what it needs, and a pull request has its results within
**2 minutes** (this repo's target: change the number here). Over it, fix that before adding a
check. NEVER trade coverage for speed: no dropping, skipping or `continue-on-error` on a check to
shorten a run.

## Checks

1. **Extend before adding**: read the whole pipeline; if a job already runs that tool, suite or scan,
   add the path, rule or flag there.
2. **Fewest jobs**: split a job only when that gives results clearly sooner. Hosted runners bill
   private repos per job, rounded up to a whole minute (three 10-second jobs cost three minutes);
   in public repos every job still waits for a runner and sets up.
3. **NEVER run the same scan, build, install or test twice**, across jobs, workflows or matrix
   entries: build once and pass the artifact on, cache dependencies by lockfile hash, and use a
   matrix only for real differences (runtime versions, OS).
4. **Scan what changed** (path filters, changed-files or affected-only modes), and never again after
   the merge: on a push to `main`, a check whose tree (`git rev-parse HEAD^{tree}`)
   already passed on the pull request reuses that result (a cache keyed by the tree) and reports
   success. Never skip the job: a skipped job also skips every job that `needs:` it, deploys
   included. The full run is scheduled.
5. **Fail fast**: cheap checks (lint, types) before slow tests, independent jobs in parallel,
   dependent ones chained (`needs:`), superseded PR runs cancelled (`concurrency:` with
   `cancel-in-progress: true`).
6. **The owner agrees first**: propose each new or changed job with what it does, why, and its run
   time before and after; change CI once the owner agrees, and the PR reports the same.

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
3. **One deploy workflow, parameterized by environment**; production behind required reviewers
   where the plan has them (GitHub Free, Pro and Team: public repos only), otherwise an environment
   limited to `main` or release tags.
4. **Deploys queue, never cancel midway**: a `concurrency:` group per environment with
   `cancel-in-progress: false`.
5. **Every deploy ends with a health check and has a rollback** (redeploy the previous artifact),
   as a pointer record under Deploy Procedures in the operational runbook.
