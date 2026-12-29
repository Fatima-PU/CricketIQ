"""Conservative question routing for the assigned v1 PSL archive."""
from dataclasses import dataclass
import re
from typing import Literal

from pydantic import Field, field_validator

from backend.api_catalog import StatsQuery
from backend.api_models import Contract
from backend.api_selections import team_filters
from backend.metrics import definition


class Question(Contract):
    question: str = Field(min_length=1, max_length=320)
    choice: int | None = Field(default=None, strict=True, ge=1, le=1000000)

    @field_validator("question")
    @classmethod
    def nonempty(cls, v):
        if not v.strip():
            raise ValueError("Question required")
        return v.strip()


class Choice(Contract):
    row: int
    label: str
    span: str
    source: str


@dataclass
class Plan:
    route: Literal["document", "statistic", "mixed", "clarification", "unsupported"]
    text: str = ""
    topic: str = ""
    params: StatsQuery | None = None
    choices: tuple[Choice, ...] = ()


def ask(text):
    return Plan("clarification", text)


def decline(text):
    return Plan("unsupported", text)


def has(q, name):
    return re.search(r"(?<!\w)" + re.escape(name.lower()) + r"(?!\w)", q) is not None


# Definition query and expected note, plus the one numeric source for player metrics.
METRICS = {
    "bat_sr": (r"strike rate|bat_sr|sr", "batting strike rate", "B02"),
    "bat_avg": (r"(?:batting )?average|bat_avg", "batting average", "B02"),
    "bowl_economy": (r"(?:bowling )?economy(?: rate)?|bowl_economy", "bowling economy", "W02"),
    "team_run_rate": (r"run rate|rpo|team_run_rate", "team run rate", ""),
    "decided_win_pct": (r"win percentage|decided_win_pct", "decided win percentage formula", "T03"),
    "bat_sixes": (r"sixes|bat_sixes", "", "B03"),
    "team_wickets_lost": (r"wickets lost|team_wickets_lost", "missing wickets", ""),
    "bowl_wickets": (r"(?:bowling )?wickets|bowl_wickets", "", "W02"),
    "bat_runs": (r"runs|bat_runs|team_runs", "", "B02"),
}
FILL = set("""what is are was were how many much did does do by give me show tell calculate calculated
explain definition define of the for and his her their its it a an in at from scored score get
please recorded listed batting bowling player total team psl career span highest lowest totals
both lists all opponents year calendar v1 kya hai hain ka ki ke kitne kitni kitna tha thi batao btao aur formula
ne banaye banay banayi banai banaya banayein li liye liyein liy lagaye maare mare
mein mai mujhe mjhe bta do btaen btayein dikhao kitny kitnay h hn ha hy uska uski uske
can you could would my tell about got take took taken made make have has hit get tell want know you can please kia skte sakte mujhay btaein about bata dein den""".split())


def route(data, body):
    q = " ".join(body.question.lower().replace("’", "'").split())
    if re.search(r"\b(?:seasons?|editions?)\b|\bpsl[\s-]*(?:\d+|[ivx]+)\b", q):
        return decline("Try a final by PSL edition, or a calendar year for selected team innings.")
    if re.search(r"\b(?:ipl|world cup|international|rules?|standings|net run rate|toss|live|predict\w*|champions?|finals?|weather|salary|captain|age|born|birth\w*|points table|super over|odds|auction|playoffs?|forecast)\b", q):
        return decline("That question is outside the selected PSL records. For rules, specify a supported edition. Predictions need two teams.")
    years = re.findall(r"\b\d{4}\b", q)
    if len(years) > 1:
        return ask("Choose one calendar year.")
    year = int(years[0]) if years else None
    if year is not None and year not in data.options.years:
        return decline("The year is outside the recorded calendar range.")
    q = re.sub(r"\bwickets? (?:did )?(.+?) (?:lose|lost)\b", r"wickets lost \1", q)
    if ("quetta" in q or "gladiators" in q) and re.search(r"\bwins?\b", q) and not year:
        if "percentage" not in q:
            return Plan("document", topic="Quetta wins")
    if ("wickets" in q and ("missing" in q or "bare" in q)) or ("overs" in q and "legal balls" in q):
        return Plan("document", topic=q)
    found = [name for name, (pattern, _, _) in METRICS.items() if re.search(r"\b(?:" + pattern + r")\b", q)]
    if "team_wickets_lost" in found and "bowl_wickets" in found:
        found.remove("bowl_wickets")
    if len(found) > 1:
        return ask("Please ask for one metric at a time.")
    if not found:
        if body.choice or year or re.search(r"\b(?:how many|kitne|kitni|total|exact)\b", q):
            return ask("Choose a supported metric such as runs, batting average or team run rate.")
        return Plan("document", topic=q)

    metric = found[0]
    pattern, topic, source = METRICS[metric]
    explanation = bool(re.search(r"\b(explain|define|definition|formula|calculated|kya|matlab)\b|what is (?:a |the )?.+ and ", q))
    rest = re.sub(r"\b(?:" + pattern + r")\b", " ", q).replace("'s", "")
    rest = re.sub(r"\b\d{4}\b", " ", rest)
    rest = re.sub(r"[^a-z0-9_]+", " ", rest).strip()
    if re.search(r"\b(?:highest|lowest)\b", q) and not re.search(r"\b(?:highest|lowest) totals\b", q):
        return ask("For rankings use the Rankings page. For team totals specify the list.")
    if topic and not year and not body.choice and not (set(rest.split()) - FILL) and not re.search(
            r"\b(how many|kitne|kitni|kitna|total|totals|lists|his|her|their|its)\b", q):
        return Plan("document", topic=topic)

    options = data.options
    teams = [t for t in options.teams if has(rest, t)]
    for name in teams:
        rest = rest.replace(name.lower(), " ")
    venues = []
    for venue in options.venues:
        city = venue.lower().split(" (")[0]
        if not has(rest, city):
            continue
        shared = any(t.lower().startswith(city + " ") for t in options.teams)
        if shared and not re.search(r"\b(?:in|at|venue) " + re.escape(city) + r"\b", rest):
            if not any(has(rest, v.lower()) for v in options.venues if v != venue):
                return ask("Please use the full team name or put 'at' before the ground.")
            continue
        venues.append(venue)
        rest = re.sub(r"\b" + re.escape(city) + r"\b", " ", rest)
    for name in options.teams:
        city, short = name.lower().split(" ", 1)
        if has(rest, short) or has(rest, city):
            if name not in teams:
                teams.append(name)
            rest = re.sub(r"\b(?:" + re.escape(city) + "|" + re.escape(short) + r")\b", " ", rest)
    if len(teams) > 1 or len(venues) > 1:
        return ask("Use one full team name and one venue per question.")
    if "Dubai (DICS)" in venues:
        rest = rest.replace("dics", " ")
    lists = [code for code, terms in (("T01", ("t01", "highest totals")), ("T02", ("t02", "lowest totals")),
                                      ("team_innings", ("both lists", "team_innings"))) if any(has(q, t) for t in terms)]
    if len(lists) > 1:
        return ask("Choose Highest totals, Lowest totals or Both lists.")
    if metric == "bowl_wickets" and teams:
        return ask("Do you mean team wickets lost? For credited wickets, include a bowler name.")
    if metric == "bat_runs" and (teams or lists or has(q, "team") or has(q, "team_runs")):
        source, metric = "", "team_runs"
    unused = set(rest.split()) - FILL - {"t01", "t02", "team_innings", "venue"}
    if source in ("", "T03"):
        if unused or body.choice:
            return ask("Check the team and venue. Try “Multan Sultans run rate in Rawalpindi 2023 T01”.")
        if source == "T03" and (not teams or year or lists or venues):
            return ask("Win percentage needs one team and uses its whole reported span.")
        params = StatsQuery(source=source or (lists[0] if lists else "team_innings"), metric_id=metric,
                            team=teams[0] if teams else None, venue=venues[0] if venues else None, year=year)
    else:
        if year or venues or teams or lists:
            return decline("Player totals cover recorded spans only. A season, year, team or ground cannot be isolated.")
        name = " ".join(w for w in rest.split() if w not in FILL)
        if not name:
            return ask("Include a player name, for example “Babar Azam runs”.")
        rows = data.tables[source]
        matches = [Choice(row=int(r.source_row), label=r.player_label, span=r.span, source=source)
                   for r in rows.itertuples() if name == re.sub(r"[^a-z0-9]+", " ", r.player_display.lower()).strip()]
        if not matches and len(name)>=4 and " " not in name:
            matches = [Choice(row=int(r.source_row), label=r.player_label, span=r.span, source=source)
                       for r in rows.itertuples() if r.player_display.lower().split()[0]==name]
        if not matches:
            return ask("Use the exact player name from Players, for example Babar Azam or Rashid Khan.")
        if body.choice is not None:
            matches = [r for r in matches if r.row == body.choice]
            if not matches:
                return ask("That row does not match the requested player and list.")
        if len(matches) != 1:
            return Plan("clarification", "Which recorded entry do you mean?", choices=tuple(matches))
        params = StatsQuery(source=source, source_row=matches[0].row, metric_id=metric)
    definition(params.source, params.metric_id)
    team_filters(data, params)
    if explanation and topic:
        return Plan("mixed", topic=topic, params=params)
    return Plan("statistic", params=params)
