"""Staging-only real API smoke, no retained successful CI appointment.

The old age-based cleanup remains a fallback after crashes/ambiguous POSTs.
Never execute this script against production. All payloads are synthetic.
"""
import datetime as dt
import json
import os
import signal
import sys
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import HTTPRedirectHandler, Request, build_opener
from zoneinfo import ZoneInfo

CLINIC = ZoneInfo("America/Los_Angeles")
ALLOWED_HOSTS = {
    "https://api-staging.drfarahvipurgentcare.com",
    "https://api.staging.drfarah.proxbenovh.cloud",
}


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def request(base, path, *, body=None, headers=None, method="GET"):
    req = Request(base + "/api/v1" + path, method=method,
                  data=json.dumps(body).encode() if body is not None else None,
                  headers={"Accept": "application/json", **(headers or {})})
    try:
        with build_opener(NoRedirect()).open(req, timeout=30) as resp:
            return resp.status, json.load(resp)
    except HTTPError as exc:
        try:
            return exc.code, {}
        finally:
            exc.close()


def run(base, service, token, *, call=request, now=None):
    if base not in ALLOWED_HOSTS or not token or not service:
        raise RuntimeError("invalid staging smoke configuration")
    fixed_clock = now is not None
    now = now or dt.datetime.now(dt.timezone.utc)
    today = now.astimezone(CLINIC).date()
    end = today + dt.timedelta(days=13)
    query = urlencode({"service_code": service, "start_date": today, "end_date": end})
    code, data = call(base, "/availability?" + query)
    if code != 200 or not isinstance(data.get("slots"), list):
        raise RuntimeError("availability request failed")
    starts = sorted(dt.datetime.fromisoformat(x["starts_at"]) for x in data["slots"])
    if any(s.tzinfo is None or s <= now or not today <= s.astimezone(CLINIC).date() <= end for s in starts):
        raise RuntimeError("invalid elapsed or out-of-range availability")
    if len(set(starts)) != len(starts):
        raise RuntimeError("duplicate availability slots")
    same_day = sum(s.astimezone(CLINIC).date() == today for s in starts)
    print("Clinic-local today:", today, "same-day slots:", same_day, "window slots:", len(starts))
    # A five-minute margin prevents the smoke itself racing the clock.
    # This is not a new patient booking lead-time requirement.
    minimum = (now if fixed_clock else dt.datetime.now(dt.timezone.utc)) + dt.timedelta(minutes=5)
    safe = [s for s in starts if s > minimum]
    if not safe:
        raise RuntimeError("no safe future slot in booking window")
    chosen = safe[0]
    print("Smoke slot clinic time:", chosen.astimezone(CLINIC).isoformat())
    payload = {
        "service_code": service, "starts_at": chosen.isoformat(),
        "first_name": "Jenkins", "last_name": "SmokeTest",
        "email": "smoke-test@example.com", "phone": "+1-555-000-0000",
        "reason_category": "General appointment request", "source": "ci",
    }
    headers = {"Content-Type": "application/json", "X-CI-Token": token}
    key = None
    try:
        code, result = call(base, "/appointments", method="POST", body=payload, headers=headers)
        if code != 201:
            raise RuntimeError("appointment creation did not return 201: HTTP " + str(code))
        key = result.get("id")
        if type(key) is not int or key < 1:
            key = None
            raise RuntimeError("missing valid CI appointment id; orphan cleanup may be required")
        if result.get("status") != "pending":
            raise RuntimeError("unexpected appointment status")
        # A duplicate request must be rejected; do not treat a failed initial
        # creation as a successful smoke.
        duplicate, duplicate_body = call(base, "/appointments", method="POST", body=payload, headers=headers)
        if duplicate == 201:
            extra = duplicate_body.get("id")
            if type(extra) is int and extra > 0 and extra != key:
                cleanup(base, extra, token, call)
        if duplicate != 409:
            raise RuntimeError("duplicate appointment was not rejected: HTTP " + str(duplicate))
        print("Booking created: HTTP 201; duplicate rejected: HTTP 409")
    finally:
        if key is not None:
            cleanup(base, key, token, call)
    print("STAGING_BOOKING_SMOKE=PASS")


def cleanup(base, key, token, call):
    code, result = call(base, "/internal/cleanup-ci?" + urlencode({"appointment_id": key}),
                        method="POST", headers={"Authorization": "Bearer " + token})
    if code != 200 or result.get("deleted") != 1:
        raise RuntimeError("exact CI fixture cleanup not confirmed")
    print("CI fixture teardown: PASS")


def terminate(signum, frame):
    raise SystemExit(128 + signum)


if __name__ == "__main__":
    signal.signal(signal.SIGTERM, terminate)
    try:
        run(os.environ.get("STAGING_API_URL", "").rstrip("/"),
            os.environ.get("SERVICE_CODE", ""), os.environ.get("CLEANUP_TOKEN", ""))
    except (RuntimeError, ValueError, TypeError, KeyError, URLError, OSError):
        # No raw network exception, URL, body, or credentials in logs.
        print("STAGING_BOOKING_SMOKE=FAIL; inspect stage and orphan recovery", file=sys.stderr)
        sys.exit(1)
