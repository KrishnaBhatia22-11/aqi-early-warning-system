import os
import unittest
from pathlib import Path

os.environ.setdefault("DATABASE_URL", "postgresql://u:p@localhost:5432/db")

from fastapi.testclient import TestClient

from api.main import app

ROOT = Path(__file__).resolve().parent.parent
NOTE = ("Estimated from the current reading and a typical daily pattern. Not a machine learning "
        "forecast, and its accuracy has not been tested.")


class ForecastWordingTests(unittest.TestCase):
    def test_api_keeps_confidence_and_the_docs_say_it_is_not_measured(self):
        body = TestClient(app).post("/api/v1/forecast", json={"city": "Delhi", "base_aqi": 200}).json()
        self.assertEqual([body["forecast"][i]["confidence"] for i in (0, 23)], [92, 72])
        spec = app.openapi()
        self.assertIn(NOTE, " ".join(spec["paths"]["/api/v1/forecast"]["post"]["description"].split()))
        fields = spec["components"]["schemas"]["ForecastHour"]["properties"]
        self.assertIn("Not a measured confidence", fields["confidence"]["description"])
        self.assertIn("illustrative range", fields["upper"]["description"])

    def test_note_is_shown_beside_every_chart_of_this_estimate(self):
        src = ROOT / "frontend" / "src"
        self.assertIn(NOTE, (src / "utils" / "forecastNote.js").read_text(encoding="utf-8"))
        for name in ("components/ForecastChart.jsx", "pages/DashboardPage.jsx", "pages/CityComparisonPage.jsx"):
            self.assertIn("{FORECAST_NOTE}", (src / name).read_text(encoding="utf-8"), name)

    def test_forecast_is_not_described_as_ai_or_ml(self):
        files = ["README.md", "frontend/index.html", "api/routes/share.py", "api/routes/chat.py",
                 *(p.relative_to(ROOT) for p in (ROOT / "frontend" / "src").rglob("*.js*"))]
        for name in files:
            text = (ROOT / name).read_text(encoding="utf-8").lower()
            for claim in ("diurnal ai model", "ml forecast", "ml-powered 24-hour", "physics-informed"):
                self.assertNotIn(claim, text, str(name))


if __name__ == "__main__":
    unittest.main()
