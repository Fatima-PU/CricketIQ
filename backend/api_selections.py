"""Keep directional batting filters separate from either-side fixture searches."""
from backend.analytics import fixture_summary
from backend.api_data import SCOPE, SOURCES, dimensions, overview
from backend.api_spans import PLAYER_SCOPE, TEAM_SCOPE, context, identity, page, player_row
from backend.explorer import outcomes
from backend.filters import CAREERS, COMBINED, Filters, select_rows
from backend.metrics import calculate, count, definition

FIXTURE_SCOPE = ("Provisional date, ground and team pairs from T01 and T02. Either side matches. "
                 "Only listed scores are available. The result belongs to the batting team.")
GROUP_COLUMNS = {"venue": "ground", "team": "team", "opponent": "opponent"}


def team_filters(snapshot, params):
    return dimensions(snapshot, Filters(team=params.team, opponent=params.opponent,
                                        year=params.year, venue=params.venue))


def head_to_head(snapshot, params):
    where = team_filters(snapshot, params)
    coverage = fixture_summary(snapshot.tables, where)
    reverse = Filters(team=where.opponent, opponent=where.team, year=where.year, venue=where.venue)
    coverage["scope"] = FIXTURE_SCOPE + " Each side includes only its own batting contributions."
    return dict(**coverage, outcomes=outcomes(snapshot.tables, where),
                sides=[overview(snapshot, COMBINED, side) for side in (where, reverse)])


def innings(row):
    return dict(source=row["source_table"], source_row=row["source_row"],
                innings_number=row["innings_number"], team=row["team"], opponent=row["opponent"],
                team_runs=count(row["team_runs"]), legal_balls=count(row["legal_balls"]),
                wickets_lost=count(row["wickets_lost"]), result=row["result"])


def matches(snapshot, params):
    where = team_filters(snapshot, params)
    rows = select_rows(snapshot.tables, COMBINED, where, fixtures=True)
    term = (params.search or "").casefold()
    fixtures = {}
    for row in rows.sort_values("innings_number").to_dict("records"):
        key = row["fixture_key"]
        day = row["match_date"].date()
        if term and not any(term in label.casefold() for label in
                            (row["team"], row["opponent"], row["ground"], day.isoformat())):
            continue
        if key not in fixtures:
            fixtures[key] = dict(fixture_key=key, match_date=day, venue=row["ground"],
                                 both_listed=False, innings=[])
        item = fixtures[key]
        item["innings"].append(innings(row))
        item["both_listed"] = len(item["innings"]) == 2
    order = -1 if params.sort == "newest" else 1
    items = sorted(fixtures.values(), key=lambda x: (order * x["match_date"].toordinal(), x["fixture_key"]))
    return dict(**context(COMBINED, FIXTURE_SCOPE, **where.active(), search=params.search),
                **page(params, items, params.sort), selected_innings=sum(len(x["innings"]) for x in items))


def stats(snapshot, params):
    """A metric, source and optional grouping from the public contract. No free-form expressions."""
    code, metric, group = params.source, params.metric_id, params.group_by
    definition(code, metric)
    where = team_filters(snapshot, params)
    if code in CAREERS:
        if params.source_row is None or group is not None or where.active():
            raise ValueError("Supply a player source row alone.")
        row = player_row(snapshot, code, params.source_row)
        return dict(**context(code, PLAYER_SCOPE, source_row=params.source_row),
                    identity=identity(row), span=row["span"], summary=calculate(metric, [row]))
    if params.source_row is not None:
        raise ValueError("Only player spans take row IDs.")
    if code == "T03":
        if group or set(where.active()) != {"team"}:
            raise ValueError("Choose one team for T03.")
        records = select_rows(snapshot.tables, code, where).to_dict("records")
        if len(records) > 1:
            raise ValueError("Ambiguous team span.")
        return dict(**context(code, TEAM_SCOPE, **where.active()),
                    span=records[0]["span"] if records else None, summary=calculate(metric, records))

    rows = select_rows(snapshot.tables, code, where)
    groups = []
    if group:
        keys = rows.match_date.dt.year if group == "year" else rows[GROUP_COLUMNS[group]]
        for key, part in rows.groupby(keys, sort=True):
            label = int(key) if group == "year" else str(key)
            groups.append(dict(key=label, measure=calculate(metric, part.to_dict("records"))))
    return dict(**context(code, f"{SOURCES[code]}. {SCOPE}", **where.active()),
                summary=calculate(metric, rows.to_dict("records")), group_by=group, groups=groups)
