"""Exercise paging, identity, read-only validation and the assigned snapshot."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from fastapi.testclient import TestClient
import pandas as pd

from analysis.clean_dataset import OUT
from backend.api_data import TABLES, prepare
from backend.main import create_app
from backend.metrics import METRICS


def example():
    """Synthetic frames. The second fixture has only a Karachi innings."""
    a, b = "Islamabad United", "Karachi Kings"

    def frame(code, items):
        return pd.DataFrame([
            dict(source_table=code, source_row=n, team=side, opponent=opp, team_runs=runs,
                 legal_balls=balls, wickets_lost=lost, fixture_key=key, innings_number=order,
                 ground="Lahore", match_date=pd.Timestamp(day), result=result)
            for n, (side, opp, runs, balls, lost, key, order, day, result) in enumerate(items, 1)
        ]).astype({"wickets_lost": "Int64"})

    high = frame("T01", [(a, b, 203, 120, 2, "a", 1, "2022-03-01", "won")])
    low = frame("T02", [(b, a, 144, 120, None, "a", 2, "2022-03-01", "lost"),
                        (b, a, 110, 90, 0, "b", 1, "2023-03-04", "lost")])
    bat = pd.DataFrame([
        dict(source_table="B02", source_row=n, player_label=label, review_identity=False,
             span="2020-2023", matches=20, innings=10, not_outs=no, runs=runs, balls_faced=balls)
        for n, label, no, runs, balls in [
            (2, "B (KK)", 0, 200, 120), (1, "A (KK)", 0, 200, 140),
            (3, "C (IU)", None, 170, 110), (4, "D (IU)", 10, 5, 4),
        ]
    ]).astype({"not_outs": "Int64"})
    return prepare({"T01": high, "T02": low, "B02": bat})


class Checks(unittest.TestCase):
    def request(self, path, status=200, **params):
        response = self.client.get("/api/v1/" + path, params=params or None)
        self.assertEqual(response.status_code, status, (path, response.text[:200]))
        data = json.loads(response.text, parse_constant=lambda value: self.fail(value))
        if status == 200:
            self.assertEqual(data["data_version"], "v1")
            self.assertTrue(data["scope"])
            self.assertIn("filters", data)
        return data


class TestIsolatedExplorer(Checks):
    @classmethod
    def setUpClass(cls):
        cls.client = cls.enterClassContext(TestClient(create_app(loader=lambda folder: example())))

    def test_search_and_stable_pages(self):
        p = self.request("players", page=2, page_size=1, search="kk")
        self.assertEqual((p["total"], p["items"][0]["source_row"]), (2, 2))
        self.assertFalse(self.request("players", page=9)["items"])
        self.assertFalse(self.request("players", search=".")["items"])

    def test_competition_ranks_survive_search_and_page_boundaries(self):
        opts = dict(source="B02", metric_id="bat_runs", page_size=1)
        rows = [self.request("leaderboards", page=n, **opts)["items"][0] for n in (1, 2, 3)]
        self.assertEqual([r["rank"] for r in rows], [1, 1, 3])
        self.assertEqual([r["source_row"] for r in rows], [1, 2, 3])
        single = self.request("leaderboards", search="C (IU)", **opts)
        self.assertEqual((single["total"], single["eligible"], single["items"][0]["rank"]), (1, 4, 3))

    def test_profile_retains_small_sample_and_nulls(self):
        r = self.request("comparison", source="B02", left=3, right=4)
        left = {m["metric_id"]: m for m in r["left"]["metrics"]}
        right = {m["metric_id"]: m for m in r["right"]["metrics"]}
        self.assertEqual(left["bat_avg"]["reason"], "missing_input")
        self.assertEqual(right["bat_avg"]["reason"], "zero_denominator")
        self.assertEqual(right["bat_sr"]["value"], 125)
        ranks = self.request("leaderboards", source="B02", metric_id="bat_sr")
        self.assertEqual((ranks["below_minimum"], ranks["eligible"]), (1, 3))

    def test_match_filter_is_symmetric_and_preserves_gaps(self):
        p = self.request("matches", team="United", opponent="Kings", page_size=1)
        self.assertEqual((p["total"], p["selected_innings"]), (2, 3))
        self.assertFalse(p["items"][0]["both_listed"])
        self.assertEqual(p["items"][0]["innings"][0]["wickets_lost"], 0)
        other = self.request("matches", team="Kings", opponent="United", sort="oldest", search="2022")
        item = other["items"][0]
        self.assertTrue(item["both_listed"])
        self.assertIsNone(item["innings"][1]["wickets_lost"])
        self.assertEqual([x["source"] for x in item["innings"]], ["T01", "T02"])

    def test_head_to_head_does_not_invent_the_reply(self):
        p = self.request("teams/compare", year=2023, team="United", opponent="Karachi")
        self.assertEqual((p["candidate_fixtures"], p["single_innings"]), (1, 1))
        a, b = p["sides"]
        self.assertEqual(a["team_runs"]["reason"], "no_records")
        self.assertEqual(b["team_runs"]["value"], 110)

    def test_grouping_uses_pooled_counts_and_preserves_missing(self):
        opts = dict(source="team_innings", team="Karachi", group_by="year")
        r = self.request("stats", metric_id="team_run_rate", **opts)
        self.assertAlmostEqual(r["summary"]["value"], (144 + 110) * 6 / 210)
        self.assertEqual([g["key"] for g in r["groups"]], [2022, 2023])
        r = self.request("stats", metric_id="team_wickets_lost", **opts)
        self.assertEqual(r["summary"]["reason"], "missing_input")
        self.assertEqual(r["groups"][1]["measure"]["value"], 0)

    def test_filtered_empty_stats_are_distinct_from_unknown_row(self):
        r = self.request("stats", source="T01", metric_id="team_runs", team="Karachi", group_by="venue")
        self.assertEqual((r["groups"], r["summary"]["reason"]), ([], "no_records"))
        self.request("players/B02/50", 404)
        self.request("stats", 404, source="B02", source_row=50, metric_id="bat_runs")
        self.request("comparison", 404, source="B02", left=1, right=50)

    def test_query_bounds_and_unsupported_combinations(self):
        for path in [
            "matches?page=0", "matches?page_size=51", "players?page=10001", "players?search=%20",
            "matches?opponent=Karachi", "matches?sort=ground", "teams/compare?team=Kings&opponent=Karachi",
            "teams?year=2022", "players/B02/1?extra=123", "players?source=B02&source=B03",
            "comparison?source=B02&left=2&right=2", "leaderboards?source=B02&metric_id=bowl_economy",
            "stats?source=T01&metric_id=team_runs&year=2022.0", "stats?source=T03&metric_id=decided_wins",
            "stats?source=B02&metric_id=bat_avg&source_row=1&year=2022",
            "stats?source=T01&metric_id=team_runs&source_row=1",
            "stats?source=T03&metric_id=decided_wins&team=Kings&group_by=team",
            "stats?source=T01&metric_id=team_runs&group_by=season", "players?source=F03",
            "stats?source=T01&metric_id=team_runs&metric_id=team_runs",
        ]:
            self.request(path, 422)

    def test_unknown_parameters_and_expressions_never_enter_the_result(self):
        for key in ("metric_id", "source", "group_by", "team", "expression", "sql", "unknown"):
            opts = dict(source="T01", metric_id="team_runs")
            opts[key] = "private_probe();"
            reply = self.request("stats", 422, **opts)
            self.assertNotIn("private_probe", str(reply))
        self.assertEqual(self.client.post("/api/v1/stats", json={}).status_code, 405)

    def test_openapi_exposes_typed_queries(self):
        schema = self.client.get("/openapi.json").json()
        op = schema["paths"]["/api/v1/stats"]["get"]
        fields = {p["name"]: p for p in op["parameters"]}
        self.assertEqual(set(fields["metric_id"]["schema"]["enum"]), set(METRICS))
        self.assertTrue({"200", "404", "422", "503"} <= op["responses"].keys())
        self.assertNotIn("requestBody", op)
        self.assertIn("post", schema["paths"]["/api/v1/assistant"])
        self.assertIn("post", schema["paths"]["/api/v1/predict"])
        self.assertEqual(len(schema["paths"]), 13)


@unittest.skipUnless((OUT / "manifest.json").is_file(), "Requires local processed data")
class TestAssignedExplorer(Checks):
    @classmethod
    def setUpClass(cls):
        cls.client = cls.enterClassContext(TestClient(create_app(data_dir=OUT.parent)))

    def test_quetta_sources_remain_separate(self):
        row = self.request("teams", team="Quetta")["items"][0]
        wins = next(m["value"] for m in row["metrics"] if m["metric_id"] == "decided_wins")
        self.assertEqual((wins, row["timeline_wins"]["value"], row["wins_disagree"]), (44, 43, True))
        self.assertEqual(self.request("teams")["total"], 6)

    def test_team_statistics_and_span(self):
        r = self.request("stats", source="T03", team="Multan", metric_id="decided_win_pct")
        self.assertEqual((r["span"], r["groups"]), ("2018-2024", []))
        self.assertAlmostEqual(r["summary"]["value"], 45 / 77 * 100)

    def test_ambiguous_labels_kept_separate(self):
        p = self.request("players", source="W02", search="Mohammad Irfan")
        self.assertEqual(p["total"], 2)
        self.assertTrue(all(i["review_identity"] for i in p["items"]))
        self.assertEqual(len({i["source_row"] for i in p["items"]}), 2)

    def test_rank_direction_and_thresholds(self):
        bowl = self.request("leaderboards", source="W02", metric_id="bowl_economy")
        self.assertEqual(bowl["items"][0]["label"], "Rashid Khan (LQ)")
        self.assertEqual(bowl["minimum"], 120)
        bat = self.request("leaderboards", source="B02", metric_id="bat_avg")
        self.assertEqual((bat["eligible"], bat["unavailable"], bat["minimum"]), (89, 24, 10))
        self.assertAlmostEqual(bat["items"][0]["value"], 53.36, places=2)

    def test_all_span_measures_agree_across_routes(self):
        for code in ("B02", "B03", "W02", "F01", "F02"):
            p = self.request(f"players/{code}/1")["item"]
            for metric in p["metrics"]:
                r = self.request("stats", source=code, source_row=1, metric_id=metric["metric_id"])
                self.assertEqual(r["groups"], [])
                self.assertEqual(r["summary"], metric)
                self.assertEqual((r["identity"]["label"], r["span"]), (p["label"], p["span"]))

    def test_grouping_matches_both_reference_years(self):
        opts = dict(source="T01", team="Multan", venue="Rawalpindi", metric_id="team_run_rate")
        p = self.request("stats", group_by="year", **opts)
        rates = {g["key"]: g["measure"] for g in p["groups"]}
        self.assertAlmostEqual(rates[2023]["value"], 6 * 711 / 355)
        self.assertEqual(rates[2024]["value"], 10.7)
        self.assertNotIn(2018, rates)
        for group in ("venue", "team", "opponent"):
            r = self.request("stats", group_by=group, **opts)
            self.assertEqual(sum(g["measure"]["rows"] for g in r["groups"]), r["summary"]["rows"])

    def test_matches_and_pair(self):
        p = self.request("matches")
        self.assertEqual((p["total"], p["selected_innings"]), (219, 300))
        opts = dict(team="Multan", opponent="Quetta", venue="Rawalpindi", year=2023)
        pair = self.request("teams/compare", **opts)
        self.assertEqual((pair["candidate_fixtures"], pair["paired_innings"]), (1, 1))
        item = self.request("matches", **opts)["items"][0]
        self.assertEqual([r["team_runs"] for r in item["innings"]], [262, 253])
        self.assertEqual([side["team_runs"]["value"] for side in pair["sides"]], [262, 253])

    def test_missing_extended_table_disables_snapshot(self):
        with TemporaryDirectory() as tmp:
            folder = Path(tmp) / "v1"
            folder.mkdir()
            for name in ["manifest.json"] + [code + ".csv" for code in TABLES if code != "W02"]:
                (folder / name).write_bytes((OUT / name).read_bytes())
            with TestClient(create_app(data_dir=Path(tmp))) as client:
                for route in ("/health", "/api/v1/players", "/api/v1/matches", "/api/v1/overview"):
                    response = client.get(route)
                    self.assertEqual(response.status_code, 503)
                    self.assertNotIn(tmp, response.text)


class TestStep08(Checks):
    @classmethod
    def setUpClass(cls):
        cls.client = cls.enterClassContext(TestClient(create_app(loader=lambda _: example())))

    def test_outcomes_are_symmetric_and_count_paired_result_once(self):
        for first, other, key in [("United", "Kings", "team_wins"), ("Kings", "United", "opponent_wins")]:
            p = self.request("teams/compare", team=first, opponent=other)
            self.assertEqual(p["outcomes"][key], 2)
            self.assertEqual(sum(p["outcomes"].values()), p["candidate_fixtures"])

    def test_conflicting_results_unknown_and_ties(self):
        from backend.explorer import outcomes
        from backend.filters import Filters
        tables = example().tables
        tables["T02"].loc[0, "result"] = "won"
        tables["T02"].loc[1, "result"] = "tied"
        result = outcomes(tables, Filters(team="United", opponent="Kings"))
        self.assertEqual(result, dict(team_wins=0, opponent_wins=0, unresolved=1, tied=1))

    def test_span_distribution_and_missing_examples(self):
        p = self.request("players/B02/1")
        bins = p["distribution"]["bins"]
        self.assertEqual(sum(b["frequency"] for b in bins), 4)
        self.assertEqual(sum(b["selected"] for b in bins), 1)
        self.assertEqual(p["examples"]["reason"], "no_records")

    def test_unsupported_filters_remain_rejected(self):
        for path in ("comparison?source=W02&left=1&right=1", "players/B02/1?year=2023",
                     "comparison?source=B02&left=1&right=2&venue=Lahore",
                     "matches?team=United&opponent=Islamabad", "matches?opponent=Multan"):
            self.request(path, 422)


@unittest.skipUnless((OUT / "manifest.json").is_file(), "Requires local processed data")
class TestStep08Snapshot(Checks):
    @classmethod
    def setUpClass(cls):
        cls.client = cls.enterClassContext(TestClient(create_app(data_dir=OUT.parent)))

    def test_distributions_have_source_bound_samples(self):
        for code, source in (("B02", "B01"), ("B03", "B04"), ("W02", "W01"), ("F01", None), ("F02", None)):
            with self.subTest(code=code):
                p = self.request(f"players/{code}/1")
                d = p["distribution"]
                self.assertEqual(sum(x["frequency"] for x in d["bins"]), d["usable"])
                self.assertEqual((p["examples"] or {}).get("source"), source)
        p = self.request("players/B02/1")["examples"]
        self.assertEqual((len(p["points"]), p["iqr_runs"]), (9, 12))

    def test_no_automatic_link_for_ambiguous_label(self):
        rows = self.request("players", source="W02", search="Mohammad Irfan")["items"]
        self.assertEqual(len(rows), 2)
        for row in rows:
            p = self.request("players/W02/" + str(row["source_row"]))
            self.assertEqual(p["examples"]["points"], [])
            self.assertEqual(p["examples"]["reason"], "identity_review")

    def test_outcome_reference(self):
        p = self.request("teams/compare", team="Multan", opponent="Quetta", year=2023, venue="Rawalpindi")
        self.assertEqual(p["outcomes"], dict(team_wins=1, opponent_wins=0, tied=0, unresolved=0))
