"""Isolated examples for the feasibility audit. No archive or Git checkout required."""
import unittest

from analysis.audit_feasibility import (FIELDS, check_headers, inputs, inspect_group,
                                         sample_review, top_listed)
from analysis.audit_relationships import match_key
from analysis.feasibility_report import chart_plan


def fixture(**changes):
    row = {"Team": "Y", "Opposition": "v X", "Match Date": "31 Dec 2022",
           "Ground": "North", "Inns": "1", "Result": "lost", "Score": "120/7"}
    return {**row, **changes}


def reverse(**changes):
    return fixture(**{"Team": "X", "Opposition": "v Y", "Inns": "2",
                      "Result": "won", "Score": "121/3", **changes})


class TestFeasibility(unittest.TestCase):
    def test_order_does_not_use_batting_side_or_result(self):
        rows = [fixture(), reverse(), fixture(Result="won", Score="200/1")]
        self.assertEqual(len({match_key(r) for r in rows}), 1)
        for row in rows:
            self.assertEqual(inputs(match_key(row)), {"team_a": "X", "team_b": "Y"})
        self.assertEqual([inspect_group(match_key(r), [r])[1] for r in rows], ["A", "A", "B"])

    def test_prohibited_inputs(self):
        key = match_key(fixture())
        for field in ("Result", "Inns", "Score", "RR", "Overs", "career", "list", "Match Date"):
            with self.assertRaises(ValueError):
                inputs(key, ("team_a", "team_b", field), ground_confirmed=True)
        with self.assertRaises(ValueError):
            inputs(key, ("team_a",))

    def test_venue_needs_confirmation(self):
        key = match_key(fixture())
        fields = ("team_a", "team_b", "ground")
        with self.assertRaises(ValueError):
            inputs(key, fields)
        self.assertEqual(inputs(key, fields, ground_confirmed=True)["ground"], "North")

    def test_pair_is_one_label(self):
        stats = sample_review([reverse(), fixture()])
        self.assertEqual((stats["innings"], stats["candidate_keys"]), (2, 1))
        self.assertEqual(stats["overall"]["from_two_innings"], 1)
        self.assertEqual(stats["overall"]["side_a"], 1)
        self.assertEqual(stats, sample_review([fixture(), reverse()]))

    def test_no_guess_for_tied_conflicting_or_ambiguous_rows(self):
        key = match_key(fixture())
        self.assertEqual(inspect_group(key, [fixture(Result="tied")]), ("tied", None))
        self.assertEqual(inspect_group(key, [fixture(), reverse(Result="lost")]), ("contradiction", None))
        self.assertEqual(inspect_group(key, [fixture(Result="NR")]), ("unresolved", None))
        for rows in ([], [fixture(), fixture()], [fixture(), reverse(Inns="1")],
                     [fixture(Inns="3")], [fixture(), reverse(Ground="South")]):
            self.assertEqual(inspect_group(key, rows), ("ambiguous", None))

    def test_dates_stay_together_at_cutoff(self):
        rows = [fixture(), fixture(**{"Match Date": "01 Jan 2023"}),
                reverse(**{"Match Date": "01 Jan 2023"}),
                fixture(**{"Match Date": "01 Jan 2023", "Ground": "West"}),
                fixture(**{"Match Date": "02 Jan 2023", "Result": "tied"})]
        info = sample_review(rows)
        self.assertEqual(info["earlier"]["from_one_innings"], 1)
        self.assertEqual(info["later"]["labels"], 2)
        self.assertEqual(info["later"]["dates"], 1)
        self.assertEqual(info["excluded"], {"tied": 1})
        self.assertLess(info["earlier"]["last"], info["later"]["first"])

    def test_empty_holdout(self):
        info = sample_review([fixture()])
        self.assertIsNone(info["later"]["first"])
        self.assertIsNone(info["points_per_later_case"])

    def test_leaders_keep_spans_and_ties(self):
        rows = [{"Player": label, "Span": "2020-2022", "Runs": runs}
                for label, runs in [("A", "9"), ("B", "10"), ("C", "10"), ("D", "-")]]
        top = top_listed(rows, "Runs")
        self.assertEqual(top["value"], 10)
        self.assertEqual([p["label"] for p in top["players"]], ["B", "C"])
        self.assertEqual(top["players"][0]["span"], "2020-2022")

    def test_schema_change_requires_review(self):
        with self.assertRaises(ValueError):
            check_headers("T02", [field for field in FIELDS["T02"] if field != "Result"])

    def test_chart_fields_checked(self):
        sources = {k: {"checked_headers": list(v)} for k, v in FIELDS.items()}
        plan = chart_plan(sources)
        self.assertEqual(len({row["question"] for row in plan}), 10)
        sources["B02"]["checked_headers"].remove("Runs")
        with self.assertRaises(ValueError):
            chart_plan(sources)
