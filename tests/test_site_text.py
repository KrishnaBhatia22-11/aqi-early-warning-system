import json
import os
import re
import unittest
from pathlib import Path

os.environ.setdefault("DATABASE_URL", "postgresql://u:p@localhost:5432/db")

from fastapi.testclient import TestClient

from api.main import app
from api.routes.forecast import _recommendation

ROOT = Path(__file__).resolve().parent.parent


def read(name):
    return (ROOT / name).read_text(encoding="utf-8")


class SiteTextTests(unittest.TestCase):
    def test_city_count_is_45_and_waqi_is_not_named_as_a_source(self):
        for name in ("frontend/index.html", "frontend/src/utils/seo.js"):
            counts = set(re.findall(r"\b(\d+) (?:Indian )?cities", read(name), flags=re.I))
            self.assertEqual(counts, {"45"}, name)
            self.assertNotIn("WAQI", read(name))

    def test_api_page_paths_exist(self):
        page = read("frontend/src/pages/ApiPage.jsx")
        listed = re.findall(r'method: "(\w+)",\s+path: "([^"]+)"', page)
        self.assertEqual(len(listed), 4)
        paths = app.openapi()["paths"]
        for method, path in listed:
            self.assertIn(method.lower(), paths.get(path, {}), path)
        self.assertNotRegex(page, r'(BASE\}|onrender\.com)/(predict|cities)')

    def test_api_page_predict_example_is_accepted(self):
        page = read("frontend/src/pages/ApiPage.jsx")
        body = json.loads(re.search(r'path: "/api/v1/predict".*?body: `(.*?)`', page, flags=re.S).group(1))
        self.assertEqual(TestClient(app).post("/api/v1/predict", json=body).status_code, 200)

    def test_advice_from_the_estimate_suggests_and_does_not_instruct(self):
        for peak in (30, 80, 150, 250, 350, 450):
            for trend in ("RISING", "FALLING", "STABLE"):
                self.assertNotRegex(_recommendation(peak, trend), r"(?i)mandatory|avoid|should|must|stay indoors|will ")
        self.assertIn("Consider an N95 mask if you go out", _recommendation(350, "STABLE"))


if __name__ == "__main__":
    unittest.main()
