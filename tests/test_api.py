"""Test the local API with isolated frames and, when available, the verified PSL tables."""
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock, patch

from fastapi.testclient import TestClient
import pandas as pd

from analysis.check_metrics import verify_reference
from analysis.clean_dataset import OUT, load_table
from backend.api_data import prepare
from backend.main import create_app
from scripts.setup_dataset import load_manifest


def sample():
    """Synthetic test data. Key x has two scores and key y has a single score."""
    def frame(code, rows):
        return pd.DataFrame([
            dict(source_table=code, source_row=i, team=team, opponent=opp, team_runs=score,
                 legal_balls=balls, wickets_lost=lost, fixture_key=key, innings_number=side,
                 ground=venue, match_date=pd.Timestamp(date))
            for i, (team, opp, score, balls, lost, key, side, venue, date) in enumerate(rows, 1)
        ]).astype({"wickets_lost": "Int64"})

    a, b = "Islamabad United", "Karachi Kings"
    return {"T01": frame("T01", [(a, b, 210, 120, 3, "x", 1, "Lahore", "2022-03-01"),
                                  (a, b, 200, 100, 0, "y", 1, "Karachi", "2023-03-03")]),
            "T02": frame("T02", [(b, a, 125, 112, None, "x", 2, "Lahore", "2022-03-01")])}


OVERVIEW = "/api/v1/overview"
FILTERS = "/api/v1/filters"


class TestAPI(unittest.TestCase):
    def setUp(self):
        self.loader = Mock(return_value=prepare(sample()))
        with patch.dict(os.environ, FRONTEND_ORIGIN="http://localhost:5173"):
            self.client = self.enterContext(TestClient(create_app(loader=self.loader)))

    def test_health_and_single_load(self):
        self.assertEqual(self.client.get("/health").json(),
                         dict(status="ok", data_version="v1", reason=None))
        for url in [FILTERS, OVERVIEW, OVERVIEW]:
            self.assertEqual(self.client.get(url).status_code, 200)
        self.loader.assert_called_once()

    def test_options_are_from_both_lists(self):
        result = self.client.get(FILTERS).json()
        self.assertEqual(result["years"], [2022, 2023])
        self.assertEqual(result["venues"], ["Karachi", "Lahore"])
        self.assertFalse(result["supports_season"])
        self.assertFalse(result["supports_toss"])

    def test_combined_does_not_count_both_sides_as_two_fixtures(self):
        data = self.client.get(OVERVIEW).json()
        self.assertEqual((data["selected_innings"], data["candidate_fixtures"]), (3, 2))
        self.assertEqual(data["team_runs"]["value"], 535)
        self.assertAlmostEqual(data["team_run_rate"]["value"], 535 * 6 / 332)
        wickets = data["team_wickets_lost"]
        self.assertEqual((wickets["value"], wickets["reason"], wickets["usable_rows"]),
                         (None, "missing_input", 2))

    def test_reported_wickets_follow_filters_and_keep_unknowns_separate(self):
        for query, subtotal in [("", 3), ("?source=T01", 3), ("?source=T02", None),
                                ("?year=2023", 0), ("?source=T02&year=2023", None)]:
            reply = self.client.get(OVERVIEW + query).raise_for_status().json()
            self.assertEqual(reply["reported_wickets_lost"], subtotal, query)
        self.assertIsNone(self.client.get(OVERVIEW).json()["team_wickets_lost"]["value"])

    def test_direction_and_aliases(self):
        data = self.client.get(OVERVIEW, params=dict(team="Islamabad", opponent="v Kings",
                                                     year=2022, venue="Lahore")).json()
        self.assertEqual(data["filters"], dict(team="Islamabad United", opponent="Karachi Kings",
                                               year=2022, venue="Lahore"))
        self.assertEqual(data["team_runs"]["value"], 210)
        self.assertEqual(data["team_run_rate"]["denominator"], 120)
        self.assertEqual(data["candidate_fixtures"], 1)

    def test_real_zero_is_distinct_from_missing(self):
        m = self.client.get(OVERVIEW + "?year=2023").json()["team_wickets_lost"]
        self.assertEqual(m["value"], 0)
        self.assertIsNone(m["reason"])

    def test_empty_selection_is_json_with_nulls(self):
        r = self.client.get(OVERVIEW + "?source=T02&year=2023")
        self.assertEqual(r.status_code, 200)
        d = json.loads(r.text, parse_constant=lambda value: self.fail(value))
        self.assertEqual(d["selected_innings"], 0)
        for name in ["team_run_rate", "team_runs", "team_wickets_lost"]:
            self.assertIsNone(d[name]["value"])
            self.assertEqual(d[name]["reason"], "no_records")

    def test_invalid_or_repeated_filters(self):
        for q in ("season=2022", "year=2022&year=2023", "year=2022.0", "year=0000", "team=",
                  "source=B01", "team=Kings&opponent=Karachi", "venue=Nowhere", "team=Unknown",
                  "year=2001", "source=t01", "team=Kings&team=Kings", "team=" + "X" * 61):
            self.assertEqual(self.client.get(OVERVIEW + "?" + q).status_code, 422, q)

    def test_untrusted_input_is_rejected_without_echo(self):
        for route in (OVERVIEW, "/health", FILTERS):
            for key in ("sql", "venue", "team", "source", "expression", "year"):
                r = self.client.get(route, params={key: "DROP TABLE private_probe"})
                self.assertEqual(r.status_code, 422)
                self.assertNotIn("private_probe", r.text)

    def test_unknown_path_and_read_only_methods(self):
        self.assertEqual(self.client.get("/api/v1/not-a-route").status_code, 404)
        self.assertEqual(self.client.post(OVERVIEW, json={}).status_code, 405)

    def test_openapi_documents_filters_and_codes(self):
        schema = self.client.get("/openapi.json").json()["paths"]
        operation = schema[OVERVIEW]["get"]
        self.assertEqual({p["name"] for p in operation["parameters"]},
                         {"source", "year", "team", "opponent", "venue"})
        self.assertTrue({"200", "422", "503"}.issubset(operation["responses"]))
        self.assertIn("application/json", operation["responses"]["200"]["content"])
        self.assertEqual(self.client.get("/docs").status_code, 200)

    def test_origin_is_explicit(self):
        good = "http://localhost:5173"
        for origin in (good, "https://not-local.invalid"):
            headers = {"origin": origin, "access-control-request-method": "GET"}
            r = self.client.options(OVERVIEW, headers=headers)
            self.assertEqual(r.headers.get("access-control-allow-origin"), good if origin == good else None)
        with patch.dict(os.environ, FRONTEND_ORIGIN="*"):
            with self.assertRaises(ValueError):
                create_app()

    def test_missing_or_invalid_build_is_unavailable(self):
        with TemporaryDirectory() as tmp:
            folder = Path(tmp) / "v1"
            for body in (None, "{broken", '{"version": 1, "archive_sha256": "unassigned"}'):
                if body is not None:
                    folder.mkdir(exist_ok=True)
                    (folder / "manifest.json").write_text(body, encoding="utf-8")
                with TestClient(create_app(data_dir=Path(tmp))) as client:
                    for path in ("/health", FILTERS, OVERVIEW):
                        result = client.get(path)
                        self.assertEqual(result.status_code, 503)
                        self.assertIn("data_unavailable", result.text)
                        self.assertNotIn(tmp, result.text)

    def test_configured_directory_and_one_snapshot_per_start(self):
        loader = Mock(return_value=prepare(sample()))
        with TemporaryDirectory() as tmp, patch.dict(os.environ, DATA_DIR=tmp):
            app = create_app(loader=loader)
            with TestClient(app) as client:
                self.assertEqual(client.get("/health").status_code, 200)
            loader.assert_called_once_with(Path(tmp) / "v1")
            self.assertIsNone(app.state.snapshot)


@unittest.skipUnless((OUT / "manifest.json").is_file(), "Requires local processed data")
class TestAssignedAPI(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.client = cls.enterClassContext(TestClient(create_app(data_dir=OUT.parent)))

    def test_original_reference_equals_the_api(self):
        expected = verify_reference({"T01": load_table("T01")}, load_manifest())
        params = dict(source="T01", **expected["filters"])
        response = self.client.get(OVERVIEW, params=params)
        self.assertEqual(response.status_code, 200)
        body = response.json()
        self.assertEqual(body["filters"], expected["filters"])
        self.assertEqual({**body["team_run_rate"], "source": body["source"],
                          "filters": body["filters"], "data_version": body["data_version"]}, expected)
        self.assertEqual(body["selected_innings"], 3)

    def test_year_changes_the_result(self):
        params = dict(team="Multan Sultans", venue="Rawalpindi", source="T01", year=2024)
        body = self.client.get(OVERVIEW, params=params).json()
        self.assertEqual(body["filters"]["year"], 2024)
        m = body["team_run_rate"]
        self.assertEqual((m["rows"], m["numerator"], m["denominator"], m["value"]), (2, 428, 240, 10.7))
        body = self.client.get(OVERVIEW, params={**params, "year": 2018}).json()
        self.assertEqual(body["team_run_rate"]["reason"], "no_records")

    def test_snapshot_counts_and_unknown_wickets(self):
        data = self.client.get(OVERVIEW).json()
        self.assertEqual((data["selected_innings"], data["candidate_fixtures"]), (300, 219))
        missing = data["team_wickets_lost"]
        self.assertEqual(data["reported_wickets_lost"], 1428)
        self.assertIsNone(missing["value"])
        self.assertEqual(missing["usable_rows"], 228)
        self.assertEqual(missing["reason"], "missing_input")

    def test_wicket_subtotals_for_each_list(self):
        for source, total in [("T01", 494), ("T02", 934)]:
            reply = self.client.get(OVERVIEW, params={"source": source}).raise_for_status().json()
            self.assertEqual(reply["reported_wickets_lost"], total)
            self.assertIsNone(reply["team_wickets_lost"]["value"])

    def test_corrupt_processed_csv_is_unavailable(self):
        with TemporaryDirectory() as tmp:
            folder = Path(tmp) / "v1"
            folder.mkdir()
            (folder / "manifest.json").write_bytes((OUT / "manifest.json").read_bytes())
            (folder / "T01.csv").write_bytes(b"changed")
            with TestClient(create_app(data_dir=Path(tmp))) as client:
                self.assertEqual(client.get("/health").status_code, 503)
