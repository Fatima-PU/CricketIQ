"""Verify non-interactive plotting against the Step 04 reference. No external data."""
import argparse
from io import BytesIO
from math import isclose
from pathlib import Path

import matplotlib
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure
from matplotlib import image as mpimg, patheffects
import numpy as np
import seaborn as sns

from analysis.check_metrics import REFERENCE, verify_reference
from analysis.clean_dataset import load_table
from backend.filters import select_rows
from backend.metrics import calculate
from scripts.setup_dataset import RAW, ROOT, check_files, load_manifest, plain_path, require

PREVIEW = ROOT / "reports" / "generated" / "eda_preview.png"
INK, MUTED, TEAL, MARK = "#102e44", "#466179", "#087968", "#a64b19"


def reference_data():
    source = load_manifest()
    check_files(RAW, source["files"])
    tables = {"T01": load_table("T01")}
    combined = verify_reference(tables, source)
    rows = select_rows(tables, "T01", REFERENCE).sort_values("match_date")
    rates = [calculate("team_run_rate", [row])["value"] for row in rows.to_dict("records")]
    require(all(value is not None for value in rates), "Missing rate in the selected innings")
    return rows.assign(rate=rates), combined


def reference_figure(rows, combined):
    """Draw the three innings without pooling, smoothing or predicting later play."""
    with sns.axes_style("whitegrid"), matplotlib.rc_context({"font.family": "DejaVu Sans"}):
        fig = Figure(figsize=(11, 5.6), dpi=140, facecolor="white")
        FigureCanvasAgg(fig)
        fig.text(.045, .91, "CRICKETIQ    /    PSL    /    HIGHEST TOTALS", color=TEAL,
                 weight="bold", fontsize=10)
        fig.text(.045, .807, "Multan Sultans’ scoring rate in Rawalpindi", color=INK, weight="bold", fontsize=23)
        fig.text(.045, .742, f"March 2023   ·   {len(rows)} selected innings   ·   "
                 f"{combined['numerator']} runs from {combined['denominator']} legal balls",
                 fontsize=12, color=MUTED)
        ax = fig.add_axes([.265, .264, .545, .355])
        pos = np.arange(len(rows))
        colors = sns.color_palette([TEAL], n_colors=len(rows))
        bars = ax.barh(pos, rows.rate.to_numpy(dtype=float), height=.52, color=colors, edgecolor="none")
        ax.set(xlim=(0, 15), ylim=(len(rows) - .5, -.5), xticks=range(0, 16, 3), yticks=[])
        ax.set_axisbelow(True)
        ax.grid(axis="x", linewidth=.7, color="#dce6eb")
        ax.tick_params(axis="x", length=0, pad=7, labelsize=10, colors=MUTED)
        ax.set_xlabel("Runs per over", fontsize=11, color=INK, labelpad=8)
        sns.despine(ax=ax, left=True, bottom=True)
        rate = combined["value"]
        ax.axvline(rate, color=MARK, linestyle=(0, (3, 3)), linewidth=1.8, zorder=4,
                   path_effects=[patheffects.withStroke(linewidth=3.1, foreground="white")])
        ax.text(rate, 1.055, f"Combined {rate:.2f}", transform=ax.get_xaxis_transform(),
                color=MARK, ha="center", va="bottom", weight="bold", fontsize=10)
        fig.text(.045, .642, "OPPONENT", color=MUTED, weight="bold", fontsize=9)
        fig.text(.862, .642, "RUNS", ha="center", color=MUTED, weight="bold", fontsize=9)
        fig.text(.935, .642, "BALLS", ha="center", color=MUTED, weight="bold", fontsize=9)
        for idx, row in enumerate(rows.itertuples()):
            y = .619 - (idx + .5) * .355 / len(rows)
            fig.text(.045, y+.011, row.opponent, color=INK, fontsize=11, weight="bold")
            fig.text(.045, y-.029, f"{row.match_date.day} March", color=MUTED, fontsize=10)
            ax.text(row.rate + .20, idx, f"{row.rate:.2f}", color=INK, va="center",
                    fontsize=11, weight="bold")
            fig.text(.862, y, str(row.team_runs), ha="center", va="center", color=INK, fontsize=12)
            fig.text(.935, y, str(row.legal_balls), ha="center", va="center", color=INK, fontsize=12)
            require(isclose(bars[idx].get_width(), row.rate), "Plotted rate differs from the query")
        fig.text(.045, .078, "The combined rate weights each innings by legal balls faced.",
                 color=INK, fontsize=10.5, weight="bold")
        fig.text(.045, .033, "Source  ·  Muhammad Khalid, Pakistan Super League Datasets (Kaggle), "
                 "T01  ·  Selected high scores only. Season coverage is incomplete.", color=MUTED, fontsize=9)
    return fig


def render_png(fig):
    """Produce a PNG in memory and verify that its decoded pixels are not blank."""
    buffer = BytesIO()
    fig.savefig(buffer, format="png", dpi=fig.dpi, facecolor="white")
    data = buffer.getvalue()
    pixels = mpimg.imread(BytesIO(data), format="png")
    require(data.startswith(b"\x89PNG\r\n\x1a\n") and np.ptp(pixels[:, :, :3]) > .1,
            "Empty or unreadable plot")
    return data


def save_preview(path: Path, data: bytes):
    for location in (path.parent.parent, path.parent, path):
        plain_path(location)
    path.parent.mkdir(exist_ok=True)
    if path.exists():
        require(path.is_file() and path.read_bytes() == data,
                f"Different preview preserved at {path}. Review it before retrying.")
        return False
    with path.open("xb") as stream:
        stream.write(data)
    return True


def run(write=False):
    rows, combined = reference_data()
    fig = reference_figure(rows, combined)
    try:
        data = render_png(fig)
    finally:
        fig.clear()
    if write:
        created = save_preview(PREVIEW, data)
        print("Created" if created else "Verified", PREVIEW.relative_to(ROOT).as_posix())
    print(f"PASS: Matplotlib {matplotlib.__version__} | Seaborn {sns.__version__} | PNG decoded")
    print(f"PASS: T01 | {len(rows)} selected innings | {combined['value']:.2f} runs per over")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true", help="Render in memory only (default)")
    mode.add_argument("--preview", action="store_true", help="Save a local, ignored PNG")
    try:
        run(parser.parse_args().preview)
    except (OSError, KeyError, ValueError) as exc:
        parser.exit(1, f"STOPPED: {exc}\n")
