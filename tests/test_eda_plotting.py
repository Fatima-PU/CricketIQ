"""Plotting checks for the shared run-rate example and local preview handling."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import numpy as np
from matplotlib.figure import Figure

from analysis.check_plotting import reference_data, reference_figure, render_png, save_preview
from analysis.clean_dataset import OUT


class TestPlotOutput(unittest.TestCase):
    def test_empty_figure_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "Empty"):
            render_png(Figure(figsize=(1, 1), facecolor="white"))

    def test_preview_never_replaces_local_work(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "generated" / "example.png"
            self.assertTrue(save_preview(path, b"first"))
            self.assertFalse(save_preview(path, b"first"))
            with self.assertRaisesRegex(ValueError, "preserved"):
                save_preview(path, b"second")
            self.assertEqual(path.read_bytes(), b"first")


@unittest.skipUnless((OUT / "manifest.json").is_file(), "Requires the local v1 build")
class TestReferenceChart(unittest.TestCase):
    def test_rates_match_independent_ball_counts(self):
        rows, result = reference_data()
        self.assertEqual(rows.source_row.tolist(), [32, 5, 1])
        np.testing.assert_allclose(rows.rate, [6 * 205 / 120, 6 * 244 / 115, 6 * 262 / 120])
        self.assertAlmostEqual(result["value"], 6 * 711 / 355)
        self.assertNotAlmostEqual(result["value"], float(rows.rate.mean()))

    def test_reference_marker_and_bars(self):
        rows, result = reference_data()
        fig = reference_figure(rows, result)
        self.addCleanup(fig.clear)
        ax = fig.axes[0]
        np.testing.assert_allclose([bar.get_width() for bar in ax.patches], rows.rate)
        np.testing.assert_allclose(ax.lines[0].get_xdata(), [result["value"]] * 2)
        self.assertEqual(ax.get_xlabel(), "Runs per over")
        self.assertIn("Combined 12.02", [item.get_text() for item in ax.texts])
        self.assertTrue(render_png(fig).startswith(b"\x89PNG"))
