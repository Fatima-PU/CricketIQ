"""Small synthetic fixtures for the Step 02.4 relationship diagnostics."""
import unittest

from analysis.audit_relationships import (CAREERS, DATED, balls, batting_links, day, index_rows,
                                          link_performances, match_key, player_checks,
                                          result_probe, team_checks, validate)


def sample(team="A", other="B", innings="1", result="won", when="8 Mar 2023"):
    return {"Team": team, "Opposition": "v " + other, "Ground": "Park", "Match Date": when,
            "Inns": innings, "Result": result, "Score": "150/6"}


class TestRelationships(unittest.TestCase):
    def test_unordered_pair_and_date(self):
        a = sample()
        b = sample("B", "A", "2", "lost", "08 Mar 2023")
        self.assertEqual(match_key(a), match_key(b))
        self.assertNotEqual(match_key(a), match_key({**b, "Ground": "Other"}))
        self.assertEqual(a["Match Date"], "8 Mar 2023")
        with self.assertRaises(ValueError):
            day("29 Feb 2023")
        with self.assertRaises(ValueError):
            match_key(sample("A", "A"))

    def test_over_notation(self):
        self.assertEqual(balls("3.3"), 21)
        self.assertEqual(balls("328.5"), 1973)
        with self.assertRaises(ValueError):
            balls("2.6")
        with self.assertRaises(ValueError):
            balls("3.50")

    def test_star_discrepancy_preserved(self):
        high = {**sample(), "Player": "X", "Runs": "93*"}
        six = {**high, "Runs": "93"}
        other = {**six, "Match Date": "9 Mar 2023"}
        result = batting_links([high], [six, other])
        self.assertEqual(result["name_only_pairs"], 2)
        self.assertEqual(result["unique_pairs"], 1)
        self.assertEqual(result["star_only"], 1)
        self.assertEqual(result["exact"], 0)
        self.assertEqual(high["Runs"], "93*")

    def test_ambiguous_links_are_not_counted(self):
        row = {**sample(), "Player": "X", "Runs": "40"}
        result = batting_links([row, row], [row])
        self.assertEqual(result["ambiguous_keys"], 1)
        self.assertEqual(result["unique_pairs"], 0)
        self.assertEqual(batting_links([row], [{**row, "Runs": "41"}])["other_difference"], 1)

    def test_fixture_results(self):
        a, b = sample(), sample("B", "A", "2", "lost")
        self.assertEqual(result_probe([a, b]), "consistent")
        self.assertEqual(result_probe([a, a]), "ambiguous")
        self.assertEqual(result_probe([a, {**b, "Result": "won"}]), "contradiction")
        self.assertEqual(result_probe([sample(result="tied")]), "tied")
        self.assertEqual(result_probe([sample(result="no result")]), "unresolved")

    def test_bowling_links_use_the_batting_opponent_and_innings(self):
        a, b = sample(), sample("B", "A", "2", "lost")
        bowler = {**b, "Runs": "19", "Wkts": "3", "Inns": "1"}
        target = index_rows([a, b], match_key)
        self.assertEqual(link_performances([bowler], target, True)["one_target"], 1)
        self.assertEqual(link_performances([bowler], index_rows([b], match_key), True)["one_target"], 0)
        self.assertEqual(link_performances([{**bowler, "Inns": "2"}], target, True)["one_target"], 0)
        self.assertEqual(link_performances([{**bowler, "Wkts": "7"}], target, True)["above_team_wickets"], 1)

    def test_short_names_do_not_establish_identity(self):
        data = {key: [] for key in CAREERS}
        data["W02"] = [{"Player": "X (AA)", "Span": "2020-2021", "Mat": "4"},
                       {"Player": "X (BB)", "Span": "2020-2021", "Mat": "3"}]
        data["B02"] = [data["W02"][0]]
        data["B03"] = [data["W02"][1]]
        result = player_checks(data)
        self.assertEqual(result["raw_labels"], 2)
        self.assertEqual(result["base_labels"], 1)
        self.assertIn("X", result["multiple_coded_labels"])
        self.assertEqual(result["batting_shared_rows"], 0)

    def test_summary_disagreement_and_timeline_jump(self):
        data = {key: [] for key in DATED}
        data["L01"] = [{"": "Match # 1", "Alpha": "1"}, {"": "Match # 2", "Alpha": "3"}]
        data["T03"] = [{"Team": "Alpha A", "Won": "1", "Tie+W": "1", "Mat": "2"}]
        result = team_checks(data)
        self.assertEqual(result["bad_steps"], [2])
        self.assertEqual(result["comparisons"][0]["difference"], -1)

    def test_rate_tolerance_and_keeper_markers(self):
        data = {"B01": [{"Runs": "1", "Balls": "3", "SR": "33.33"},
                        {"Runs": "1", "Balls": "3", "SR": "34.00"}],
                "F02": [{"Dis": "3", "Ct": "2", "St": "-", "Mat": "5", "Inns": "5"},
                        {"Dis": "3", "Ct": "2", "St": "2", "Mat": "5", "Inns": "5"}]}
        checks = validate(data)
        self.assertEqual(checks["Batting strike rate"]["exceptions"], [["B01", 2]])
        keepers = checks["Keeper dismissals equal catches plus stumpings"]
        self.assertEqual(keepers, {"tested": 1, "exceptions": [["F02", 2]]})

    def test_team_total_format_and_career_balls(self):
        data = {"T01": [{**sample(), "Score": "120/11", "Overs": "20.0", "RR": "6.00"}],
                "W02": [{"Overs": "1.4", "Runs": "10", "Econ": "6.00", "Balls": "9",
                         "Inns": "2", "Mat": "1"}]}
        checks = validate(data)
        self.assertEqual(checks["Score format and explicit wickets"]["exceptions"], [["T01", 1]])
        self.assertEqual(checks["Career overs agree with balls"]["exceptions"], [["W02", 1]])
        self.assertEqual(checks["Career innings within appearances"]["exceptions"], [["W02", 1]])
        self.assertFalse(checks["Economy"]["exceptions"])
