"""Selection semantics, candidate counts and the real cross-layer reference."""
import json
import unittest

import pandas as pd

from analysis.check_metrics import check_rates, check_snapshot, verify_reference
from analysis.clean_dataset import OUT, load_table
from backend.analytics import fixture_summary, query
from backend.filters import COMBINED, Filters, select_rows, team_id
from scripts.setup_dataset import load_manifest


def sample():
    """Two views of one fixture plus an unmatched opponent innings. Synthetic only."""
    a, b, c = "Karachi Kings", "Quetta Gladiators", "Multan Sultans"

    def make(code, rows):
        return pd.DataFrame([dict(source_table=code, source_row=i, team=team, opponent=other,
                                  team_runs=runs, fixture_key=key, innings_number=number,
                                  ground=venue, match_date=pd.Timestamp(date))
                             for i, (team, other, runs, key, number, venue, date)
                             in enumerate(rows, 1)])
    return {
        "T01": make("T01", [(a, b, 204, "x", 1, "Lahore", "2020-03-01")]),
        "T02": make("T02", [(b, a, 140, "x", 2, "Lahore", "2020-03-01"),
                             (c, a, 130, "y", 1, "Karachi", "2021-02-28")]),
    }


class TestMetricFilters(unittest.TestCase):
    def test_exact_aliases(self):
        for alias in ("Karachi", "Kings", "Karachi Kings"):
            self.assertEqual(team_id(alias), "Karachi Kings")
        self.assertEqual(Filters(opponent="v United").opponent, "Islamabad United")
        for bad in ("King", "karachi", "v Kings", "KK", "Unknown"):
            with self.assertRaises(ValueError):
                Filters(team=bad)

    def test_calendar_vs_season(self):
        self.assertEqual(len(select_rows(sample(), COMBINED, Filters(year=2020))), 2)
        for options in (dict(season="2020"), dict(year="2020"), dict(year=True), dict(venue=" ")):
            with self.assertRaises(ValueError):
                Filters(**options)

    def test_contributions_only(self):
        filters = Filters(team="Kings", opponent="v Gladiators", year=2020, venue="Lahore")
        result = query(sample(), COMBINED, "team_runs", filters)
        self.assertEqual((result["value"], result["rows"]), (204, 1))
        self.assertEqual(result["filters"]["team"], "Karachi Kings")

    def test_either_side_even_if_selected_team_score_absent(self):
        result = fixture_summary(sample(), Filters(team="Karachi"))
        self.assertEqual((result["selected_innings"], result["candidate_fixtures"]), (3, 2))
        self.assertEqual((result["paired_innings"], result["single_innings"]), (1, 1))
        one = fixture_summary(sample(), Filters(team="Kings", opponent="Multan"))
        self.assertEqual(one["single_innings"], 1)
        self.assertEqual(query(sample(), COMBINED, "team_runs", Filters(team="Kings", year=2021))["reason"],
                         "no_records")

    def test_unsupported_filters_do_not_disappear(self):
        with self.assertRaises(ValueError):
            select_rows(sample(), "T01", Filters(player="A"))
        with self.assertRaises(ValueError):
            Filters(team="Karachi", opponent="Kings")
        with self.assertRaises(ValueError):
            fixture_summary(sample(), Filters(opponent="Karachi"))
        with self.assertRaises(ValueError):
            query(sample(), "T01", "bowl_wickets")
        with self.assertRaises(ValueError):
            query(sample(), "B01", "bat_avg")

    def test_filter_copy_does_not_mutate_inputs(self):
        data = sample()
        before = data["T01"].copy()
        output = select_rows(data, "T01")
        output.loc[0, "team_runs"] = -99
        pd.testing.assert_frame_equal(data["T01"], before)

    def test_repeated_lineage_rejected_before_filter(self):
        data = sample()
        data["T02"]["source_row"] = 1
        with self.assertRaisesRegex(ValueError, "duplicate"):
            select_rows(data, COMBINED, Filters(year=2020))

    def test_duplicate_innings_detected_across_lists(self):
        data = sample()
        data["T02"].loc[0, "innings_number"] = 1
        with self.assertRaisesRegex(ValueError, "duplicate"):
            fixture_summary(data)

    def test_never_pool_overlapping_rankings(self):
        rows = pd.DataFrame(dict(source_table=["B02", "B03"], source_row=[1, 1],
                                 player_label=["A", "B"], span=["2020-2021"] * 2))
        with self.assertRaisesRegex(ValueError, "mixed"):
            select_rows({"B02": rows}, "B02")

    def test_do_not_merge_short_names_or_allocate_by_team(self):
        rows = pd.DataFrame(dict(source_table=["B02"] * 2, source_row=[1, 2],
                                 player_label=["A (IU)", "A (KK)"], span=["2020-2021"] * 2, runs=[10, 20]))
        tables = {"B02": rows}
        with self.assertRaises(ValueError):
            query(tables, "B02", "bat_runs")
        for filters in [Filters(year=2020), Filters(team="Kings"), Filters(venue="Lahore")]:
            with self.assertRaises(ValueError):
                select_rows(tables, "B02", filters)
        self.assertEqual(len(select_rows(tables, "B02", Filters(player="A"))), 0)
        picked = query(tables, "B02", "bat_runs", Filters(player="A (KK)", span="2020-2021"))
        self.assertEqual(picked["value"], 20)


@unittest.skipUnless((OUT / "manifest.json").is_file(), "Requires the local v1 build")
class TestAssignedMetrics(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source = load_manifest()
        cls.tables = {item["id"]: load_table(item["id"]) for item in cls.source["files"]}

    def test_reference_and_json(self):
        result = verify_reference(self.tables, self.source)
        self.assertEqual(f"{result['value']:.2f}", "12.02")
        self.assertEqual(json.loads(json.dumps(result, allow_nan=False)), result)

    def test_snapshot_coverage_and_limits(self):
        check_snapshot(self.tables)
        self.assertEqual(check_rates(self.tables), (1166, 34))
