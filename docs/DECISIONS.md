# Decisions — Dr. Farah VIP Urgent Care

Only approved decisions belong in this file. Do not add hypotheses or proposed technology/content choices as decisions.

## Project identity

- **Slug:** `drfarah` (repository, Kubernetes namespace, container image, Keycloak realm).
- **Language:** English — phase 1.
- **Timezone:** `America/Los_Angeles`.

## Project control model — 2026-10-21, refined 2026-10-24

- **DECISION:** GitHub is the durable project memory for roadmap, current handoff, approved decisions, stable project facts, code, runbooks and technical evidence.
- **DECISION:** `ROADMAP.md` is the single master sequencing document for website, marketing, growth, analytics, operations and related workstreams. Detailed runbooks/specs may exist, but no competing roadmap should be maintained.
- **DECISION:** OpenProject remains authoritative for live work-package status, assignee, dates, dependencies, milestones and completion.
- **DECISION:** the existing `BG-20` ChatGPT project tab will remain as the single active project workspace; the other specialized tabs may be retired after the unified GitHub control plane and Project Source routers are verified.
- **DECISION:** workstream identities BG-00 through BG-90 remain valid and are referenced in GitHub/OpenProject even though separate chat tabs are retired.
- **DECISION:** `PROJECT_HANDOFF.md` is the live cross-workstream resume point; `HANDOFF.md` remains detailed historical website/deployment evidence.
- **DECISION:** a blocked roadmap item may be bypassed only when its dependency, restart condition and hard/soft blocker status are documented and the next task is safe to execute independently.
- **DECISION:** no material project decision, blocker or next-step dependency should exist only in chat.
- **DECISION:** ChatGPT Project Source `.md` files should be minimal bootstrap/router documents; they must not become a parallel source of business/project truth. GitHub and current live systems supersede them according to the authority hierarchy.

## Growth Acceleration operating model — approved 2026-10-28

- **DECISION:** the project objective is an integrated growth/marketing system across Google Ads, Search Console, Google Business Profile, GA4, first-party attribution, the website/landing paths, completed-visit measurement, service economics, AI/ChatGPT Ads, partner/referral channels and Growth Intelligence.
- **DECISION:** execution is parallel by default. A blocker in one lane must not stall safe independent work in another lane.
- **DECISION:** production is the destination for validated growth infrastructure. Coherent changes should be promoted from `dev` to `main` promptly after normal quality/staging gates rather than left indefinitely in development.
- **DECISION:** related changes should be batched before CI/build to reduce unnecessary build cycles; quality/correctness is not to be sacrificed to reduce build count.
- **DECISION:** historical Google Ads campaigns/settings must be mined for useful evidence before cleanup or deletion. Obsolete objects may then be archived/removed when safe.
- **DECISION:** the paused legacy Smart campaign is not the default relaunch vehicle. The first new paid experiment should use a more controllable architecture, expected to be Search unless current evidence demonstrates a better alternative.
- **DECISION:** missing exact clinic economics must not block campaign research/design. Explicit provisional assumptions may be used from live market/account evidence and must be replaced when authoritative revenue/margin/capacity figures become available.
- **DECISION:** AI/ChatGPT advertising is a serious paid-channel workstream. Current eligibility/policy must be verified before spend, and any pilot must use finite budget, measurement and stop/scale rules.
- **DECISION:** `PROJECT_HANDOFF.md` must be updated after material sessions so a new tab/operator can resume without reconstructing the project from chat history.

## Git branch and release strategy — approved 2026-10-29

- **DECISION:** normal repository flow is `feature/fix/docs branch -> dev -> main`. `dev` is the integration/staging branch and `main` is production.
- **DECISION:** before a normal production promotion, current `main` history must already be contained in `dev`; if `main` has commits absent from `dev`, reconciliation/back-merge takes priority over a new release.
- **DECISION:** normal production releases should promote the coherent validated `dev` state rather than reconstructing a subset of `dev` on a branch based on `main`.
- **DECISION:** a direct `main` hotfix is an exception reserved for production recovery/urgent production-only needs. Every such hotfix must be immediately reconciled/back-merged into `dev` and validated there before the exception is considered complete.
- **DECISION:** selective production promotion/cherry-picking is an exception only when the rest of `dev` is intentionally not production-ready and the selected change is demonstrably independent. Omitted `dev` work must be documented and the resulting `main` must be immediately reconciled back into `dev`.
- **DECISION:** before any production promotion, inspect exact branch heads, CI status and complete `main...dev` diff; never assume a file tested on `dev` is safe to copy alone without checking dependencies.
- **DECISION:** `PROJECT_HANDOFF.md` records material branch/release state and any required reconciliation. Deferred production work or unresolved reconciliation belongs in `ROADMAP.md`.
- **DECISION:** autonomous execution must check branch lineage before production promotion and must repair `main`/`dev` drift before unrelated production releases.
- **DECISION:** `docs/GIT_RELEASE_STRATEGY.md` is the detailed operating procedure for these rules.

## Google marketing control — updated 2026-10-28

- **DECISION:** Behnam has administrative access to Google Ads and Google Business Profile and will directly coordinate their operational work from the unified project workspace.
- **DECISION:** Google Ads, Google Business / Local SEO / Reputation, Search Console, GA4 and the website are operated as one integrated acquisition system because their measurement, landing-page, local-search and conversion dependencies overlap.
- **DECISION:** live Google Ads is authoritative for current Ads configuration/performance; live verified GBP is authoritative for current profile configuration; Search Console is authoritative for organic Google Search data it reports; GA4 is authoritative for its configured analytics reporting.
- **DECISION:** the prior assumption that Google Ads had never run is superseded by live account evidence. BG20-01 is a historical forensic audit + relaunch-readiness audit.
- **DECISION:** do not materially scale paid traffic until booking and completed-visit measurement hard gates are validated. Small controlled learning spend may begin only when the experiment-specific minimum booking/landing/measurement dependencies are satisfied.
- **DECISION:** default connected-account operating mode is `read → analyze → recommend/act within authorization → validate → measure → record evidence`.
- **DECISION:** platform-reported conversions are not assumed to equal completed patient visits.
- **DECISION:** `visit_completed` is the intended primary business-outcome conversion once reliable source/appointment linkage and Google Ads import are validated; `booking_request_created` remains a lead/secondary signal rather than a completed visit.
- **DECISION:** the project should use useful lawful/platform-compliant marketing measurement and attribution without arbitrary self-imposed restrictions, while excluding unnecessary medical-record detail and respecting applicable privacy/consent/platform requirements.
- **DECISION:** the Google Business service catalogue will not be bulk-reduced merely because it is extensive. Services will be evaluated for factual availability, demand, economics, clarity, duplication, conversion usefulness, claims/pricing accuracy and platform policy before change.

## Google Ads current spend/measurement authorization — 2026-11-10

- **OWNER DECISION:** Dr. Farah likely re-enabled Search on 2026-11-09 and the operator expressly chooses to leave **existing Urgent Care and Traveler Search ENABLED** at their then-current $10/day and $5/day average budgets; do not interpret prior PAUSED state as current. This is **not** authorization to increase budgets, enable other groups, create campaigns, or falsely claim policy clearance. Verify actual live state before a future write.
- **OWNER DECISION:** Prioritize cost control and real completed patients; do not remove useful conversion/attribution tracking merely to avoid an imaginary per-conversion charge. Search is currently Manual CPC (ECPC off), and Conversion measurement itself is free. Keep paid-click controls, accurate first-party/Ads diagnostics, clinical privacy boundaries and existing paused Near Me ad group until the review supports another decision.
- **EVIDENCE / NOT YET A DECISION:** Current Google Ads `Calls from ads` is Primary, Every, but whether to make it One, whether to set Google-hosted Local Actions Secondary, how to implement extra alert/auto-rule limits, whether to alter price/$240 vs $250 or Walk-In copy, whether to remove/keep a competitor negative, or whether to retry Near Me all require their specified current readback and clinic approval. This entry does not preapprove those interventions.
- **AUTHORITY:** `ROADMAP.md` §3A/3B and `docs/GOOGLE_ADS_COST_CONTROL_CONVERSION_STRATEGY_2026-11-10.md` describe gated next actions; Google Ads account itself remains source of truth. Protect the privacy and booking source-of-truth architecture; no PHI in marketing platforms.

## Google Ads budget drift and owner decision pending — 2026-11-15

- **OBSERVED, NOT APPROVED:** Urgent Search daily average is $36 following Nov 11 Recommendations-path $10→$36 change; owner screenshots show Auto-apply History 0 active recommendations. Exact operator/automaticity remains unproven.
- **PROPOSAL, NOT EXECUTED:** Restore Urgent average budget $36→$10 (campaign stays ENABLED), Traveler $5 stays ENABLED, Near Me stays PAUSED; requires explicit owner confirmation, billing and readback.
- **EVIDENCE:** Nov 9–15 $189.83 served spend/51 clicks/16 phone_calls/6 Ads calls; Walk-In still attracts Near Me queries $59.33/17 clicks. Neither absence of ad calls nor local actions proves completed-visit outcome.
- **PRICE:** Owner-confirmed Urgent from $250. Targeted proposal fixes 3 $240 website displays, staging/CI and production checks still pending. See `docs/GOOGLE_ADS_RESTART_SPEND_NEAR_ME_AUDIT_2026-11-15.md`.

## Acquisition measurement and Matomo scope — approved 2026-11-11

- **OWNER DECISION:** Urgent Care starting visit price is **$250** (not the stale $240 site amount). Keep actual inclusion/conditional claim accurate; correct website/booking/service displays to source-of-truth $250 through validated release. Walk-In acceptance remains an independent clinic fact to verify.
- **OWNER DECISION:** Implement **full** Matomo acquisition/marketing/booking-funnel/completed-business-outcome analytics using existing self-hosted `https://matomo.soria-ai.fr/`; plan and acceptance in Issue #142. Do not limit to page views or arbitrarily forbid meaningful legal event tracking. Do not leak medical form content or override applicable privacy/consent obligations; secure/aggregate/track only appropriate data and confirm admin permissions before deployment.
- **EVIDENCE, NOT MARKETING LABEL:** `web` is generic/legacy; `other` unknown/referrer fallback; `production-verification` source provenance is unverified (not a canonical Source in current repo). Verify record-level metadata before including in acquisition ROI. `google_organic` is intended unpaid, not automatically proof.
- **NOT YET VERIFIED:** Google Ads Auto-apply subscription settings, recommendation application History and automated rule configuration cannot be directly read via connected Windsor.ai. Campaign recommendations **are not proof Auto-apply is enabled**. Do not guess, toggle, raise spend or change bidding without actual account settings and reasoned review.

## Domains

The final clinic-domain migration is approved as a controlled cutover.

Production:
- `drfarahvipurgentcare.com`
- `api.drfarahvipurgentcare.com`
- `admin.drfarahvipurgentcare.com`

Staging:
- `staging.drfarahvipurgentcare.com`
- `api-staging.drfarahvipurgentcare.com`
- `admin-staging.drfarahvipurgentcare.com`

The old `*.drfarah.proxbenovh.cloud` hosts are transition/rollback compatibility hosts only. Keycloak remains on `keycloak.soria-academie.fr`.

Staging and production admin hostnames are deliberately separate so a `dev` deployment cannot overwrite the production admin SPA. See `docs/migration/FINAL_DOMAIN_CUTOVER.md` for the detailed historical cutover procedure and gates where still relevant.

## Infrastructure placement

- **Frontend (public + admin):** static output on Hestia / BM1.
- **API:** FastAPI on K3s / BM2, Traefik ingress.
- **Database:** PostgreSQL, dedicated database and credentials for `drfarah`.
- **Admin auth:** Keycloak realm `drfarah`, client `drfarah-admin`, PKCE S256.
- **Registry:** `harbor.proxbenovh.cloud/devops-project-harbor/drfarah-api`.

Current email transport and production evidence are maintained in the live technical handoff/runbook; do not use older transport wording in this file as a substitute for current configuration evidence.

## Product scope

- Booking-first, minimal-navigation product.
- The legacy website is a research input, not a migration template.
- Phase 1 excludes clinical AI, EHR integration, lab interpretation, online payment unless separately approved, and AI phone receptionist.
- Growth/marketing work may create evidence-backed landing pages and tracking requirements, but changes follow repository/Jenkins controls.

## CI/CD

- Jenkins-only deployment.
- No secrets in Git — safe examples/references only.
- Proposed changes use separate branches/PRs; `dev` integrates/stages and `main` represents production.
- Normal promotion is `dev -> main` after validated integration/staging gates.
- Production-only hotfixes must be back-merged/reconciled into `dev` immediately.

## Environment isolation

- Separate Kubernetes namespaces for staging and production:
  - `drfarah` — production.
  - `drfarah-staging` — staging.
- Separate Deployments, Services, Ingresses, Secrets, PVCs and PostgreSQL instances per environment.
- Frontend staging and production have separate Hestia docroots.
- Jenkins mapping: feature/fix/docs branches validate, `dev` deploys staging, `main` deploys production after approval.
- Measurement implementation must preserve staging/production analytics isolation.
- See `docs/architecture/ENVIRONMENT_ISOLATION.md` for full rationale.

## Recurring Google Ads review and no-auto-apply decision — 2026-11-23

- **OWNER FINANCIAL CONTROL RETAINED:** Urgent Search daily average remains $10; Traveler Search $5. On 2026-11-23 live `REPORT=recommendations` showed `CAMPAIGN_BUDGET` suggesting **$110/day** for Urgent (11×); **NOT APPROVED OR APPLIED**. All 26 proposals remain undismissed as observed. Do not confuse dismissal with rejecting a proposal for now; no Google Ads `Apply` or `Dismiss` API write was made. Google projected `costMicros` / `conversions` do not prove billed cost or completed visits.
- **REVIEW POLICY:** No unattended recommendation application, dynamic image enablement, Performance Max opt-in, broader keyword additions, or Smart Bidding migration. Each candidate requires live context, patient outcome economics, ad/landing compliance and owner signoff before any write.
- **RECURRING GOVERNANCE:** Adopt `docs/OPERATIONS_RECURRING_CADENCE.md` R01–R12: weekly Monday Recommendations review and paid search terms/Rules/Billing; weekdays budget/schedule/health; weekly Friday source→completed-visit reconciliation and docs; biweekly SEO; monthly invoice/economics; post-change CI/release checks. Evidence log and next-due required for every cycle; don't close recurrent work after one pass.
- **CURRENT KNOWN GAP:** 20 KEYWORD recommendation texts/match types were not returned by the summary; review incomplete at per-keyword level. Separate dated audit `docs/GOOGLE_ADS_RECOMMENDATIONS_REVIEW_2026-11-23.md`. Next weekly review Mon 2026-11-30 Pacific. Operator-triggered Jenkins is not a running unattended scheduled review.

## Live API Auto-apply subscriptions readback — 2026-11-23

**FACT:** Jenkins direct Google Ads API v26 `REPORT=auto_apply` returned **zero recommendation_subscription records**, zero ENABLED and zero PAUSED with a passing build and 8/8 Python regression tests. This is **not a global proof of no automation**; Google Ads native Rules, manager scripts, scheduled changes, policy automation, billing and historical Recommendations-path actors remain to be checked separately. **No change to Auto-apply subscriptions or other live Ads settings was made.** Include this check in recurring R06 review.

## Proposed keyword selection / clinic confirmation gate — 2026-11-23

**EVIDENCE, NOT AN OWNER APPROVAL:** All 20 live Urgent Walk-In Google Ads KEYWORD recommendations were read back: Exact match, suggested $4 CPC bid each; current actual Keyword overlap and qualified-visit performance unknown. Analyst completed individual triage **6 conditional shortlist, 9 hold, 5 do not add now**. No keywords/bids or budgets changed. Full reasons `docs/GOOGLE_ADS_KEYWORD_RECOMMENDATIONS_REVIEW_2026-11-23.md`. Until owner/Dr. Farah confirms true unscheduled walk-in acceptance, last-admission rules, service suitability, geographic area and outcomes, **do not add**. If clinically and economically justified, propose at most 1–2 exact high-intent tests under unchanged owner-approved $10/day budget, following explicit owner approval, baseline, close-variant/duplicate audit, and rollback.

**CI and communications:** `PR-144/17` root Jenkins SUCCESS, exact feature SHA `5a7a1ce...` green; PR merge still conflicts with latest dev documentation and requires reconciliation/new SHA verification. Draft Dr. Farah English update stored `docs/DR_FARAH_BUSINESS_UPDATE_2026-11-23.md`; publishing/sending not implied by saving. R02 weekly recommendations remain recurring.

## Urgent-care patient-intent prioritization and outstanding clinic workflow promises — 2026-11-23

**NEW OWNER FACT:** Dr. Farah's practice truly evaluates urgent-care cases, and a meaningful share of intended patients need prompt/same-day attention. Therefore `urgent care near me`, `closest walk in urgent care` and `open urgent clinic` are **potentially relevant patient search intents**, not automatically negative keywords simply because they are high-spend/local. Verified Nov 16–20 term `urgent care near me` in Walk-In spent $92.13, 24 clicks, 2 platform conversions, but completed patient source remains unverified.

**ANALYST EVALUATION, NOT ADS-ACCOUNT WRITE:** With the new clinical context, reclassify 20 Exact $4 CPC-bid recommendations from preliminary 6 conditional / 9 hold / 5 reject-for-now to **8 conditional urgency candidates / 7 hold / 5 do not add now**. Detailed list and exact cost interpretations in `docs/GOOGLE_ADS_URGENT_CARE_MARKETING_EVALUATION_2026-11-23.md`. No Google suggestions applied. Before any 1–2 keyword trial, first confirm existing keyword/negative/close-variant overlap, service intake and local range, same-day landing/call funnel, and explicitly obtain owner budget/bid approval; current Urgent average $10/day, Traveler $5/day unchanged. A proposed $4 CPC bid is neither a charge per keyword nor a fixed daily cost. Google’s $110/day proposal is **not approved**; normal full-month average-budget examples (unchanged $10→$110) imply $304→$3,344 monthly charging-limit references, not actual expected costs.

**PENDING OWNER COMMITMENTS TO DR. FARAH, NOT DELIVERED:**
- Issue #147: repair public same-day online booking, presently excluded by `frontend/booking.js` start-tomorrow logic and potentially wrong UTC clinic-day serialization; requires service/clinical cutoff and cross-timezone/regression acceptance. No booking code change or production deployment claimed.
- Issue #148: private Telegram channel/bot with prompt generic admin-only booking notifications *after confirmed booking*, no PHI, bot token in secure server secret, delivery retries/deduplication; no bot/channel or live integration claimed.
These are P0 conversion/operations prerequisites, not evidence of a feature already delivered.

**DECISION OWNER:** Dr. Farah to validate true walk-in rules, urgent vs emergency scope, last appointment/admission, geographic area, real qualified calls/seen patient counts and approximate collected revenue. Clinical ad copy/sitelink/image approval remains hers. No marketing platform writes follow from drafting her progress update.


## Owner-approved development and release strategy — 2026-12-05

**DECISION:** Routine implementation and tests occur directly on `dev` rather than a new feature branch for each task. Owner reports 20–30 minutes per Jenkins build; target **two full build cycles**, integrated dev/staging then main/production, instead of three. Batch coherent code/test/docs changes in one commit/ref update where possible. After exact dev CI and staging/clinic acceptance, inspect full diff and main ancestry; where repository rules permit promote exact tested dev SHA non-forced to main (no redundant promotion-PR build), then verify main CI/deploy/smoke. Honor required PR/review/protection if applicable; no bypass, force push, or skipping tests. Risky/concurrent work may need an isolated feature branch. Existing successful feature PRs are integrated safely. Earlier mandatory feature-first strategy superseded. Authoritative details: `docs/GIT_RELEASE_STRATEGY.md` §3. Actual Jenkins trigger/protection settings were not changed; extra builds may still occur under existing configuration or when fixes are required.

**CURRENT BOOKING EVIDENCE:** PR #149 exact SHA `77b19f8a10be3fb31cad5c9f5aa173b1367d1ee8` GitHub Jenkins SUCCESS. Integrated dev staging and production acceptance still pending; Issue #147 stays open.


## Telegram Admin notification architecture and release checkpoint — 2026-12-05

Owner requested Issue #148 execution after main green. Verified exact release SHA `f22a3597c8fca4cdb1264d37d5123c801a39b6ff`, main/5 SUCCESS, owner staging acceptance. Telegram is opt-in with private clinic-admin channel, independent staging/prod bot and secret, fixed generic notification plus authenticated Admin portal, no patient details, durable outbox and bounded retries. Booking request remains pending until clinic confirmation. No external send from transaction, no retroactive notification when disabled; ambiguous provider responses may duplicate a generic alert. Require clinic privacy/security approval, stage synthetic test and exact dev CI before production. Runbook `docs/TELEGRAM_ADMIN_NOTIFICATIONS_RUNBOOK.md`. No bot credential or live activation yet.


## Appointment removal and Telegram cutover — 2026-12-06

Owner accepted Telegram staging end-to-end (sent=1, failed=0), disabled staging (enabled=false, pending=0), chose same bot/channel for sequential production reuse. Exact green dev `5361764...` promoted to main; production activation/smoke pending. For admin appointment removal (#150), default to reversible archive, not physical destruction: clinic-admin only, terminal status required, preserve appointment and linked records, restore visibility without status change or email. Active appointment cancellation remains explicit. No permanent purge policy approved. CI/staging gates apply.


## Staging capacity parity and CI fixture lifecycle — 2026-12-06

Paired runtime check proved identical hours, service durations/buffers and scheduling logic, but 3 occupied staging appointments (2 CI) vs 0 production on Dec 7. Staging noon availability is a data/test contamination issue; do not copy production patients or remove unverified non-CI records. CI creates with reserved authenticated source=ci only on staging, requires 201 plus duplicate 409, cleans exact returned ID immediately in finally, and retains age-based orphan recovery. Smoke window now starts clinic-local today with 5-minute smoke-only safety margin. API cleanup restricted to staging and nonempty valid token. Five local mocked script tests passed; API and deployed Jenkins evidence pending. Reopen #147 until Monday real same-day acceptance; keep Telegram production activation and admin promotion gated.


## Independent Google Ads management — 2026-12-06 (owner decision, #151)

Owner requested permanent first-party Google Ads API/Jenkins infrastructure rather than relying on Windsor or paid connector subscriptions. Existing reporting credential/Google Data Manager unchanged. Separate management service account with direct Standard access only to advertiser 652-510-3588; no admin or manager-wide access. Separate credential and manual job, restricted Jenkins ACL, reviewed immutable source. ValidateOnly default, explicit typed plan and preflight/hash including state + source, manual APPLY gate, sparse update and verified readback; reject drift in approved $10/$5 budgets, Manual CPC, 15 schedules, $4 keyword cap. No raw mutation endpoint/input or automatic recommendation apply. Initial scope exact keyword status/paused add, exact Urgent campaign negatives, existing Urgent RSA copy only; expand reviewed adapters when needed. No spending authorization inferred from infrastructure approval. New tests/live permission and GAQL verification pending. Existing Windsor changes: one live readback-verified booking sitelink, four exact negatives and two paused positives with provider write receipts (independent readback pending). Clinic policy approval and existing keyword/negative coverage still govern keyword activation. Never share credentials in chat or Git.


## Controlled RSA batch and approval handoff — 2026-12-06 (#151)

Owner requested consolidated approved changes in one build. First single RSA validate succeeded; first apply failed closed before mutation due to declarative environment override, even after manual input. Fix local approval scope and explicit withEnv handoff; preserve human/digest guards. Add bounded 2–5 distinct RSA-only batch using AdsService mutate partialFailure=false, all before states included in digest, revalidation, atomic API operation and each readback. For current run combine both active Urgent RSA copy additions, preserve existing descriptions/pins/URLs/status. New source requires fresh validation, one batch APPLY with manual approval. No mixed batch or automatic write, no new keyword enabling before clinical readiness, no increase in budgets. Jenkins live acceptance pending.


## First-party Ads operator coverage and selected keyword authorization — 2026-12-06

**DECISION:** Owner directs continuing with our own Google Ads API/Jenkins infrastructure rather than Windsor.ai for current operations. Expand necessary typed, tested adapters without removing the scope, validation, manual approval, state-drift, budget and readback safeguards. No broad spending authority inferred from infrastructure expansion. Owner specifically requests activation of the two previously selected existing Exact Walk-In criteria 707363207732 and 851240975646, preserving current bids and budgets. Verify live status first (prior Windsor execution receipt absent), coverage and factual clinic intake before APPLY; do not repeat an already enabled target. Other recommendations (budget increase, automated bidding, unreviewed dynamic imagery) are not approved.
