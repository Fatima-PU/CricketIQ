"""Small hand calculations, denominator safeguards and ranking rules."""
import json
import unittest

import pandas as pd

from analysis.audit_relationships import balls
from backend.analytics import leaderboard, query, score_spread, timeline_wins
from backend.filters import Filters
from backend.metrics import aggregate, calculate


def careers(code, rows):
    """Synthetic listed spans for unit tests only."""
    return {code: pd.DataFrame([dict(source_table=code, source_row=i, span="2020-2021", **row)
                                for i, row in enumerate(rows, start=1)])}


class TestMetrics(unittest.TestCase):
    def test_weighted_strike_rate(self):
        result = aggregate("bat_sr", [(30, 20), (10, 10)])
        self.assertEqual((result["numerator"], result["denominator"]), (40, 30))
        self.assertAlmostEqual(result["value"], 4000 / 30)
        self.assertNotEqual(result["value"], 125)

    def test_not_out_runs_still_count(self):
        self.assertEqual(aggregate("bat_avg", [(30, 1), (10, 0)])["value"], 40)
        row = {"runs": 40, "innings": 2, "not_outs": 1}
        self.assertEqual(calculate("bat_avg", [row])["value"], 40)

    def test_all_not_out_is_undefined(self):
        result = aggregate("bat_avg", [(43, 0)])
        self.assertIsNone(result["value"])
        self.assertEqual((result["reason"], result["denominator"]), ("zero_denominator", 0))

    def test_empty_zero_and_missing_differ(self):
        self.assertEqual(aggregate("bat_sr", [])["reason"], "no_records")
        self.assertEqual(aggregate("bat_sr", [(0, 3)])["value"], 0)
        self.assertEqual(aggregate("bat_sr", [(0, 0)])["reason"], "zero_denominator")
        self.assertEqual(aggregate("bat_sr", [(10, None)])["reason"], "missing_input")

    def test_no_partial_rate(self):
        result = aggregate("bowl_economy", [(8, 6), (None, 12)])
        self.assertEqual((result["rows"], result["usable_rows"]), (2, 1))
        self.assertIsNone(result["value"])
        self.assertIsNone(result["denominator"])

    def test_missing_not_outs_do_not_recreate_the_published_average(self):
        row = dict(player_label="Example", runs=44, innings=2, not_outs=pd.NA, batting_average=22)
        result = query(careers("B02", [row]), "B02", "bat_avg")
        self.assertEqual(result["reason"], "missing_input")
        self.assertIsNone(result["value"])

    def test_invalid_counts(self):
        for value in (-1, 1.5, True, "3"):
            with self.assertRaises(ValueError):
                aggregate("bat_sr", [(value, 4)])
        with self.assertRaises(ValueError):
            calculate("bat_avg", [dict(runs=12, innings=1, not_outs=2)])

    def test_overs_to_balls(self):
        self.assertEqual(balls("3.4"), 22)
        self.assertEqual(balls("19.1"), 115)
        self.assertEqual(aggregate("bowl_economy", [(22, balls("3.4"))])["value"], 6)
        with self.assertRaises(ValueError):
            balls("3.6")

    def test_run_rate_uses_all_balls(self):
        self.assertAlmostEqual(aggregate("team_run_rate", [(12, 6), (6, 12)])["value"], 6)

    def test_bare_wickets_are_unknown(self):
        result = aggregate("team_wickets_lost", [(None, None), (0, None)])
        self.assertEqual(result["reason"], "missing_input")
        self.assertEqual(result["usable_rows"], 1)

    def test_tie_breaks_and_other_outcomes(self):
        row = dict(team="Multan Sultans", wins=2, losses=1, tie_break_wins=1,
                   tie_break_losses=1, ties=1, draws=1, no_results=2)
        tables = careers("T03", [row])
        self.assertEqual(query(tables, "T03", "ordinary_wins")["value"], 2)
        self.assertEqual(query(tables, "T03", "decided_wins")["value"], 3)
        self.assertEqual(query(tables, "T03", "decided_win_pct")["value"], 60)

    def test_last_step_only_even_out_of_order(self):
        table = pd.DataFrame(dict(source_table=["L01"] * 3, source_row=[2, 1, 3],
                                  step_number=[2, 1, 3], quetta_wins=[1, 1, 2]))
        result = timeline_wins({"L01": table}, "Gladiators")
        self.assertEqual((result["step"], result["value"]), (3, 2))

    def test_rank_cutoff_preserves_ties(self):
        data = careers("B02", [dict(player_label=k, runs=n) for k, n in zip("BAC", (15, 15, 13))])
        result = leaderboard(data, "B02", "bat_runs", limit=1)
        self.assertEqual([r["label"] for r in result["entries"]], ["A", "B"])
        self.assertEqual([r["rank"] for r in leaderboard(data, "B02", "bat_runs")["entries"]], [1, 1, 3])

    def test_sr_ranking_threshold_does_not_hide_profile(self):
        data = careers("B02", [dict(player_label=k, runs=200, balls_faced=n)
                               for k, n in zip("AB", (99, 100))])
        board = leaderboard(data, "B02", "bat_sr")
        self.assertEqual((board["eligible"], board["below_minimum"]), (1, 1))
        self.assertGreater(query(data, "B02", "bat_sr", Filters(player="A"))["value"], 200)

    def test_missing_and_small_average_samples_separate(self):
        data = careers("B02", [dict(player_label=k, runs=200, innings=12, not_outs=n)
                               for k, n in zip("ABC", (2, 3, pd.NA))])
        board = leaderboard(data, "B02", "bat_avg")
        self.assertEqual((board["eligible"], board["below_minimum"], board["unavailable"]), (1, 1, 1))

    def test_economy_ranks_ascending(self):
        data = careers("W02", [dict(player_label=k, runs_conceded=runs, legal_balls=n)
                               for k, runs, n in [("A", 140, 120), ("B", 120, 120), ("C", 20, 119)]])
        board = leaderboard(data, "W02", "bowl_economy")
        self.assertEqual([r["label"] for r in board["entries"]], ["B", "A"])

    def test_keeper_null_and_fielding_zero(self):
        data = careers("F02", [dict(player_label="A", dismissals=pd.NA)])
        self.assertIsNone(query(data, "F02", "keeper_dismissals")["value"])
        field = careers("F01", [dict(player_label="A", catches=0)])
        self.assertEqual(query(field, "F01", "field_catches")["value"], 0)

    def test_selected_score_spread(self):
        frame = pd.DataFrame(dict(source_table=["B01"] * 3, source_row=[1, 2, 3],
                                  fixture_key=["a", "b", "c"], team=["Multan Sultans"] * 3,
                                  player_label=["Example"] * 3, runs=[25, 10, 40], review_identity=False))
        pick = Filters(player="Example")
        result = score_spread({"B01": frame}, "B01", pick)
        self.assertEqual((result["rows"], result["median_runs"], result["iqr_runs"]), (3, 25, 15))
        self.assertEqual(score_spread({"B01": frame.head(2)}, "B01", pick)["reason"], "small_sample")
        flagged = frame.assign(review_identity=True)
        self.assertEqual(score_spread({"B01": flagged}, "B01", pick)["reason"], "identity_review")
        json.dumps(result, allow_nan=False)
