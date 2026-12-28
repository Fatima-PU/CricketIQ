"""Evidence for team pairs and distributions within one named list."""
from collections import Counter, defaultdict

from backend.analytics import leaderboard, score_spread
from backend.filters import COMBINED, Filters, checked_table, select_rows
from backend.metrics import count

# Fixed count bands start at zero. The last band includes the highest observed count.
BANDS = {"B02": ("bat_runs", 500), "B03": ("bat_sixes", 15),
         "W02": ("bowl_wickets", 15), "F01": ("field_catches", 6),
         "F02": ("keeper_dismissals", 12)}
PERFORMANCE = {"B02": ("B01", "runs"), "B03": ("B04", "runs"), "W02": ("W01", "wickets")}


def outcomes(tables, where):
    """Deduplicate perspectives. Missing or conflicting markers have no assigned winner."""
    rows = select_rows(tables, COMBINED, where, fixtures=True)
    votes = defaultdict(set)
    for r in rows.itertuples():
        marker = str(r.result)
        if marker == "tied":
            key = "tied"
        elif marker in ("won", "lost"):
            winner = r.team if marker == "won" else r.opponent
            key = "team_wins" if winner == where.team else "opponent_wins"
        else:
            key = "unresolved"
        votes[r.fixture_key].add(key)
    totals = Counter(next(iter(v)) if len(v) == 1 else "unresolved" for v in votes.values())
    return {k: totals[k] for k in ("team_wins", "opponent_wins", "tied", "unresolved")}


def distribution(tables, source, row_id):
    """Describe span totals without pooling overlapping lists or imputing missing values."""
    metric, width = BANDS[source]
    ranked = leaderboard(tables, source, metric)
    counts = Counter()
    chosen = None
    for entry in ranked["entries"]:
        bucket = count(entry["value"]) // width
        counts[bucket] += 1
        if entry["source_row"] == row_id:
            chosen = bucket
    bins = [dict(low=i * width, high=(i + 1) * width - 1, frequency=counts[i], selected=i == chosen)
            for i in range(max(counts, default=-1) + 1)]
    return dict(metric_id=metric, unit=ranked["unit"], total=ranked["rows"],
                usable=ranked["eligible"], bins=bins)


def listed_examples(tables, source, row):
    """A separate exact-label lookup, never an identity link or a career series."""
    if source not in PERFORMANCE:
        return None
    code, field = PERFORMANCE[source]
    label = row.get("player_display")
    result = dict(source=code, unit=field, points=[], median_runs=None, iqr_runs=None, reason=None)
    if not label or row["review_identity"] or code not in tables:
        return dict(result, reason="identity_review" if row["review_identity"] else "no_records")
    spans = checked_table(tables, source)
    where = Filters(player=label)
    selected = select_rows(tables, code, where)
    if spans.player_display.eq(label).sum() != 1 or selected.review_identity.any():
        return dict(result, reason="identity_review")
    if selected.empty:
        return dict(result, reason="no_records")
    for item in selected.sort_values(["match_date", "source_row"]).to_dict("records"):
        result["points"].append(dict(source_row=int(item["source_row"]), day=item["match_date"].date(),
                                     venue=item["ground"], value=count(item[field])))
    if field == "runs":
        spread = score_spread(tables, code, where)
        for name in ("median_runs", "iqr_runs", "reason"):
            result[name] = spread[name]
    return result
