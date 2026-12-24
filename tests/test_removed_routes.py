import os
import unittest
from unittest import mock

os.environ.setdefault("DATABASE_URL", "postgresql://u:p@localhost:5432/db")

from fastapi.testclient import TestClient

from api.main import app
from api.routes import db


class CleanupRemovedTests(unittest.TestCase):
    def test_cleanup_address_is_404_and_never_reaches_the_database(self):
        # No `with TestClient(...)`: startup (database, scheduler, warmup) must not run here.
        with mock.patch.object(db, "AsyncSessionLocal") as session:
            for method in ("GET", "POST", "DELETE"):
                response = TestClient(app).request(method, "/api/v1/db/cleanup")
                self.assertEqual(response.status_code, 404, method)
        session.assert_not_called()


class ForecastRemovedTests(unittest.TestCase):
    def test_forecast_address_is_gone(self):
        response = TestClient(app).post("/api/v1/forecast", json={"city": "Delhi", "base_aqi": 200})
        self.assertEqual(response.status_code, 404)
        self.assertNotIn("/api/v1/forecast", app.openapi()["paths"])


if __name__ == "__main__":
    unittest.main()
