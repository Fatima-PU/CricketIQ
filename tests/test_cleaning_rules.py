"""Focused Step 03.2 tests. All rows are synthetic. No local archive is needed."""
import unittest

import pandas as pd

from analysis.cleaning_rules import CITY, CLUBS, DASH_FIELDS, FIELDS, SHORT, dash_reason
from analysis.plan_cleaning import examine


def example(code, values):
    """A literal input for header and marker tests, not a real performance."""
    row = dict.fromkeys(FIELDS[code], "1")
    if "Opposition" in row:
        row.update(Team="Kings", Opposition="v United")
    return pd.DataFrame([{**row, **values}], dtype=object)


class TestCleaningRules(unittest.TestCase):
    def test_snapshot_mapping_size(self):
        self.assertEqual(len(FIELDS), 12)
        self.assertEqual(sum(map(len, FIELDS.values())), 133)
        self.assertEqual(sum(map(len, DASH_FIELDS.values())), 21)
        for fields in FIELDS.values():
            self.assertEqual(len(fields), len({item.name for item in fields.values()}))

    def test_distinct_field_meanings(self):
        self.assertEqual(FIELDS["L01"][""].name, "step_label")
        self.assertEqual(FIELDS["B02"]["0"].name, "ducks")
        self.assertNotEqual(FIELDS["W02"]["Balls"], FIELDS["B01"]["Balls"])
        self.assertNotEqual(FIELDS["W02"]["SR"], FIELDS["B02"]["SR"])
        self.assertNotEqual(FIELDS["T01"]["Inns"], FIELDS["B02"]["Inns"])

    def test_unreported_minutes_stay_unknown_without_mutation(self):
        frame = example("B01", {"Mins": "-", "Runs": "91*"})
        before = frame.copy(deep=True)
        self.assertEqual(examine("B01", frame)["Mins"], {"minutes": 1})
        pd.testing.assert_frame_equal(frame, before)

    def test_score_below_threshold_supports_zero(self):
        self.assertEqual(dash_reason("B03", "100", {"100": "-", "HS": "99*"}), "high_score")
        self.assertEqual(dash_reason("B02", "50", {"50": "-", "HS": "49"}), "high_score")

    def test_hundred_does_not_exclude_a_fifty(self):
        self.assertEqual(dash_reason("B02", "50", {"50": "-", "HS": "115*"}), "unresolved")

    def test_unknown_threshold_stays_unresolved(self):
        self.assertEqual(dash_reason("B02", "50", {"50": "-", "HS": "?"}), "unresolved")
        self.assertEqual(dash_reason("W02", "4", {"4": "-", "BBI": "-"}), "unresolved")

    def test_best_figures_set_a_bound(self):
        self.assertEqual(dash_reason("W02", "5", {"5": "-", "BBI": "4/12"}), "best_figures")
        self.assertEqual(dash_reason("W02", "4", {"4": "-", "BBI": "5/12"}), "unresolved")

    def test_keeper_balance_requires_a_known_total_and_component(self):
        self.assertEqual(dash_reason("F02", "St", {"Ct": "4", "St": "-", "Dis": "4"}), "keeper")
        self.assertEqual(dash_reason("F02", "Ct", {"Ct": "-", "St": "1", "Dis": "1"}), "keeper")
        self.assertEqual(dash_reason("F02", "St", {"Ct": "-", "St": "-", "Dis": "-"}), "unresolved")
        self.assertEqual(dash_reason("F02", "St", {"Ct": "1", "St": "-", "Dis": "2"}), "unresolved")

    def test_inconsistent_complete_keeper_row_stops_review(self):
        with self.assertRaisesRegex(ValueError, "dismissal identity"):
            examine("F02", example("F02", {"Dis": "2", "Ct": "1", "St": "2"}))

    def test_real_zero_is_not_a_marker(self):
        self.assertEqual(examine("B01", example("B01", {"6s": "0"}))["6s"], {})

    def test_unseen_marker_or_blank_requires_review(self):
        for value in ("-", " ", None):
            with self.assertRaises(ValueError):
                examine("B01", example("B01", {"Player": value}))

    def test_header_order_is_part_of_the_contract(self):
        with self.assertRaisesRegex(ValueError, "header"):
            examine("B01", example("B01", {}).iloc[:, ::-1])

    def test_aliases_and_incorrect_opponent(self):
        self.assertEqual(set(CITY.values()), set(CLUBS))
        self.assertEqual(set(SHORT.values()), set(CLUBS))
        for opponent in ("v Kings", "Unknown", "v Utd"):
            with self.assertRaisesRegex(ValueError, "team aliases"):
                examine("B04", example("B04", {"Opposition": opponent}))

    def test_similar_names_remain_distinct(self):
        frame = pd.concat([example("B02", {"Player": f"A Example ({team})"}) for team in ("IU", "KK")])
        before = frame.copy(deep=True)
        self.assertEqual(examine("B02", frame), examine("B02", frame))
        pd.testing.assert_frame_equal(before, frame)
        self.assertEqual(frame["Player"].nunique(), 2)
