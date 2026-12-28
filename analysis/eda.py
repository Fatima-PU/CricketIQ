"""Create or verify ten analytical PNGs, a Markdown report and a verification record."""
import argparse
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from platform import system

import matplotlib as mpl
import numpy as np
import seaborn as sns

from analysis.check_plotting import render_png
from analysis.eda_charts import CHARTS
from analysis.eda_report import report
from analysis.eda_stats import study
from scripts.setup_dataset import ROOT, plain_path, require

REPORTS = ROOT / "reports"
RECORD = "eda_manifest.json"


def digest(data):
    return sha256(data).hexdigest()


def inputs(s):
    """Hash the plotted values at higher precision than the displayed statistics."""
    frames = ("annual", "wins", "corr", "venues", "batting", "averages", "bowling", "repeated")
    values = {}
    for name in frames:
        frame = getattr(s, name)
        values[name] = [list(frame.columns), list(frame.index), [
            [None if x is None else round(float(x), 9) if isinstance(x, (float, np.floating))
             and np.isfinite(x) else str(x) for x in row]
            for row in frame.itertuples(index=False, name=None)]]
    values["totals"] = {code: arr.tolist() for code, arr in s.totals.items()}
    return digest(json.dumps(values, sort_keys=True, default=str).encode())


def render(s):
    files = {"eda.md": report(s).encode("utf-8")}
    with mpl.rc_context({"font.family": "DejaVu Sans", "font.size": 10,
                         "axes.grid": False, "savefig.bbox": None}):
        for name, make in CHARTS.items():
            fig = make(s)
            try:
                files[f"figures/{name}.png"] = render_png(fig)
            finally:
                fig.clear()
    return files


def record(s, files):
    sources = ("eda_stats.py", "eda_charts.py", "eda_report.py", "eda.py", "check_plotting.py")
    return dict(data_version="v1", inputs_sha256=inputs(s),
                analysis_sha256={name: digest(Path(__file__).with_name(name).read_text(
                    encoding="utf-8-sig").encode()) for name in sources},
                renderer=dict(system=system(), matplotlib=mpl.__version__, seaborn=sns.__version__,
                              freetype=mpl.ft2font.__freetype_version__),
                sha256={name: digest(blob) for name, blob in files.items()})


def save(folder, files, meta, write):
    """Check every conflict before creating any file. Never overwrite an existing output."""
    plain_path(folder)
    plain_path(folder / "figures")
    target = folder / RECORD
    plain_path(target)
    same = True
    if target.exists():
        prior = json.loads(target.read_text(encoding="utf-8-sig"))
        for field in ("data_version", "inputs_sha256", "analysis_sha256"):
            require(prior[field] == meta[field], f"Changed analysis or data ({field}). Review outputs.")
        require(set(prior["sha256"]) == set(files), "Different EDA file list")
        same = prior["renderer"] == meta["renderer"]
        if same:
            require(prior == meta, "Rebuilt outputs differ. Check the plotting environment.")
        meta = prior

    missing = {}
    for name, blob in files.items():
        path = folder / name
        plain_path(path)
        if path.exists():
            old = path.read_bytes()
            if name.endswith(".md"):
                old = old.replace(b"\r\n", b"\n")
            require(digest(old) == meta["sha256"][name], f"Conflicting output preserved at {name}")
            if same or name.endswith(".md"):
                require(old == blob, f"Regenerated output differs at {name}")
            else:
                pixels = mpl.image.imread(BytesIO(old), format="png")
                require(np.ptp(pixels[:, :, :3]) > .1, f"Invalid stored PNG at {name}")
        else:
            require(write, f"Missing {name}. Run with --write first.")
            require(digest(blob) == meta["sha256"][name], f"Restore {name} from the original renderer.")
            missing[path] = blob
    if not target.exists():
        require(write, "Missing EDA verification record. Run with --write first.")
        missing[target] = (json.dumps(meta, indent=2, sort_keys=True) + "\n").encode()
    for path, blob in missing.items():
        path.parent.mkdir(exist_ok=True)
        with path.open("xb") as stream:
            stream.write(blob)
    return len(missing), same


def run(write=False):
    s = study()
    files = render(s)
    count, same = save(REPORTS, files, record(s, files), write)
    print(f"PASS: {len(CHARTS)} figures | reports/eda.md | reports/{RECORD} | {count} created")
    print("PASS: all outputs match this renderer." if same else
          "PASS: inputs, analysis sources, report and saved hashes match. Different renderer, pixels not compared.")
    print(f"PASS: raw pair counts agree | {s.annual['keys'].sum()} candidates | "
          f"{s.venues['count'].sum()} scores with explicit wickets | T01 reference {s.checks['reference']:.2f}")
    print("REVIEW: calendar years only, no toss choices, incomplete scores and conflicting Quetta wins.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--write", action="store_true", help="Create missing outputs only")
    mode.add_argument("--check", action="store_true", help="Rebuild in memory and verify the saved files")
    try:
        run(parser.parse_args().write)
    except (AssertionError, KeyError, OSError, ValueError) as exc:
        parser.exit(1, f"STOPPED: {exc}\n")
