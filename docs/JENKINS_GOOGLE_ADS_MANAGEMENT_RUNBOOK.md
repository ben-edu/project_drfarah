# Google Ads direct management — operator runbook (Issue #151)

Date: 2026-12-06. Initial implementation, pending Jenkins and live acceptance. Account: 652-510-3588 USD Pacific. Existing reporting job is read-only. This is separate from application deployment and Google Data Manager. No new Google Ads mutation performed during infrastructure setup.

## 1. Preserve existing authentication and scope

Existing `drfarah-google-data-manager-sa-json` and standalone reporting job continue to work. Do not change their privileges or revoke credentials used by offline conversion workflows. Use the **same Google Cloud project** with already enabled Google Ads API and production API access; determine project ID from the existing key locally without sharing it. In Google Cloud Console → IAM & Admin → Service Accounts create e.g. `drfarah-ads-management`. No project Owner/Editor IAM role is needed merely for Ads authorization. Prefer organization-approved secure identity/key management; current Jenkins ADC flow expects a service-account JSON file. If key creation is disallowed by policy, stop and arrange approved authentication, do not disable organization policy. Create/download a JSON key only if permitted; store securely and remove uncontrolled local copies after Jenkins import. Never paste key/token into chat, repo, console or build parameters.

In Google Ads advertiser account 652-510-3588 → Admin → Access and security → Users → + → service account email → **Standard** → Add account. Direct access to this advertiser only; no manager-wide access, Admin, billing or user administration needed for these operations. Confirm Google Cloud project access level and permissible use if a validate-only call is denied. Current read success without developer token is proven; developer tokens sunset Sep 9, 2026. A valid read token does not establish write authorization.

Sources: https://developers.google.com/google-ads/api/docs/oauth/service-accounts
https://developers.google.com/google-ads/api/docs/oauth/access-model
https://developers.google.com/google-ads/api/docs/api-policy/access-levels
https://developers.google.com/google-ads/api/docs/api-policy/developer-token

## 2. First accept source and migrate read-only job

After exact new dev CI green, configure existing `drfarah-google-ads-api-validate`:
- Pipeline script from SCM, Git repository `https://github.com/ben-edu/project_drfarah.git`, existing Git credentials unchanged.
- Branch Specifier `*/dev`, Script Path `jenkins/google-ads/Jenkinsfile`.
- Save and first manual run. Jenkins may show old choices until it loads the new Jenkinsfile. Then run `REPORT=inventory`, `OUTPUT_FORMAT=summary`, dates blank. All static reports have no serving date filters. Check exact `REPORT_SOURCE_COMMIT` and SUCCESS. If a GAQL report fails, preserve previous validated reporting path, provide report/request ID and safe error, do not invent data. Manager-owned shared lists may require manager-side readback. Keep old feature branch until repoint and green inventory are verified; then resolve #144 supersession and safe branch cleanup separately.

## 3. New credential and manual management job

In restricted Jenkins folder/domain: Manage Jenkins / Credentials → Add Credentials → Secret file; upload permitted management service-account JSON, ID **drfarah-google-ads-management-sa-json**, description Google Ads management for this advertiser. No secret values in Git. Restrict job build/configure/replay/credentials to trusted operators; credential must not be exposed to untrusted jobs/agents, PR builds, or arbitrary users. Use a trusted Docker-capable agent with the existing Harbor robot credential and access to the pinned API image; if shared agents allow untrusted jobs, isolate first.

New Item → Pipeline → name **drfarah-google-ads-management**. Pipeline script from SCM → Git, same repository/SCM credential as reporting. Branch Specifier = **full reviewed immutable commit SHA** after green CI, not a mutable feature branch. Script Path `jenkins/google-ads-management/Jenkinsfile`. No webhook, SCM polling, or cron; job must be manual. Restrict input approval to authorized operator via job/folder ACL. Disable concurrent builds in code. The pinned API image is the previously proven reporting image; runner modules are mounted read-only. Keep credential lifetime and API-version upgrade on maintenance agenda.

First run default `MODE=PROBE`, `PLAN_JSON` and `APPROVED_PLAN_SHA256` blank. Job runs mocked safety tests without Google credentials. Probe reads current account/budgets/schedules/keyword state and submits a **validateOnly=true** update for one existing paused $4-or-less Exact candidate; it never sends a real mutation. Expected `MUTATE_VALIDATE_ONLY=true`, `VALIDATE_ONLY=PASS`, `MANAGEMENT_RESULT=VALIDATED_ONLY`, Finished SUCCESS. If no unique paused candidate or budget/schedule drift, stop and review. For 403, capture safe error code/request ID, verify direct user role and project permission; do not broaden privilege blindly. No production changes in probe.

## 4. Typed plans and actual write gates

Supported initial plan JSON, one operation per run, actual IDs from inventory (examples use illustrative ids; do not run without review):
- `{"action":"keyword_status","criterion_id":"123","status":"ENABLED"}` or PAUSED, Walk-In only, existing positive Exact, effective CPC <= $4.
- `{"action":"keyword_add_paused","text":"example urgent term","cpc_bid_micros":4000000}` (created PAUSED, Exact, no duplicate literal text).
- `{"action":"negative_exact_add","text":"example competitor query"}` (Urgent campaign only, Exact).
- `{"action":"rsa_copy","ad_id":"123","headlines":[{"text":"Headline A"},{"text":"Headline B"},{"text":"Headline C"}],"descriptions":[{"text":"Description A"},{"text":"Description B"}]}` (actual complete reviewed lists, preserve existing pinned assets and unmodified URLs/status, only existing nonshared RSA in two enabled Urgent groups).

A plan is a proposed change, not authorization. Review actual keyword/negative coverage and clinical intake/cutoffs, claims, ad copy and cost before considering enabling any term. Exact matches may include close variants; same budget does not guarantee same spend. No raw GAQL or arbitrary mutate fields exposed. Initial code does NOT support budgets/bids/schedules/campaign status edits, sitelink writes, other campaigns or automated recommendations; later add explicitly scoped reviewed adapters.

Run `MODE=VALIDATE` with exact plan JSON, blank approval hash. Save nonsecret CHANGE_PREVIEW and PLAN_SHA256, confirm VALIDATE_ONLY=PASS. The digest includes exact code commit, account, guard, plan, before-state and keyword coverage. Operator explicitly reviews all changes and authorizes exact plan. For APPLY, repeat same source/JSON, paste exact digest, click Build and approve Jenkins manual input. Pipeline re-reads live state, revalidates the operation, blocks if state differs, writes one operation (partialFailure=false), reads it back and verifies budget/schedule guard. Only MANAGEMENT_RESULT=APPLIED_VERIFIED is completion. Digest is a binding check, not a signature or substitute for Jenkins access controls. No automatic retries after ambiguous network or readback errors; inspect actual live state and change history first. Read + mutate is not a cross-request transaction; serialize approved operator activity. Preserve before copy/status for a reviewed inverse plan; creation rollback (pause/remove negative) not supported by this initial tool, use explicit native UI review if necessary. Never promise zero cost merely because a budget is unchanged. No patient identifiers or clinical records in plans or outputs.

Sources: https://developers.google.com/google-ads/api/docs/concepts/api-structure
https://developers.google.com/google-ads/api/rest/common/mutate
https://developers.google.com/google-ads/api/docs/responsive-search-ads/mutate-ads
https://developers.google.com/google-ads/api/reference/rpc/v26/MutateAdGroupCriteriaRequest

## 5. Recurrence and next steps

Read-only reporting remains safe for scheduled reviews after live validation. Set a separate read-only schedule for R01 weekday and R02/R03 weekly previous complete week, validate actual trigger/timezone and delivery; no automatic mutations. This turn does not configure Jenkins ACL, credential, schedules or execution. Close #151 only after operator source migration, live inventory, permission probe, actual reviewed write and independent readback, and documented handoff. No new API privileges assumed from read success.

## 6. 2026-12-06 approval handoff correction and RSA-only atomic batch

For immutable full commit SHA, **disable Lightweight checkout** in the Jenkins SCM configuration (initial attempt fetched SHA as a branch). Management APPLY /5 failed before mutate despite operator input approval: a fixed declarative environment value overwrote later assignment. Corrected gate uses a local boolean in the same script scope, explicit withEnv binding, and shell MODE/approval assertion. Check OPERATOR_APPROVAL=GRANTED and APPROVAL_HANDOFF=true for APPLY; NOT_REQUIRED and false for VALIDATE/PROBE. No operator-supplied approval flag. Python verifies digest and approval again. Never bypass these gates.

New typed JSON `{"action":"rsa_batch","plans":[...two to five distinct rsa_copy plans...]}`. Only existing nonshared Urgent RSAs within already allowed enabled ad groups; no mixed types or duplicate targets. One AdsService mutate with partialFailure=false; all operations validate together, all commit or fail together according to the API. Readback verifies each returned resource and exact copy and final budget/schedule guard. Readback/network errors after a mutation do not prove rollback; reconcile before retry. Review exact preview before approving. New code changes source SHA, so previous digests are invalid. Use the reviewed batch plan at docs/ads-plans/urgent-rsa-batch-2026-12-06.json. Re-pin after exact dev CI green; first VALIDATE with blank hash, then APPLY with fresh hash and explicit manual approval. Do not use prior single-RSA hash. No writes in first failed APPLY, and no new write until this corrected path is accepted.

Reference: https://developers.google.com/google-ads/api/docs/mutating/service-mutates


## 7. Keyword batches, capped bids and combined operator review — 2026-12-06

New code pending exact CI and live validation: `keyword_bid` accepts existing positive Exact Walk-In criterion ID and an explicit integer `cpc_bid_micros` in 1..4,000,000; status and text preserved. `keyword_update_batch` accepts 2–5 distinct existing Exact Walk-In targets, each a typed `keyword_status` or `keyword_bid` plan. One AdGroupCriterionService mutate request, partialFailure=false, same before-state/source/coverage fingerprint, fresh validation, manual approval, re-read and verified per-target readback. No duplicate, already-matching, mixed endpoint or out-of-scope target allowed. A stale/ambiguous state must be reconciled, not retried. No live bid changes are authorized by adding this adapter.

For the owner's two explicitly requested keyword activations use `docs/ads-plans/urgent-keyword-enable-2026-12-06.json` only if a fresh read-only inventory confirms BOTH remain PAUSED with expected texts, Exact match, Walk-In scope and CPC <= $4, and the coverage/clinical claim check is satisfactory. A previous Windsor attempt has no result in this session: do not assume either state. If both already ENABLED, no write; if only one remains paused, use the existing single keyword_status plan for that criterion. Preserve $10/$5 budgets and existing schedule. Do not apply a stale digest or waive manual Jenkins approval.

New reporting selection `operator_review` combines all existing inventory, full_audit and recommendation_keywords reports without duplicating requests; static reports have no dates, dated reports use chosen window (under 30 days). Run via reporting job, not management credentials. Native billing, Rules/scripts and compliance are still separate verification paths.

### Coverage expansion backlog (no live authorization)

Direct API is the primary workflow. Do not add a universal raw mutation facility. Remaining practical Search lifecycle adapters, in order of actual need: (1) negative removal/rollback and broader reviewed keyword/group scopes; (2) existing campaign/ad-group/ad status, bid and budget controls with explicit before/after policy and independently approved spend ceilings; (3) asset create/link/update/unlink with scope and shared-use verification; (4) schedule/geo/language/network and bidding strategy changes with full effective-state guard; (5) new campaign/group/ad creation paused by default, conversion goal settings, recommendation detail and explicit per-item dismissal, reporting extensions and native billing reconciliation. Each requires typed schema, current v26 reference, mocks, validateOnly, approval and readback; account admin, payment profiles, billing model and Rules/scripts may require native UI or separate permissions. Never claim universal API coverage or unlimited quotas. No Windsor use for this work absent explicit fresh necessity/authorization. Reference: https://developers.google.com/google-ads/api/docs/campaigns/bidding/set-bids ; https://developers.google.com/google-ads/api/docs/billing/overview ; https://developers.google.com/google-ads/api/docs/best-practices/quotas .
