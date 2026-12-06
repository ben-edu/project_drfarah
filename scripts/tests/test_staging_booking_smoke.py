"""Pure standard-library regression tests for staging booking smoke."""
import datetime as dt
import importlib.util
from pathlib import Path
import unittest

spec = importlib.util.spec_from_file_location(
    "staging_booking_smoke", Path(__file__).resolve().parents[1] / "staging-booking-smoke.py"
)
smoke = importlib.util.module_from_spec(spec)
spec.loader.exec_module(smoke)
BASE = "https://api-staging.drfarahvipurgentcare.com"
NOW = dt.datetime(2026, 12, 7, 18, tzinfo=dt.timezone.utc)


class SmokeTests(unittest.TestCase):
    def fake(self, duplicate=409, initial=201, same_day=True):
        calls = []
        slot = "2026-12-07T18:30:00+00:00" if same_day else "2026-12-08T17:00:00+00:00"
        def call(base, path, **kwargs):
            calls.append((path, kwargs))
            if path.startswith("/availability?"):
                return 200, {"slots": [{"starts_at": slot}]}
            if path.startswith("/internal/cleanup-ci?"):
                return 200, {"deleted": 1}
            posts = [p for p, _ in calls if p == "/appointments"]
            if len(posts) == 1:
                return initial, {"id": 42, "status": "pending"}
            return duplicate, {"id": 43, "status": "pending"}
        return calls, call

    def test_same_day_and_exact_teardown(self):
        calls, call = self.fake()
        smoke.run(BASE, "urgent-care", "test-token", call=call, now=NOW)
        self.assertIn("start_date=2026-12-07", calls[0][0])
        self.assertIn("end_date=2026-12-20", calls[0][0])
        self.assertEqual(calls[1][1]["body"]["source"], "ci")
        self.assertEqual(calls[1][1]["body"]["starts_at"], "2026-12-07T18:30:00+00:00")
        self.assertEqual(calls[-1][0], "/internal/cleanup-ci?appointment_id=42")

    def test_closed_day_future_fallback(self):
        calls, call = self.fake(same_day=False)
        smoke.run(BASE, "urgent-care", "test-token", call=call, now=NOW)
        self.assertEqual(calls[1][1]["body"]["starts_at"], "2026-12-08T17:00:00+00:00")
        self.assertEqual(calls[-1][0], "/internal/cleanup-ci?appointment_id=42")

    def test_initial_conflict_is_failure(self):
        calls, call = self.fake(initial=409)
        with self.assertRaises(RuntimeError):
            smoke.run(BASE, "urgent-care", "test-token", call=call, now=NOW)
        self.assertEqual(len(calls), 2)

    def test_duplicate_failure_still_tears_down(self):
        calls, call = self.fake(duplicate=500)
        with self.assertRaises(RuntimeError):
            smoke.run(BASE, "urgent-care", "test-token", call=call, now=NOW)
        self.assertEqual(calls[-1][0], "/internal/cleanup-ci?appointment_id=42")

    def test_no_production_requests(self):
        calls, call = self.fake()
        with self.assertRaises(RuntimeError):
            smoke.run("https://api.drfarahvipurgentcare.com", "urgent-care", "test-token", call=call, now=NOW)
        self.assertEqual(calls, [])


if __name__ == "__main__":
    unittest.main()
