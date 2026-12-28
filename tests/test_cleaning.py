"""Parser fixtures plus an integration check when the assigned CSVs are present."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import pandas as pd

from analysis.audit_relationships import balls, day
from analysis.plan_cleaning import DICTIONARY
from analysis.clean_dataset import clean_inputs, encode, load_table, publish
from analysis.clean_fields import ambiguous_names, batting_score, clean_table, player_parts, team_score
from analysis.cleaning_report import match_count, unique
from analysis.cleaning_rules import FIELDS
from scripts.setup_dataset import RAW


def batting(**overrides):
    data = {"Player": "Example", "Runs": "45*", "Mins": "-", "Balls": "30", "4s": "2",
            "6s": "0", "SR": "150.00", "Team": "Kings", "Opposition": "v Zalmi",
            "Ground": "Example ground", "Match Date": "9 Feb 2017"}
    return pd.DataFrame([{**data, **overrides}], columns=list(FIELDS["B01"]))


class TestCleaning(unittest.TestCase):
    def test_star_is_a_visible_marker(self):
        self.assertEqual(batting_score("45*"), (45, True))
        self.assertEqual(batting_score("45"), (45, False))
        with self.assertRaises(ValueError):
            batting_score("45**")

    def test_bare_score_preserves_unknown_wickets(self):
        self.assertEqual(team_score("59"), (59, None))
        self.assertEqual(team_score("127/0"), (127, 0))
        self.assertEqual(team_score("80/10"), (80, 10))
        with self.assertRaises(ValueError):
            team_score("101/11")

    def test_overs_are_not_decimals(self):
        self.assertEqual(balls("328.5"), 1973)
        self.assertEqual(balls("10.2"), 62)
        with self.assertRaises(ValueError):
            balls("10.6")

    def test_date_parsing(self):
        self.assertEqual(day("9 Feb 2017"), "2017-02-09")
        with self.assertRaises(ValueError):
            day("29 Feb 2023")

    def test_duration_unknown_and_sixes_zero(self):
        source = batting()
        original = source.copy(deep=True)
        clean, markers = clean_table("B01", source)
        self.assertTrue(pd.isna(clean.at[0, "minutes"]))
        self.assertEqual(clean.at[0, "sixes"], 0)
        self.assertEqual(str(clean.minutes.dtype), "Int64")
        self.assertEqual(markers, [dict(source_table="B01", source_row=1, source_header="Mins",
                                        clean_field="minutes", token="-", reason="minutes", zero_candidate=False)])
        pd.testing.assert_frame_equal(source, original)

    def test_zero_candidate_is_not_a_zero(self):
        example = dict.fromkeys(FIELDS["B02"], "1")
        example.update({"Player": "Example (KK)", "Span": "2017-2018", "HS": "24*", "100": "-"})
        frame, evidence = clean_table("B02", pd.DataFrame([example]))
        self.assertTrue(evidence[0]["zero_candidate"])
        self.assertTrue(pd.isna(frame.at[0, "hundreds"]))

    def test_fixture_key_is_symmetric(self):
        a = clean_table("B01", batting())[0].iloc[0]
        b = clean_table("B01", batting(Team="Zalmi", Opposition="v Kings"))[0].iloc[0]
        self.assertEqual(a.fixture_key, b.fixture_key)
        self.assertEqual(a.team, "Karachi Kings")
        self.assertEqual(a.opponent, b.team)

    def test_reject_unapproved_team(self):
        for label in ("Kings", "Unknown"):
            with self.assertRaisesRegex(ValueError, "B01 data row 1"):
                clean_table("B01", batting(Opposition="v " + label))

    def test_bad_token_is_not_silently_coerced(self):
        for change in [dict(Balls="1.5"), dict(SR="nan"), dict(Mins=""), dict(Runs="x"), dict(Player="-")]:
            with self.assertRaisesRegex(ValueError, "B01 data row 1"):
                clean_table("B01", batting(**change))

    def test_ambiguous_labels_keep_distinct_evidence(self):
        names = ["Example (KK)", "Example (IU/KK)"]
        flagged = ambiguous_names({"a": pd.DataFrame({"Player": names})})
        self.assertEqual(flagged, {"Example"})
        self.assertEqual(player_parts(names[1]), ("Example", "IU/KK"))
        frame = pd.concat([batting(Player=n) for n in names], ignore_index=True)
        clean = clean_table("B01", frame, flagged)[0]
        self.assertTrue(clean.review_identity.all())
        self.assertEqual(clean.player_label.tolist(), names)
        self.assertEqual(clean.source_row.tolist(), [1, 2])

    def test_reject_duplicate_and_missing_keys(self):
        for keys in [[1, 1], [1, None]]:
            with self.assertRaises(ValueError):
                unique(pd.DataFrame({"k": keys}), ["k"], "test")

    def test_many_to_many_inflation_is_blocked(self):
        a = pd.DataFrame({"k": [1, 1, 2]})
        b = pd.DataFrame({"k": [1, 1]})
        with self.assertRaises(pd.errors.MergeError):
            match_count(a, b, ["k"], "many_to_one")
        self.assertEqual(match_count(a, b.iloc[:1], ["k"], "many_to_one"), 2)

    def test_read_only_check_does_not_create_outputs(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "v1"
            with self.assertRaises(ValueError):
                publish(path, {"a.csv": b"example\n"}, False)
            self.assertFalse(path.exists())

    def test_non_destructive_rerun(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "v1"
            expected = {"a.csv": b"example\n"}
            self.assertTrue(publish(path, expected, True))
            self.assertFalse(publish(path, expected, True))
            (path / "a.csv").write_bytes(b"local work")
            with self.assertRaises(ValueError):
                publish(path, expected, True)
            self.assertEqual((path / "a.csv").read_bytes(), b"local work")

    def test_extra_file_stops_publication(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "v1"
            path.mkdir()
            (path / "other").write_text("preserve", encoding="utf-8")
            with self.assertRaises(ValueError):
                publish(path, {"a.csv": b"new"}, True)
            self.assertEqual((path / "other").read_text(), "preserve")
            self.assertFalse((path / "a.csv").exists())


@unittest.skipUnless(any(RAW.rglob("*.csv")), "Local instructor data is not present")
class TestAssignedData(unittest.TestCase):
    def test_real_reconciliation_and_repeatability(self):
        quality, tables, markers, report = clean_inputs()
        dictionary = DICTIONARY.read_text(encoding="utf-8-sig")
        self.assertEqual(sum(s.startswith("### ") for s in dictionary.splitlines()), 12)
        self.assertIn("\n## 5. Additional columns in v1\n", dictionary)
        self.assertEqual(sum(len(t) for t in tables.values()), 1378)
        self.assertEqual(len(markers), 866)
        self.assertEqual(int(markers.zero_candidate.sum()), 437)
        self.assertEqual(int(tables["T01"].wickets_lost.isna().sum() + tables["T02"].wickets_lost.isna().sum()), 72)
        pair = tables["T01"].iloc[:2]
        self.assertEqual(pair.source_row.tolist(), [1, 2])
        self.assertEqual(pair.score_text.tolist(), ["262/3", "253/8"])
        self.assertEqual(pair.fixture_key.nunique(), 1)
        self.assertEqual(pair.team.nunique(), 2)
        self.assertEqual(pair.innings_number.nunique(), 2)
        self.assertIn("Quetta Gladiators", report)
        self.assertEqual(tables["W02"].loc[tables["W02"].review_identity, "player_label"].nunique(), 2)
        export = encode(tables, markers, quality)
        self.assertEqual(len(json.loads(export["manifest.json"])["files"]), 13)
        with TemporaryDirectory() as tmp:
            folder = Path(tmp) / "v1"
            publish(folder, export, True)
            publish(folder, encode(tables, markers, quality), False)
            for key, table in {**tables, "dash_evidence": markers}.items():
                pd.testing.assert_frame_equal(table, load_table(key, folder), check_exact=False, rtol=0, atol=1e-12)
