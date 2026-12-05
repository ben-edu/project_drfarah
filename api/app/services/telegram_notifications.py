"""Opt-in, privacy-minimized Telegram staff alerts with durable retries.

No appointment details are loaded or sent by the dispatcher. Telegram is
not the system of record. External delivery may duplicate on ambiguous
network failures, despite one logical event per appointment.
"""
import argparse
import datetime as dt
import json
import logging
import re
from threading import Event
from urllib.error import HTTPError, URLError
from urllib.request import HTTPRedirectHandler, Request, build_opener
from uuid import uuid4

from sqlalchemy import func, select, update
from sqlalchemy.orm import Session

from app.core.config import Settings, get_settings
from app.core.database import _get_session_local
from app.models.telegram_outbox import TelegramAdminOutbox as Outbox

logger = logging.getLogger(__name__)
MAX_ATTEMPTS = 8
LEASE_SECONDS = 120
POLL_SECONDS = 2
TIMEOUT_SECONDS = 8
MAX_AGE = dt.timedelta(hours=24)
PORTALS = {
    "staging": "https://admin-staging.drfarahvipurgentcare.com",
    "prod": "https://admin.drfarahvipurgentcare.com",
}


def utcnow():
    return dt.datetime.now(dt.timezone.utc)


def enabled(settings: Settings) -> bool:
    return bool(
        settings.TELEGRAM_ADMIN_ENABLED
        and settings.ENVIRONMENT in PORTALS
        and re.fullmatch(r"[0-9]+:[A-Za-z0-9_-]+", settings.TELEGRAM_ADMIN_BOT_TOKEN.get_secret_value())
        and re.fullmatch(r"-100[0-9]+", settings.TELEGRAM_ADMIN_CHAT_ID.get_secret_value())
    )


def enqueue(db: Session, appointment_id: int, settings: Settings) -> None:
    if enabled(settings):
        now = utcnow()
        db.add(Outbox(
            appointment_id=appointment_id, status="pending", attempts=0,
            created_at=now, next_attempt_at=now,
        ))


class DeliveryError(Exception):
    def __init__(self, code: str, retryable: bool, retry_after: int = 0):
        super().__init__(code)
        self.code = code
        self.retryable = retryable
        self.retry_after = retry_after


class _NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def _decode(raw):
    try:
        value = json.loads(raw)
        return value if isinstance(value, dict) else {}
    except (ValueError, UnicodeError):
        return {}


def _failure(status, body):
    if status == 429:
        params = body.get("parameters")
        delay = params.get("retry_after", 0) if isinstance(params, dict) else 0
        delay = delay if isinstance(delay, int) and not isinstance(delay, bool) else 0
        return DeliveryError("rate_limited", True, max(0, min(delay, 86400)))
    if status in (400, 401, 403, 404):
        return DeliveryError("destination_or_auth", False)
    if 300 <= status < 400:
        return DeliveryError("unexpected_redirect", False)
    return DeliveryError("provider_error", True)


def _call(settings, method, payload):
    token = settings.TELEGRAM_ADMIN_BOT_TOKEN.get_secret_value()
    # Never log exception strings, raw bodies, or credential-bearing URLs.
    request = Request(
        "https://api.telegram.org/bot" + token + "/" + method,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with build_opener(_NoRedirect()).open(request, timeout=TIMEOUT_SECONDS) as response:
            body = _decode(response.read(65536))
    except HTTPError as exc:
        try:
            body = _decode(exc.read(65536))
        finally:
            exc.close()
        raise _failure(exc.code, body) from None
    except (URLError, OSError, TimeoutError, ValueError):
        raise DeliveryError("network_error", True) from None
    if body.get("ok") is not True:
        status = body.get("error_code", 500)
        raise _failure(status if isinstance(status, int) else 500, body)
    return body.get("result")


def _private_channel(settings):
    if not enabled(settings):
        raise DeliveryError("disabled_or_invalid", False)
    chat_id = settings.TELEGRAM_ADMIN_CHAT_ID.get_secret_value()
    chat = _call(settings, "getChat", {"chat_id": chat_id})
    if (
        not isinstance(chat, dict)
        or str(chat.get("id")) != chat_id
        or chat.get("type") != "channel"
        or chat.get("username")
        or chat.get("active_usernames")
    ):
        raise DeliveryError("not_private_channel", False)
    return chat_id


def send_alert(settings: Settings, *, synthetic: bool = False):
    chat_id = _private_channel(settings)
    text = (
        "TEST — Admin booking notifications are connected. No patient booking."
        if synthetic else
        "New appointment request received. Open the secure Admin dashboard to review."
    )
    result = _call(settings, "sendMessage", {
        "chat_id": chat_id,
        "text": text + "\n" + PORTALS[settings.ENVIRONMENT],
        "link_preview_options": {"is_disabled": True},
        "protect_content": True,
    })
    if not isinstance(result, dict) or not isinstance(result.get("message_id"), int):
        raise DeliveryError("ambiguous_response", True)


def dispatch_one(settings: Settings, session_factory, *, clock=utcnow, deliver=send_alert) -> bool:
    """Claim atomically, send outside DB transaction, finalize by lease.

    Competing workers may select the same row, but only one conditional
    UPDATE can claim it. If a process dies the lease expires. A lost
    response after acceptance can duplicate a generic alert.
    """
    if not enabled(settings):
        return False
    now = clock()
    with session_factory() as db:
        db.execute(update(Outbox).where(
            Outbox.status == "pending", Outbox.next_attempt_at <= now,
            (Outbox.attempts >= MAX_ATTEMPTS) | (Outbox.created_at <= now - MAX_AGE),
        ).values(status="failed", claim_token=None, last_error="expired_or_exhausted"))
        item = db.execute(select(Outbox.appointment_id, Outbox.attempts).where(
            Outbox.status == "pending", Outbox.next_attempt_at <= now,
            Outbox.attempts < MAX_ATTEMPTS, Outbox.created_at > now - MAX_AGE,
        ).order_by(Outbox.next_attempt_at, Outbox.appointment_id).limit(1)).first()
        if item is None:
            db.commit()
            return False
        key, previous_attempts = item
        token = str(uuid4())
        claimed = db.execute(update(Outbox).where(
            Outbox.appointment_id == key, Outbox.status == "pending",
            Outbox.next_attempt_at <= now, Outbox.attempts == previous_attempts,
        ).values(
            claim_token=token, attempts=previous_attempts + 1,
            next_attempt_at=now + dt.timedelta(seconds=LEASE_SECONDS),
        )).rowcount
        db.commit()
        if claimed != 1:
            return False

    error = None
    try:
        deliver(settings)
    except DeliveryError as exc:
        error = exc
    except Exception:
        error = DeliveryError("unexpected_transport", True)

    finished = clock()
    if error is None:
        values = dict(status="sent", delivered_at=finished, last_error=None)
    elif not error.retryable or previous_attempts + 1 >= MAX_ATTEMPTS:
        values = dict(status="failed", last_error=error.code)
    else:
        delay = max(10 * (2 ** previous_attempts), error.retry_after)
        values = dict(status="pending", last_error=error.code,
                      next_attempt_at=finished + dt.timedelta(seconds=delay))
    with session_factory() as db:
        count = db.execute(update(Outbox).where(
            Outbox.appointment_id == key, Outbox.claim_token == token,
        ).values(claim_token=None, **values)).rowcount
        db.commit()
    if count == 1:
        if error is None:
            logger.info("Telegram staff alert delivered")
        else:
            logger.warning("Telegram staff alert status=%s category=%s", values["status"], error.code)
    else:
        logger.warning("Telegram staff alert claim lost; inspect queue counts")
    return True


def run_worker(settings: Settings, stop: Event):
    logger.info("Telegram staff alert worker started")
    while not stop.is_set():
        try:
            dispatch_one(settings, _get_session_local())
        except Exception:
            logger.error("Telegram staff alert worker database/dispatch failure")
        stop.wait(POLL_SECONDS)


def status_counts(session_factory):
    with session_factory() as db:
        counts = dict(db.execute(select(Outbox.status, func.count()).group_by(Outbox.status)).all())
        return {state: counts.get(state, 0) for state in ("pending", "sent", "failed")}


def main():
    parser = argparse.ArgumentParser(description="Staff-only Telegram operation; no patient data output")
    parser.add_argument("action", choices=["status", "check", "test"])
    args = parser.parse_args()
    settings = get_settings()
    try:
        if args.action == "status":
            print(json.dumps({"enabled": enabled(settings), **status_counts(_get_session_local())}))
        elif args.action == "check":
            _private_channel(settings)
            print("TELEGRAM_PRIVATE_CHANNEL_CHECK=PASS")
        else:
            send_alert(settings, synthetic=True)
            print("TELEGRAM_SYNTHETIC_TEST=PASS")
    except DeliveryError as exc:
        print("TELEGRAM_CHECK_FAILED=" + exc.code)
        return 1
    except Exception:
        print("TELEGRAM_CHECK_FAILED=internal_error")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
