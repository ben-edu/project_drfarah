"""Tests for POST /api/v1/appointments — appointment creation."""

import datetime
from unittest.mock import patch
from zoneinfo import ZoneInfo

import pytest
from fastapi.testclient import TestClient

from app.core.database import reset_engine

CLINIC_TZ = ZoneInfo("America/Los_Angeles")


def _slot_at(year, month, day, hour, minute):
    """Return a UTC ISO timestamp for a clinic-local time."""
    local = datetime.datetime(year, month, day, hour, minute, tzinfo=CLINIC_TZ)
    return local.astimezone(datetime.timezone.utc).isoformat()


def _days_ahead(n):
    now = datetime.datetime.now(CLINIC_TZ)
    d = now.date() + datetime.timedelta(days=n)
    return d.year, d.month, d.day


def _next_working_day(db):
    """Return (year, month, day) for a future date with active working hours.

    Queries the first active WorkingHours record, finds the next occurrence
    of its weekday, and returns the date. The returned date is always in the
    future (next week if today matches the weekday).

    Does not hard-code calendar dates or depend on the current weekday.
    """
    from app.models.working_hours import WorkingHours

    wh = db.query(WorkingHours).filter(
        WorkingHours.is_active == True
    ).first()
    assert wh is not None, "No active working hours in seed data"

    today = datetime.datetime.now(CLINIC_TZ).date()
    days_until = (wh.weekday - today.weekday()) % 7
    if days_until == 0:
        days_until = 7  # Use next week to avoid edge cases with today
    target_date = today + datetime.timedelta(days=days_until)

    return target_date.year, target_date.month, target_date.day


@pytest.fixture(autouse=True)
def test_app_setup():
    import importlib
    import app.main
    importlib.reload(app.main)
    yield app.main.app
    reset_engine()


def _client(app):
    return TestClient(app)


VALID_APPOINTMENT = {
    "first_name": "Jane",
    "last_name": "Doe",
    "email": "jane@example.com",
    "phone": "+1-310-555-0189",
    "reason_category": "General appointment request",
}


class TestAppointmentCreate:
    def test_public_request_cannot_skip_email_with_ci_source(
        self, seeded_db, test_app_setup
    ):
        from app.routers import appointments as router

        y, m, d = _next_working_day(seeded_db)
        payload = {
            **VALID_APPOINTMENT,
            "service_code": "urgent-care",
            "starts_at": _slot_at(y, m, d, 10, 0),
            "source": "ci",
        }
        with patch.object(router, "send_appointment_emails") as send:
            with _client(test_app_setup) as client:
                response = client.post("/api/v1/appointments", json=payload)
        assert response.status_code == 403
        send.assert_not_called()

    def test_authorized_staging_smoke_appointment_skips_email(
        self, seeded_db, test_app_setup, monkeypatch
    ):
        from app.routers import appointments as router

        monkeypatch.setattr(router.settings, "ENVIRONMENT", "staging")
        monkeypatch.setattr(router.settings, "CLEANUP_TOKEN", "test-ci-secret")
        y, m, d = _next_working_day(seeded_db)
        payload = {
            **VALID_APPOINTMENT,
            "service_code": "urgent-care",
            "starts_at": _slot_at(y, m, d, 10, 0),
            "source": "ci",
        }
        with patch.object(router, "send_appointment_emails") as send:
            with _client(test_app_setup) as client:
                response = client.post(
                    "/api/v1/appointments", json=payload,
                    headers={"X-CI-Token": "test-ci-secret"},
                )
        assert response.status_code == 201, response.text
        send.assert_not_called()

    def test_invalid_ci_token_is_rejected(
        self, seeded_db, test_app_setup, monkeypatch
    ):
        from app.routers import appointments as router

        monkeypatch.setattr(router.settings, "ENVIRONMENT", "staging")
        monkeypatch.setattr(router.settings, "CLEANUP_TOKEN", "test-ci-secret")
        y, m, d = _next_working_day(seeded_db)
        payload = {
            **VALID_APPOINTMENT,
            "service_code": "urgent-care",
            "starts_at": _slot_at(y, m, d, 10, 0),
            "source": "ci",
        }
        with _client(test_app_setup) as client:
            response = client.post(
                "/api/v1/appointments", json=payload,
                headers={"X-CI-Token": "wrong-token"},
            )
        assert response.status_code == 403

    def test_creates_appointment_returns_201(self, seeded_db, test_app_setup):
        app = test_app_setup
        y, m, d = _next_working_day(seeded_db)
        payload = {
            **VALID_APPOINTMENT,
            "service_code": "urgent-care",
            "starts_at": _slot_at(y, m, d, 10, 0),
        }
        with _client(app) as client:
            resp = client.post("/api/v1/appointments", json=payload)
            assert resp.status_code == 201, resp.text

    def test_response_contains_required_fields(self, seeded_db, test_app_setup):
        app = test_app_setup
        y, m, d = _next_working_day(seeded_db)
        payload = {
            **VALID_APPOINTMENT,
            "service_code": "urgent-care",
            "starts_at": _slot_at(y, m, d, 10, 0),
        }
        with _client(app) as client:
            resp = client.post("/api/v1/appointments", json=payload)
            body = resp.json()
            assert body["id"] >= 1
            assert body["status"] == "pending"
            assert body["service_code"] == "urgent-care"
            assert body["first_name"] == "Jane"
            assert "ends_at" in body
            assert "created_at" in body

    def test_ends_at_derived_from_service_duration(self, seeded_db, test_app_setup):
        app = test_app_setup
        y, m, d = _next_working_day(seeded_db)
        starts_at = _slot_at(y, m, d, 10, 0)
        payload = {
            **VALID_APPOINTMENT,
            "service_code": "urgent-care",
            "starts_at": starts_at,
        }
        with _client(app) as client:
            resp = client.post("/api/v1/appointments", json=payload)
            body = resp.json()
            starts = datetime.datetime.fromisoformat(body["starts_at"])
            ends = datetime.datetime.fromisoformat(body["ends_at"])
            diff = (ends - starts).total_seconds() / 60
            assert diff == 30  # urgent-care is 30 min

    def test_409_on_double_booking(self, seeded_db, test_app_setup):
        app = test_app_setup
        y, m, d = _next_working_day(seeded_db)
        starts_at = _slot_at(y, m, d, 10, 0)
        payload = {
            **VALID_APPOINTMENT,
            "service_code": "urgent-care",
            "starts_at": starts_at,
        }
        with _client(app) as client:
            r1 = client.post("/api/v1/appointments", json=payload)
            assert r1.status_code == 201
            r2 = client.post("/api/v1/appointments", json=payload)
            assert r2.status_code == 409, r2.text

    def test_422_for_past_slot(self, seeded_db, test_app_setup):
        app = test_app_setup
        payload = {
            **VALID_APPOINTMENT,
            "service_code": "urgent-care",
            "starts_at": _slot_at(2020, 1, 1, 10, 0),
        }
        with _client(app) as client:
            resp = client.post("/api/v1/appointments", json=payload)
            assert resp.status_code == 422

    def test_422_outside_working_hours(self, seeded_db, test_app_setup):
        app = test_app_setup
        y, m, d = _next_working_day(seeded_db)
        payload = {
            **VALID_APPOINTMENT,
            "service_code": "urgent-care",
            "starts_at": _slot_at(y, m, d, 7, 0),  # 7 AM, before 9 AM open
        }
        with _client(app) as client:
            resp = client.post("/api/v1/appointments", json=payload)
            assert resp.status_code == 422

    def test_404_for_unknown_service(self, seeded_db, test_app_setup):
        app = test_app_setup
        y, m, d = _days_ahead(4)
        payload = {
            **VALID_APPOINTMENT,
            "service_code": "nonexistent",
            "starts_at": _slot_at(y, m, d, 10, 0),
        }
        with _client(app) as client:
            resp = client.post("/api/v1/appointments", json=payload)
            assert resp.status_code == 404

    def test_409_blocked_period(self, seeded_db, test_app_setup):
        app = test_app_setup
        from app.models.blocked_period import BlockedPeriod
        from app.models.working_hours import WorkingHours
        from app.models.service import Service

        # Query an active working-hour record from the seeded database.
        wh = seeded_db.query(WorkingHours).filter(
            WorkingHours.is_active == True
        ).first()
        assert wh is not None, "No active working hours in seed data"

        # Get the urgent-care service for its duration.
        svc = seeded_db.query(Service).filter(
            Service.code == "urgent-care"
        ).first()
        assert svc is not None

        # Find the next future occurrence of this working-hour weekday.
        today = datetime.datetime.now(CLINIC_TZ).date()
        days_until = (wh.weekday - today.weekday()) % 7
        if days_until == 0:
            days_until = 7  # Use next week to avoid edge cases with today
        target_date = today + datetime.timedelta(days=days_until)

        # Choose a slot one hour after opening.
        slot_hour = wh.start_time.hour + 1
        slot_minute = wh.start_time.minute

        # Ensure the service duration fits before the working interval ends.
        slot_end_minutes = slot_hour * 60 + slot_minute + svc.duration_minutes
        interval_end_minutes = wh.end_time.hour * 60 + wh.end_time.minute
        assert slot_end_minutes <= interval_end_minutes, (
            "Service duration exceeds working hours interval"
        )

        local_start = datetime.datetime(
            target_date.year, target_date.month, target_date.day,
            slot_hour, slot_minute, tzinfo=CLINIC_TZ,
        )
        utc_start = local_start.astimezone(datetime.timezone.utc)

        # Blocked period covers one hour from the slot start.
        local_end = local_start + datetime.timedelta(hours=1)
        utc_end = local_end.astimezone(datetime.timezone.utc)

        bp = BlockedPeriod(
            starts_at=utc_start,
            ends_at=utc_end,
            reason="Test blocked period",
            is_active=True,
        )
        seeded_db.add(bp)
        seeded_db.commit()

        payload = {
            **VALID_APPOINTMENT,
            "service_code": "urgent-care",
            "starts_at": utc_start.isoformat(),
        }
        with _client(app) as client:
            resp = client.post("/api/v1/appointments", json=payload)
            assert resp.status_code == 409, resp.text
            body = resp.json()
            assert "blocked" in body.get("detail", "").lower()

    def test_cancelled_appointment_does_not_block(self, seeded_db, test_app_setup):
        """A cancelled appointment should not block the same slot."""
        from app.models.appointment import Appointment
        from app.models.service import Service
        app = test_app_setup
        y, m, d = _next_working_day(seeded_db)
        svc = seeded_db.query(Service).filter(Service.code == "urgent-care").first()

        starts_utc = datetime.datetime.fromisoformat(_slot_at(y, m, d, 10, 0))
        duration = datetime.timedelta(minutes=svc.duration_minutes)
        cancelled = Appointment(
            service_id=svc.id,
            starts_at=starts_utc,
            ends_at=starts_utc + duration,
            first_name="X", last_name="Y", email="x@x.com", phone="0",
            reason_category="Test", status="cancelled",
        )
        seeded_db.add(cancelled)
        seeded_db.commit()

        payload = {
            **VALID_APPOINTMENT,
            "service_code": "urgent-care",
            "starts_at": _slot_at(y, m, d, 10, 0),
        }
        with _client(app) as client:
            resp = client.post("/api/v1/appointments", json=payload)
            assert resp.status_code == 201, resp.text

    def test_no_sensitive_fields_in_response(self, seeded_db, test_app_setup):
        app = test_app_setup
        y, m, d = _next_working_day(seeded_db)
        payload = {
            **VALID_APPOINTMENT,
            "service_code": "urgent-care",
            "starts_at": _slot_at(y, m, d, 10, 0),
        }
        with _client(app) as client:
            resp = client.post("/api/v1/appointments", json=payload)
            text = resp.text.lower()
            for forbidden in ("password", "token", "secret", "smtp",
                              "psycopg", "database_url", "stack", "traceback"):
                assert forbidden not in text, f"'{forbidden}' found in response"

    def test_422_invalid_email(self, seeded_db, test_app_setup):
        app = test_app_setup
        y, m, d = _days_ahead(4)
        payload = {
            **VALID_APPOINTMENT,
            "service_code": "urgent-care",
            "starts_at": _slot_at(y, m, d, 10, 0),
            "email": "not-an-email",
        }
        with _client(app) as client:
            resp = client.post("/api/v1/appointments", json=payload)
            assert resp.status_code == 422

    def test_422_no_timezone_offset(self, seeded_db, test_app_setup):
        app = test_app_setup
        y, m, d = _days_ahead(4)
        payload = {
            **VALID_APPOINTMENT,
            "service_code": "urgent-care",
            "starts_at": f"{y}-{m:02d}-{d:02d}T10:00:00",  # naive
        }
        with _client(app) as client:
            resp = client.post("/api/v1/appointments", json=payload)
            assert resp.status_code == 422

    def test_422_empty_first_name(self, seeded_db, test_app_setup):
        app = test_app_setup
        y, m, d = _days_ahead(4)
        payload = {
            **VALID_APPOINTMENT,
            "service_code": "urgent-care",
            "starts_at": _slot_at(y, m, d, 10, 0),
            "first_name": "",
        }
        with _client(app) as client:
            resp = client.post("/api/v1/appointments", json=payload)
            assert resp.status_code == 422

    def test_source_defaults_to_none(self, seeded_db, test_app_setup):
        app = test_app_setup
        y, m, d = _next_working_day(seeded_db)
        payload = {
            **VALID_APPOINTMENT,
            "service_code": "urgent-care",
            "starts_at": _slot_at(y, m, d, 10, 0),
        }
        with _client(app) as client:
            resp = client.post("/api/v1/appointments", json=payload)
            body = resp.json()
            assert body.get("source") is None or "source" not in body

    def test_cleanup_ci_requires_token(self, seeded_db, test_app_setup):
        """Cleanup endpoint rejects requests without a valid token."""
        app = test_app_setup
        with _client(app) as client:
            resp = client.post("/api/v1/internal/cleanup-ci")
            assert resp.status_code == 401

    def test_cleanup_ci_with_valid_token(self, seeded_db, test_app_setup, monkeypatch):
        from app.routers import appointments as router

        monkeypatch.setattr(router.settings, "ENVIRONMENT", "staging")
        monkeypatch.setattr(router.settings, "CLEANUP_TOKEN", "test-cleanup-token")
        with _client(test_app_setup) as client:
            resp = client.post(
                "/api/v1/internal/cleanup-ci",
                headers={"Authorization": "Bearer test-cleanup-token"},
            )
            assert resp.status_code == 200
            assert resp.json() == {"deleted": 0}

    def test_cleanup_ci_exact_id_and_orphan_guard(self, seeded_db, test_app_setup, monkeypatch):
        from app.models.appointment import Appointment
        from app.routers import appointments as router

        monkeypatch.setattr(router.settings, "ENVIRONMENT", "staging")
        monkeypatch.setattr(router.settings, "CLEANUP_TOKEN", "test-ci-secret")
        y, m, d = _next_working_day(seeded_db)
        headers = {"Authorization": "Bearer test-ci-secret"}
        root = "/api/v1/internal/cleanup-ci"
        with patch.object(router, "send_appointment_emails"):
            with _client(test_app_setup) as client:
                ids = []
                for hour, source in [(9, "ci"), (10, "ci"), (11, None)]:
                    payload = {
                        **VALID_APPOINTMENT,
                        "service_code": "urgent-care",
                        "starts_at": _slot_at(y, m, d, hour, 0),
                    }
                    if source:
                        payload["source"] = source
                    response = client.post(
                        "/api/v1/appointments", json=payload,
                        headers={"X-CI-Token": "test-ci-secret"},
                    )
                    assert response.status_code == 201, response.text
                    ids.append(response.json()["id"])
                assert client.post(root, headers=headers).json() == {"deleted": 0}
                assert client.post(root + f"?appointment_id={ids[0]}").status_code == 401
                assert client.post(root + f"?appointment_id={ids[2]}", headers=headers).json() == {"deleted": 0}
                assert client.post(root + f"?appointment_id={ids[0]}", headers=headers).json() == {"deleted": 1}
                assert client.post(root + f"?appointment_id={ids[0]}", headers=headers).json() == {"deleted": 0}
                seeded_db.expire_all()
                assert seeded_db.get(Appointment, ids[0]) is None
                assert seeded_db.get(Appointment, ids[2]) is not None
                orphan = seeded_db.get(Appointment, ids[1])
                orphan.created_at = datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(hours=2)
                seeded_db.commit()
                assert client.post(root, headers=headers).json() == {"deleted": 1}
                seeded_db.expire_all()
                assert seeded_db.get(Appointment, ids[1]) is None
                assert seeded_db.get(Appointment, ids[2]) is not None

    def test_cleanup_ci_rejects_production_and_empty_token(self, seeded_db, test_app_setup, monkeypatch):
        from app.routers import appointments as router

        monkeypatch.setattr(router.settings, "CLEANUP_TOKEN", "test-ci-secret")
        monkeypatch.setattr(router.settings, "ENVIRONMENT", "prod")
        with _client(test_app_setup) as client:
            assert client.post(
                "/api/v1/internal/cleanup-ci?appointment_id=1",
                headers={"Authorization": "Bearer test-ci-secret"},
            ).status_code == 401
            monkeypatch.setattr(router.settings, "ENVIRONMENT", "staging")
            monkeypatch.setattr(router.settings, "CLEANUP_TOKEN", "")
            assert client.post(
                "/api/v1/internal/cleanup-ci",
                headers={"Authorization": "Bearer "},
            ).status_code == 401

    def test_vip_mobile_buffer_respected(self, seeded_db, test_app_setup):
        """VIP mobile visit has 15-min buffer before and after."""
        app = test_app_setup
        y, m, d = _next_working_day(seeded_db)
        # Book at 9:15 AM — the 15-min buffer before pushes occupied start to 9:00 AM,
        # which is exactly at opening time (valid).
        starts_at = _slot_at(y, m, d, 9, 15)
        payload = {
            **VALID_APPOINTMENT,
            "service_code": "vip-mobile",
            "starts_at": starts_at,
        }
        with _client(app) as client:
            resp = client.post("/api/v1/appointments", json=payload)
            assert resp.status_code == 201
            body = resp.json()
            starts = datetime.datetime.fromisoformat(body["starts_at"])
            ends = datetime.datetime.fromisoformat(body["ends_at"])
            diff = (ends - starts).total_seconds() / 60
            assert diff == 45  # vip-mobile is 45 min service


class TestSameDayAppointment:
    def test_select_and_book_today_then_reject_conflict_and_elapsed_slot(
        self, seeded_db, test_app_setup, monkeypatch
    ):
        from types import SimpleNamespace
        from app.routers import appointments as router
        from app.services import scheduling

        day = datetime.date(2026, 12, 7)
        now = datetime.datetime(2026, 12, 7, 10, 0, tzinfo=CLINIC_TZ).astimezone(datetime.timezone.utc)

        class FrozenDateTime(datetime.datetime):
            @classmethod
            def now(cls, tz=None):
                return now.astimezone(tz) if tz else now.replace(tzinfo=None)

        # Freeze the clocks in these two modules only, not the global datetime
        # module used by SQLAlchemy or Pydantic. No real email is sent.
        monkeypatch.setattr(scheduling, "_utc_now", lambda: now)
        monkeypatch.setattr(router, "datetime", SimpleNamespace(
            datetime=FrozenDateTime, date=datetime.date,
            timezone=datetime.timezone, timedelta=datetime.timedelta,
        ))

        url = f"/api/v1/availability?service_code=urgent-care&start_date={day}&end_date={day}"
        with patch.object(router, "send_appointment_emails") as send:
            with _client(test_app_setup) as client:
                availability = client.get(url)
                assert availability.status_code == 200
                slots = availability.json()["slots"]
                assert slots
                first = slots[0]["starts_at"]
                assert datetime.datetime.fromisoformat(first) > now
                assert datetime.datetime.fromisoformat(first).astimezone(CLINIC_TZ).date() == day
                payload = {**VALID_APPOINTMENT, "service_code": "urgent-care", "starts_at": first}
                booked = client.post("/api/v1/appointments", json=payload)
                assert booked.status_code == 201, booked.text
                assert booked.json()["status"] == "pending"
                assert client.post("/api/v1/appointments", json=payload).status_code == 409
                remaining = client.get(url).json()["slots"]
                assert first not in [slot["starts_at"] for slot in remaining]
                past = {**payload, "starts_at": now.isoformat()}
                rejected = client.post("/api/v1/appointments", json=past)
                assert rejected.status_code == 422
                assert rejected.json()["detail"] == "Slot is in the past"
            assert send.call_count == 1
