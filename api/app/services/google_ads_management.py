"""Operator-only Google Ads v26 management; no import from application startup.

Only typed, reviewed operations for the existing Urgent Search campaign.
Never use raw GAQL, raw mutation JSON, arbitrary accounts, or auto-apply.
"""
from __future__ import annotations

import hashlib
import hmac
import json
import os
import re
import sys
from dataclasses import dataclass
from typing import Any

import httpx
from app.services.google_ads_reporting import (
    API_ROOT, CUSTOMER_ID, GoogleAdsReadError, get_access_token, read_report,
)

URGENT = "24414014329"
TRAVELER = "24404901753"
LOCAL = "23637947414"
WALK_IN = "199388744537"
URGENT_GROUPS = {WALK_IN, "196894367450"}
ROOT = "customers/" + CUSTOMER_ID
BUDGETS = {URGENT: ("15988400106", 10_000_000), TRAVELER: ("15989903931", 5_000_000)}
DAYS = ("MONDAY", "TUESDAY", "WEDNESDAY", "THURSDAY", "FRIDAY")


class ManagementError(RuntimeError):
    """Safe diagnostics only; never raw provider bodies or credentials."""


def fail(message):
    raise ManagementError(message)


def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)


def digest(value):
    return hashlib.sha256(canonical(value).encode("utf-8")).hexdigest()


def require(condition, message):
    if not condition:
        fail(message)


def digits(value):
    require(isinstance(value, str) and re.fullmatch(r"[0-9]{1,20}", value), "invalid resource id")
    return value


def exact_keys(obj, keys):
    require(isinstance(obj, dict) and set(obj) == set(keys), "unknown or missing plan fields")


def text(value, limit):
    require(isinstance(value, str) and 0 < len(value) <= limit and value == value.strip()
            and all(ord(ch) >= 32 and ord(ch) != 127 for ch in value), "invalid text")
    return value


def norm(value):
    return " ".join(value.casefold().split())


def assets(values, kind):
    low, high, limit = (3, 15, 30) if kind == "headlines" else (2, 4, 90)
    pins = {"HEADLINE_1", "HEADLINE_2", "HEADLINE_3"} if kind == "headlines" else {"DESCRIPTION_1", "DESCRIPTION_2"}
    require(isinstance(values, list) and low <= len(values) <= high, "invalid asset list size")
    result = []
    for value in values:
        require(isinstance(value, dict) and set(value) in ({"text"}, {"text", "pinnedField"}), "invalid asset fields")
        row = {"text": text(value["text"], limit)}
        if "pinnedField" in value:
            require(value["pinnedField"] in pins, "invalid asset pin")
            row["pinnedField"] = value["pinnedField"]
        result.append(row)
    require(len({norm(x["text"]) for x in result}) == len(result), "duplicate asset text")
    return result


def normalized_live_assets(values):
    require(isinstance(values, list) and all(isinstance(v, dict) and isinstance(v.get("text"), str) for v in values),
            "missing current RSA assets")
    return [{"text": v["text"], **({"pinnedField": v["pinnedField"]} if v.get("pinnedField") not in (None, "UNSPECIFIED", "UNKNOWN") else {})} for v in values]


def sorted_assets(values):
    return sorted(values, key=canonical)


def parse_plan(value):
    require(isinstance(value, dict), "plan must be an object")
    action = value.get("action")
    if action == "keyword_status":
        exact_keys(value, ("action", "criterion_id", "status"))
        digits(value["criterion_id"])
        require(value["status"] in ("ENABLED", "PAUSED"), "invalid target status")
        return value
    if action == "keyword_bid":
        exact_keys(value, ("action", "criterion_id", "cpc_bid_micros"))
        digits(value["criterion_id"])
        require(type(value["cpc_bid_micros"]) is int and 0 < value["cpc_bid_micros"] <= 4_000_000, "CPC exceeds limit")
        return value
    if action == "keyword_add_paused":
        exact_keys(value, ("action", "text", "cpc_bid_micros"))
        text(value["text"], 80)
        require(len(value["text"].split()) <= 10, "keyword too long")
        require(type(value["cpc_bid_micros"]) is int and 0 < value["cpc_bid_micros"] <= 4_000_000, "CPC exceeds limit")
        return value
    if action == "negative_exact_add":
        exact_keys(value, ("action", "text"))
        text(value["text"], 80)
        require(len(value["text"].split()) <= 10, "keyword too long")
        return value
    if action == "rsa_copy":
        exact_keys(value, ("action", "ad_id", "headlines", "descriptions"))
        digits(value["ad_id"])
        return {**value, "headlines": assets(value["headlines"], "headlines"), "descriptions": assets(value["descriptions"], "descriptions")}
    fail("unsupported action")


def one(rows, label):
    require(len(rows) == 1, label + ": expected exactly one matching resource")
    return rows[0]


def check_guard(read):
    account = one(read("account"), "account").get("customer", {})
    require(str(account.get("id")) == CUSTOMER_ID and account.get("currencyCode") == "USD"
            and account.get("timeZone") == "America/Los_Angeles", "wrong account, currency or timezone")
    campaigns = {str(r["campaign"]["id"]): r["campaign"] for r in read("campaigns")}
    budgets = {str(r["campaignBudget"]["id"]): r["campaignBudget"] for r in read("budgets")}
    guard = {}
    for cid, (bid, amount) in BUDGETS.items():
        c = campaigns.get(cid, {})
        b = budgets.get(bid, {})
        require(c.get("status") == "ENABLED" and c.get("advertisingChannelType") == "SEARCH"
                and c.get("biddingStrategyType") == "MANUAL_CPC"
                and c.get("campaignBudget") == ROOT + "/campaignBudgets/" + bid,
                "Search campaign configuration drift")
        require(int(b.get("amountMicros", 0)) == amount and b.get("explicitlyShared", False) is False
                and int(b.get("referenceCount", 0)) == 1, "approved budget drift or shared budget")
        guard[cid] = {"budget_id": bid, "budget_micros": amount, "bidding": "MANUAL_CPC", "status": "ENABLED"}
    seen = []
    for r in read("schedules"):
        c = r.get("campaign", {})
        criterion = r.get("campaignCriterion", {})
        window = criterion.get("adSchedule", {})
        require(criterion.get("status") == "ENABLED" and window.get("startMinute") in ("THIRTY", 30, "30")
                and window.get("endMinute") in ("THIRTY", 30, "30") and str(window.get("startHour")) == "8"
                and str(window.get("endHour")) == "16", "schedule drift")
        seen.append((str(c.get("id")), window.get("dayOfWeek")))
    expected = [(cid, day) for cid in (URGENT, TRAVELER, LOCAL) for day in DAYS]
    require(sorted(seen) == sorted(expected), "schedule drift or incomplete schedule")
    return {"campaigns": guard, "schedule": sorted(seen)}


def walk_rows(read):
    return [r for r in read("keyword_inventory")
            if str(r.get("campaign", {}).get("id")) == URGENT and str(r.get("adGroup", {}).get("id")) == WALK_IN]


def keyword_view(row):
    ag, k = row["adGroup"], row["adGroupCriterion"]
    require(ag.get("status") == "ENABLED", "target ad group is not enabled")
    return {"resourceName": k["resourceName"], "criterion_id": str(k["criterionId"]),
            "status": k.get("status"), "negative": k.get("negative", False),
            "keyword": k.get("keyword", {}),
            "cpc_bid_micros": int(k.get("effectiveCpcBidMicros") or k.get("cpcBidMicros") or ag.get("cpcBidMicros") or 0)}


@dataclass(frozen=True)
class Prepared:
    endpoint: str
    operation: dict[str, Any]
    before: dict[str, Any]


def prepare(plan, read):
    action = plan["action"]
    if action in ("keyword_status", "keyword_bid"):
        row = one([r for r in walk_rows(read) if str(r.get("adGroupCriterion", {}).get("criterionId")) == plan["criterion_id"]], "keyword")
        before = keyword_view(row)
        require(before["resourceName"] == ROOT + "/adGroupCriteria/" + WALK_IN + "~" + plan["criterion_id"], "criterion scope mismatch")
        require(before["negative"] is False and before["keyword"].get("matchType") == "EXACT"
                and before["status"] in ("PAUSED", "ENABLED"), "not an existing positive Exact keyword")
        require(0 < before["cpc_bid_micros"] <= 4_000_000, "effective CPC above approved ceiling")
        if action == "keyword_status":
            require(before["status"] != plan["status"], "keyword already matches target status")
            return Prepared("adGroupCriteria", {"update": {"resourceName": before["resourceName"], "status": plan["status"]}, "updateMask": "status"}, before)
        require(before["cpc_bid_micros"] != plan["cpc_bid_micros"], "keyword already matches target bid")
        before["explicit_cpc_bid_micros"] = row["adGroupCriterion"].get("cpcBidMicros")
        return Prepared("adGroupCriteria", {"update": {"resourceName": before["resourceName"], "cpcBidMicros": str(plan["cpc_bid_micros"])}, "updateMask": "cpcBidMicros"}, before)
    if action == "keyword_add_paused":
        rows = walk_rows(read)
        require(rows and all(r.get("adGroup", {}).get("status") == "ENABLED" for r in rows), "Walk-In group not verified enabled")
        existing = [keyword_view(r) for r in rows]
        require(not any(not k["negative"] and norm(k["keyword"].get("text", "")) == norm(plan["text"]) for k in existing), "duplicate keyword text; review existing match types")
        return Prepared("adGroupCriteria", {"create": {"adGroup": ROOT + "/adGroups/" + WALK_IN,
                        "status": "PAUSED", "negative": False, "keyword": {"text": plan["text"], "matchType": "EXACT"},
                        "cpcBidMicros": str(plan["cpc_bid_micros"])}},
                        {"walk_in_keywords": sorted(existing, key=canonical)})
    if action == "negative_exact_add":
        rows = [r["campaignCriterion"] for r in read("campaign_negatives") if str(r.get("campaign", {}).get("id")) == URGENT]
        require(not any(norm(k.get("keyword", {}).get("text", "")) == norm(plan["text"]) for k in rows), "existing negative with same text; review match type")
        return Prepared("campaignCriteria", {"create": {"campaign": ROOT + "/campaigns/" + URGENT,
                        "negative": True, "keyword": {"text": plan["text"], "matchType": "EXACT"}}},
                        {"urgent_negatives": sorted(rows, key=canonical)})
    row = one([r for r in read("rsa_inventory") if str(r.get("adGroupAd", {}).get("ad", {}).get("id")) == plan["ad_id"]], "RSA (must not be shared)")
    ag, adrow = row["adGroup"], row["adGroupAd"]
    require(str(row["campaign"]["id"]) == URGENT and str(ag["id"]) in URGENT_GROUPS and ag.get("status") == "ENABLED"
            and adrow.get("status") in ("ENABLED", "PAUSED"), "RSA outside approved scope")
    ad = adrow["ad"]
    require(ad.get("type") == "RESPONSIVE_SEARCH_AD", "not RSA")
    rsa = ad.get("responsiveSearchAd", {})
    before = {"ad_id": plan["ad_id"], "ad_group_id": str(ag["id"]), "status": adrow["status"],
              "finalUrls": ad.get("finalUrls", []), "headlines": normalized_live_assets(rsa.get("headlines")),
              "descriptions": normalized_live_assets(rsa.get("descriptions"))}
    for kind in ("headlines", "descriptions"):
        require(all(a in plan[kind] for a in before[kind] if "pinnedField" in a), "existing pinned asset would be lost")
    require(any(sorted_assets(before[k]) != sorted_assets(plan[k]) for k in ("headlines", "descriptions")), "RSA already matches plan")
    return Prepared("ads", {"update": {"resourceName": ROOT + "/ads/" + plan["ad_id"],
                    "responsiveSearchAd": {"headlines": plan["headlines"], "descriptions": plan["descriptions"]}},
                    "updateMask": "responsiveSearchAd.headlines,responsiveSearchAd.descriptions"}, before)


@dataclass(frozen=True)
class PreparedBatch:
    endpoint: str
    operations: list[dict[str, Any]]


def prepare_rsa_batch(plan, read):
    exact_keys(plan, ("action", "plans"))
    items = plan["plans"]
    require(isinstance(items, list) and 2 <= len(items) <= 5, "RSA batch requires 2 to 5 plans")
    require(all(isinstance(p, dict) and p.get("action") == "rsa_copy" for p in items), "batch supports RSA copy only")
    plans = [parse_plan(p) for p in items]
    require(len({p["ad_id"] for p in plans}) == len(plans), "duplicate RSA target")
    # Read a single inventory snapshot per preparation for all RSA targets.
    rows = read("rsa_inventory")
    prepared = [prepare(p, lambda report: rows if report == "rsa_inventory" else read(report)) for p in plans]
    require(all(p.endpoint == "ads" for p in prepared), "invalid RSA batch endpoint")
    return plans, prepared, PreparedBatch("ads", [p.operation for p in prepared])


def prepare_keyword_batch(plan, read):
    exact_keys(plan, ("action", "plans"))
    items = plan["plans"]
    require(isinstance(items, list) and 2 <= len(items) <= 5, "keyword batch requires 2 to 5 plans")
    require(all(isinstance(p, dict) and p.get("action") in ("keyword_status", "keyword_bid") for p in items),
            "keyword batch supports status and bid updates only")
    plans = [parse_plan(p) for p in items]
    require(len({p["criterion_id"] for p in plans}) == len(plans), "duplicate keyword target")
    rows = read("keyword_inventory")
    prepared = [prepare(p, lambda report: rows if report == "keyword_inventory" else read(report)) for p in plans]
    require(all(p.endpoint == "adGroupCriteria" for p in prepared), "invalid keyword batch endpoint")
    return plans, prepared, PreparedBatch("adGroupCriteria", [p.operation for p in prepared])


def mutate(client, token, prepared, *, validate_only):
    require(prepared.endpoint in {"adGroupCriteria", "campaignCriteria", "ads"}, "unsupported mutation endpoint")
    is_batch = isinstance(prepared, PreparedBatch)
    if is_batch:
        require(prepared.endpoint in ("ads", "adGroupCriteria") and 2 <= len(prepared.operations) <= 5, "invalid mutation batch")
        require(all(isinstance(op.get("update"), dict) and "resourceName" in op["update"] for op in prepared.operations),
                "batch must contain updates only")
    operations = prepared.operations if is_batch else [prepared.operation]
    try:
        response = client.post(API_ROOT + "/" + ROOT + "/" + prepared.endpoint + ":mutate",
                               headers={"Authorization": "Bearer " + token, "Content-Type": "application/json"},
                               json={"operations": operations, "validateOnly": validate_only, "partialFailure": False})
    except httpx.HTTPError:
        fail("mutation transport failed; if APPLY, reconcile inventory before retrying")
    request_id = response.headers.get("request-id", "")
    safe_id = request_id if re.fullmatch(r"[A-Za-z0-9_-]{1,128}", request_id) else "unavailable"
    if response.status_code != 200:
        codes = []
        try:
            for detail in response.json().get("error", {}).get("details", []):
                for err in detail.get("errors", []):
                    for key, value in err.get("errorCode", {}).items():
                        if isinstance(value, str) and re.fullmatch(r"[A-Za-z0-9_]{1,100}", key) and re.fullmatch(r"[A-Z0-9_]{1,100}", value):
                            codes.append(key + "=" + value)
        except (ValueError, TypeError, AttributeError):
            pass
        fail("mutate HTTP " + str(response.status_code) + " request-id=" + safe_id + " " + ",".join(sorted(set(codes))[:8]))
    try:
        payload = response.json()
    except ValueError:
        fail("invalid mutation response; reconcile before retry")
    require(isinstance(payload, dict) and not payload.get("partialFailureError"), "unexpected mutation response")
    print("MUTATE_VALIDATE_ONLY=" + str(validate_only).lower() + " request-id=" + safe_id, flush=True)
    if validate_only:
        require(not payload.get("results"), "unexpected mutation results on validation")
        return None
    results = payload.get("results", [])
    require(isinstance(results, list) and len(results) == len(operations), "mutation result count mismatch; reconcile before retry")
    require(all(isinstance(result, dict) and isinstance(result.get("resourceName"), str) and result["resourceName"].startswith(ROOT + "/") for result in results), "invalid mutation resource response")
    resources = [result["resourceName"] for result in results]
    if is_batch:
        require(resources == [op["update"]["resourceName"] for op in operations], "batch result targets mismatch; reconcile before retry")
        return resources
    return resources[0]


def verify(plan, prepared, resource, read):
    action = plan["action"]
    if action in ("keyword_status", "keyword_bid", "keyword_add_paused"):
        row = one([r for r in walk_rows(read) if r.get("adGroupCriterion", {}).get("resourceName") == resource], "keyword readback")
        k = keyword_view(row)
        if action == "keyword_status":
            require(resource == prepared.before["resourceName"] and k["status"] == plan["status"]
                    and k["keyword"] == prepared.before["keyword"] and k["cpc_bid_micros"] == prepared.before["cpc_bid_micros"],
                    "keyword status readback mismatch")
        elif action == "keyword_bid":
            require(resource == prepared.before["resourceName"] and k["negative"] is False
                    and k["status"] == prepared.before["status"] and k["keyword"] == prepared.before["keyword"]
                    and k["cpc_bid_micros"] == plan["cpc_bid_micros"]
                    and int(row["adGroupCriterion"].get("cpcBidMicros") or 0) == plan["cpc_bid_micros"],
                    "keyword bid readback mismatch")
        else:
            require(k["status"] == "PAUSED" and k["negative"] is False and k["keyword"] == {"text": plan["text"], "matchType": "EXACT"}
                    and k["cpc_bid_micros"] == plan["cpc_bid_micros"], "created keyword readback mismatch")
        return k
    if action == "negative_exact_add":
        row = one([r["campaignCriterion"] for r in read("campaign_negatives")
                   if str(r.get("campaign", {}).get("id")) == URGENT and r.get("campaignCriterion", {}).get("resourceName") == resource], "negative readback")
        require(row.get("negative") is True and row.get("status") == "ENABLED"
                and row.get("keyword") == {"text": plan["text"], "matchType": "EXACT"}, "negative readback mismatch")
        return row
    require(resource == ROOT + "/ads/" + plan["ad_id"], "RSA resource mismatch")
    row = one([r for r in read("rsa_inventory") if str(r.get("adGroupAd", {}).get("ad", {}).get("id")) == plan["ad_id"]], "RSA readback")
    adrow = row["adGroupAd"]
    ad = adrow["ad"]
    require(adrow.get("status") == prepared.before["status"] and str(row["adGroup"]["id"]) == prepared.before["ad_group_id"]
            and ad.get("finalUrls", []) == prepared.before["finalUrls"], "RSA non-copy field drift")
    rsa = ad.get("responsiveSearchAd", {})
    require(all(sorted_assets(normalized_live_assets(rsa.get(k))) == sorted_assets(plan[k]) for k in ("headlines", "descriptions")), "RSA copy readback mismatch")
    return {"resourceName": resource, "adStrength": adrow.get("adStrength"), "approval": adrow.get("policySummary", {}).get("approvalStatus")}


def probe_plan(read):
    for term in ("urgent clinic open near me", "urgent care near me walk in clinic"):
        rows = [keyword_view(r) for r in walk_rows(read) if r.get("adGroupCriterion", {}).get("status") == "PAUSED"]
        matches = [r for r in rows if r["negative"] is False and r["keyword"].get("matchType") == "EXACT"
                   and norm(r["keyword"].get("text", "")) == term and 0 < r["cpc_bid_micros"] <= 4_000_000]
        if len(matches) == 1:
            return {"action": "keyword_status", "criterion_id": matches[0]["criterion_id"], "status": "ENABLED"}
    fail("no unique paused candidate for permission probe; use VALIDATE with a reviewed plan")


def keyword_context(plan, read):
    # Fingerprint live positive/negative coverage for any keyword change,
    # including shared-set bindings. Manager-owned list contents may require
    # separate review; the operator must inspect the inventory before APPLY.
    if plan["action"] not in ("keyword_status", "keyword_bid", "keyword_update_batch", "keyword_add_paused", "negative_exact_add"):
        return {}
    reports = ("keyword_inventory", "campaign_negatives", "shared_negative_sets",
               "shared_negative_keywords", "account_negatives")
    return {name: digest(sorted(read(name), key=canonical)) for name in reports}


def execute_batch(mode, plan, source_commit, expected_digest, human_approval, read, send):
    require(mode in ("VALIDATE", "APPLY"), "batch requires VALIDATE or APPLY")
    is_rsa = plan["action"] == "rsa_batch"
    prepare_batch = prepare_rsa_batch if is_rsa else prepare_keyword_batch
    inventory = "rsa_inventory" if is_rsa else "keyword_inventory"
    def prepare_snapshot():
        cache = {}
        def snapshot(report):
            if report not in cache:
                cache[report] = read(report)
            return cache[report]
        guard = check_guard(snapshot)
        plans, prepared, batch = prepare_batch(plan, snapshot)
        context = keyword_context(plan, snapshot)
        return guard, plans, prepared, batch, context
    guard, plans, prepared, batch, context = prepare_snapshot()
    envelope = {"source_commit": source_commit, "account": CUSTOMER_ID, "guard": guard,
                "plan": {"action": plan["action"], "plans": plans},
                "before": [p.before for p in prepared], "endpoint": batch.endpoint,
                "operations": batch.operations}
    if not is_rsa:
        envelope["keyword_context"] = context
    fingerprint = digest(envelope)
    print("CHANGE_PREVIEW=" + canonical(envelope), flush=True)
    print("PLAN_SHA256=" + fingerprint, flush=True)
    if mode == "APPLY":
        require(human_approval == "true", "Jenkins manual approval required")
        require(isinstance(expected_digest, str) and hmac.compare_digest(fingerprint, expected_digest), "approved hash mismatch; revalidate current state")
    send(batch, validate_only=True)
    print("VALIDATE_ONLY=PASS; no change made by validation", flush=True)
    if mode == "VALIDATE":
        print("MANAGEMENT_RESULT=VALIDATED_ONLY", flush=True)
        return
    current_guard, current_plans, current_prepared, current_batch, current_context = prepare_snapshot()
    require(current_guard == guard and current_plans == plans and current_prepared == prepared
            and current_batch == batch and current_context == context, "state changed after validation; stop")
    # One typed service request, partialFailure=false; no sequential partial writes.
    resources = send(current_batch, validate_only=False)
    print("MUTATION_RETURNED_RESOURCES=" + canonical(resources), flush=True)
    require(isinstance(resources, list) and resources == [op["update"]["resourceName"] for op in batch.operations],
            "batch mutation resources mismatch; reconcile before retry")
    rows = read(inventory)
    snapshot = lambda report: rows if report == inventory else read(report)
    after = [verify(p, b, resource, snapshot) for p, b, resource in zip(plans, prepared, resources)]
    require(check_guard(read) == guard, "post-change budget/schedule verification failed")
    print("READBACK=" + canonical(after), flush=True)
    print("MANAGEMENT_RESULT=APPLIED_VERIFIED", flush=True)


def execute(mode, plan, source_commit, expected_digest, human_approval, read, send):
    require(mode in ("PROBE", "VALIDATE", "APPLY"), "invalid mode")
    require(isinstance(source_commit, str) and re.fullmatch(r"[0-9a-f]{40}", source_commit), "invalid source commit")
    if mode == "PROBE":
        require(not plan and not expected_digest, "probe accepts no plan or approval hash")
        plan = probe_plan(read)
    if isinstance(plan, dict) and plan.get("action") in ("rsa_batch", "keyword_update_batch"):
        return execute_batch(mode, plan, source_commit, expected_digest, human_approval, read, send)
    plan = parse_plan(plan)
    guard = check_guard(read)
    prepared = prepare(plan, read)
    context = keyword_context(plan, read)
    envelope = {"source_commit": source_commit, "account": CUSTOMER_ID, "guard": guard, "plan": plan,
                "before": prepared.before, "keyword_context": context, "endpoint": prepared.endpoint, "operation": prepared.operation}
    fingerprint = digest(envelope)
    print("CHANGE_PREVIEW=" + canonical(envelope), flush=True)
    print("PLAN_SHA256=" + fingerprint, flush=True)
    if mode == "APPLY":
        require(human_approval == "true", "Jenkins manual approval required")
        require(isinstance(expected_digest, str) and hmac.compare_digest(fingerprint, expected_digest), "approved hash mismatch; revalidate current state")
    send(prepared, validate_only=True)
    print("VALIDATE_ONLY=PASS; no change made by validation", flush=True)
    if mode != "APPLY":
        print("MANAGEMENT_RESULT=VALIDATED_ONLY", flush=True)
        return
    # Rebuild immediately before mutation; abort on drift. Google Ads does not
    # offer a transaction spanning the read + mutate; serialize operator writes.
    current = prepare(plan, read)
    require(check_guard(read) == guard and current == prepared and keyword_context(plan, read) == context, "state changed after validation; stop")
    resource = send(current, validate_only=False)
    print("MUTATION_RETURNED_RESOURCE=" + resource, flush=True)
    after = verify(plan, current, resource, read)
    require(check_guard(read) == guard, "post-change budget/schedule verification failed")
    print("READBACK=" + canonical(after), flush=True)
    print("MANAGEMENT_RESULT=APPLIED_VERIFIED", flush=True)


def main():
    try:
        mode = os.environ.get("ADS_MANAGEMENT_MODE", "PROBE")
        raw = os.environ.get("ADS_PLAN_JSON", "").strip()
        require(len(raw) <= 16000, "plan too large")
        plan = json.loads(raw) if raw else None
        token = get_access_token()
        with httpx.Client(timeout=35.0, follow_redirects=False) as client:
            def read(report):
                return read_report(report=report, ads_customer_id=CUSTOMER_ID, token=token, client=client)
            def send(prepared, *, validate_only):
                return mutate(client, token, prepared, validate_only=validate_only)
            execute(mode, plan, os.environ.get("ADS_SOURCE_COMMIT", ""), os.environ.get("ADS_APPROVED_DIGEST", "").strip(),
                    os.environ.get("ADS_HUMAN_APPROVAL", "false"), read, send)
        return 0
    except (ManagementError, GoogleAdsReadError) as exc:
        print("MANAGEMENT_FAILED: " + str(exc), file=sys.stderr)
    except Exception as exc:
        print("MANAGEMENT_FAILED: " + type(exc).__name__ + "; no raw details; if APPLY reconcile before retry", file=sys.stderr)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
