# Direct Google Ads API — read-only reporting (2026-11-22)

Status: FEATURE BRANCH / DRAFT PR #144. The authenticated Google Ads API v26 production read was **successfully completed on 2026-11-22** using the existing Jenkins credential; production account/campaign/budget/daily reporting and later full-audit Jenkins execution were operator-confirmed. The reporting code is READ ONLY; owner-approved budget and schedule *write actions* were separately performed through an Ads connector, not this module. Do not confuse these operations. The newer summarized Jenkins console formatter **passed** operator-supplied Jenkins `full_audit` on 2026-11-22; budget readback verified Urgent $10/day, and all 7 report types returned.

Dedicated Jenkins SCM setup, job parameters, GitHub hook details and troubleshooting: [JENKINS_GOOGLE_ADS_REPORTING_RUNBOOK.md](JENKINS_GOOGLE_ADS_REPORTING_RUNBOOK.md).

## Existing infrastructure reused
Existing Google Data Manager authentication and service-account Kubernetes mount are preserved. Data Manager sends offline 'visit_completed' conversions; this new module reads inbound Google Ads reporting using a *different OAuth scope*. A successful Data Manager validateOnly=HTTP 200 does not demonstrate Google Ads API read permission.

Files: api/app/services/google_ads_reporting.py, scripts/google-ads-readonly-report.py, api/tests/test_google_ads_reporting.py. No new paid connectors, dependencies, cron jobs, production routes or API credentials.

## Access prerequisites
1. Identify the *existing* Google Cloud project/service account used by Data Manager. The deployment references Kubernetes secret drfarah-google-data-manager-credentials and GOOGLE_APPLICATION_CREDENTIALS=/var/run/secrets/google-data-manager/credentials.json. Never paste or commit the JSON private key.
2. In the same Google Cloud project, enable **Google Ads API**, check production API access level (Explorer or higher; Test only cannot read production Ads).
3. Ensure the service-account email appears in Google Ads account 652-510-3588 under Admin > Access and security, ideally with Read-only permission. If via a manager account, determine its login-customer-id.
4. Developer tokens were **sunset 2026-09-09**; new access is associated with the Google Cloud project. Do not block on obtaining a developer token. The Data Manager OAuth scope is NOT interchangeable with the Ads scope https://www.googleapis.com/auth/adwords.

## Operator verification (trusted runtime only)
From repository root with existing ADC safely available:

    python scripts/google-ads-readonly-report.py --report account
    python scripts/google-ads-readonly-report.py --report campaigns
    python scripts/google-ads-readonly-report.py --report budgets
    python scripts/google-ads-readonly-report.py --report daily --start 2026-11-09 --end 2026-11-15
    python scripts/google-ads-readonly-report.py --report ad_groups --start 2026-11-09 --end 2026-11-15
    python scripts/google-ads-readonly-report.py --report search_terms --start 2026-11-09 --end 2026-11-15
    python scripts/google-ads-readonly-report.py --report changes --start 2026-11-09 --end 2026-11-15

The 'changes' preset is limited to fewer than 30 days and can identify Change Event client type/actor where available. It does not independently verify Auto-apply subscription settings or billed cost (Google Ads UI authoritative). Campaign-served cost, platform conversions, calls and real completed patient visits are distinct.

## Next acceptance gate
Get actual Google Cloud API enablement, access-level and Google Ads service-account permissions verified; run account + campaigns read-only check; validate v26 GAQL on real account; inspect exact permissions/errors. Only after success run recent daily, search terms, budgets and change events. Log non-secret request IDs/evidence in GitHub. No campaign writes or unauthorized spending.

Sources: 
- https://developers.google.com/google-ads/api/docs/api-policy/developer-token
- https://developers.google.com/google-ads/api/docs/api-policy/access-levels
- https://developers.google.com/google-ads/api/docs/oauth/service-accounts
- https://developers.google.com/google-ads/api/fields/v26/overview
- https://developers.google.com/google-ads/api/docs/release-notes

## Schedule compliance API readback (added 2026-11-23)

The targeted `schedules` report uses read-only `GoogleAdsService.SearchStream` and Google Ads API v26 campaign-criterion ad schedule fields for Urgent Search `24414014329`, Traveler Search `24404901753`, and Local Services `23637947414`:

    python scripts/google-ads-readonly-report.py --report schedules

Once Jenkins loads the updated SCM Jenkinsfile, `REPORT=schedules` displays a compact `SCHEDULE_COMPLIANCE` result. `full_audit` now includes schedules among its eight reports. This confirms the actual account state after the 2026-11-22 owner-requested schedule write without making another update. **New schedule GAQL is not live-validated until next Jenkins Build.** Schema reference: https://developers.google.com/google-ads/api/fields/v26/campaign_criterion .

**2026-11-23 extension:** Local Services received an authorized successful Mon–Fri 08:30–16:30 schedule write. The read-only `schedules` report now queries all three currently enabled campaigns; summary expects precisely 15 weekday windows. API readback has not been run after these changes.

## November 23 schedule and recommendations update

Read-only `schedules` has now **passed on live Google Ads account** with 15 rows across three enabled campaigns (Urgent Search, Traveler Search, Local Services), Monday–Friday 08:30–16:30, `SCHEDULE_COMPLIANCE=PASS`. This meets the clinic-specified operating hours as of that readback.

`recommendations` is the new ninth report. v26 GAQL selects resource name, type, campaign, dismissed status, impact and campaign budget recommendation detail from `recommendation`. This is **read only**; it does not invoke RecommendationService Apply/Dismiss methods. The new query is **pending first live Jenkins run**; do not use stale Nov 11 recommendations as current account facts. Google docs: https://developers.google.com/google-ads/api/docs/recommendations .

## Direct auto-apply recommendation subscription audit (added 2026-11-23)

`REPORT=auto_apply` queries read-only `recommendation_subscription` for type, status, created/modified times and resource names using Ads API v26 SearchStream. Documentation: https://developers.google.com/google-ads/api/fields/v26/recommendation_subscription . It cannot change a subscription. The status report prints each subscription and counts ENABLED versus PAUSED; empty readback does not rule out independent account Rules/scripts. **Live Jenkins test pending.**

`REPORT=recommendation_keywords` separately retrieves `recommendation.keyword_recommendation` text/match type/recommended CPC and target ad group (if present). **Live Jenkins test pending.** `full_audit` includes ten normal reports (including `auto_apply`) but excludes the more verbose on-demand per-keyword detail report.

## 2026-12-06 canonical integration

The reviewed reporting code is ported onto the current dev without overwriting newer control documents. Existing reporting service-account authentication remains unchanged. New inventory reports cover paused/unserved keywords, negatives, shared lists, RSA copy/strength/policy and linked account/campaign/ad-group assets. Live GAQL validation still required; no mutation in this reporting module. Do not delete the former PR #144 branch until operator has repointed the dedicated Jenkins job and verified `REPORT_SOURCE_COMMIT` and inventory success.
