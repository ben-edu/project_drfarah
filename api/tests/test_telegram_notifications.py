"""No actual Telegram calls or patient email; synthetic fixtures only."""
import datetime as dt
from unittest.mock import patch

from fastapi.testclient import TestClient
from pydantic import SecretStr
from sqlalchemy.orm import sessionmaker

from app.core.config import Settings
from app.models.appointment import Appointment
from app.models.telegram_outbox import TelegramAdminOutbox as Outbox
from app.services import telegram_notifications as tg


def settings():
    return Settings(
        ENVIRONMENT="staging", TELEGRAM_ADMIN_ENABLED=True,
        TELEGRAM_ADMIN_BOT_TOKEN=SecretStr("123456:synthetic_token"),
        TELEGRAM_ADMIN_CHAT_ID=SecretStr("-1001234567890"),
    )


def create_event(db, services):
    now = dt.datetime.now(dt.timezone.utc)
    a = Appointment(
        service_id=services[0].id, starts_at=now + dt.timedelta(days=1),
        ends_at=now + dt.timedelta(days=1, minutes=30),
        first_name="Synthetic", last_name="Test", email="test@example.com",
        phone="5550100", reason_category="Synthetic only", status="pending",
    )
    db.add(a)
    db.flush()
    tg.enqueue(db, a.id, settings())
    key = a.id
    db.commit()
    return key


def test_disabled_and_invalid_config_never_enqueue(seeded_db):
    config = Settings(ENVIRONMENT="staging", TELEGRAM_ADMIN_ENABLED=False)
    tg.enqueue(seeded_db, 999, config)
    seeded_db.commit()
    assert seeded_db.query(Outbox).count() == 0
    config.TELEGRAM_ADMIN_ENABLED = True
    assert not tg.enabled(config)
    config = settings()
    config.TELEGRAM_ADMIN_CHAT_ID = SecretStr("@public")
    assert not tg.enabled(config)


def test_commit_retry_and_dedup(seeded_db, seed_services):
    key = create_event(seeded_db, seed_services)
    factory = sessionmaker(bind=seeded_db.get_bind())
    now = tg.utcnow() + dt.timedelta(seconds=1)
    calls = []

    def fail(_):
        calls.append("fail")
        raise tg.DeliveryError("rate_limited", True, 60)

    assert tg.dispatch_one(settings(), factory, clock=lambda: now, deliver=fail)
    assert not tg.dispatch_one(settings(), factory, clock=lambda: now + dt.timedelta(seconds=20), deliver=fail)
    assert tg.dispatch_one(settings(), factory, clock=lambda: now + dt.timedelta(seconds=61),
                           deliver=lambda _: calls.append("sent"))
    assert not tg.dispatch_one(settings(), factory, clock=lambda: now + dt.timedelta(hours=1),
                               deliver=lambda _: calls.append("duplicate"))
    seeded_db.expire_all()
    row = seeded_db.get(Outbox, key)
    assert row.status == "sent" and row.attempts == 2 and row.delivered_at
    assert calls == ["fail", "sent"]


def test_lease_recovery_and_terminal_failure(seeded_db, seed_services):
    key = create_event(seeded_db, seed_services)
    factory = sessionmaker(bind=seeded_db.get_bind())
    now = tg.utcnow() + dt.timedelta(seconds=1)
    row = seeded_db.get(Outbox, key)
    row.claim_token = "previous-worker"
    row.attempts = 1
    row.next_attempt_at = now + dt.timedelta(seconds=30)
    seeded_db.commit()
    def denied(_):
        raise tg.DeliveryError("destination_or_auth", False)
    assert not tg.dispatch_one(settings(), factory, clock=lambda: now, deliver=denied)
    assert tg.dispatch_one(settings(), factory, clock=lambda: now + dt.timedelta(seconds=31), deliver=denied)
    seeded_db.expire_all()
    row = seeded_db.get(Outbox, key)
    assert row.status == "failed" and row.attempts == 2 and row.claim_token is None
    assert not tg.dispatch_one(settings(), factory, clock=lambda: now + dt.timedelta(hours=1), deliver=denied)


def test_private_destination_and_generic_message(monkeypatch):
    cfg = settings()
    captured = []
    def api(_, method, payload):
        captured.append((method, payload))
        if method == "getChat":
            return {"id": -1001234567890, "type": "channel"}
        return {"message_id": 1}
    monkeypatch.setattr(tg, "_call", api)
    tg.send_alert(cfg)
    assert len(captured) == 2
    body = captured[1][1]
    assert set(body) == {"chat_id", "text", "link_preview_options", "protect_content"}
    assert body["text"] == (
        "New appointment request received. Open the secure Admin dashboard to review.\n"
        "https://admin-staging.drfarahvipurgentcare.com"
    )
    assert body["protect_content"] and body["link_preview_options"]["is_disabled"]
    def public(_, method, payload):
        assert method == "getChat"
        return {"id": -1001234567890, "type": "channel", "username": "public"}
    monkeypatch.setattr(tg, "_call", public)
    import pytest
    with pytest.raises(tg.DeliveryError, match="not_private_channel"):
        tg.send_alert(cfg)


def test_public_booking_persists_event_but_conflict_does_not(seeded_db, upcoming_monday, monkeypatch):
    import importlib
    import app.main
    from app.routers import appointments as router

    importlib.reload(app.main)
    cfg = settings()
    original = tg.enqueue
    monkeypatch.setattr(tg, "enqueue", lambda db, key, _: original(db, key, cfg))
    from zoneinfo import ZoneInfo
    start = dt.datetime.combine(dt.date.fromisoformat(upcoming_monday), dt.time(10),
                                tzinfo=ZoneInfo("America/Los_Angeles"))
    payload = {
        "service_code": "urgent-care", "starts_at": start.isoformat(),
        "first_name": "Synthetic", "last_name": "Test",
        "email": "test@example.com", "phone": "+1-310-555-0189",
        "reason_category": "Synthetic test",
    }
    with patch.object(router, "send_appointment_emails"):
        with TestClient(app.main.app) as client:
            response = client.post("/api/v1/appointments", json=payload)
            assert response.status_code == 201, response.text
            assert client.post("/api/v1/appointments", json=payload).status_code == 409
    rows = seeded_db.query(Outbox).all()
    assert len(rows) == 1 and rows[0].appointment_id == response.json()["id"]
    assert rows[0].status == "pending"


def test_ci_booking_suppresses_telegram(seeded_db, upcoming_monday, monkeypatch):
    import importlib
    import app.main
    from app.routers import appointments as router
    importlib.reload(app.main)
    monkeypatch.setattr(router.settings, "ENVIRONMENT", "staging")
    monkeypatch.setattr(router.settings, "CLEANUP_TOKEN", "synthetic-ci")
    from zoneinfo import ZoneInfo
    start = dt.datetime.combine(dt.date.fromisoformat(upcoming_monday), dt.time(10),
                                tzinfo=ZoneInfo("America/Los_Angeles"))
    payload = {
        "service_code": "urgent-care", "starts_at": start.isoformat(),
        "first_name": "Synthetic", "last_name": "CI", "email": "test@example.com",
        "phone": "+1-310-555-0189", "reason_category": "Synthetic test", "source": "ci",
    }
    with patch.object(tg, "enqueue") as enqueue, patch.object(router, "send_appointment_emails") as email:
        with TestClient(app.main.app) as client:
            response = client.post("/api/v1/appointments", json=payload, headers={"X-CI-Token": "synthetic-ci"})
            assert response.status_code == 201, response.text
        enqueue.assert_not_called()
        email.assert_not_called()
    assert seeded_db.query(Outbox).count() == 0
