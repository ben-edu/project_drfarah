# PROJECT HANDOFF — Dr. Farah VIP Urgent Care

> **Live unified resume document.** Continue from this file + `ROADMAP.md`; live systems remain authoritative for their own state.

**Last updated:** 2026-12-06  
**Repository:** `ben-edu/project_drfarah`  
**Canonical branch:** `dev`  
**Production branch:** `main`  
**Canonical roadmap:** `ROADMAP.md`

---

## 0AE. 2026-12-06 — Owner directs first-party API expansion and remaining selected keyword activation

**DECISION:** Owner explicitly requests direct Google Ads API/Jenkins as the primary path, no Windsor for these operations; extend necessary typed capabilities rather than relying on external subscription. Owner explicitly authorizes enabling the two selected existing Exact keywords (no bid or budget increase). Previous Windsor activation attempt had no returned execution receipt in chat; actual live keyword state unknown, verify before any write. Clinical acceptance/claim accuracy and keyword coverage still need verification; owner wants no unnecessary delay. 

**CODE:** Add scoped keyword_bid and keyword_update_batch (2–5 distinct Exact Walk-In targets, one atomic adGroupCriteria request, current coverage + source fingerprint, fresh guard/revalidation/manual gate and per-target readback); keep $4 CPC ceiling, $10/$5 budgets and existing schedule. Add read-only operator_review composite selection and regression cases; exact CI and live acceptance pending. See docs/JENKINS_GOOGLE_ADS_MANAGEMENT_RUNBOOK.md §7 and docs/ads-plans/urgent-keyword-enable-2026-12-06.json. No current live change from this code commit. Remaining broader direct API adapters documented in runbook; no unlimited raw mutate or new privileges.

**NEXT TODAY:** after exact new dev CI green, reporting job on dev REPORT=operator_review, summary, Nov 23–Dec 5 (or chosen closed period). Verify REPORT_SOURCE_COMMIT, actual two keyword statuses/text/CPC, negative coverage, recent RSA policy/strength, settings and recommendations. If both already ENABLED, no repeat; if both PAUSED and reviewed coverage/claims pass, repin management job to exact green SHA, VALIDATE reviewed keyword batch then same plan/digest APPLY with explicit Jenkins approval; if one paused use single typed plan. Confirm live readback and guard. Promote exact accepted dev to main only after CI/staging and full diff/ancestry; verify production CI/smoke. Then doctor-facing English report with actual evidence (booking same-day deployed, Monday clinical-day acceptance outstanding; Telegram verified; ads changes and spend; no false completed-visit claim). Defer recurring cadence setup, billing/Rules native check, #144 cleanup, Matomo/SEO and remaining adapters not essential for today's activation; retain in roadmap. No direct Jenkins console/action access in ChatGPT; operator runs jobs. No production ref move yet.

---

## 0AD. 2026-12-06 — Corrected management Jenkins APPLY /7 accepted (#151)

**FACT — operator-supplied Jenkins console evidence:** GitHub exact dev `7274865eea6a93234514c5669eac5a811662ea37` Jenkins dev/6 SUCCESS. Management VALIDATE (15:04 console) checked out this exact SHA, 15 mocked tests passed, OPERATOR_APPROVAL=NOT_REQUIRED, APPROVAL_HANDOFF=false, two RSA operations, validateOnly request b5RO747LhEvm06QssK65LQ, VALIDATED_ONLY and SUCCESS. Reviewed digest `554cfc7a35639ac36715aaf8808c37a617b84690433cc5a11f2604a670118774`.

**FACT — actual approved write:** [management /7 console](https://jenkins.proxbenovh.cloud/job/drfarah-google-ads-management/7/console), owner ben approved exact source/digest at 15:07:28 console time. OPERATOR_APPROVAL=GRANTED, APPROVAL_HANDOFF=true, matching live plan/guard, revalidation request Fyh7Q0J4mxwBzZD2Qzeb8g PASS, actual validateOnly=false request _DUKBOQrtSmsJOOJNT6x3Q, returned both intended resources. READBACK at 15:07:41 for ads 829963008380 and 829832740743; MANAGEMENT_RESULT=APPLIED_VERIFIED, Finished SUCCESS. Both now 15 headlines (all original 10 retained plus five reviewed additions) and four unchanged descriptions; runner verifies ad status, URLs, full copy and post-write guard. Urgent $10/day and Traveler $5/day, Manual CPC and 15 schedule entries preserved. No keyword, campaign, budget, bid or schedule mutation in this batch. The previous manual approval defect is operationally resolved; do not repeat APPLY or reuse its digest. Evidence is the operator console including direct API readback, not a separately authenticated Jenkins session by ChatGPT.

**FOLLOW-UP / DATA_GAP:** Both RSA readbacks immediately after write had adStrength=PENDING, approval=UNKNOWN; no assertion of policy approval, improved strength, resumed delivery or conversion uplift. Run next read-only inventory (also capture REPORT_SOURCE_COMMIT to finish reporting source migration evidence) and check policy/strength again in next normal review if still pending. Keep two previously added Exact keywords PAUSED until clinic intake/working-day acceptance. Docker temporary credential config warning recurred; cleanup trap is present, actual cleanup not independently checked. No credentials in evidence. #151 management write gate passed; retain issue open for remaining reporting source marker/preservation and release closure; do not retire #144 until source and preservation checks. Main unchanged at 6e92a018ac7ef62a52652fc560646d9870790a8a. Next release: verify exact new dev head CI, ancestry, complete diff and required staging/owner acceptance before main promotion; keep working management job pinned to the tested SHA unless another reviewed code change warrants repinning. R02 Dec 7 LA and clinic outcomes/booking #147 follow-up remain queued. No OpenProject status independently verified.

---

## 0AC. 2026-12-06 — Ads inventory and live validate-only accepted; approval handoff fix and RSA batching (#151)

**FACT:** Exact dev c5a605d23a63006f33b1cccb6aa179d9f3aad0ed dev/5 SUCCESS. Operator repointed reporting job, ran all 13 inventory reports SUCCESS, independently confirmed booking sitelink and four Exact competitor negatives ENABLED, two $4 Exact positive criteria 707363207732 / 851240975646 PAUSED. Urgent Walk-In RSA 829963008380 POOR, Beverly Hills RSA 829832740743 AVERAGE, both policy APPROVED. Management job full SHA with Lightweight checkout disabled; 12 mocked tests passed; live PROBE validateOnly SUCCESS (request EwVcPchHA-67oJD6GZmHJQ). Live single RSA VALIDATE 14:17 SUCCESS (request lE3Fw7m3qRLXQREiCtcuUQ), digest 3f536bec4f50cfd12bc346c5f0dc654542102cb817c2048b345642e29c5839c8. APPLY build /5 at 14:25 owner approved, same digest, but Python failed closed at "Jenkins manual approval required" before any mutate call. Root cause: declarative environment ADS_HUMAN_APPROVAL=false overshadowed later env assignment; no Ads mutation from failed build.

**Correction:** approval and execution now share local CPS boolean, input precedes credential binding, explicit withEnv handoff, shell checks MODE/approval and logs nonsecret OPERATOR_APPROVAL / APPROVAL_HANDOFF. Python hash and human gate retained. Also implement bounded rsa_batch (2–5 distinct rsa_copy plans within existing authorized Urgent groups only), same AdsService request, partialFailure=false; validate all as one, hash source/guard/all before states and operations, re-read immediately before write, verify all returned resources and both ad copies plus guard. No mixed batches, arbitrary mutations, or automatic retries. Added mocked tests for atomic request, wrong digest/missing approval/source drift, duplicates/mixed plans, state drift and malformed results; new CI/live acceptance pending. Current reviewed plan `docs/ads-plans/urgent-rsa-batch-2026-12-06.json` retains all 10 headlines + 4 descriptions per ad and adds 5 factual headlines each. Supersedes single RSA plan for this run; old digest invalid under new SHA. Owner requested consolidated execution; one fresh batch VALIDATE and one manually approved batch APPLY, not separate runs per ad. No keyword activation until clinic acceptance/actual weekday and coverage; no spend/budget/bidding/schedule changes.

**NEXT:** exact correction dev CI green, operator repin management job to new reviewed full SHA (Lightweight checkout OFF), run VALIDATE with saved batch JSON and blank hash. Confirm APPROVAL_HANDOFF=false, validateOnly true, 2 operations, fresh digest; then APPLY same source/JSON/hash with manual input, verify APPROVAL_HANDOFF=true, real mutation and both READBACK entries + APPLIED_VERIFIED. No live write claimed until evidence. Main remains prior accepted SHA, promotion only after new dev/management acceptance. Old PR #144 branch still retained pending reporting source marker and preservation checks. Reporting cadence/clinic follow-up remain pending.

---

## 0AB. 2026-12-06 — Booking/Telegram release accepted; permanent direct Ads operations (Issue #151)

**FACT:** Exact prior integrated release `6e92a018ac7ef62a52652fc560646d9870790a8a` dev/main identical, main/7 SUCCESS. Owner confirmed staging CI residual cleanup remaining=0; Dec 7 public Urgent availability parity 31 slots, first 09:00 PST both environments. Owner confirmed production Admin archive and synthetic booking notification delivered through Telegram; Issues #148 and #150 CLOSED. No independent Kubernetes status readback for Telegram; owner E2E is the evidence. Issue #147 remains open ONLY for real clinic-local working-day same-day acceptance (Monday Dec 7); no fake new production booking needed. Cancel/archive any remaining verified owner synthetic appointment as appropriate.

**FACT:** Nov 23 sent clinic report (Handoff 0V) asked walk-in/intake/catchment, answered calls/booked/seen/source and collected revenue; response still pending. Latest live read-only Ads full_audit Nov 23–Dec 5, operator Jenkins SUCCESS Dec 6: Urgent served cost $142.50 / 39 clicks / 1,135 impressions / 1 primary conversion / 50 all conversions / 2 phoneCalls, Traveler zero served. Walk-In $91.52/27/0, Beverly Hills $50.98/12/1. Visible search terms $118.71/33 clicks (83.3% cost coverage). Urgent $10 / Traveler $5, Manual CPC, 15/15 schedule PASS; 28 undismissed recommendations (22 Exact keywords at $4 suggested bid, 1 budget $20, 1 maximize conversions, 1 RSA, 2 RSA strength, 1 dynamic images). No enabled auto-apply subscriptions returned; native Rules/Billing remain pending. R02 Nov 30 unverified/missed, Dec 6 cycle recorded Issue #146; next Dec 7 LA. Served cost is not billed cost; conversions not completed patients.

**OWNER-APPROVED Ads changes completed via Windsor (no budget increase):** campaign 24414014329 Book Urgent Care sitelink asset 446389393831, live link readback ENABLED; four exact competitor negatives (Cedars Sinai Beverly Hills, Cedar Sinai Wilshire, Kaiser Permanente urgent care near me, Concentra urgent care near me), prior spend $19.19, write receipt only; two exact positive keywords `urgent clinic open near me` and `urgent care near me walk in clinic` in 199388744537, $4 bid each, created PAUSED, write receipt only. No additional budget/strategy/schedule mutation. Positive enabling and RSA still need live inventory, dedup and clinic-accurate scope. Windsor general reads blocked by free-plan account limit; selective asset reads/writes work. No paid plugin required.

**DECISION #151:** Owner requested permanent independent Google Ads API management. Port eight reviewed read-only reporting files from PR #144 into current dev without overwriting newer canonical docs; retain feature ref until operator repoints existing job and verifies new source. Add static `inventory` incl paused/unserved keywords, campaign/group/shared/account negatives, RSA text/strength/policy, account/campaign/ad-group assets. Separate manual `jenkins/google-ads-management/Jenkinsfile` uses new dedicated credential `drfarah-google-ads-management-sa-json`, direct Standard access to advertiser 652-510-3588, not manager-wide/admin. Default PROBE is validateOnly on an existing paused exact candidate; no writes. Implement typed single-operation VALIDATE/APPLY for positive Exact keyword status/paused add, exact campaign negative add, existing RSA copy (preserve pins/URLs/status); hash of source SHA, current guard/keyword coverage/before and operation; Jenkins manual input gate, revalidate, recheck, execute and read back. No arbitrary GAQL/mutate, budget/bidding/schedule/activation of campaigns, auto-apply, or credential in source. Initial implementation only, new mocked tests and live GAQL/permission checks pending. Sitelink writes and other campaign mutations are future typed adapters; no full universal writer claimed.

**NEXT IN ORDER:** exact new dev CI green; operator repoints `drfarah-google-ads-api-validate` to dev and runs inventory; create dedicated service account in same enabled Cloud project with Standard direct Ads access, store secret file in restricted Jenkins scope; create manual `drfarah-google-ads-management` pipeline from reviewed immutable commit, run MODE=PROBE with plan/hash blank. Send nonsecret console results, never key. Verify four negatives/two paused positives and RSA, address any query/permission errors, formulate exact plans; only after successful validation and explicit approval run APPLY. Keep read-only recurring scheduler separate; no scheduler configured yet. No OpenProject connector available in this session; issue #151 is GitHub evidence, not fabricated OpenProject status. Retire #144 feature only after preserved code and job repoint acceptance; no main promotion in this step.

---

## 0AA. 2026-12-06 — Staging capacity disparity diagnosed; CI fixture teardown correction

**Runtime evidence (operator paired read-only diagnostic, 01:15 PST):** Staging deployed image 5361764..., production f22a3597... at time of diagnostic. Scheduling service identical Git blob 7d6a77f3... in both; appointments router differs by notification integration. Both active hours Mon–Fri 09:00–17:00, same four service duration/buffer settings; no blocked periods on Dec 7. Staging had three non-cancelled appointments overlapping Dec 7 (two source=ci, one non-CI), production zero. Urgent/traveler 19 vs 31 choices, first 12:00 vs 09:00; mobile 16 vs 28, first 12:15 vs 09:15; rejuvenation 15 vs 27, first 12:15 vs 09:15. Data occupancy explains observed discrepancy, not scheduling logic. Non-CI row must be identified by authorized operator; never assume it is synthetic. No live record was removed by assistant. No production data copied into staging. GitHub main/6 later SUCCESS, but actual runtime image after build still requires readback.

**#147 REOPENED:** Previous owner staging acceptance was not a real same-day test. Sunday clinic closed; Monday Dec 7 working-hours acceptance pending. #150 archive on dev/3 pending when diagnostic arrived; cancel and archive only verified synthetic non-CI appointment, confirm availability. Existing CI cleanup retained one-hour orphan recovery and previously left every successful fixture until next build. Corrected Jenkins smoke to use LA today..+13, validate timestamps, choose earliest safe slot (five-minute test-only margin), require initial 201 and duplicate 409, exact source=ci ID teardown in finally; production host rejected. API cleanup restricted to staging + nonempty authenticated token; exact ID deletion still filters source=ci, age-based fallback unchanged for orphan fixtures. Five exact-blob standard-library mock tests passed locally (both Git blob hashes checked); API/Postgres tests added, Jenkins live integration pending. Process kill/lost create response may still leave an orphan for age-based cleanup; not a guarantee of zero residue under all failures.

**Sequence:** finish current dev build(s), run read-only paired diagnostic again and authorized staging-only cleanup of residual CI fixtures after no smoke is running; inspect normal test row via Admin, archive/restore acceptance #150. Exact final dev CI/staging acceptance before further main promotion. Telegram main/6 SUCCESS verified but production activation remains held until operator confirms readiness/clinic approval and same-day decision; staged bot disabled. Monday test production availability only, synthetic same-day booking on staging; retain #147 open. No new clinical schedule or lead-time rule.

---

## 0Z. 2026-12-06 — Telegram staging accepted and promoted; admin appointment archive

**TELEGRAM #148:** Owner confirmed synthetic CLI message and normal staging booking delivered in private channel; queue `enabled=true,pending=0,sent=1,failed=0`. Then disabled staging and restarted; readback `enabled=false,pending=0,sent=1,failed=0`. Owner chose sequential reuse of same bot/channel, not concurrent delivery. Exact dev SHA `5361764eb3000a6560a3b2d66e59a7aa9675b93c` Jenkins dev/2 SUCCESS, staging accepted; promoted non-forced to main on Dec 6 after ancestry/diff check. Production CI/deployment and separate production-only secret, clinic privacy approval, synthetic check/test still pending. No token or channel ID in repository. See Issue #148; code deployment is not live activation.

**ADMIN #150:** Owner reported inability to delete test/cancelled appointments. Current SPA had only status update; API had no admin delete/archive. Implemented direct-dev reversible "Remove from list (Archive)" and "Restore appointment", Archived filter, clinic-admin server-side authorization; active appointments must be cancelled first using existing status/email flow. Terminal statuses cancelled/completed/no_show can be archived; no physical deletion, no clinical record, attribution, or Telegram history removed; no additional email on archive/restore. Migration 0006 adds separate appointment_archives table with actor and time for current archived state; restore removes marker, logs operation. Archived rows excluded from default list, staff cannot access archived detail/list, status changes blocked until restored. Scheduling unchanged; cancelled/no_show already free slot; completed record retained. Tests added for auth, terminal guard, archive/list/detail/restore/idempotence, preservation of appointment/outbox and no email. JS syntax checked; full CI/staging pending. Do not claim permanent deletion or approved retention/purge policy. Test booking from Telegram can be cancelled then archived after dev deployment. No real data mutated.

---

## 0Y. 2026-12-05 — Same-day booking production green; Telegram Admin notifications implementation

**BOOKING #147 RELEASE VERIFIED:** Owner confirmed staging and main build green; GitHub exact SHA `f22a3597c8fca4cdb1264d37d5123c801a39b6ff` Jenkins main/5 SUCCESS. Both permanent branches were identical at this release before starting #148. Same-day booking fix is released. No new clinical intake/lead-time rule was introduced; owner acceptance is of the implemented availability workflow. Branch cleanup audit in Issue #141: 7 contained, 5 unique requiring archive; no branch/tag deletion performed by connector, operator script pending readback. PR #144 code remains unmerged; preserve it.

**TELEGRAM #148:** Direct-dev implementation (no feature branch): opt-in durable PostgreSQL/SQLite outbox revision 0005, enqueue in same transaction as committed non-CI public booking, separate worker with conditional lease, bounded retries and 429 handling, generic static message + authenticated environment-specific Admin link, private numeric channel validation, disabled by default, optional independent namespace-specific K8s secrets. Existing booking and email flow not dependent on external network response; no patient details or appointment identifiers sent; exact-once external delivery not guaranteed on ambiguous response. Clinic privacy approval/membership required; notification timing may be sensitive. Added API tests and updated migration bootstrap revision checks. No token, channel, secret, test message or real appointment created. Exact dev CI/staging and operator setup remain pending. Runbook `docs/TELEGRAM_ADMIN_NOTIFICATIONS_RUNBOOK.md`. Next: CI, private staging channel + bot, optional secret, synthetic check/test and E2E, owner acceptance, main promotion + production smoke.

---

## 0X. 2026-12-05 — Owner-approved direct-dev strategy; same-day booking PR #149 CI green, integration prepared

**NEW AUTHORITATIVE EXECUTION POLICY (supersedes earlier feature→dev→main instructions):** The owner reports each Jenkins build typically takes 20–30 minutes and explicitly requests routine development and testing directly on `dev`, then promotion of the validated integrated snapshot to `main`. Target two full builds (dev/staging and main/production), not a routine third feature build. Batch code/tests/docs into one coherent commit/ref update; retain exact-head CI, staging/clinic acceptance, main ancestry, complete diff, and production smoke. No force pushes, skipping required checks, or premature production promotion. Where allowed by actual repository rules, use non-forced fast-forward of the exact approved dev SHA to main to avoid redundant promotion-PR builds; otherwise honor required PR checks. Separate feature branches are exceptions only. See `docs/GIT_RELEASE_STRATEGY.md` §3 and `docs/DECISIONS.md`. Jenkins configuration was not changed; existing PR builds or retries can still add cycles.

**BOOKING #147:** User supplied Jenkins SUCCESS; GitHub independently confirmed `continuous-integration/jenkins/pr-head=success` for PR #149 head `77b19f8a10be3fb31cad5c9f5aa173b1367d1ee8` (PR-149/1). The seven code/test files are being integrated unchanged into dev together with this policy/documentation update in one history-preserving commit (parents: prior dev `4598d66cb7cbc4557f2f7a368713e4a515f92923` and the tested feature SHA). No new feature branch or duplicate feature build requested. Integrated dev CI/staging and clinic intake/last-admission acceptance remain pending, then production promotion and smoke. No claim of production fix, live booking, or Ads change. Main last read `37794a7490ff338e1648fd788b0c38527fef838a`; final integration SHA recorded in Git/issue evidence after ref update. The existing dev→main draft PR #145 is legacy workflow; do not treat it as approved or merge before staging acceptance.

---

## 0W. 2026-12-05 — Same-day booking fix implemented; PR #149 ready for CI, staging and clinical acceptance

**OWNER REQUEST:** Begin Issue #147 now. No newer clinic response confirming additional minimum lead-time or admission policy supplied. Preserve existing configured services, working hours, buffers, and pending appointment confirmation semantics; don't promise walk-in availability or guaranteed immediate admission.

**CODE (feature branch `fix/same-day-booking-147-20261205`, PR #149 → dev; exact head `77b19f8a10be3fb31cad5c9f5aa173b1367d1ee8`):** `frontend/booking.js` previously requested tomorrow onwards and serialized UTC/browser calendar dates. Now compute clinic-local today in America/Los_Angeles, request 14 inclusive calendar dates, label current-day slots Today, provide explicit phone fallback if none today, distinguish no slots from API failure, drop elapsed slots, refresh after conflict or expired/invalid working-hour slot, and ignore stale availability responses. `frontend/book.html` includes notices, accurate wording and versioned script. `api/app/services/scheduling.py` now applies effective working-hour dates per clinic calendar day, with sorted/deduped slots; no new business hours, lead-time rule, capacity limit, or POST validation relaxation. The server still rejects past, outside-hours, blocked, and conflicting requests. No real appointment or Google Ads action performed.

**TEST EVIDENCE:** Executed actual feature booking JS and committed regression harness `scripts/tests/test_same_day_booking.js` in a credential-free JS evaluator: **7 scenarios PASS** (UTC rollover, spring/fall DST, today + elapsed slots + 409 recovery, no today with future slots, API error, elapsed while waiting, stale-response rejection). Added same script to Jenkins frontend validation. Added **3 API tests** in `api/tests/test_availability.py` and `api/tests/test_appointments.py`: same-day future slots/blocks/buffers/closing, dated schedule/weekend, synthetic pending booking + 409 repeat and 422 past. **API tests and Jenkins exact-head CI not yet verified** at this checkpoint; GitHub PR #149 mergeable=true, draft, no reported checks yet.

**RELEASE STATUS:** PR #149 OPEN/DRAFT, branch based on dev `bf2294da9f59dc2b371276cf14f61661010e7071`. Production main unchanged as last read `37794a7490ff338e1648fd788b0c38527fef838a`. No merge/deploy. Next verify actual Jenkins PR #149 exact head success; merge to dev after checks; staging synthetic test (same-day active clinic hours, no actual patient email; existing authorized CI smoke route), mobile/timezone and clinic intake policy/last admission verification; then controlled main release and production smoke. Saturday Dec 5 is not a suitable day to require nonempty live same-day slots under normal Mon–Fri hours. Issue #147 stays OPEN until production acceptance. Issue #148 Telegram remains separate. Update Handoff and Roadmap when gates pass.

---

## 0V. 2026-11-23 — Dr. Farah business report SENT by owner; move to same-day booking execution

**OWNER CONFIRMED:** The revised clinic-facing progress report was sent to Dr. Farah on 2026-11-23. Sent communication concerns completed Ads budget/dayparting, 26 recommendation audit, urgent-care keyword intent and cost, and outstanding promised same-day booking/Telegram admin alerts. **Response from Dr. Farah is pending**; do not fabricate service, walk-in, last-admission, revenue or attribution decisions.

**NEXT EXECUTION ORDER:** 1. Prioritize Issue #147 same-day online availability (frontend currently starts tomorrow; clinic-local date UTC serialization bug). Build isolated feature branch, test future same-day availability, clinic timezone/DST, zero slots/call-first fallback, backend working hours/conflicts; secure Dr. Farah intake/last admission requirements before live deployment. 2. Issue #148 staff-only Telegram booking alerts with generic notification and token/destination secret only in secure config, after committed booking and idempotent retries; do not put PHI in Telegram. 3. Reconcile recurring marketing recommendations with Dr. Farah responses and clinic aggregate patient outcomes, keep $10 Urgent and no auto-apply.

**CURRENT RELEASE CHECK:** GitHub root PR #144 exact checked head `7f8df3d...` CI SUCCESS (Jenkins PR-144/18), but PR is still DRAFT / `mergeable=false` against rapidly changing `dev`, so do not merge blindly. PR #145 `dev→main` has SUCCESS exact head Jenkins PR-145/19 and is clean, but remains DRAFT pending staging release/owner acceptance; `main` not promoted. Distinguish CI success from production booking fixes.

---

## 0U. 2026-11-23 — Urgent-care patient intent prioritized; same-day booking / Telegram admin notification registered as open promises

**OWNER CLINICAL-CONTEXT CLARIFICATION:** Dr. Farah's practice genuinely delivers urgent care and many intended patients need urgent evaluation. This changes marketing **priority**, not live Ads authorization: urgent/near-me/walk-in/open-now search themes are worth retaining and carefully testing IF medically appropriate intake and accurate office-hours/last-admission claims can be supported. Original conservative 20-keyword triage 6 conditional/9 hold/5 avoid is superseded by a **provisional urgency-focused 8 conditional candidates / 7 hold / 5 avoid**; analyst evaluations, costs and all 20 text rows in `docs/GOOGLE_ADS_URGENT_CARE_MARKETING_EVALUATION_2026-11-23.md`. No keywords, bids, budget, RSA, sitelinks or other recommendation applied. At most 1–2 proposed Exact high-intent keywords after live existing-coverage review, true walk-in policy and owner authorization. Historic `urgent care near me` = $92.13/24 clicks/2 Ads platform conversions (Nov 16–20) in Walk-In, not 2 verified completed visits. "Near me" is not automatically irrelevant.

**PROPOSAL COST EXPLANATION:** All 20 Google-suggested Exact keywords propose max CPC $4, not $4 daily per keyword and no incremental budget by themselves. Sitelinks/RSA/images are normal billable **clicks** within campaign budget (no separate fixed fee), but can redistribute/accelerate spend; exact change unknown. Google's suggested Urgent **$110/day** would raise average daily budget by **+$100/day (11×)** versus owner-approved $10. Illustration for normal unchanged full-month campaign charging-limit reference **$304 vs $3,344**; NOT spend prediction with Mon–Fri ad hours, budget adjustments or separate Local Services. Maximize Conversions can change CPC allocation without a separate platform subscription fee; PMax may add budget if new standalone campaign is configured. Hold automatic bidding, PMax and dynamic imagery pending verified qualified/completed visits and clinic content approvals. Dr. Farah should decide clinical service claims, walk-in acceptance/last admission, preferred geographic reach and whether to approve future bounded experiments.

**P0 OWNER COMMITMENTS — BOTH NOT IMPLEMENTED / NOT DEPLOYED:**
- **Same-day online appointments Issue #147:** Existing `frontend/booking.js` `loadAvailability()` begins tomorrow (`start.setDate(start.getDate() + 1)`), and date serialization uses UTC rather than clinic LA day. Backend can generate future same-day slots subject to business hours/blocks/appointments, but full end-to-end behavior not yet tested; exact fix requires clinic timezone, minimum notice, capacity, duration/buffers, conflicts, DST, clinical cutoff and staging verification. Fix promised to Dr. Farah, currently root cause identified and engineering work OPEN.
- **Telegram admin new-booking alert Issue #148:** Owner promised private Telegram channel/bot that promptly notifies Admin after each confirmed booking. Not created/integrated/tested here. Enforce secure bot secret, role-controlled admin membership, post-commit event/dedupe/retry, generic **no-PHI** notification (no patient identities, medical data, sensitive appointment details) with link to authenticated Admin. No Telegram alert is live.

**MARKETING/BOOKING RELATIONSHIP:** Urgent-intent visitors may be deterred if online same-day booking is unavailable; until verified fix, a truthful phone-first urgent clinic CTA is reasonable, not a guarantee of same-day immediate admission. Admin notification accelerates staff response but doesn't itself reduce Google CPC. Confirm emergency vs urgent-care boundaries and service pricing truth ($250 starting urgent evaluation) with Dr. Farah. Updated doctor message `docs/DR_FARAH_BUSINESS_UPDATE_2026-11-23.md` explicitly mentions both outstanding commitments, seven recommendation categories, cost exposure and the clinic metrics needed.

**ONGOING:** Issue #146 weekly Google Ads recommendations/quality, cost, calls→completed patients; daily budget/hours checks; QA after booking/notification deployments. Never equate Google Ads conversions with completed patients or promise unsupervised execution. Feature reporting PR #144 and dev→main PR #145 release gates remain separate from actual Ads account changes; validate exact head before any merge.

---

## 0T. 2026-11-23 — All 20 recommended keywords reviewed; root Jenkins PR-144/17 green; doctor update drafted

**VERIFIED LIVE KEYWORD RECOMMENDATIONS (owner-supplied 10:05 Jenkins `REPORT=recommendation_keywords`):** `ROWS=20`, each `EXACT`, `recommendedCpcBidMicros=4000000` ($4 proposed bid), all for Urgent Search `24414014329` / Walk-In ad group `199388744537`; `Finished: SUCCESS`. Every term individually evaluated with reasons in `docs/GOOGLE_ADS_KEYWORD_RECOMMENDATIONS_REVIEW_2026-11-23.md`: **6 conditional shortlist, 9 hold, 5 do not add now**. NONE approved/added. Exact match can include same-intent close variants; current keyword duplication and direct patient outcomes are unverified. At $10/day budget, propose at most 1–2 bounded trial terms after owner confirms walk-ins, patient eligibility, geographic radius/hours and reception outcome data.

**ROOT CI VERIFIED:** Owner-supplied Jenkins `project_drfarah/PR-144/17` console ends `SUCCESS — all required stages completed`, `Finished: SUCCESS`. GitHub status at feature SHA `5a7a1ce02a4b72ec469aa74f617e95b83d98fd74` is `continuous-integration/jenkins/pr-head = success`. Earlier `This commit cannot be built` error no longer applies to THIS checked SHA, though historical root-cause cannot be inferred from the supplied tail. **Release still blocked by Git merge conflict**: PR #144 `mergeable_state=dirty` vs newer `dev` due independently updated canonical `PROJECT_HANDOFF.md`, `ROADMAP.md`, `docs/DECISIONS.md`. Merge strategy: preserve newer canonical dev docs, integrate tested feature read-only reporting code, recheck exact new SHA/CI before merging. Successful PR CI does not imply staging acceptance or release to main.

**DOCTOR COMMUNICATION:** Concise English draft, clinic decisions/weekly KPI requests, and plain-language 26 recommendation dispositions saved to `docs/DR_FARAH_BUSINESS_UPDATE_2026-11-23.md`. Requires confirmation of 2 visits' Google Ads attribution, calls answered/qualified, bookings/completed visits, approximate collected revenue, true walk-in/admission policy, allowed services and geographic catchment. No PII/PHI requested. Do not claim all 26 recommendations approved or that RSA/Sitelink actual text/image proposals were evaluated; those content details remain for clinic review.

**ONGOING:** Every Monday R02 recheck recommendations (next Nov 30 LA); R06 account `auto_apply` read returned 0 subscriptions, but Rules/scripts must still be independently inspected. Clinic schedule 15/15 PASS for three enabled campaigns; Urgent $10, Traveler $5. No new Ads mutation in this review. Production PR #145 remains draft; main not changed.

**IMMEDIATE NEXT:** align conflict-prone feature docs with canonical dev without losing historical evidence, green exact-head PR#144 CI, merge feature→dev, verify dev/staging, then inspect dev→main diff and promote PR#145 only after verified production gate. Separate clinic business/medical approvals and finance data pending.

---

## 0S. 2026-11-23 — Auto-apply direct readback succeeded, keyword detail + Jenkins root CI still open

**OWNER-SUPPLIED LIVE JENKINS (09:41, account `6525103588`):** Dedicated `drfarah-google-ads-api-validate` ran the new `Python reporting runner regression tests` stage and **all 8 tests PASS**, then read-only `REPORT=auto_apply` returned **ROWS=0**, `AUTO_APPLY_SUBSCRIPTIONS total=0 enabled=0 paused=0`, `AUTO_APPLY_REVIEW=NO_ENABLED_SUBSCRIPTIONS_RETURNED; CHECK_ACCOUNT_RULES_SEPARATELY`, `Google Ads API read-only reports SUCCESS`, `Finished: SUCCESS`. Therefore **no enabled Google Ads recommendation auto-apply subscriptions were returned from the API in this verified snapshot**. This does NOT exclude account/manager-level automated Rules/scripts, past Google Ads Recommendations-path budget changes, or another campaign's future automation. Nothing was enabled/disabled. Docker login emitted a transient credential-store warning; this is not credential disclosure in this supplied log and did not fail the build, but secure credential-helper handling remains an ops hardening item.

**20 KEYWORD DETAILS OPEN:** The successful `REPORT=recommendations` showed 20 KEYWORD proposals but did not include keyword text or match type. Read-only `REPORT=recommendation_keywords` is implemented in draft PR #144 (not included in the 10-preset `full_audit`) but **has NOT produced live console output**. Cannot truthfully say that 20 individual suggested keywords were inspected until owner runs dedicated SCM Jenkins with `REPORT=recommendation_keywords, OUTPUT_FORMAT=summary`; review each candidate against clinic offerings/price/policy and historic paid-search terms and do not add them automatically.

**ROOT CI INVESTIGATION STATUS:** GitHub PR #144 head `5a7a1ce02a4b72ec469aa74f617e95b83d98fd74` returned Jenkins status `pending`, `This commit is being built` pointing to `PR-144/17` as checked Nov 23; older heads returned `error: This commit cannot be built`. Jenkins root PR job console URL could not be read without authentication; no cause of the historical CI error can be verified from GitHub's abbreviated status alone. Distinguish passing standalone Google Ads reporting regression job from root project CI. Feature PR remains draft. Production PR #145 exact previously checked head `4729fb4...` returned SUCCESS (PR-145/7), but staging+owner acceptance/production release smoke still required; **main not changed by this work**.

**RELEASE / REPORT GATE:** User wants a short understandable Dr. Farah note only after 20 keyword detail and root CI analysis. We can already report the 26 type-level recommendations, $110 unapproved budget suggestion, schedule PASS for all 3 and 8 regression tests/auto_apply zero. A per-keyword conclusion or root CI root-cause resolution must not be invented; a doctor-facing report should remain provisional or clearly describe those as pending if delivered before their logs.

**NEXT:** (1) Jenkins operator `REPORT=recommendation_keywords`, `OUTPUT_FORMAT=summary`; (2) inspect Jenkins PR-144/17 Console Output if it fails (and any previous `This commit cannot be built` builds), or verify completed CI green; (3) record per-keyword dispositions, then finalize doctor's concise English update with explicit clinic request for weekly aggregate Ads-linked answered calls, booked/completed visits and approximate revenue, no identities/clinical notes; (4) continue R01-R12 cadence and controlled feature→dev→main release.

---

## 0R. 2026-11-23 — Direct auto-apply subscription audit implemented; pending Jenkins readback

**FOLLOW-UP CODE IN FEATURE PR #144 (still unmerged):** Added `REPORT=auto_apply` read-only GAQL for `recommendation_subscription.type/status/create_date_time/modify_date_time`. Google's v26 field docs confirm selectability. The report prints how many subscription types are ENABLED vs PAUSED, without modifying them. The direct Google Ads `full_audit` now includes **10** report presets. A new `recommendation_keywords` detail report remains available on-demand, not included in full_audit. **Both new GAQL reports and the relocated credential-free test stage still need owner-run Jenkins live validation.**

**R06 RECURRING CONTROL:** When verified, use `auto_apply` weekly Mondays plus manual native UI Rules/scripts/history; absence of subscription rows cannot rule out other Ads automations. Recurring operations are documented in `docs/OPERATIONS_RECURRING_CADENCE.md`, and analysis of the 26 current Google recommendations in `docs/GOOGLE_ADS_RECOMMENDATIONS_REVIEW_2026-11-23.md`. All 26 remain read-only proposals; no Apply or Dismiss was invoked. PR #144 root CI gate still needs exact-head successful validation, separate from standalone Jenkins.

---

## 0Q. 2026-11-23 — Weekly review cycle recorded; keyword detail pending; Jenkins test isolation repaired

**RECURRING R02 cycle completed:** Live 2026-11-23 `REPORT=recommendations` = 26 undismissed; seven types, including 20 KEYWORD and campaign budget suggestion $110/day (not authorized). Dated assessment in `docs/GOOGLE_ADS_RECOMMENDATIONS_REVIEW_2026-11-23.md`, next weekly due Monday Nov 30 (Pacific). Durable R01–R12 operational schedule in `docs/OPERATIONS_RECURRING_CADENCE.md`, tracking Issue #146. This is a recurring activity, **not permanently complete**.

**ENGINEERING FOLLOW-UP (feature PR #144 only):** Added separate read-only `REPORT=recommendation_keywords` GAQL to expose actual suggested keyword text/match type/optional recommended CPC (not included in original 26-row summary); live run is **PENDING**. Kept `full_audit` at nine reports. Discovered isolated root Jenkins `API — tests` mounts just `api/`, so regression test under `api/tests/` couldn't see `scripts/` and `jenkins/` in that container. Moved runner regression test to `scripts/tests/test_google_ads_report_runner.py` and inserted a credential-free Python 3.12 stage in dedicated SCM Google Ads Job before its credentials are bound. **New test stage and keyword detail query not yet live-run.** This fixes an independently verified test design problem but does NOT prove that the Jenkins PR-head `This commit cannot be built` problem is fixed. Root PR-144 CI output needs actual diagnostic Console.

**PRODUCTION RELEASE GATE:** Draft PR #145 `dev→main` Jenkins `PR-145` was reporting SUCCESS for its then-current head as of this session, but `dev` keeps moving because Docs/Handoff are updated often; require a fresh exact-head green and actual staging $250 price/service/booking evidence before promotion. `main` unchanged as last verified; **no deployment or main merge performed**.

**NEXT:** (1) ask operator to run dedicated Jenkins `REPORT=recommendation_keywords`, `OUTPUT_FORMAT=summary` on latest feature branch; confirm Python regression stage passes and review term intent; (2) get root `PR-144` Jenkins Console Output for `This commit cannot be built`, then exact-head CI; (3) stage and promote reviewed dev→main only through approved strategy; (4) follow R01–R12 recurring program, including billing/Auto-apply and patient visit linkage.

---

## 0P. 2026-11-23 — Google Ads 26 live recommendations reviewed; recurring operations cadence established

**LATEST OWNER-SUPPLIED JENKINS `REPORT=recommendations` (displayed 09:16 2026-11-23):** 26 undismissed Google Ads v26 recommendations, successful read-only production report: 20 KEYWORD, 1 CAMPAIGN_BUDGET, 1 MAXIMIZE_CONVERSIONS_OPT_IN, 1 PERFORMANCE_MAX_OPT_IN, 1 RESPONSIVE_SEARCH_AD, 1 SITELINK_ASSET, 1 DYNAMIC_IMAGE_EXTENSION_OPT_IN. Urgent Search `24414014329` recommendation proposes **$110/day**, versus live owner-approved and read-back-verified **$10/day**. **NO recommendation accepted, dismissed or applied.** Budget, automated bidding, Performance Max and images are on hold; RSA/Sitelink require reviewed copy/landing; KEYWORD content missing and needs details before per-keyword decisions. Google's optimization forecasts are not patient outcomes. Source and analysis: `docs/GOOGLE_ADS_RECOMMENDATIONS_REVIEW_2026-11-23.md`; next review **Monday 2026-11-30 Pacific**, also immediately after material Ads change.

**RECURRING PROGRAM:** `docs/OPERATIONS_RECURRING_CADENCE.md` + GitHub Issue #146 are now the authoritative operations checklist with IDs R01–R12, frequencies, LA timezone, owners/roles, sources, evidence capture, escalation and explicit next-due. Highlights: weekday budget/schedule/health scan before clinic 08:30; Monday weekly recommendations, search terms, spend/Auto-apply/finance check; Friday patient-call→booking→completed-visit/source review and docs/PR backlog; biweekly GSC; monthly billed invoices and economics; after every change CI→staging→production smoke and update Handoff. Recurring does **NOT** mean completed forever or automatically scheduled: Jenkins GitHub SCM hook does not schedule weekly checks. Manual operator runs until an actual safe scheduler is configured and tested.

**LATEST PROVEN CLINIC AD SCHEDULE:** 15/15 windows Mon–Fri 08:30–16:30 `America/Los_Angeles` across all three enabled campaigns; `SCHEDULE_COMPLIANCE=PASS` (owner-supplied 2026-11-23 Jenkins). Urgent $10/day / Traveler $5/day verified, original "near me" ad group PAUSED. These are live Google Ads account changes already made, independent of Git branch release.

**RELEASE:** PR #144 feature→dev remains Draft, latest previously observed root Jenkins `error: This commit cannot be built`; separate reporting Job success does NOT unblock root CI. PR #145 dev→main is Draft, prior Jenkins PR checks may have succeeded at a prior SHA, but the head tracks `dev` and changes as more docs land. DO NOT promote without exact-current-head CI, staging, complete diff and release smoke. `main` last verified SHA `37794a7490ff338e1648fd788b0c38527fef838a`. Direct Jenkins PR-144 Console Output is unavailable to assistant without operator evidence.

**NEXT IN ORDER:** (1) fetch 20 KEYWORD details via GAQL read-only and review intent/copy; (2) inspect root PR-144 Jenkins Console, fix real CI root cause, pass exact-head tests; (3) validate integrated staging and promote only approved dev snapshot to main; (4) execute the R01–R12 recurring operations cycles and maintain event-driven docs. No Ads writes in this review.

---

## 0N. 2026-11-23 — Local Services ad hours also set; three-campaign readback required

**FACT / LIVE WRITE SUCCESS:** After completing Urgent and Traveler Search Mon–Fri 08:30–16:30, Google Ads connector `set_ad_schedule` also successfully changed **enabled Local Services campaign `23637947414`** to Monday–Friday 08:30–16:30 `America/Los_Angeles`. Five previous schedule windows were replaced with five new ones; no pause, budget, targeting or bid changes. The clinic's request now has successful write responses for **all three campaigns that were ENABLED in the 2026-11-22 API account report**, with Legacy Smart PAUSED. Still verify **read-after-write actual window state**, especially Local Services, rather than claiming this is definitively enforced indefinitely.

**UPDATED READ-ONLY AUDIT:** `schedules` GAQL query and runner compliance expectation now include all three IDs `24414014329`, `24404901753`, `23637947414`. Expected **15 ENABLED schedule windows** exactly, 5 per campaign, weekdays 08:30–16:30. Any mismatch prints `SCHEDULE_COMPLIANCE=DRIFT_OR_INCOMPLETE` and does not mutate Ads. New query has NOT been run against production yet; GAQL compatibility on Local Services needs first Jenkins run.

**NEXT:** Run SCM Jenkins report `REPORT=schedules, OUTPUT_FORMAT=summary` (or full_audit); capture actual entries and compliance. Review PR #144 Jenkins CI (previous `This commit cannot be built`) separately. Native billing/Auto-apply and first-party patient attribution remain outstanding.

---

## 0M. 2026-11-23 — Dr. Farah request closed on writes, schedule readback added, PR CI blocker

**CLINIC REQUEST:** Dr. Farah reports 2–3 Google Ads calls/day and two in-clinic patients last week (owner-reported, cannot confidently attribute every visit to Ads). She requested Search ads weekdays only with 16:30–16:45 Pacific cutoff, 45–60 min before 17:30 closing.

**ALREADY DONE Nov 22 (Google Ads tool success):** Urgent Search budget $36→$10/day, retained ENABLED; Traveler Search stays $5/day and ENABLED. Both Search campaigns have replacement Mon–Fri **08:30–16:30 America/Los_Angeles** schedules, no weekends; 21 API Change Events were captured, and the later live budget readback independently verified Urgent $10. Local Services not modified.

**NOV 23 PROGRESS:** New read-only `schedules` GAQL report added to `google_ads_reporting.py`, exposed in CLI and `jenkins/google-ads/Jenkinsfile` choices; `full_audit` now contains 8 reports. `scripts/google-ads-report-runner.py` prints exact schedule rows and `SCHEDULE_COMPLIANCE=PASS` only if both campaigns have precisely Mon–Fri 08:30–16:30; deviations labeled `DRIFT_OR_INCOMPLETE` (no automatic Ads write). Added unit tests, docs/runbook. **New schedules report has NOT yet been run in Jenkins**. Requires operator-run Build and console evidence (or validated GitHub-hook auto-trigger).

**CI BLOCKER:** PR #144 is draft; checked PR head `e4dda10` Jenkins status = `error`, description **"This commit cannot be built"**, URL `https://jenkins.proxbenovh.cloud/job/project_drfarah/job/PR-144/7/display/redirect`. No direct Jenkins Console Output reader is available. This is separate from successful reporting Job; exact CI root cause unknown. Must inspect the PR #144 Jenkins job console and restore green CI before merge.

**NEXT:** Read actual schedule windows through `REPORT=schedules` (or `full_audit`), confirm compliance; retrieve PR-head CI failure console; check actual billed spend and native Ads Auto-apply/rules; then review PR #144 to merge to dev and switch this Jenkins reporting job SCM branch from feature to dev. Track post-change call/visit outcomes vs spend and retain privacy boundaries.

---

## 0L. 2026-11-22 — SCM Google Ads full_audit and new summary mode PASSED (operator-supplied console)

**LIVE ACCEPTANCE (22:36 Jenkins console, Google Ads account TZ America/Los_Angeles):** After extracting formatter into `scripts/google-ads-report-runner.py`, the owner ran `drfarah-google-ads-api-validate` with `REPORT=full_audit`; all 7 read-only API reports returned and finished `Google Ads API read-only reports SUCCESS` / `Finished: SUCCESS`. New `summary` logic ran successfully (`SEARCH_TERMS_SUMMARY`, `PAID_TERM`, `CHANGE_TYPES` were printed). This definitively clears the previous Groovy/Python syntax blocker. This console excerpt does **not** include the checkout commit SHA or Build number, so don't ascribe an unverified SHA or number to the passing build.

**Budget verification (read-after-write from Ads API):** Campaign Urgent Search `24414014329`, budget `15988400106` now **$10/day** (`amountMicros=10000000`) and `ENABLED`. Traveler Search `24404901753`, budget `15989903931` **$5/day**, `ENABLED`. Paused Legacy Smart budget $30/day. API Local Services budget record $0.01 is not proof of Local Services billed limit. All reported budgets unshared.

**Actual returned DATE WINDOW 2026-11-16..22 (5 dated rows, Nov 16–20 only, Urgent Search):** **$216.17 served cost**, **58 clicks**, **1,876 impressions**, **15 metrics.phoneCalls**, **6 platform conversions**, **32 allConversions**. Missing Nov 21–22 daily rows not proof of zero spend. This interval predates the late-Nov-22 budget/schedule changes; do not evaluate post-change efficiency from it. Served cost is not billed cost. The clinic's separately reported 2 patients last week are not attributable to these Ads rows absent matched patient-source/outcome evidence.

**Ad group split:** Walk-In Same-Day `199388744537`: $154.34/41 clicks/3 platform conversions/1,648 impressions (**71.4%** of campaign cost). Beverly Hills `196894367450`: $61.83/17 clicks/3 platform conversions/228 impressions. Separate Near Me group `204328258769` remains PAUSED and $0 for window; this DOES NOT block broad near-me search terms in Walk-In.

**Search Terms (summary; 201 rows, 17 paid):** 46 reported term-clicks and $170.45 term-level cost vs 58 campaign clicks and $216.17 campaign cost; Search Terms coverage is not exhaustive. Single phrase `urgent care near me` cost **$92.13**, 24 clicks, 2 platform conversions **within Walk-In**, equivalent 42.6% of all campaign spend during this window. Since it produced counted platform conversions, **do not blindly negative the generic phrase**. Other paid competitor-name, insurance-intent and broad terms need contextual evaluation before applying targeted negative keywords. No keyword changes made.

**Change Events:** 21 events (1 campaign budget resource and 20 campaign criterion changes), all Google Ads API; evidence corroborates Nov 22 budget/schedule writes. These Change Event selected fields do not independently expose all actual hours; separate Ad Schedule readback remains prudent.

**REMAINING:** Verify native Ads billing and Auto-apply settings, post-Nov-22 spend/call/visit outcomes under new $10/day + weekday schedule, and (if relevant) narrow keyword/match-type safeguards after contextual review. PR #144 still draft/unmerged; new full_audit passing console is operator evidence, PR-head CI result checked separately. No further Ads write triggered by reporting test.

---

## 0K. 2026-11-22 — Repaired SCM reporting job after Python/Groovy escape failure

**FACT:** Owner reran Jenkins `drfarah-google-ads-api-validate`, SCM checked out `ba17e55e817b37e3b66efd64235833d0f8ef3d50` and failed with Python `SyntaxError: unterminated string literal` on inline summary formatter `replace("\\n",...)`. This is a Groovy triple-single-quote escape-processing failure, **NOT** Google Ads authorization or platform budget state. The job failed before API reads; it performed NO Ads changes.

**FIX ON FEATURE BRANCH (draft PR #144):** Extracted report formatter/date checking into independent stdlib Python `scripts/google-ads-report-runner.py`; Jenkinsfile now bind-mounts and executes it, no Python heredoc. Added regression tests `api/tests/test_google_ads_report_runner.py`, testing paid-term summaries, raw output, invalid dates and absence of embedded Python. See `docs/JENKINS_GOOGLE_ADS_REPORTING_RUNBOOK.md`. GitHub commits from this repair are unmerged; **no Jenkins execution of repaired source yet**.

**NEXT:** Owner to rerun Jenkins Build with Parameters (`REPORT=full_audit`, `OUTPUT_FORMAT=summary`), inspect `REPORT_SOURCE_COMMIT`, final success, then bring back concise budget and paid-terms output. Do not infer API connection loss or Ads state mutation from this parser failure. Keep PR draft until passing.

---

## 0J. 2026-11-22 — Jenkins SCM pipeline execution confirmed (partial console evidence)

**OWNER-SUPPLIED CONSOLE TAIL (timestamp 21:39 LA-unverified Jenkins host time):** `Google Ads API read-only reports SUCCESS`; `Finished: SUCCESS`. Source was the Google Ads reporting pipeline and final stages returned `search_terms` followed by `changes`. User-provided pasted log begins **midway through Search Terms**, so it **does not contain** account/budgets/campaigns/daily/ad_groups sections or the full Search Terms response. Do not claim complete report inspection based on this truncated excerpt.

**Visible Search Terms excerpt:** 117 search-term rows for Urgent campaign `24414014329`, ad group `199388744537`; in the **visible subset only**, 250 impressions, 0 clicks, $0 served cost, 0 platform conversions. Includes competitor and broad queries, but these rows alone do not establish paid waste; do not apply broad negatives solely from zero-cost impressions. To judge paid leakage, examine full ordered paid terms from earlier in the output.

**Change Event live readback:** `row_count=21` on 2026-11-22; one `CAMPAIGN_BUDGET` entry for Urgent budget `15988400106` at Ads-account time 12:24:27, and 20 `CAMPAIGN_CRITERION` entries for Urgent `24414014329` at 12:25:08 and Traveler `24404901753` at 12:25:10, all `GOOGLE_ADS_API`. Supports real change audit for the already-approved $36->$10 budget and Mon-Fri 08:30–16:30 schedules, although the Change Events excerpt itself does not include old/new amounts or the full weekday windows. Earlier write actions returned success for target state. No further Ads changes performed.

**POST-RUN OPERATOR IMPROVEMENT (new commit after the successful build):** `jenkins/google-ads/Jenkinsfile` now includes `OUTPUT_FORMAT=summary|raw` with `summary` default. In summary mode it prints all small account/budget/campaign/daily/ad_group reports, but replaces verbose Search Terms with aggregate clicks/impressions/cost and top 20 **paid** terms, and replaces verbose Change Events with resource-type counts and 8 recent changes. `raw` still prints full JSON for forensic audits. This changed Jenkinsfile was **not yet executed**; requires next Jenkins build to validate. Do not mistake the earlier success for validation of the updated formatter.

**NEXT:** Verify `budgets` readback shows `amountMicros=10000000` for `15988400106`; review full performance and expensive search terms rather than a truncated tail. Improve operator pipeline output ergonomics if needed (summarized paid terms + artifact), avoid printing service-account credentials or storing healthcare-sensitive search strings in public GitHub. PR #144 still pending review/merge.

---

## 0I. 2026-11-22 — Direct Ads production API passed; approved budget and weekday scheduling applied

**LIVE WRITE CONFIRMED by Google Ads connector:** Urgent Search campaign `24414014329` budget changed from $36/day to **$10/day** (`10000000` micros). Campaign was not paused. Traveler Search `24404901753` retains **$5/day**. Both campaigns received replacement Ad Schedule rules Monday–Friday **08:30–16:30** in **America/Los_Angeles**, no Saturday/Sunday windows. Ads account response confirmed success for both campaigns: Urgent replaced 5 previous schedule windows; Traveler replaced 7. Do not assume other campaign types (Local Services) changed. Official clinic site publishes Mon–Fri 08:30–17:30 and weekends closed; earlier 16:30 cessation is owner-requested.

**CLINIC-REPORTED RESULT (not verified attribution):** Dr. Farah says approximately 2–3 calls per day from Google Ads last week and two patients visited. This is an owner-reported business outcome and must not be conflated with platform phoneCalls or conversion counts; no patient identifiable information recorded. Weekly period/lead attribution not independently verified.

**SCM JENKINS FILE:** New separate pipeline `jenkins/google-ads/Jenkinsfile` added to feature branch / draft PR #144. It parameterizes full_audit, account, campaigns, budgets, daily, ad_groups, search_terms, changes plus LA-local date range; reuses existing secure Jenkins credential and pinned Harbor image; `checkout scm` supports GitHub-driven changes without editing an inline Script. Existing `drfarah-google-ads-api-validate` Jenkins job still needs **ONE-TIME UI switch** to Definition=`Pipeline script from SCM`, repository `https://github.com/ben-edu/project_drfarah.git`, branch `feature/google-ads-api-readonly-reporting-20261122` until PR #144 merge (then `dev`), Script Path=`jenkins/google-ads/Jenkinsfile`. No Jenkins connector access to change job or start builds; new SCM pipeline itself **not yet Jenkins-executed**. Existing inline job pinned old SHA and WILL FAIL after feature branch advanced if rerun without switching to SCM.

**PENDING:** Execute SCM Jenkins full_audit, review live report anomalies and GAQL; verify Google Ads UI readback of budget and both ad schedules, check native Auto-apply Recommendations and billed-cost ledger, consider conversion pipeline vs owner-reported patient outcomes. Do not claim PR #144 production merged or any delivery deployment. Ad schedule is a hard served-hours constraint but reduced hours/budget can limit leads.

---

## 0H. 2026-11-22 — Direct Google Ads API reporting foundation (review PR)

**FACT:** Existing Data Manager API handles outbound offline conversion ingestion, not Google Ads cost/keyword/Change Event reads. A separate read-only Google Ads v26 SearchStream client, bounded GAQL report presets, CLI, and mocked tests are proposed in feature/google-ads-api-readonly-reporting-20261122. No Ads settings/budget/production deployment modified. Source specification: docs/GOOGLE_ADS_DIRECT_API_READONLY_2026-11-22.md.

**DATA_GAP / NEXT:** Confirm current Google Cloud project's Google Ads API activation and Explorer-or-higher production access, service account presence in Ads customer 652-510-3588 (or authorized manager), and run a real read-only account/campaign/budget query. The existing Data Manager credential's authorization for Google Ads reporting is unproven. Developer tokens were sunset September 9, 2026; Cloud project now controls API access. Preserve existing P0 spend controls and don't treat GAQL cost as billed cost or platform conversions as patients.

---

## 0G. 2026-11-15 — Urgent Ads budget raised, near-me queries in Walk-In, price fix proposed

**CRITICAL LIVE FINANCIAL FACT:** Urgent Search currently ENABLED with $36/day average (earlier owner-authorized $10), Traveler Search ENABLED $5/day. Google Ads Change Event Nov 11 16:16:34 shows $10→$36 via `GOOGLE_ADS_RECOMMENDATIONS`; **does not prove Auto-apply**. Owner screenshot Auto-apply History 0 enrolled and no rows, Manage shows one apparently checked Remove redundant keywords but saved state unknown. Next: verify Change History actor and Billing, obtain explicit owner confirmation to restore Urgent to $10 while keeping ENABLED; no Ads mutation done.

**RESTART METRICS (Nov 9–15, LA timezone):** $189.83 served cost/51 clicks/1,148 impressions/16 phone_calls/6 ad-call conversions/55 All Conversions; Nov 12/13 $71.98 each. Whole Nov 1–15 $471.50/119 clicks/25 phone_calls/11 counted calls/89 All Conversions, not actual patients or billed-cost ledger. Two groups: Beverly Hills $93.07/23 clicks/6 counted calls, Walk-In $96.76/28 clicks/0 counted calls. Dedicated Near Me PAUSED, but Walk-In served `urgent care near me` for $59.33/17 clicks/0 calls; historic Near Me $160.09/40 clicks/0 counted calls/22 local actions. Do not unpause/delete blindly or exclude all Near Me intent; require real clinic outcomes.

**SITE PRICE WORK:** Owner-approved Urgent starting price $250; review candidate changes exactly 3 obsolete website $240 price displays to $250, no API/booking/Ads Tag changes. CI and staging approval before production. Matomo full implementation Issue #142 remains planned, awaits account access. Authoritative report `docs/GOOGLE_ADS_RESTART_SPEND_NEAR_ME_AUDIT_2026-11-15.md`, work issue #110. Current main unchanged at this checkpoint.

---

## 0F. 2026-11-11 — actual Ads control audit, Source forensics and full Matomo authorization

**OWNER DECISIONS:** Keep Urgent and Traveler Search currently ENABLED at pre-existing $10/$5 average daily budgets; Near Me PAUSED. Actual Urgent Care starting price is **$250** per owner; the Ads RSA already shows $250 but existing landing and potentially other site displays say $240, so next web fix is the **site**, once all price locations and service metadata are audited. The owner also directs a **complete Matomo acquisition + funnel + completed-visit measurement project** using existing `https://matomo.soria-ai.fr/` (Issue #142), not a token pageview-only implementation. Need platform access/site ID and design validation to deliver, not reason to discard useful capabilities.

**LIVE ADS TECHNICAL READ (Windsor.ai, 2026-11-11):** Urgent Search #24414014329 ENABLED and Traveler #24404901753 ENABLED; dedicated nonshared budget IDs `15988400106` $10 and `15989903931` $5 (reference count 1). Beverly Hills effective ad-group Max CPC $4.50, Walk-In $4, paused Near Me $4.50, traveler groups $3.50/$4/$3.50; keyword-level CPC null/inherit group bids. Recommendations include `CAMPAIGN_BUDGET`, `MAXIMIZE_CONVERSIONS_OPT_IN`, sitelink and creative/asset suggestions. **These are only recommendations, NOT evidence Auto-apply is on.** Connector lacks direct Auto-apply subscription/rule settings or writes. Google Ads native UI Manage/History and Bulk actions Rules are the exact next control-plane inspection; no settings were changed. Nov 10 reported served spend changed between data reads ($3.37→$20.23); verify `Billed cost`, overdelivery credits and historical Nov 7 budget drop before judging unexpected fees.

**SOURCE CLARIFICATION FROM USER:** Reserve Admin has `web`, `other`, `production-verification` in addition to Google labels. `frontend/app.js` classifies Google Ads by ad-click ID or paid UTM; `booking.js` relies on source snapshot but its fallback can say `google_organic` for `utm_source=google` without checking CPC. API prefers nested attribution when present; generic `web` is accepted legacy source and appears in tests, `other` unknown, `production-verification` not found in current repo as a canonical marketing channel. **Never count the latter as a valid patient lead or automatically call it synthetic without record provenance**. Review nonclinical record-level attribution + test with paid ID/UTM before tagging channels; source and patient-reported origin should be separate. The earlier 22 Near Me local actions = 6 directions + 15 engagements + 1 site visit, not 22 actual visits.

**MATOMO EXECUTION:** Full scope established in Issue #142; owner instance URL alone does not grant administrator/API access. Preserve meaningful cross-page acquisition/source/booking funnel and completed-visit metrics with event/goal server/JS architecture, compatibility with existing first-party source and privacy-safe data handling. Evaluate sensitive page tracking on actual lawful design, not blanket exclusion of useful operational measurement. Distinguish website phone-click from connected/qualified telephone call. Do not double-count Ads conversions or transmit symptoms/form fields/PHI to Google or Matomo.

**EXACT NEXT:** (1) Google Ads native Auto-apply Manage/History, account settings, automated Rules/scripts, billed vs served with exact account evidence; (2) verify public/API price locations then test and promote owner-approved $250 website correction with normal CI; (3) attribution provenance and Matomo service/site access, implement full Issue #142 end to end; (4) call→book→completed visit dashboard, only then choose bidding/near-me expansion. Read-only audit document `docs/GOOGLE_ADS_AUTO_APPLY_SOURCE_MATOMO_AUDIT_2026-11-11.md`. No campaign/Tag/site live edits in this checkpoint.

---

## 0E. 2026-11-10 — owner-approved continued Search activity and no-conversion-fee strategy

**OWNER DECISION (this turn):** Preserve current ENABLED state of Urgent Care Search campaign `24414014329` ($10/day **average**) and Traveler Search campaign `24404901753` ($5/day **average**) because Dr. Farah likely re-enabled them. Keep existing Near Me ad group `204328258769` PAUSED for now. The goal is economical real completed visits, not increasing Google-reported conversion counts; do not change ads, Google tags, bids or medical claims without verified necessity, and do not create spending not already authorized.

**FACT — mechanism:** Google Ads Conversion Tracking is a free measurement feature. Under existing Manual CPC / ECPC off, Ads bills ad clicks; Conversion is a report of an action and Cost/conv = paid spend / counted actions, **not a second charge**. `Calls from ads` via call assets does not need a Google Ads website tag on clinical booking pages. Click-to-call is intent, not call answer; a booking request is not confirmed appointment or completed visit. Existing `frontend/analytics.js` sends GA4 limited allowed public pages only, consent-guarded, and intentionally excludes health service/booking/registration; first-party booking attribution is preserved. No Google Tag removal or new Google Ads clinical events is justified by a billing fear alone.

**LIVE CONNECTOR SNAPSHOT — 2026-11-10 (not a guarantee of instantaneous refresh):** Account 652-510-3588 USD/Los Angeles; both Search campaigns ENABLED since 2026-11-09 Google Ads web changes; Near Me paused since Nov 7. Urgent 2026-11-01..10 $302.30 / 73 clicks / 16 reported phone_calls / 8 counted Calls from ads / 37 All Conversions; Beverly Hills $115.22/26 clicks/8 calls, Near Me $160.09/40 clicks/0 counted ad calls (+22 local actions), Walk-In $26.99/7 clicks/0 calls. Travel no sampled spend. Two call assets and six RSA approved in limited reads; all other asset policy coverage incomplete. Average budgets for active campaigns $10 / $5, not hard daily caps; possible ~$456 aggregate monthly budget reference if unchanged and fully active. Separate Local Services system-generated ENABLED and $0 reported sample spend; check independent billing.

**ACTIONABLE GAPS:** (1) native Ads UI: account and per-campaign budgets, keyword CPC bids and modifiers, auto-apply recommendations/automation, Local Services billing; (2) `Calls from ads` minimum duration, Count Every→potential One if actual lead definition supports it, campaign goal selection, Local Actions secondary/diagnostic, approved call reporting/privacy/recording; (3) clinic non-PHI call-to-book-to-visit reconciliation and appropriate future offline completed visits; (4) fix RSA `Urgent Visit From $250` vs site `Starting From $240` once clinic price approved, and verify Walk-In truth; (5) preserve Near Me as a paused experiment, re-evaluate only on real outcomes; (6) check all ad/sitelink/policy approvals and healthcare scope. Avoid unsupported broad certification claims.

**EXECUTION STATUS:** Read-only research and Git documentation ONLY; **no Google Ads platform change, bid/goal mutation, campaign pause, or website tag edit made** in this session. User expressly wants existing live campaigns to remain enabled, but specific changes that affect spend, clinical claims, goals or user tracking must have exact pre/post state and be validated. Native Ads UI/connected API limitations documented. Authoritative detailed runbook `docs/GOOGLE_ADS_COST_CONTROL_CONVERSION_STRATEGY_2026-11-10.md`; integrated priority queue `ROADMAP.md` 3A/3B; issue #110. Next session starts from account readback and clinical price/walk-in/qualified-call truth rather than rebuilding campaigns.

---

## 0D. 2026-11-08 — verified staging medical Hero release + repository governance checkpoint

**OWNER ACCEPTANCE — FACT:** The owner personally tested the new owner-supplied Dr. Farah medical Hero on `staging.drfarahvipurgentcare.com` and accepted its appearance. Remaining image refinements are explicitly lower-priority future Phase D/P3-04 work. The owner reports mobile Call/Book and clinic phone CTAs work; do not revisit their functionality without new evidence.

**SOURCE / RELEASE — FACT:** Owner's original PNG `docs/design/ChatGPT Image Aug 25, 2026, 01_02_02 PM.png` is copied **byte-identically** to `frontend/assets/hero-dr-farah-medical-20260825.png` (Git blob `3ee896f84c04866c40d143930c7298b1e21cbbbb`, 1,854,065 bytes). CSS no longer hides the actual physician Hero/portrait behind weight-loss or pre-op service artwork; mobile/tablet show the full Hero photograph above the headline while preserving existing Call/Book/menu. PR #138 was closed **without merging**, PR #139 exact-head `71b8caaa` succeeded and merged into `dev` as `964471fe65487e5ccf6b800b32f28a0f5f54dc6a` (Jenkins `dev/2` SUCCESS). Exact `PR-140/1` CI SUCCESS; full six-file production PR #140 merged to `main` commit `37794a7490ff338e1648fd788b0c38527fef838a`. Production Jenkins `main/4` status at this checkpoint: **SUCCESS (exact SHA `37794a74`, Jenkins `main/4`)**. Main Jenkins success (if/when confirmed) proves the configured server-side deploy/smoke, not an operator's external phone browser; **the owner has now confirmed the new visual changes are present on the public production site**. Earlier the owner reported Call/Book and phone working. Formal breakpoint-by-breakpoint, apex/www and longer-term cache verification remain unproven; Issue #134 should retain those residual checks (do not claim exhaustive device QA).

**GIT HISTORY — GOVERNANCE:** Before PR #140, earlier emergency hotfix PR #137 had left `main` and `dev` divergent (3 commits on each side). PR #140 was an exact-head, clean full-`dev` visual promotion into `main`, preserving the production Jenkinsfile hotfix and both merge histories. This control-plane documentation commit is built on the new `main` release merge and advanced to `dev` via a lease-checked, **non-force fast-forward** from old dev head `964471fe`. Verified lineage target: `main` is an ancestor of `dev` after the ref update; confirm again with GitHub compare readback. Do not rewrite commits or create a second unnecessary production PR. Document this exception to the normal release-invariant sequence; future work must obey `docs/GIT_RELEASE_STRATEGY.md` and reconcile hotfixes promptly.

**BRANCH CLEANUP — FACT:** 13 branches in initial inventory: 2 permanent (`dev`, `main`), 7 old refs with 0 unique commits and proven ancestors of both permanent branches (safe-prune candidates), and 4 old refs with unique/unmerged commits (retained). Full audited SHA inventory, safe commands and outstanding administrator actions: `docs/repo/BRANCH_AUDIT_2026-11-08.md` and Issue #141. GitHub `delete_branch_on_merge=true`, no open PRs after #140 merge. **Actual remote branch deletion was NOT performed**: connected GitHub toolset offers no delete-ref mutation. Do not report stale refs removed until operator-side deletion has been confirmed. GitHub branch protection endpoint returned HTTP 403, so protection settings were not verified. Jenkins Multibranch branch/PR job duplication and orphaned jobs need an administrator-side SCM-discovery review; do not rerun builds to simulate cleanup.

**SAFETY / DEFERRED:** No Google Ads spend, enablement, patient data, booking backend, PHI, credential or medical offer changes in this visual release and hygiene work. Ads remain PAUSED under the policy/measurement gates in Roadmap. Original roadmap A–N phases and P0–P3 priorities remain intact.

**EXACT RESUME ORDER:** (1) Production Hero was observed by owner and Jenkins `main/4` succeeded. Verify release lineage and any remaining 320/375/680/768/1024px, apex/www/cache QA under Issue #134; no need to reopen the resolved visual-release work. (2) Confirm safe removal of seven merged refs in Issue #141 by an authenticated GitHub admin; retain four divergent branches until archived/reviewed. (3) Resume highest Roadmap P0: Dr. Farah certification/policy reply, Google healthcare certification and call-asset compliance (Issues #106/#110), ad vs site price/walk-in consistency, legal notices and conversion/real completed-visit measurement; keep paid campaigns paused absent explicit authorization. (4) Defer optional picture replacements/optimization and other site polish to Phase D / P3-04.

---

## 0C. 2026-11-08 — roadmap integration and production mobile mismatch

**FACT:** On Nov 8, user personally verified new menu + Call/Book visual UX on staging but reported it **absent from the production site** despite PR #129 merge to `main`. The `main` source repository contains responsive menu JS/CSS. Jenkins exact-head `main/1` SUCCESS and `dev/47` SUCCESS. This does NOT prove that the public production origin is serving those exact bytes. Treat as user-observed P0 incident requiring real HTTP + browser verification, no assumption that previous green CI closed it. Production DNS/HAProxy/Hestia docroot, caching, correct file response, stage skip and Jenkins smoke coverage must be checked. Current Jenkins home smoke only asserts generic "Dr. Farah", not responsive asset markers; cache policy differs between staging (`no-store`) and production (`no-cache`). Suspect cache/stale endpoint is a hypothesis, not proven cause.

**ACTION:** The original roadmap was stale about paused campaign budgets, certification approval path, child status and unfinished mobile code. `ROADMAP.md` section 3A is now the single cross-lane P0–P3 dependency/owner/gate/action queue, preserving all pre-existing A–N phases and BG work IDs. Separately resolve P0-01 deploy discrepancy; do not introduce unauthorized paid traffic.

**RESEARCH (official notice 2026-11-04):** Google announced a future updated US/UK/Canada telemedicine qualification route using NABP Healthcare Merchant Accreditation in addition to LegitScript. Verify effective date, exact clinic eligibility and Google certification before claiming use. NABP official FAQ publicly lists $1,075 first-year application / $1,075 annual thereafter (may have extra domain charges); validate current total and requirements. The 2026-10-31 policy-isolated paid Search / defer LegitScript decision remains in force, and no services should be misrepresented to bypass certification.

**NEXT:** Implement source and production smoke/asset-cache control fix through normal feature -> dev -> main only after user-ready staging acceptance/CI; verify actual production bytes and viewport. Route root-cause records to `docs/` and roadmap P0-01. No Ads enable, conversion edits or new spend in this update.

---

## 0B. 2026-11-08 — independent Google Ads + site forensic audit

**FACT — CI/release:** Jenkins `main/1` and `dev/47` both read SUCCESS on their exact heads `0b7ddb6a31a831d6aa8843c3e42c9b240750a796` and `6931e147fe369b3b8407caa83cc7c174e2ba9e04`. PR #129 production merge and #130 ancestry-only reconciliation are complete. Staging mobile UX received user visual acceptance. Independent real-device production smoke remains a verification task, not a proven failure.

**FACT — Google Ads account** `652-510-3588`, Urgent Care Search pilot `24414014329`: PAUSED, configured $10/day; Traveler Search `24404901753`: PAUSED, $5/day. Historical urgent-care pilot (Nov 2–6) delivered 2,271 impressions, 68 clicks (2.99% CTR), $281.67 cost (~$4.14 CPC), 9 reported phone calls, 3 `Calls from ads` conversions (~$93.89 / platform conversion), 27 All Conversions including 8 directions/15 engagements/1 website visit + 3 calls. Neither reported calls nor conversions demonstrate booked/completed visits. No spend or campaign activation authorized by this audit.

**FACT — key segmentation:** 61/68 clicks and $251.10 (~89% spend) from mobile. Beverly Hills ad group 23 clicks/$101.93/3 ad-call conversions; `Near Me` 40/$160.09/0 ad-call conversions (already PAUSED at ad-group level); Walk-In 5/$19.65/0. Search impression share ~24.95%; rank lost ~26.13%, budget lost ~48.92% — not a reason to scale without verified economics. Manual CPC, enhanced CPC disabled; positive and negative geo presence setting; Search Partners and Display targeted OFF as current configuration, although historical partner impressions without clicks exist.

**FACT — conversion-action audit:** "Calls from ads" is enabled, Primary, type AD_CALL, counting MANY_PER_CLICK. Three Google-hosted Local actions (Directions, Other engagements, Website visits) are also marked Primary for their own goals, but appeared only in All Conversions for the sampled campaign. Primary label alone does not mean campaign bidding uses it; verify its selected account/campaign conversion goals in Google Ads UI. Manual CPC means it is not currently smart-bidding based on these 3 calls. Google auto-tagging true. Connected API currently supports observing but not editing conversion-action goal/count settings.

**FACT — site/code:** Ad headline "Urgent Visit From $250" conflicts with the urgent-care landing page's "Starting From $240" (business source also approx $240). "Walk-In Urgent Care" claim must match actual walk-in acceptance: current online booking is a *request*, pending clinic confirmation. Main/traveler landings use dedicated phone/booking CTAs. Responsive navigation fix merged and staging accepted, but paid media remained 89% mobile before fix. GA4 implementation deliberately *excludes* health-intent paid landings, booking and registration: measured 3 direct GA4 sessions on Oct 15–Nov 7, not a reliable paid-funnel denominator. The code has first-party UTM/GCLID/GBRAID/WBRAID -> booking attribution; live completed-visit import and clinic call/appointment reconciliation remain unproven. `terms.html` and `notice-of-privacy-practices.html` source still state legal-review placeholders; obtain approved text rather than automatically changing it.

**DATA_GAP — priority:** Official connected call dispositions/duration/answer rate and first Google-attributed completed visits; campaign-selected conversion goals and per-action counted lead semantics; approved clinical offers/prices and insurance coverage; search-term negative readback after write (write accepted but cached readback limited); performance of traveler pilot untested (zero actual traffic). Production live browser smoke not independently confirmed from this environment. Historical Google Ads call asset compliance and certification sensitivity remain open.

**RECOMMENDATION — ordered:** (P0) reconcile 9 reported Google calls with answered/qualified/booking/completed outcomes without exposing PHI; correct ad/landing price and walk-in promises; finalize lawful clinic legal notices and call compliance; verify primary vs secondary goals and lead "One" counting; confirm mobile funnel. (P1) preserve PAUSED state until clinic explicit restart; if authorized test tightly controlled local Beverly Hills phrase/exact with $10/day average cap and only qualified services, while Near Me remains PAUSED; set precise stop rules, weekly Search Terms/negatives. (P2) fully validate `visit_completed` offline import/dedup and then evaluate appropriate Smart Bidding; separately pilot traveler/hotel and Pre-Op based on economics and policy; do not open unrestricted PMax/AI Max/remarketing without eligibility/evidence. Daily budget is *average* and can reach ~2x on a given day per Google official policy; review account-level and actual spending if a strict business cap is necessary.

**Detailed evidence and recommendations:** `docs/INDEPENDENT_GOOGLE_ADS_SITE_AUDIT_2026-11-08.md`. This is an analysis and next-action proposal, NOT approval to spend, enable campaigns, change conversions, or modify clinical/legal content. `ROADMAP.md` remains the only master roadmap.

---

## 0A. 2026-11-07 — release reconciliation and independent Google Ads audit checkpoint

**FACT — release:** User approved staging visuals for mobile/tablet navigation and Call/Book actions. PR #129 merged the tested `dev` state into production `main` as commit `0b7ddb6a31a831d6aa8843c3e42c9b240750a796`. PR #130 reconciled the production merge ancestry back to `dev` as `6931e147fe369b3b8407caa83cc7c174e2ba9e04`. GitHub source-branch auto-deletion briefly removed `main` during reconciliation; `main` was immediately restored to its exact prior production merge SHA. Verified `main...dev`: 1 commit ahead, 0 behind and 0 content-file changes. This is correct ancestry, not an outstanding code diff.

**FACT — Jenkins at audit start:** `main/1` and `dev/47` exact-head statuses are still pending; `PR-130/1` successful. Avoid additional branch/CI writes during these builds. Production deployment/smoke are not declared green until verified.

**FACT — Ads at last known live read:** Google Ads account `652-510-3588`; local Urgent Care Search campaign `24414014329` PAUSED at $10/day; Traveler Search `24404901753` PAUSED at $5/day. Prior data: local Search $281.67 / 68 clicks / 3 `Calls from ads` conversions (not patients), reported 9 phone_calls over Nov 1–7. Five targeted competitor/location negatives added. This is not proof of conversion to appointments or completed visits.

**IN PROGRESS — independent account/site audit requested:** Revalidate current Google Ads conversion action settings, ad-call reporting, geo, campaign/search terms, bidding, creatives, assets, search partners, landing experience, privacy/consent, booking source persistence, and policy. Distinguish FACT/HYPOTHESIS/DATA_GAP; document prioritized interventions with verification and retain paused state until explicit operating decision. Any release readback updates and research conclusions must be recorded in canonical handoff on a safe GitHub branch once concurrent Jenkins runs finish.

---

## 0. 2026-11-07 — cost containment, attribution audit and mobile CTA fix

FACT — Google Ads account 652-510-3588: local Search campaign 24414014329 and traveler Search campaign 24404901753 remain PAUSED; 2026-11-07 live readback confirms configured daily budgets were reduced from $40 to $10 and from $20 to $5 respectively. Both budget writes succeeded. No campaign was enabled. Historical 2026-10-28..2026-11-07 local Search spend $281.67 / 68 clicks / 3 reported Conversions. These 3 belong to `Calls from ads` (not verified patients); All Conversions also contains 8 Directions + 15 Other engagements + 1 Website visit. Call connection/duration, appointment, completed visit and realized CAC are not yet reconciled.

FACT — 5 narrowly targeted competitor/location negative keywords were successfully added to local Search: PHRASE "cedars urgent care", "exer urgent care", "excer urgent care", "kaiser urgent care"; EXACT "8767 wilshire blvd urgent care". Do not negative broad legitimate "urgent care near me" without outcome evidence. Search term report revealed $78.34 for 20 clicks on "urgent care near me" and zero primary conversions in the observed period; this is directional, not proof of zero business outcomes.

FACT — PR #126, the documented ads launch strategy/clinic policy decision branch, merged to dev on 2026-11-07 as ebfe2ce5e001ad02d4af62269ffb618f5ef32ce6. Before normal promotion, confirm its Jenkins dev/45 result, lineage main subset dev, and current integrated site state.

IN DEVELOPMENT — dedicated responsive defect issue #127 tracks this change. This responsive-navigation change adds an accessible mobile/tablet menu for widths <=1040px, retains a visible Book CTA in header, labels call CTAs with 310-467-0101, and provides persistent two-button mobile quick actions at <=680px on pages lacking them. Existing pre-op phone-scheduling exception stays phone-first. The change is NOT production-verified merely because code is committed; require branch/staging CI, 320/375/680/768/1024px visual/functional checks, then normal dev -> main release and production smoke.

DECISION/GATE — do not re-enable either paused Search campaign based only on these counts. Clinic-approved call-asset/recording compliance remains a hard gate where applicable; validate real connected calls and completed visits. `Calls from ads` is a reporting conversion (duration/qualification criteria), not an extra charge and not automatically an appointment. The connected write interface does not expose editing conversion-action goals; inspect actual UI settings before changing them.

See `docs/ADS_COST_MOBILE_AUDIT_2026-11-07.md`.

---

## 1. Operating model

Growth Acceleration / parallel execution. Independent safe lanes continue while external dependencies wait. Hard-gate only production breakage, privacy/security, data integrity, policy prohibition or unauthorized spend. Real-data tests that inherently require traffic belong inside controlled pilots. Optimize toward completed visits and defensible economics.

Never send unnecessary patient PII/PHI, reason-for-visit or clinical content to marketing systems.

User-facing project explanations default to Persian script; use exact English UI labels only when useful.

Git/release control follows `docs/GIT_RELEASE_STRATEGY.md`: normal flow is `feature/fix/docs -> dev -> main`; current `main` must be contained in `dev` before normal promotion; production-only exceptions must be reconciled back into `dev`. Avoid redundant Jenkins builds.

---

## 2. Current Git / deployment state

FACT — before this final visual/docs release batch, `dev` head `a082d584ea09904363a38d38ec59b368bd4305b8` passed Jenkins `dev/43`.

FACT — PR #123 merged the exact green head `62c71c6a91796f0b9f2cb3fc05348bde8482d650` into `dev`. This brought the real uploaded service-image mapping and responsive hero changes into the integration branch.

FACT — the user visually reviewed staging after the service-image refresh and confirmed that the new images are materially better. Website development is intentionally paused for now so the project can return to Google Ads, but the website is NOT considered finished.

KNOWN WEBSITE DEFECT — mobile/tablet navigation/menu visibility/usability remains poor and requires a dedicated later responsive-navigation implementation. This is durably tracked in `ROADMAP.md` / issue #114 and must not be forgotten.

RELEASE HYGIENE — legacy/fake test assets and duplicate upload-name files are removed in the final release-cleanup batch before production promotion. The active service-image mapping must use only the accepted service assets.

DECISION — after the final release-cleanup/docs SHA is CI-green, promote it through the normal `dev -> main` path. Live `main` is authoritative for the exact production SHA after merge.

---

## 3. Booking / first-party attribution / completed outcome

`G1 BOOKING HEALTHY`: GREEN unless a new regression appears.

Production supports source/UTM, GCLID/GBRAID/WBRAID, opaque marketing session ID, first/last-touch context and partner/traveler markers. `appointment_attributions` is 1:1 and persisted atomically with booking. Marketing attribution excludes page path, service, reason-for-visit, patient PII and clinical content.

`visit_completed`: authoritative appointment status `completed`; deterministic transaction key `visit_completed:<appointment_id>`; occurrence time `starts_at`; non-clinical attribution only.

Google Data Manager validate-only acceptance is complete: a real request returned HTTP 200. First legitimate completed paid visit remains the live recording + replay/dedupe + reconciliation acceptance. Keep `Visit Completed` Secondary until that passes.

---

## 4. Local Google Search pilot

Google Ads customer `652-510-3588`.

Campaign `24414014329` — `Search | Urgent Care | Beverly Hills | Pilot | 2026-10-28` — PAUSED.

- Manual CPC; provisional configured $40/day; no authorized spend.
- Five-mile Beverly Hills targeting and clinic-hours schedule.
- Exact/Phrase positives + negatives; no Broad.
- Three PAUSED ad groups and three PAUSED RSAs.
- Live campaign read confirms positive geo `PRESENCE`.
- Production landing: `https://drfarahvipurgentcare.com/urgent-care-beverly-hills`.

Ad groups:
1. `Urgent Care | Beverly Hills` — `196894367450` — $4.50 default CPC.
2. `Urgent Care | Near Me` — `204328258769` — $4.50 default CPC.
3. `Walk-In | Same-Day` — `199388744537` — $4.00 default CPC.

RSAs: `829832740743`, `829881874987`, `829963008380`.

Keyword Planner: `urgent care beverly hills` ~1,000 average monthly searches, MEDIUM competition, historical average CPC ~$3.56. Do not change bids from planner data alone.

NEXT — after the current release/docs closure, return to Google Ads: review Dr. Farah's response, policy/certification implications, ad/asset status and controlled-launch readiness. Do not enable/spend without explicit authorization.

---

## 5. Traveler / pre-arrival Google Search pilot

Campaign `24404901753` — `Search | Traveler Care | Beverly Hills | Pre-Arrival | Pilot | 2026-10-29` — PAUSED.

- Manual CPC; configured $20/day while paused; no authorized spend.
- US geography, English, 06:00–22:00 schedule.
- EU political-ad declaration: No.
- Live campaign read confirms `PRESENCE`.
- 36 Exact/Phrase positives + 32 campaign negatives.
- Policy-safe assets: four callouts, one structured snippet, four sitelinks.
- Dedicated landing: `https://drfarahvipurgentcare.com/traveler-medical-care-beverly-hills`.

Ad groups:
1. `Traveler Doctor | Beverly Hills` — `200882856919` — $3.50 default CPC.
2. `Hotel Medical Care | Beverly Hills` — `203251601244` — $3.50 default CPC.
3. `Visitor Urgent Care | Beverly Hills` — `200882859839` — $4.00 default CPC.

RSAs: `829861283229`, `829861321812`, `829991120837`.

Keyword evidence supports a precise initial pilot. Do not broaden blindly into expensive generic Beverly Hills doctor/concierge traffic.

DATA_GAP — current connector can return zero ad/asset-level policy rows even when campaign-level reads work. Zero rows are not approval.

---

## 6. Google healthcare policy / LegitScript

FACT — `Clinic Services` sitelink asset `434419668405` pointing to `/services` is DISAPPROVED for `PRESCRIPTION_DRUG_SALE` with missing United States certification and limited under `HEALTH_IN_PERSONALIZED_ADS`.

DECISION — do not delete/hide the legitimate service to bypass policy.

Correct path: Dr. Farah completes LegitScript Healthcare Merchant Certification for `drfarahvipurgentcare.com`; after approval, complete Google healthcare certification for child account `652-510-3588`, US telemedicine/prescription-drug services. Issue #106 tracks this.

NEW FACT — Dr. Farah has now responded. Her response has not yet been interpreted in this handoff; review it as the immediate next Google Ads/certification task. Do not assume from the existence of a response that LegitScript or Google certification is approved.

Do not request portal passwords, payment details, PHI or patient records.

Last verified standard LegitScript pricing (2026-10-29): $975 non-refundable application fee + $2,150 annual certification after approval; standard first-year total $3,125.

SITE READINESS GAP — clinic/legal-approved Terms and Notice of Privacy Practices are still required before final certification readiness.

Certification does not remove Google's separate health-sensitive personalization restrictions.

---

## 7. Call asset / mandatory post-certification review

Issue #110 is OPEN.

The Google Ads call asset for `310-467-0101` was rejected because the account has not completed the applicable Call Ads Supplemental Terms/compliance path.

Do not blindly accept call-recording terms for a healthcare advertiser. Clinic/legal must determine the applicable HIPAA Covered Entity / Business Associate implications. If required, request Google Support exclusion from monitoring/recording before retrying the call asset. Call recording remains off unless clinic/legal explicitly approves.

Issue #110 also mandates a full post-certification review of both campaigns, all ads/assets, policies and landing destinations. Do not close it early.

---

## 8. Search / website growth state

Search Console property: `sc-domain:drfarahvipurgentcare.com`.

High-priority evidence remains concentrated around urgent-care near-page-one queries and strong-ranking Pre-Op medical-clearance queries with low CTR. The first evidence-led urgent-care + Pre-Op title/meta/on-page improvement batch is production-deployed.

Production indexing architecture is intentional: source/staging pages may contain `noindex`; production preparation removes it and installs production robots/sitemap behavior. Do not remove staging noindex as an SEO fix.

### 2026-10-31 visual/image work completed
- real uploaded service images mapped to service pages;
- PRP and Weight Loss use different images;
- Urgent Care, IV, Pre-Op, Virtual, Hotel/Traveler and Traveler Medical use distinct service assets;
- mobile/tablet hero presentation improved so imagery is separated from overlaid text;
- user reviewed staging and accepted the new image quality as materially improved;
- legacy/fake test assets are not to remain in the final production release tree.

### Website development still open
The site is not considered fully finished. The most explicit current defect is mobile/tablet navigation: the menu bar/navigation is not adequately visible/usable. A dedicated responsive navigation pass is required later, along with continuing visual hierarchy/spacing/typography/accessibility/performance QA. This work is recorded in `ROADMAP.md` / issue #114 and is deferred only so the project can return to Google Ads now.

---

## 9. GBP / GA4 / AI Ads

GBP location `locations/6719840585856592244`; primary category `Urgent care center`; captured baseline 5.0 / 109 reviews. Core factual cleanup/reputation cadence remains open.

GA4 property `489069776`, stream `11211773871`, measurement `G-D58FTMF05S`. Safe public-page allowlist remains intentional; sensitive health-intent landings remain outside the current GA4 allowlist. Soft receipt/settings validation remains.

ChatGPT Ads remains a later paid-growth lane. Ads Manager installed; prior discovery found no accessible clinic ad account; Windsor `openai_ads` has no connected account. No spend without policy/measurement/budget gates.

---

## 10. Current blockers / gates

- B-001 Booking/Brevo — CLOSED.
- B-002 Data Manager — SCALE GATE only: first legitimate live completed-visit import + replay/dedupe + reconciliation.
- B-003 Local paid destination — CLOSED.
- B-004 Local campaign geo — CLOSED; live readback `PRESENCE`.
- B-005 GA4 live receipt/settings — SOFT.
- B-006 authoritative clinic economics/capacity — SOFT.
- B-007 ChatGPT Ads eligibility/account access — SOFT / WAITING_EXTERNAL.
- B-008 LegitScript + Google healthcare certification — ACTIVE EXTERNAL / HIGH PRIORITY; issue #106; Dr. Farah response received and pending review.
- B-009 Traveler landing production readiness — CLOSED.
- B-010 Call asset compliance/post-cert review — OPEN; issue #110.
- B-011 Git release alignment — enforce `main ⊆ dev`; current visual release is moving through normal `dev -> main` promotion.
- B-012 Website visual/responsive development — PARTIAL / OPEN; issue #114. Image refresh accepted; mobile/tablet navigation remains defective and further site polish is planned.
- B-013 Ad/asset policy readback — DATA_GAP; do not infer approval from zero rows.

---

## 11. Exact next actions

1. Finish the final site visual/docs release: remove fake/duplicate image artifacts, CI-validate exact SHA, merge to `dev`, then promote validated `dev` to `main` and production.
2. Immediately after release closure, review Dr. Farah's new response and determine exact LegitScript / Google healthcare certification / call-asset actions.
3. Re-read all six RSA and relevant asset policy/review statuses when a fresh source is available.
4. Keep both Search campaigns PAUSED until policy/readiness review and explicit spend authorization are satisfied.
5. Resolve issue #110 call-asset compliance path and preserve mandatory post-certification full review.
6. Later website pass: implement mobile/tablet navigation and continue responsive/accessibility/performance/visual polish; do not treat the current site as development-complete.
7. Continue GBP factual cleanup, Search Console monitoring and GA4 soft validation in parallel where useful.
8. First legitimate paid completed visit → Data Manager live import + replay/dedupe + reconciliation; keep `Visit Completed` Secondary until passed.
9. ChatGPT Ads remains later, after final Google launch configuration is stable.

---

## 12. Resume protocol

Read this file, then `ROADMAP.md`; check exact `dev`, `main`, Jenkins statuses, branch lineage and live Ads state. Before any Git write that can trigger CI, verify no relevant build is already pending/running. Before production promotion, enforce `docs/GIT_RELEASE_STRATEGY.md`. Preserve spend/privacy/data/policy hard gates. Continue safe independent lanes instead of waiting on external dependencies. Never recreate existing campaign/ad objects without live read-back. Update this handoff after material sessions and keep deferred work in `ROADMAP.md`/issues.

---

## 13. Current operational checkpoint — 2026-11-23 (supersedes historical paid PAUSED/overspend notes above)

**Owner- and clinic-authorized Google Ads state, independently verified:**
- Account `652-510-3588`, time zone `America/Los_Angeles`. Urgent Search `24414014329` ENABLED at **$10/day** (budget `15988400106 amountMicros=10000000`, live API readback). Traveler Search `24404901753` ENABLED at **$5/day**. Legacy Smart PAUSED. This supersedes older instructions describing both Search campaigns as PAUSED and the earlier $36 Urgent spending alert.
- Dr. Farah requested Mon–Fri only and stopping 45–60 minutes before closing; owner/assistant applied **08:30–16:30 Mon–Fri** to Urgent, Traveler and system Local Services `23637947414` via authorized Google Ads actions. Independent production Google Ads API readback Nov 23 returned **15 ENABLED weekday schedule rows, exactly five per campaign**, `SCHEDULE_COMPLIANCE=PASS`, Jenkins job `drfarah-google-ads-api-validate` `Finished: SUCCESS`. No weekends. No new budget or bid writes from the verification.
- Dr. Farah reported ~2–3 calls/day and 2 patients visited in the prior week; **clinic-reported, not reliably Ads-to-patient attributed**. Platform calls/conversions and billed cost are distinct; no PHI uploaded. Need Ads billed cost, Auto-apply subscription/rule readbacks, call→patient matching without PII/PHI, and post-cutoff performance.
- Standalone direct v26 Google Ads API reports and Python summary succeeded via Jenkins SCM pipeline. Current work **draft PR #144** on `feature/google-ads-api-readonly-reporting-20261122` (to dev), with source `jenkins/google-ads/Jenkinsfile`; further code/doc evidence in PR feature `PROJECT_HANDOFF.md`, `docs/JENKINS_GOOGLE_ADS_REPORTING_RUNBOOK.md`. **NEW read-only ninth `recommendations` query is not yet Jenkins live-tested**, so current Nov 23 Google recommendations are NOT reviewed; Nov 11 historical proposed budget/bid/asset ideas must not be auto-applied. Direct Windsor.ai read is blocked by Free-plan account limits.
- **RELEASE GATE:** PR #144 root Jenkins `PR-144` CI previously returned `error: This commit cannot be built` even though separate reporting Jenkins job passed; exact PR job console is unavailable to ChatGPT, and no green root CI/staging release evidence for the latest code. Approved production path remains `feature -> dev -> main`, after CI and staging. As of last verified, main `37794a7490ff338e1648fd788b0c38527fef838a` is ancestor of dev `d59e190914271ffda00ff5313b56c27744d99949`; dev includes $250 website price edits and docs not silently eligible for production. **Do not claim code merged or deployed** before signed gates.
- **CURRENT NEXT (priority):** (1) run Jenkins reporting `REPORT=recommendations`, `OUTPUT_FORMAT=summary` and evaluate proposals, no auto-apply; (2) investigate PR-144 Jenkins `This commit cannot be built`, exact-head CI and staging, then feature->dev and validated dev->main; (3) native Ads billed ledger/Auto-apply/Rules; (4) call-to-qualified-to-completed attribution; (5) website production $250 price verification and pending Matomo issue #142.

\n**2026-11-23 production staging gate update:** Draft promotion PR **#145** `dev → main` opened for the existing integrated dev delta (including already-PR-CI-tested owner-confirmed $250 front-end price correction and documentation). Opening the PR **does not merge or deploy**. It remains DRAFT pending exact dev-head Jenkins staging CI, website $250 acceptance and full diff/release smoke. Separate direct Ads API/Jenkins reporting PR **#144** is still feature→dev, **not included** in PR #145 at its creation. PR #145 tracks `dev`; inspect its current diff before any merge because future dev merges would add new files automatically. As of this checkpoint main remains unchanged.\n
**Persistence note:** Canonical dev handoff has this deliberately short, current checkpoint. Extended logs, new report code and in-flight roadmap/decision docs remain in draft PR #144 until CI and merge. Earlier dated sections are retained for audit history and must not override this newer account fact.
