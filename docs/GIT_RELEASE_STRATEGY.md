# Git Branch and Release Strategy — Dr. Farah

**Status:** APPROVED  
**Approved:** 2026-10-29; **revised by owner 2026-12-05**  
**Applies to:** `ben-edu/project_drfarah`

## 1. Objective

Prevent branch drift, silent omission of tested development work, and production-only history from accumulating outside the integration branch.

The normal release path is:

`dev (direct development + integrated CI/staging) -> main (production CI/deploy/smoke)`

`dev` is the integration/staging branch. `main` is production. A normal production release must promote a coherent, validated `dev` state rather than manually copying selected files from `dev` to a branch based on `main`.

## 2. Core invariant

Before a normal `dev -> main` promotion, the current production `main` history must already be contained in `dev`.

Operationally, the intended invariant is:

`main` is an ancestor of `dev` before release.

If `main` contains commits that are not in `dev`, the next action is reconciliation/back-merge, not a new production promotion.

## 3. Standard development flow — owner revision 2026-12-05

The project owner explicitly replaces the former mandatory feature-branch-first workflow. Jenkins full builds typically take 20–30 minutes. The normal target is **two full build cycles per integrated release**, not three: one on `dev`, one on `main`.

1. Inspect current dev/main heads, existing in-flight work, and the planned diff. Develop and add tests directly on `dev` by default; do not routinely create a new feature branch or a feature-to-dev PR. Run feasible local/credential-free checks first.
2. Batch related code, tests and Handoff/Roadmap/Decisions updates into a coherent commit; prefer one non-forced, expected-head-checked ref update rather than many file-by-file pushes that trigger repeated Jenkins builds.
3. Run Jenkins integrated CI and staging deployment on the exact `dev` commit. Verify staging behavior, existing safeguards, and any required owner/clinic acceptance. If a check fails, fix or safely revert on dev; never promote a failing or stale snapshot.
4. Before release, inspect the complete main..dev diff, verify main is an ancestor of dev, and confirm the exact current dev SHA is the one that passed CI/staging. Do not silently include unrelated unvalidated work.
5. Where repository rules and owner-approved access permit, promote the **exact tested dev commit** to main via a non-forced fast-forward with an expected-head check, avoiding a redundant full promotion-PR test of the same snapshot. If mandatory branch protection, review or required checks demand a PR, use the required PR workflow and do not bypass it. Existing draft promotion PRs are not authorization to release.
6. Verify main Jenkins production deployment and smoke tests for the actual released commit. Record the released SHA and acceptance evidence. If production fails, stop and follow controlled rollback/recovery; never force-push.

A separate feature branch remains an exception for risky/experimental or concurrent work that must be isolated, or when repository rules require it. Existing feature PRs with verified tests are integrated safely rather than recreated or discarded. The revision changes **where** routine testing occurs, not the tests, security gates, staging acceptance or production safeguards.

Jenkins discovery/trigger settings and repository protection were not modified by the policy change. An already configured multibranch PR job can still run an extra build; avoid redundant moving promotion PRs where policy allows, and verify actual CI behavior before claiming exactly two jobs. A failed build, retry, or material change may necessarily require additional runs.

## 4. Production hotfix exception

A direct fix based on `main` is allowed only when production recovery or another urgent production-only condition makes the normal `dev -> main` path inappropriate.

When a production hotfix is used:

1. branch from current `main`;
2. make the smallest safe production fix;
3. validate and merge it to `main`;
4. immediately back-merge/reconcile the new `main` into `dev`;
5. resolve conflicts deliberately while preserving both the production fix and valid `dev` work;
6. require CI on the reconciled `dev` state;
7. do not continue unrelated release work while `main` contains production commits absent from `dev` unless a documented emergency requires it.

A production hotfix is not complete until its history and behavior are represented in `dev`.

## 5. Selective production promotion

Copying or cherry-picking only selected files/commits from `dev` onto a branch based on `main` is an exception, not the default release method.

It is allowed only when all of the following are true:

- a specific production change is time-sensitive or independently releasable;
- the rest of `dev` is intentionally not production-ready;
- dependencies of the selected change have been checked explicitly;
- omitted `dev` work is documented and is not falsely treated as deployed;
- the release diff is minimal and reviewed;
- after the production merge, `main` is immediately reconciled back into `dev` so branch history does not continue to diverge.

Selective promotion must never be used merely because branch histories have drifted. Branch drift must be repaired.

## 6. Dependency rule

A file that passed tests on `dev` is not automatically safe to copy alone to `main`.

Before any selective promotion, verify whether it depends on:

- JavaScript/CSS/assets changed elsewhere;
- API/database/schema changes;
- environment/config changes;
- routing/redirect behavior;
- CI/deployment changes;
- measurement/analytics changes;
- other files introduced in the same integrated `dev` state.

If the dependency cannot be shown to be independent, promote the coherent integrated change rather than an isolated file.

## 7. Required pre-release checks

Before opening or merging a normal production PR:

- fetch/inspect current `dev` and `main` heads;
- inspect exact Jenkins/GitHub status and staging acceptance for the candidate dev SHA; no routine feature-PR CI prerequisite;
- compare `main...dev`;
- confirm there are no production commits missing from `dev`;
- inspect the complete production diff, not just the newest feature diff;
- confirm no validated `dev` work is silently omitted unless explicitly deferred;
- record any intentional deferral in `ROADMAP.md`/`PROJECT_HANDOFF.md`.

## 8. Required post-release checks

After a production merge:

- verify the exact new `main` SHA;
- require production Jenkins/smoke result;
- if the release was a normal `dev -> main` promotion, confirm branch relationship remains expected;
- if the release was a hotfix or selective production exception, immediately create the `main -> dev` reconciliation/back-merge;
- do not call the exception complete until reconciled `dev` CI is green.

## 9. Documentation and automation rules

`PROJECT_HANDOFF.md` must record current `dev` and `main` SHAs when branch/release state materially changes, including whether reconciliation is required.

`ROADMAP.md` records any deferred production-ready work or branch-reconciliation blocker that cannot be closed immediately.

The autonomous project runner must check branch lineage before production promotion. If `main` has commits absent from `dev`, branch reconciliation takes priority over unrelated production promotion.

## 10. Current reconciliation — 2026-10-29

Historical production fixes caused `dev` and `main` to diverge. The traveler landing was then promoted through a narrow production PR as a temporary safety measure.

The approved corrective action is to create a controlled reconciliation merge whose parents include current `dev` and current `main`, preserve the valid `dev` integrated state, import the production Jenkins redirect-smoke correction, and then validate the reconciled state in CI.

Historical 2026-10-29 rule: after reconciliation normal releases returned to `feature/fix/docs -> dev -> main`. **Superseded for routine work by the 2026-12-05 owner revision in §3:** direct dev development and dev/main CI; production-only hotfixes must still be immediately reconciled.
## 11. Branch retention, cleanup and Jenkins indexing (2026-11-08)

Keep `dev` (default, integration/staging) and `main` (production) as permanent branches and maintain appropriate access controls. Actual protection/rulesets must be checked; the direct-dev policy does not authorize bypassing mandatory rules. Never force-update either ref and never squash away or rewrite release/merge history.

A stale branch is safe to remove only if its exact, freshly fetched head commit is an ancestor of **both** current `dev` and `main`, its PR is not active and it is not needed as a release/diagnostic anchor. Before deleting, fetch/prune and check `git merge-base --is-ancestor origin/<candidate> origin/dev` and the equivalent against `origin/main`. Deleting only a fully merged branch ref does not erase the commits in the retained main/dev histories.

Branches with unique/unmerged commits must be retained until their work is reviewed and those SHAs are preserved via an approved tag/archive ref or explicitly incorporated through a validated PR. Never treat a closed-but-unmerged PR as merged. Do not bulk-delete branches based only on their age or name. See `docs/repo/BRANCH_AUDIT_2026-11-08.md` and GitHub Issue #141 for the verified snapshot and outstanding operator-side removals.

GitHub's `delete_branch_on_merge` setting is enabled. In Jenkins Multibranch Pipeline, consider branch discovery configured to **exclude branches that are also PR heads**, plus pruning of orphaned jobs after confirming the correct SCM source behavior. `disableConcurrentBuilds()` prevents overlap within one job, not simultaneous branch and PR jobs. Changes to Jenkins discovery and GitHub branch protection require direct administrator read-back; absence of connector access is not a license to guess settings.

Release controls remain stronger than these maintenance tasks: exact-head CI, staging owner acceptance, production smoke and production browser acceptance, followed by immediate history reconciliation.
