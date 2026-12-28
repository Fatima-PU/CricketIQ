"""Step 03.3. Parse one source record at a time and keep its table and row number."""
from collections import defaultdict
import math
import re

import pandas as pd

from analysis.audit_relationships import balls, day
from analysis.cleaning_rules import CLUBS, FIELDS, SHORT, ZERO_CANDIDATES, dash_reason
from scripts.setup_dataset import require

MARKER_TYPES = dict(source_table="string", source_row="Int64", source_header="string",
                    clean_field="string", token="string", reason="string", zero_candidate="boolean")
EXTRA_TYPES = {
    **dict.fromkeys(("runs", "highest_runs", "start_year", "end_year", "legal_balls", "team_runs",
                     "wickets_lost", "best_wickets", "best_runs_conceded", "step_number",
                     "max_dismissals", "catches_at_max", "stumpings_at_max"), "Int64"),
    **dict.fromkeys(("star_present", "high_score_star_present", "review_identity"), "boolean"),
    **dict.fromkeys(("team", "opponent", "fixture_key", "player_display", "franchise_codes"), "string"),
}


def parts(pattern, value):
    match = re.fullmatch(pattern, value)
    require(match is not None, f"Unexpected notation {value!r}")
    return match.groups()


def batting_score(token):
    runs, star = parts(r"([0-9]+)(\*?)", token)
    return int(runs), bool(star)


def team_score(token):
    runs, wickets = parts(r"([0-9]+)(?:/([0-9]|10))?", token)
    return int(runs), int(wickets) if wickets is not None else None


def player_parts(label):
    """Keep the full label as evidence. Only the final franchise suffix is split."""
    match = re.fullmatch(r"(.+) \(([A-Z]{2}(?:/[A-Z]{2})*)\)", label)
    return match.groups() if match else (label, None)


def ambiguous_names(frames):
    labels = defaultdict(set)
    for frame in frames.values():
        if "Player" in frame:
            for full in frame["Player"]:
                name, suffix = player_parts(full)
                if suffix:
                    labels[name].add(suffix)
    return {name for name, variants in labels.items() if len(variants) > 1}


def scalar(token, kind):
    require(isinstance(token, str) and token and token.strip() == token, "Blank or untrimmed token")
    if kind == "date":
        return day(token)
    if kind == "Int64":
        parts(r"[0-9]+", token)
        return int(token)
    if kind == "Float64":
        parts(r"[0-9]+(?:\.[0-9]+)?", token)
        value = float(token)
        require(math.isfinite(value), "Non-finite rate")
        return value
    require(kind == "string", "Unsupported type")
    return token


def enrich(row, ambiguous):
    if "player_label" in row:
        name, codes = player_parts(row["player_label"])
        row.update(player_display=name, franchise_codes=codes, review_identity=name in ambiguous)
    if "span" in row:
        first, last = parts(r"([0-9]{4})-([0-9]{4})", row["span"])
        require(0 < int(first) <= int(last), "Invalid span")
        row.update(start_year=int(first), end_year=int(last))
    if "runs_text" in row:
        row["runs"], row["star_present"] = batting_score(row["runs_text"])
    if "high_score_text" in row:
        row["highest_runs"], row["high_score_star_present"] = batting_score(row["high_score_text"])
    if "score_text" in row:
        row["team_runs"], row["wickets_lost"] = team_score(row["score_text"])
        require(row["result"] in ("won", "lost", "tied"), "Unexpected team result")
    if "overs_text" in row:
        row["legal_balls"] = balls(row["overs_text"])
        require(row["legal_balls"] > 0, "Non-positive bowling exposure")
        if "balls_bowled" in row:
            require(row["balls_bowled"] == row["legal_balls"], "Bowling ball count differs")
    if "best_figures" in row:
        w, runs = parts(r"([0-9]|10)/([0-9]+)", row["best_figures"])
        row.update(best_wickets=int(w), best_runs_conceded=int(runs))
    if "max_dismissals_text" in row:
        text = row["max_dismissals_text"]
        total = ct = st = None
        if text is not None:
            total, ct, st = map(int, parts(r"(\d+) \((\d+)ct (\d+)st\)", text))
            require(total == ct + st, "Inconsistent maximum keeper dismissals")
        row.update(max_dismissals=total, catches_at_max=ct, stumpings_at_max=st)
    if "step_label" in row:
        row["step_number"] = int(parts(r"Match # ([1-9]\d*)", row["step_label"])[0])
    if "innings_number" in row:
        require(row["innings_number"] in (1, 2), "Unexpected innings number")
    if "match_date" in row:
        require(row["opponent_label"].startswith("v "), "Review opponent prefix")
        team = SHORT.get(row["team_label"])
        other = SHORT.get(row["opponent_label"][2:])
        require(team and other and team != other, "Unknown or repeated team")
        require("|" not in row["ground"], "Ambiguous ground delimiter")
        key = "|".join([row["match_date"], row["ground"], *sorted((team, other))])
        row.update(team=team, opponent=other, fixture_key=key)
    elif "team_label" in row:
        require(row["team_label"] in CLUBS, "Unknown team summary label")
        row["team"] = row["team_label"]


def typed(records, types):
    # Use explicit nullable types even when an entire field is missing.
    frame = pd.DataFrame.from_records(records, columns=list(types))
    for name, dtype in types.items():
        if dtype == "date":
            frame[name] = pd.to_datetime(frame[name], format="%Y-%m-%d", errors="raise").astype("datetime64[ns]")
        else:
            frame[name] = frame[name].astype(dtype)
    return frame


def clean_table(code, source, ambiguous=()):
    """Keep all rows. Invalid values stop the batch instead of becoming unreported nulls."""
    fields = FIELDS[code]
    require(list(source.columns) == list(fields) and len(source), f"{code}: check columns or empty table")
    records, markers = [], []
    for number, original in enumerate(source.to_dict("records"), 1):
        row = {"source_table": code, "source_row": number}
        try:
            for field, spec in fields.items():
                token = original[field]
                if token == "-":
                    reason = dash_reason(code, field, original)
                    markers.append(dict(source_table=code, source_row=number, source_header=field,
                                        clean_field=spec.name, token=token, reason=reason,
                                        zero_candidate=reason in ZERO_CANDIDATES))
                    value = None
                else:
                    value = scalar(token, spec.dtype)
                row[spec.name] = value
            enrich(row, ambiguous)
        except (TypeError, ValueError, OverflowError) as exc:
            raise ValueError(f"{code} data row {number}: {exc}") from exc
        records.append(row)
    kinds = {"source_table": "string", "source_row": "Int64", **{s.name: s.dtype for s in fields.values()}}
    for name in records[0]:
        if name not in kinds:
            kinds[name] = EXTRA_TYPES[name]
    frame = typed(records, kinds)
    require(len(frame) == len(source), "Row count changed")
    for field, spec in fields.items():
        expected = source[field].eq("-").tolist()
        require(frame[spec.name].isna().tolist() == expected, f"Null mismatch in {code}.{field}")
    return frame, markers
