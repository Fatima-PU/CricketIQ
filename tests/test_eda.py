"""Check selection, independent calculations, chart values and non-destructive output."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import numpy as np

from analysis.clean_dataset import OUT
from analysis.eda import CHARTS, digest, inputs, report, save, study
from analysis.eda_stats import describe_scores


class TestMethods(unittest.TestCase):
    def test_quartiles_retain_outliers(self):
        stats = describe_scores(np.array([70, 72, 75, 80, 140]))
        self.assertEqual((stats["n"], stats["iqr"], stats["flags"], stats["high"]), (5, 8, 1, 140))

    def test_conflict_prevents_partial_writes(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            files = {"eda.md": b"text", "figures/new.png": b"new", "figures/existing.png": b"old"}
            meta = {"sha256": {k: digest(v) for k, v in files.items()}}
            existing = root / "figures/existing.png"
            existing.parent.mkdir()
            existing.write_bytes(b"My work")
            with self.assertRaisesRegex(ValueError, "preserved"):
                save(root, files, meta, True)
            self.assertEqual(existing.read_bytes(), b"My work")
            self.assertFalse((root / "figures/new.png").exists())
            self.assertFalse((root / "eda.md").exists())

    def test_check_never_writes_and_crlf_is_portable(self):
        files = {"eda.md": b"sample\n"}
        data = dict(data_version="v1", inputs_sha256="a", analysis_sha256={}, renderer={},
                    sha256={"eda.md": digest(files["eda.md"])})
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            with self.assertRaisesRegex(ValueError, "Missing"):
                save(root, files, data, False)
            self.assertEqual(list(root.iterdir()), [])
            self.assertEqual(save(root, files, data, True), (2, True))
            (root / "eda.md").write_bytes(b"sample\r\n")
            self.assertEqual(save(root, files, data, False), (0, True))
            with self.assertRaisesRegex(ValueError, "Changed"):
                save(root, files, dict(data, inputs_sha256="other"), True)


@unittest.skipUnless((OUT / "manifest.json").is_file(), "Requires a verified v1 build")
class TestEda(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.s = study()

    def test_one_or_two_innings(self):
        a = self.s.annual
        self.assertEqual((a.single.sum(), a.paired.sum(), a["keys"].sum()), (138, 81, 219))
        np.testing.assert_array_equal(a.single + 2 * a.paired, a.T01_n + a.T02_n)

    def test_decision_denominators(self):
        teams = self.s.wins.set_index("label")
        first = teams.loc["Multan Sultans"]
        self.assertEqual((first.numerator, first.denominator), (45, 77))
        self.assertAlmostEqual(first.value, 4500 / 77)
        self.assertEqual(teams.loc["Islamabad United", "numerator"], 55 + 1)
        self.assertEqual((self.s.checks["quetta"], self.s.checks["timeline"]), (44, 43))

    def test_rank_correlation_uses_one_sample(self):
        c = self.s.corr
        self.assertEqual(len(self.s.batting), 135)
        np.testing.assert_allclose(np.diag(c), np.ones(5))
        np.testing.assert_allclose(c, c.T)
        self.assertAlmostEqual(c.at["Balls faced", "Runs"], .9831, places=4)
        self.assertAlmostEqual(c.at["Runs", "Strike rate"], .3415, places=4)

    def test_selected_scores_kept_apart(self):
        high, low = self.s.spread["T01"], self.s.spread["T02"]
        self.assertEqual((high["low"], low["high"]), (190, 164))
        self.assertEqual((high["iqr"], low["iqr"]), (11.5, 27.25))
        self.assertEqual((high["flags"], low["flags"]), (15, 5))

    def test_year_gap_and_reference(self):
        annual = self.s.annual.set_index("year")
        self.assertTrue(np.isnan(annual.at[2018, "T01"]))
        self.assertEqual(annual.at[2018, "T01_n"], 0)
        self.assertEqual(annual.at[2023, "T01_n"], 27)
        self.assertAlmostEqual(self.s.checks["reference"], (262 + 244 + 205) * 6 / (120 + 115 + 120))
        self.assertEqual(round(annual.at[2023, "T01"], 2), 10.77)

    def test_unknown_wickets_do_not_become_zero(self):
        v = self.s.venues
        self.assertEqual((v["count"].sum(), v["size"].sum()), (228, 300))
        self.assertEqual(self.s.checks["unknown"], {"T01": 2, "T02": 70})
        self.assertEqual((v.at["Multan", "count"], v.at["Multan", "mean"]), (6, 4.5))

    def test_strike_rate_and_volume(self):
        bat = self.s.batting
        self.assertTrue(bat.denominator.ge(100).all())
        self.assertAlmostEqual(bat.value.max(), 100 * 605 / 337)
        self.assertEqual(bat.numerator.max(), 3504)
        self.assertNotEqual(bat.value.idxmax(), bat.numerator.idxmax())

    def test_average_exclusions(self):
        b = self.s.averages
        self.assertEqual((len(b), b.attrs["below_minimum"], b.attrs["unavailable"]), (89, 37, 24))
        self.assertTrue(b.denominator.ge(10).all())
        self.assertAlmostEqual(b.iloc[0].value, 747 / 14)

    def test_bowling_labels_are_distinct(self):
        b = self.s.bowling
        self.assertEqual(len(b), 100)
        self.assertAlmostEqual(b.value.min(), 681 * 6 / 666)
        irfan = b[b.player_display.eq("Mohammad Irfan")]
        self.assertEqual(irfan.label.nunique(), 2)
        self.assertEqual(sorted(irfan.wickets), [22, 45])

    def test_high_score_ranges(self):
        d = self.s.repeated.set_index("name")
        self.assertEqual((len(d), d.n.sum()), (11, 53))
        self.assertEqual(d.at["Babar Azam", "iqr"], 90 - 78)
        self.assertEqual(d.at["Mohammad Rizwan", "n"], 5)

    def test_all_figures_linked_once(self):
        md = report(self.s)
        self.assertEqual(len(CHARTS), 10)
        for name in CHARTS:
            self.assertEqual(md.count(f"figures/{name}.png"), 1)
        for marker in ("**Method.**", "**Finding.**", "**Limit.**"):
            self.assertEqual(md.count(marker), 10)
        self.assertIn("12.02 runs per over", md)

    def test_each_chart_has_a_distinct_title_and_source(self):
        seen = set()
        before = inputs(self.s)
        for name, make in CHARTS.items():
            fig = make(self.s)
            try:
                self.assertTrue(any("Kaggle" in t.get_text() for t in fig.texts), name)
                seen.add(max(fig.texts, key=lambda t: t.get_fontsize()).get_text())
                ax = fig.axes[0]
                if name.startswith("05"):
                    np.testing.assert_allclose(ax.lines[0].get_ydata(), self.s.annual.T01, equal_nan=True)
                if name.startswith("02"):
                    np.testing.assert_allclose([p.get_width() for p in ax.patches], self.s.wins.value)
                if name.startswith("07"):
                    self.assertEqual(len(ax.collections[0].get_offsets()), 135)
            finally:
                fig.clear()
        self.assertEqual(len(seen), 10)
        self.assertEqual(inputs(self.s), before)

    def test_value_change_alters_signature(self):
        other = deepcopy(self.s)
        other.annual.loc[0, "paired"] += 1
        self.assertNotEqual(inputs(self.s), inputs(other))
