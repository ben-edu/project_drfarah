"""Mocked safety checks; no credentials and no live requests."""
import json
import httpx
import pytest
from app.services.google_ads_management import (
    ROOT, URGENT, TRAVELER, LOCAL, WALK_IN, DAYS, BUDGETS, ManagementError,
    Prepared, PreparedBatch, execute, mutate, parse_plan, prepare, check_guard, prepare_rsa_batch, prepare_keyword_batch,
)

SHA = "a" * 40


def fixtures():
    resource = ROOT + "/adGroupCriteria/" + WALK_IN + "~123"
    data = {
        "account": [{"customer": {"id": "6525103588", "currencyCode": "USD", "timeZone": "America/Los_Angeles"}}],
        "campaigns": [{"campaign": {"id": c, "status": "ENABLED", "advertisingChannelType": "SEARCH", "biddingStrategyType": "MANUAL_CPC", "campaignBudget": ROOT + "/campaignBudgets/" + b}} for c, (b, _) in BUDGETS.items()],
        "budgets": [{"campaignBudget": {"id": b, "amountMicros": str(amount), "explicitlyShared": False, "referenceCount": "1"}} for b, amount in BUDGETS.values()],
        "schedules": [{"campaign": {"id": c}, "campaignCriterion": {"status": "ENABLED", "adSchedule": {"dayOfWeek": day, "startHour": 8, "endHour": 16, "startMinute": "THIRTY", "endMinute": "THIRTY"}}} for c in (URGENT, TRAVELER, LOCAL) for day in DAYS],
        "keyword_inventory": [{"campaign": {"id": URGENT}, "adGroup": {"id": WALK_IN, "status": "ENABLED", "cpcBidMicros": "4000000"}, "adGroupCriterion": {"criterionId": "123", "resourceName": resource, "status": "PAUSED", "negative": False, "keyword": {"text": "urgent clinic open near me", "matchType": "EXACT"}, "effectiveCpcBidMicros": "4000000"}}],
        "campaign_negatives": [],
        "shared_negative_sets": [],
        "shared_negative_keywords": [],
        "account_negatives": [],
        "rsa_inventory": [],
    }
    return data, resource


def test_probe_never_applies(capsys):
    data, _ = fixtures()
    calls = []
    execute("PROBE", None, SHA, "", "false", data.__getitem__, lambda p, *, validate_only: calls.append(validate_only))
    assert calls == [True]
    assert "MANAGEMENT_RESULT=VALIDATED_ONLY" in capsys.readouterr().out


def test_validate_then_apply_and_readback(capsys):
    data, resource = fixtures()
    plan = {"action": "keyword_status", "criterion_id": "123", "status": "ENABLED"}
    calls = []
    def send(p, *, validate_only):
        calls.append(validate_only)
        if not validate_only:
            data["keyword_inventory"][0]["adGroupCriterion"]["status"] = "ENABLED"
            return resource
    execute("VALIDATE", plan, SHA, "", "false", data.__getitem__, send)
    digest = next(l.split("=", 1)[1] for l in capsys.readouterr().out.splitlines() if l.startswith("PLAN_SHA256="))
    assert calls == [True]
    for code, approval, sha in [("0"*64, "true", SHA), (digest, "false", SHA), (digest, "true", "b"*40)]:
        with pytest.raises(ManagementError):
            execute("APPLY", plan, sha, code, approval, data.__getitem__, send)
    assert calls == [True]
    execute("APPLY", plan, SHA, digest, "true", data.__getitem__, send)
    assert calls == [True, True, False]
    assert "MANAGEMENT_RESULT=APPLIED_VERIFIED" in capsys.readouterr().out


def test_drift_scope_and_cpc_guards():
    data, _ = fixtures()
    data["budgets"][0]["campaignBudget"]["amountMicros"] = "20000000"
    with pytest.raises(ManagementError, match="budget drift"):
        check_guard(data.__getitem__)
    data, _ = fixtures()
    data["keyword_inventory"][0]["adGroupCriterion"]["effectiveCpcBidMicros"] = "4500000"
    with pytest.raises(ManagementError, match="CPC"):
        prepare({"action": "keyword_status", "criterion_id": "123", "status": "ENABLED"}, data.__getitem__)
    for bad in [{"action": "budget", "amount": 20}, {"action": "keyword_add_paused", "text": "a", "cpc_bid_micros": 5000000}, {"action": "keyword_status", "criterion_id": "123", "status": "ENABLED", "customer": "other"}]:
        with pytest.raises(ManagementError):
            parse_plan(bad)


def test_typed_create_paused_and_exact():
    data, _ = fixtures()
    p = prepare(parse_plan({"action": "keyword_add_paused", "text": "new urgent keyword", "cpc_bid_micros": 3000000}), data.__getitem__)
    assert p.operation["create"]["status"] == "PAUSED"
    assert p.operation["create"]["keyword"]["matchType"] == "EXACT"
    p = prepare(parse_plan({"action": "negative_exact_add", "text": "example competitor"}), data.__getitem__)
    assert p.operation["create"]["negative"] is True
    assert p.operation["create"]["keyword"]["matchType"] == "EXACT"


def test_rsa_preserves_pins_and_uses_copy_mask():
    data, _ = fixtures()
    original = [{"text": "Local Urgent Care", "pinnedField": "HEADLINE_1"}, {"text": "Call Our Clinic"}, {"text": "Office Visits"}]
    descriptions = [{"text": "Check availability online."}, {"text": "Call for scheduling."}]
    data["rsa_inventory"] = [{"campaign": {"id": URGENT}, "adGroup": {"id": WALK_IN, "status": "ENABLED"},
                              "adGroupAd": {"status": "ENABLED", "ad": {"id": "55", "type": "RESPONSIVE_SEARCH_AD", "finalUrls": ["https://example.test"], "responsiveSearchAd": {"headlines": original, "descriptions": descriptions}}}}]
    plan = parse_plan({"action": "rsa_copy", "ad_id": "55", "headlines": original + [{"text": "View Appointment Times"}], "descriptions": descriptions})
    p = prepare(plan, data.__getitem__)
    assert p.endpoint == "ads"
    assert p.operation["updateMask"] == "responsiveSearchAd.headlines,responsiveSearchAd.descriptions"
    assert "finalUrls" not in p.operation["update"]
    plan["headlines"][0] = {"text": "Unpinned"}
    with pytest.raises(ManagementError, match="pinned"):
        prepare(plan, data.__getitem__)


def test_rest_validation_and_safe_errors():
    captured = []
    def handler(req):
        captured.append((str(req.url), json.loads(req.content)))
        return httpx.Response(200, json={}, headers={"request-id": "test"})
    p = Prepared("adGroupCriteria", {"update": {"resourceName": ROOT + "/adGroupCriteria/" + WALK_IN + "~123", "status": "ENABLED"}, "updateMask": "status"}, {})
    with httpx.Client(transport=httpx.MockTransport(handler)) as client:
        assert mutate(client, "secret", p, validate_only=True) is None
    assert captured[0][0].endswith("/adGroupCriteria:mutate")
    assert captured[0][1]["validateOnly"] is True
    assert captured[0][1]["partialFailure"] is False
    with httpx.Client(transport=httpx.MockTransport(lambda req: httpx.Response(403, json={"error": {"message": "PRIVATE", "details": [{"errors": [{"errorCode": {"authorizationError": "USER_PERMISSION_DENIED"}}]}]}}))) as client:
        with pytest.raises(ManagementError) as exc:
            mutate(client, "secret", p, validate_only=True)
    assert "USER_PERMISSION_DENIED" in str(exc.value)
    assert "PRIVATE" not in str(exc.value) and "secret" not in str(exc.value)


def test_keyword_coverage_changes_invalidate_approved_plan(capsys):
    data, _ = fixtures()
    plan = {"action": "keyword_status", "criterion_id": "123", "status": "ENABLED"}
    calls = []
    def send(p, *, validate_only):
        calls.append(validate_only)
    execute("VALIDATE", plan, SHA, "", "false", data.__getitem__, send)
    digest = next(l.split("=", 1)[1] for l in capsys.readouterr().out.splitlines() if l.startswith("PLAN_SHA256="))
    data["campaign_negatives"].append({"campaign": {"id": URGENT}, "campaignCriterion": {"keyword": {"text": "another term", "matchType": "EXACT"}}})
    with pytest.raises(ManagementError, match="hash mismatch"):
        execute("APPLY", plan, SHA, digest, "true", data.__getitem__, send)
    assert calls == [True]


def rsa_batch_fixture():
    data, _ = fixtures()
    original = [{"text": "Local Urgent Care"}, {"text": "Call Our Clinic"}, {"text": "Office Visits"}]
    descriptions = [{"text": "Check availability online."}, {"text": "Call for scheduling."}]
    plans = []
    for ad_id, group in (("55", WALK_IN), ("56", "196894367450")):
        data["rsa_inventory"].append({
            "campaign": {"id": URGENT}, "adGroup": {"id": group, "status": "ENABLED"},
            "adGroupAd": {"status": "ENABLED", "ad": {"id": ad_id, "type": "RESPONSIVE_SEARCH_AD",
                       "finalUrls": ["https://example.test"], "responsiveSearchAd": {"headlines": original[:], "descriptions": descriptions[:]}}}
        })
        plans.append({"action": "rsa_copy", "ad_id": ad_id, "headlines": original + [{"text": "View Appointment Times"}],
                      "descriptions": descriptions})
    return data, {"action": "rsa_batch", "plans": plans}


def test_rsa_batch_atomic_validate_and_apply(capsys):
    data, plan = rsa_batch_fixture()
    calls = []
    def handler(req):
        body = json.loads(req.content)
        assert str(req.url).endswith("/ads:mutate")
        assert body["partialFailure"] is False
        assert len(body["operations"]) == 2
        calls.append(body["validateOnly"])
        if body["validateOnly"]:
            return httpx.Response(200, json={})
        for row, op in zip(data["rsa_inventory"], body["operations"]):
            row["adGroupAd"]["ad"]["responsiveSearchAd"] = op["update"]["responsiveSearchAd"]
        return httpx.Response(200, json={"results": [{"resourceName": op["update"]["resourceName"]} for op in body["operations"]]})
    with httpx.Client(transport=httpx.MockTransport(handler)) as client:
        send = lambda p, *, validate_only: mutate(client, "secret", p, validate_only=validate_only)
        execute("VALIDATE", plan, SHA, "", "false", data.__getitem__, send)
        digest = next(l.split("=", 1)[1] for l in capsys.readouterr().out.splitlines() if l.startswith("PLAN_SHA256="))
        assert calls == [True]
        for code, approval, sha in [("0"*64, "true", SHA), (digest, "false", SHA), (digest, "true", "b"*40)]:
            with pytest.raises(ManagementError):
                execute("APPLY", plan, sha, code, approval, data.__getitem__, send)
        assert calls == [True]
        execute("APPLY", plan, SHA, digest, "true", data.__getitem__, send)
        assert calls == [True, True, False]
        assert "MANAGEMENT_RESULT=APPLIED_VERIFIED" in capsys.readouterr().out


def test_rsa_batch_rejects_mixed_duplicate_and_drift(capsys):
    data, plan = rsa_batch_fixture()
    for items in ([plan["plans"][0], plan["plans"][0]], [plan["plans"][0], {"action": "keyword_status", "criterion_id": "123", "status": "ENABLED"}]):
        with pytest.raises(ManagementError):
            prepare_rsa_batch({"action": "rsa_batch", "plans": items}, data.__getitem__)
    calls = []
    def send(p, *, validate_only):
        calls.append(validate_only)
        assert validate_only
    execute("VALIDATE", plan, SHA, "", "false", data.__getitem__, send)
    digest = next(l.split("=", 1)[1] for l in capsys.readouterr().out.splitlines() if l.startswith("PLAN_SHA256="))
    data["rsa_inventory"][1]["adGroupAd"]["ad"]["finalUrls"] = ["https://changed.test"]
    with pytest.raises(ManagementError, match="hash mismatch"):
        execute("APPLY", plan, SHA, digest, "true", data.__getitem__, send)
    assert calls == [True]


def test_rsa_batch_fails_on_bad_api_response():
    data, plan = rsa_batch_fixture()
    _, _, batch = prepare_rsa_batch(plan, data.__getitem__)
    for payload in ({"results": [{"resourceName": ROOT + "/ads/55"}]}, {"results": [{"resourceName": ROOT + "/ads/56"}, {"resourceName": ROOT + "/ads/55"}]}, {"partialFailureError": {"code": 3}}):
        with httpx.Client(transport=httpx.MockTransport(lambda req: httpx.Response(200, json=payload))) as client:
            with pytest.raises(ManagementError):
                mutate(client, "secret", batch, validate_only=False)


def keyword_batch_fixture():
    import copy
    data, _ = fixtures()
    row = copy.deepcopy(data["keyword_inventory"][0])
    row["adGroupCriterion"].update(criterionId="124", resourceName=ROOT + "/adGroupCriteria/" + WALK_IN + "~124",
                                   keyword={"text": "urgent care near me walk in clinic", "matchType": "EXACT"})
    data["keyword_inventory"].append(row)
    plan = {"action": "keyword_update_batch", "plans": [
        {"action": "keyword_status", "criterion_id": "123", "status": "ENABLED"},
        {"action": "keyword_status", "criterion_id": "124", "status": "ENABLED"}]}
    return data, plan


def test_keyword_batch_atomic_validate_apply_and_readback(capsys):
    data, plan = keyword_batch_fixture()
    calls = []
    def handler(req):
        body = json.loads(req.content)
        assert str(req.url).endswith("/adGroupCriteria:mutate")
        assert body["partialFailure"] is False
        assert len(body["operations"]) == 2
        calls.append(body["validateOnly"])
        if body["validateOnly"]:
            return httpx.Response(200, json={})
        for row, op in zip(data["keyword_inventory"], body["operations"]):
            assert op["updateMask"] == "status"
            row["adGroupCriterion"]["status"] = op["update"]["status"]
        return httpx.Response(200, json={"results": [{"resourceName": op["update"]["resourceName"]} for op in body["operations"]]})
    with httpx.Client(transport=httpx.MockTransport(handler)) as client:
        send = lambda p, *, validate_only: mutate(client, "secret", p, validate_only=validate_only)
        execute("VALIDATE", plan, SHA, "", "false", data.__getitem__, send)
        digest = next(l.split("=", 1)[1] for l in capsys.readouterr().out.splitlines() if l.startswith("PLAN_SHA256="))
        for code, approval, sha in [("0"*64, "true", SHA), (digest, "false", SHA), (digest, "true", "b"*40)]:
            with pytest.raises(ManagementError):
                execute("APPLY", plan, sha, code, approval, data.__getitem__, send)
        assert calls == [True]
        execute("APPLY", plan, SHA, digest, "true", data.__getitem__, send)
        assert calls == [True, True, False]
        assert "MANAGEMENT_RESULT=APPLIED_VERIFIED" in capsys.readouterr().out
        assert all(r["adGroupCriterion"]["status"] == "ENABLED" for r in data["keyword_inventory"])


def test_keyword_batch_rejects_duplicate_wrong_scope_and_already_enabled():
    data, plan = keyword_batch_fixture()
    with pytest.raises(ManagementError, match="duplicate"):
        prepare_keyword_batch({"action": "keyword_update_batch", "plans": [plan["plans"][0]] * 2}, data.__getitem__)
    with pytest.raises(ManagementError):
        prepare_keyword_batch({"action": "keyword_update_batch", "plans": [plan["plans"][0], {"action": "negative_exact_add", "text": "x"}]}, data.__getitem__)
    data["keyword_inventory"][1]["adGroup"]["id"] = "999"
    with pytest.raises(ManagementError):
        prepare_keyword_batch(plan, data.__getitem__)
    data, plan = keyword_batch_fixture()
    data["keyword_inventory"][1]["adGroupCriterion"]["status"] = "ENABLED"
    with pytest.raises(ManagementError, match="already matches"):
        prepare_keyword_batch(plan, data.__getitem__)


def test_keyword_batch_stops_on_coverage_drift(capsys):
    data, plan = keyword_batch_fixture()
    calls = []
    def send(p, *, validate_only):
        calls.append(validate_only)
        assert validate_only
    execute("VALIDATE", plan, SHA, "", "false", data.__getitem__, send)
    digest = next(l.split("=", 1)[1] for l in capsys.readouterr().out.splitlines() if l.startswith("PLAN_SHA256="))
    data["campaign_negatives"].append({"campaign": {"id": URGENT}, "campaignCriterion": {"keyword": {"text": "new negative"}}})
    with pytest.raises(ManagementError, match="hash mismatch"):
        execute("APPLY", plan, SHA, digest, "true", data.__getitem__, send)
    assert calls == [True]


def test_keyword_batch_rechecks_state_after_validation(capsys):
    data, plan = keyword_batch_fixture()
    calls = []
    def send(p, *, validate_only):
        calls.append(validate_only)
        assert validate_only
        if len(calls) == 2:
            data["shared_negative_keywords"].append({"sharedCriterion": {"keyword": {"text": "changed"}}})
    execute("VALIDATE", plan, SHA, "", "false", data.__getitem__, send)
    digest = next(l.split("=", 1)[1] for l in capsys.readouterr().out.splitlines() if l.startswith("PLAN_SHA256="))
    with pytest.raises(ManagementError, match="state changed"):
        execute("APPLY", plan, SHA, digest, "true", data.__getitem__, send)
    assert calls == [True, True]


def test_keyword_bid_is_sparse_capped_and_verified(capsys):
    data, resource = fixtures()
    plan = {"action": "keyword_bid", "criterion_id": "123", "cpc_bid_micros": 3500000}
    assert prepare(parse_plan(plan), data.__getitem__).operation == {
        "update": {"resourceName": resource, "cpcBidMicros": "3500000"}, "updateMask": "cpcBidMicros"}
    with pytest.raises(ManagementError):
        parse_plan({**plan, "cpc_bid_micros": 4000001})
    def send(p, *, validate_only):
        if not validate_only:
            data["keyword_inventory"][0]["adGroupCriterion"].update(cpcBidMicros="3500000", effectiveCpcBidMicros="3500000")
            return resource
    execute("VALIDATE", plan, SHA, "", "false", data.__getitem__, send)
    digest = next(l.split("=", 1)[1] for l in capsys.readouterr().out.splitlines() if l.startswith("PLAN_SHA256="))
    execute("APPLY", plan, SHA, digest, "true", data.__getitem__, send)
    assert "MANAGEMENT_RESULT=APPLIED_VERIFIED" in capsys.readouterr().out
    assert data["keyword_inventory"][0]["adGroupCriterion"]["status"] == "PAUSED"
