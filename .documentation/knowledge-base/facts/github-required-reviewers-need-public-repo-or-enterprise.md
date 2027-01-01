---
title: GitHub required reviewers and wait timers work in private repos only on Enterprise
tier: fact
domains:
  - devops
status: active
last_updated: 2027-01-01
id: github-required-reviewers-need-public-repo-or-enterprise
confidence: high
last_verified: 2027-01-01
purpose: Why can't I add required reviewers to the production environment of a private repo?
symptoms:
  - "the Required reviewers option is missing from a private repository's environment settings"
provenance:
  - issue #53; GitHub docs, https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments, read 2027-01-01
sources:
  - .claude/templates/ci-pipelines.md.template
tags:
  - gotcha
  - ci
  - github
invalidated_by:
  - GitHub makes required reviewers available to private repos on Free, Pro or Team
---

# GitHub required reviewers and wait timers work in private repos only on Enterprise

## Claim
On GitHub Free, Pro and Team, the deployment protection rules "required
reviewers" and "wait timer" work only in public repositories. Pro and Team can
still use environments, environment secrets and deployment branch restrictions
in private repositories.

## Instead
In a private repo without Enterprise, limit the production environment to the
default branch or release tags (deployment branches), as `ci-pipelines.md`
Deployments rule 3 says.

## How to verify
No local check: confirm on the GitHub docs page in `provenance`, or in the
repository's environment settings.
