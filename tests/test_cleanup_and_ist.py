import os
import unittest
from datetime import datetime, timezone
from unittest import mock

os.environ.setdefault("DATABASE_URL", "postgresql://u:p@localhost:5432/db")

from fastapi.testclient import TestClient

from api.main import app
from api.routes import db, forecast


def clock_at(instant):
    """A datetime class on a server whose local timezone is UTC (as on Render), stopped at `instant`."""
    class Clock(datetime):
        @classmethod
        def now(cls, tz=None):
            return instant.astimezone(tz) if tz else instant.replace(tzinfo=None)
    return Clock


class CleanupRemovedTests(unittest.TestCase):
    def test_cleanup_address_is_404_and_never_reaches_the_database(self):
        # No `with TestClient(...)`: startup (database, scheduler, warmup) must not run here.
        with mock.patch.object(db, "AsyncSessionLocal") as session:
            for method in ("GET", "POST", "DELETE"):
                response = TestClient(app).request(method, "/api/v1/db/cleanup")
                self.assertEqual(response.status_code, 404, method)
        session.assert_not_called()


class ForecastIndiaTimeTests(unittest.TestCase):
    def setUp(self):
        forecast._cache.clear()
        self.addCleanup(forecast._cache.clear)

    def _forecast(self, instant, **extra):
        with mock.patch.object(forecast, "datetime", clock_at(instant)):
            response = TestClient(app).post("/api/v1/forecast", json={"city": "Delhi", "base_aqi": 200, **extra})
        self.assertEqual(response.status_code, 200)
        return response.json()

    def test_0800_utc_starts_at_1300_india_time(self):
        body = self._forecast(datetime(2026, 12, 24, 8, 0, tzinfo=timezone.utc))
        self.assertEqual(body["forecast"][0]["hour"], "13:00")
        self.assertEqual(body["forecast"][0]["date_label"], "24 Dec")
        self.assertEqual(body["forecast"][-1]["hour"], "12:00")
        self.assertEqual(body["generated_at"], "2026-12-24T13:30:00+05:30")
        self.assertEqual(list(forecast._cache), ["delhi_2026122413_200"])

    def test_month_and_weekday_follow_the_india_date(self):
        # 20:00 UTC on Saturday 31 Oct is 01:30 on Sunday 1 Nov in India.
        seasonal, dow = mock.MagicMock(), mock.MagicMock()
        seasonal.get.return_value = dow.get.return_value = 1.0
        with mock.patch.object(forecast, "SEASONAL", seasonal), mock.patch.object(forecast, "DOW", dow):
            body = self._forecast(datetime(2026, 10, 31, 20, 0, tzinfo=timezone.utc))
        self.assertEqual(seasonal.get.call_args[0][0], 11)
        self.assertEqual(dow.get.call_args[0][0], 6)
        self.assertEqual(body["forecast"][0]["hour"], "01:00")
        self.assertEqual(body["forecast"][0]["date_label"], "01 Nov")

    def test_base_as_of_is_returned_in_india_time(self):
        now = datetime(2026, 12, 24, 8, 0, tzinfo=timezone.utc)
        body = self._forecast(now, base_as_of="2026-12-24T07:00:00+00:00")
        self.assertEqual(body["base_as_of"], "2026-12-24T12:30:00+05:30")

    def test_to_ist_edge_cases(self):
        self.assertIsNone(forecast._to_ist(None))
        self.assertEqual(forecast._to_ist("2026-12-24T07:00:00"), "2026-12-24T12:30:00+05:30")
        self.assertEqual(forecast._to_ist("not a time"), "not a time")


if __name__ == "__main__":
    unittest.main()
