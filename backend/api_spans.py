"""Team summaries and player span lookups. The list ID is part of every row ID."""
from backend.analytics import VERSION, leaderboard, timeline_wins
from backend.filters import Filters, checked_table, select_rows
from backend.metrics import METRICS, calculate, count

TEAM_SCOPE = "T03 team spans vary. L01 reports cumulative wins by step. Keep the two sources separate."
PLAYER_SCOPE = "One source span per entry. Franchise suffixes do not split the span by team."


class MissingRow(Exception):
    """A valid source received an unknown v1 row ID."""


def context(source, scope, **filters):
    return dict(data_version=VERSION, source=source, scope=scope,
                filters={k: v for k, v in filters.items() if v is not None})


def page(params, items, sort):
    """Slice after ranking or grouping so page boundaries do not change results."""
    start = (params.page - 1) * params.page_size
    return dict(total=len(items), page=params.page, page_size=params.page_size, sort=sort,
                items=items[start:start + params.page_size])


def measures(source, row):
    return [calculate(name, [row]) for name, spec in METRICS.items() if source in spec.sources]


def teams(snapshot, params):
    where = Filters(team=params.team)
    rows = select_rows(snapshot.tables, "T03", where).sort_values(["team", "span"])
    items = []
    for row in rows.to_dict("records"):
        metrics = measures("T03", row)
        wins = next(m["value"] for m in metrics if m["metric_id"] == "decided_wins")
        last = timeline_wins(snapshot.tables, row["team"])
        timeline = {key: last[key] for key in ("source", "step", "unit", "rows", "value", "reason")}
        mismatch = None if wins is None or last["value"] is None else wins != last["value"]
        items.append(dict(team=row["team"], span=row["span"], source_row=row["source_row"],
                          metrics=metrics, losses=count(row["losses"]), no_results=count(row["no_results"]),
                          tie_break_losses=count(row["tie_break_losses"]),
                          timeline_wins=timeline, wins_disagree=mismatch))
    return dict(**context("T03", TEAM_SCOPE, **where.active()), items=items, total=len(items))


def identity(row):
    return dict(source_row=int(row["source_row"]), label=row["player_label"],
                span=row["span"], review_identity=bool(row["review_identity"]))


def player_row(snapshot, source, source_row):
    table = checked_table(snapshot.tables, source)
    match = table.loc[table.source_row.eq(source_row)]
    if match.empty:
        raise MissingRow()
    return match.to_dict("records")[0]


def profile(snapshot, source, source_row):
    row = player_row(snapshot, source, source_row)
    return dict(**identity(row), matches=count(row["matches"]), innings=count(row["innings"]),
                metrics=measures(source, row))


def players(snapshot, params):
    records = checked_table(snapshot.tables, params.source).to_dict("records")
    term = (params.search or "").casefold()
    items = [identity(row) for row in records if term in row["player_label"].casefold()]
    if params.sort == "name":
        items.sort(key=lambda x: (x["label"].casefold(), x["span"], x["source_row"]))
    else:
        items.sort(key=lambda x: x["source_row"])
    return dict(**context(params.source, PLAYER_SCOPE, search=params.search),
                **page(params, items, params.sort))


def rankings(snapshot, params):
    result = leaderboard(snapshot.tables, params.source, params.metric_id)
    term = (params.search or "").casefold()
    items = [x for x in result.pop("entries") if term in x["label"].casefold()]
    if params.search:
        result["filters"]["search"] = params.search
    scope = "Reported team spans." if params.source == "T03" else PLAYER_SCOPE
    return dict(**result, scope=scope + " Ranks and qualification counts precede search and paging.",
                **page(params, items, "rank"))
