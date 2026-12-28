"""Check the grain of each clean table and reconcile the selected lists without pooling them."""
import pandas as pd

from analysis.cleaning_rules import CITY, FIELDS
from scripts.setup_dataset import require

BAT_KEY = ["fixture_key", "team", "player_label"]
CAREER_KEY = ["player_label", "span"]
TOTAL_KEY = ["fixture_key", "team", "innings_number"]
KEYS = {
    "B01": BAT_KEY, "B04": BAT_KEY, "W01": BAT_KEY + ["innings_number"],
    **{c: CAREER_KEY for c in ("B02", "B03", "W02", "F01", "F02")},
    "T01": TOTAL_KEY, "T02": TOTAL_KEY, "T03": ["team", "span"], "L01": ["step_number"],
}


def unique(frame, columns, context):
    require(not frame[columns].isna().any().any(), f"{context}: incomplete key")
    require(not frame.duplicated(columns).any(), f"{context}: duplicate candidate key. Review before joining.")


def match_count(left, right, keys, cardinality):
    """Only validate keys. Never aggregate a joined frame as a source table."""
    for frame in (left, right):
        require(not frame[keys].isna().any().any(), "A join key is missing")
    linked = left[keys].merge(right[keys], how="left", on=keys, validate=cardinality, indicator=True)
    require(len(linked) == len(left), "Join increased the number of rows")
    return int(linked["_merge"].eq("both").sum())


def reconcile(tables, rel):
    for code, table in tables.items():
        unique(table, ["source_table", "source_row"], code)
        unique(table, KEYS[code], code)
    innings = pd.concat([tables["T01"], tables["T02"]], ignore_index=True)
    unique(innings, ["fixture_key", "team"], "batting side")
    unique(innings, ["fixture_key", "innings_number"], "innings order")
    sizes = innings.groupby("fixture_key").size()
    fixture = rel["fixtures"]
    require(len(sizes) == fixture["team_keys"] and sizes.max() <= 2, "Fixture grouping differs")
    require(int(sizes.eq(2).sum()) == fixture["two_innings"], "Pair count differs")
    links = {}
    for code in ("B01", "B04", "W01"):
        performers = tables[code]
        keys = ["fixture_key", "team"]
        if code == "W01":
            performers = performers.assign(team=performers["opponent"])
            keys = TOTAL_KEY
        count = match_count(performers, innings, keys, "many_to_one")
        require(count == fixture["performance_links"][code]["one_target"], f"{code}: link count differs")
        links[code] = count

    bat = match_count(tables["B01"], tables["B04"], BAT_KEY, "one_to_one")
    require(bat == rel["batting"]["unique_pairs"], "Batting overlap differs")
    careers = match_count(tables["B02"], tables["B03"], CAREER_KEY, "one_to_one")
    require(careers == rel["players"]["batting_shared_rows"], "Review career overlap")
    # Nulls can be equal here only because both source literals were independently verified.
    shared = [field.name for field in FIELDS["B02"].values() if field.name not in CAREER_KEY]
    left, right = (tables[k].set_index(CAREER_KEY)[shared] for k in ("B02", "B03"))
    require(left.loc[right.index].equals(right), "Shared batting career values differ")

    summary, timeline = tables["T03"].set_index("team"), tables["L01"]
    require(timeline["step_number"].tolist() == list(range(1, len(timeline) + 1)), "Timeline order differs")
    latest = timeline.iloc[-1]
    differences = []
    for city, club in CITY.items():
        value = int(summary.loc[club, "wins"] + summary.loc[club, "tie_break_wins"])
        last = int(latest[city.lower() + "_wins"])
        if value != last:
            differences.append((club, value, last))
    known = [(t["team"], t["summary"], t["timeline"]) for t in rel["teams"]["comparisons"] if t["difference"]]
    require(sorted(differences) == sorted(known), "Unexpected team discrepancy")
    return dict(links=links, batting=bat, careers=careers, fixtures=len(sizes),
                paired=int(sizes.eq(2).sum()), single=int(sizes.eq(1).sum()),
                bare=int(innings["wickets_lost"].isna().sum()), differences=differences)


def render(quality, tables, markers, stats):
    total = sum(len(table) for table in tables.values())
    counts = markers["reason"].value_counts().to_dict()
    affected = len(markers.drop_duplicates(["source_table", "source_row"]))
    possible = int(markers["zero_candidate"].sum())
    lines = [
        "# CricketIQ cleaning and reconciliation", "",
        "Step 03.3 · [Assigned source](../docs/DATA_SOURCE.md) · "
        "[Field definitions](../docs/DATA_DICTIONARY.md) · [Input audit](data_audit.md)", "",
        f"All {total:,} source records remain in {len(tables)} separate tables. "
        "No rows were dropped or filled with an inferred value. Counts mix different units of observation. "
        "Use the named table and its coverage when reporting a result.", "",
        "## Source and output counts", "",
        "The last column lists the unique candidate key checked inside each table. "
        "The archive hash, source table and one-based data row provide a separate provenance key.", "",
        "| Table | In | Out | Excluded | Dash cells | Unique candidate key |",
        "| --- | ---: | ---: | ---: | ---: | --- |",
    ]
    for table in quality["tables"]:
        code = table["id"]
        rows = len(tables[code])
        nulls = int(markers["source_table"].eq(code).sum())
        lines.append(f"| {code} | {table['rows']} | {rows} | {table['rows']-rows} | {nulls} | "
                     f"{', '.join(KEYS[code])} |")
    dates = pd.concat([df.match_date for df in tables.values() if "match_date" in df])
    overs = sum(len(df) for df in tables.values() if "legal_balls" in df)
    spans = sum(len(df) for df in tables.values() if "span" in df)
    stars = sum(int(df.star_present.sum()) for df in tables.values() if "star_present" in df)
    ambiguous = sum(int(df.review_identity.sum()) for df in tables.values() if "review_identity" in df)
    lines += [
        "", "## Changes and exceptions", "",
        f"- Converted {len(dates)} dates to ISO format from {dates.min():%Y-%m-%d} to {dates.max():%Y-%m-%d}. "
        f"Resolved team and opponent labels on those records. Split {spans} spans into start and end years. "
        "These years do not identify a complete season.",
        f"- Stored {len(markers)} dashes on {affected} source rows as nulls with one evidence entry per cell. "
        f"{counts['minutes']} durations were unreported and {counts['unresolved']} other cells remain unresolved. "
        f"{possible} possible zeros remain null ({counts['high_score']} score bounds, "
        f"{counts['best_figures']} bowling bounds and {counts['keeper']} keeper balances). "
        "Literal numeric zeros remain zero. Missing measurements must be excluded from rate denominators.",
        f"- Converted {overs} cricket over strings into legal balls. Preserved {stars} visible stars in the "
        f"two batting innings lists. Left unreported wickets null in {stats['bare']} bare team scores.",
        f"- Flagged {ambiguous} rows whose display name has multiple franchise histories. "
        "Full labels remain separate. A false flag does not prove identity.",
        "- The assigned snapshot passed parsing and key checks. Invalid dates, malformed counts, invalid "
        "overs, unexplained markers and non-unique keys stop publication of a new output directory. "
        "Resolve a failure at its source before rerunning.", "",
        "## Cross-table checks", "",
        f"The team lists contain {stats['fixtures']} candidate fixture keys, with {stats['single']} single "
        f"and {stats['paired']} paired perspectives. The two Rawalpindi scores on 11 March 2023 "
        "share one provisional key and retain separate innings. The archive has no authoritative fixture ID.", "",
        "| Left list | Right list | Cardinality | Matched left | Unmatched left |",
        "| --- | --- | --- | ---: | ---: |",
    ]
    for code, count in stats["links"].items():
        lines.append(f"| {code} | T01 + T02 | many to one | {count} | {len(tables[code])-count} |")
    for a, b, key in (("B01", "B04", "batting"), ("B02", "B03", "careers")):
        n = stats[key]
        lines.append(f"| {a} | {b} | one to one | {n} | {len(tables[a])-n} |")
    lines += [
        "", "The batting side identifies the expected team total. For W01, use the opponent and innings number. "
        "A missing link means the relevant total is absent from the selected lists. Keep the performance.",
        "", "The batting rankings overlap. Compare B01 and B04 using player label, batting side and fixture key. "
        "For B02 and B03 use full player label and span. Shared values agree on the common career fields. "
        "Never add the two rankings. No join increased the number of left records.", "",
    ]
    for club, summary, last in stats["differences"]:
        lines.append(f"**Unresolved.** {club} has {summary} wins including tie-breaks in T03 and {last} "
                     "in the final L01 step. Preserve both totals and their sources.")
    lines += [
        "", "These score-selected tables do not support complete season totals or general match forecasting. "
        "No winner labels, model features or predictions were generated.", "",
        "## Reproduction", "",
        "Use `python -m analysis.clean_dataset --write` and then `python -m analysis.clean_dataset --check` "
        "from the project root. The second command rebuilds all expected files in memory and compares "
        "every output byte, the manifest and this report. Keep `data/processed/v1/` local.",
    ]
    return "\n".join(lines) + "\n"
