"""Planned PSL field names, types and dash evidence. No file access or value replacement."""
import re
from typing import NamedTuple


class Field(NamedTuple):
    name: str
    dtype: str
    meaning: str


def count(name, meaning):
    return Field(name, "Int64", meaning)


def rate(name, meaning):
    return Field(name, "Float64", meaning)


def label(name, meaning):
    return Field(name, "string", meaning)


PLAYER = label("player_label", "Full source label including any franchise suffix.")
TEAM = label("team_label", "Preserve the source team. Resolve only listed aliases.")
OVER = label("overs_text", "Completed overs and legal balls. Derive legal_balls separately.")
CAREER = {
    "Player": PLAYER,
    "Span": label("span", "Reported range. Derive start_year and end_year, inclusive."),
    "Mat": count("matches", "Matches in the reported span."),
    "Inns": count("innings", "Innings in the indicated role across the span."),
}
CONTEXT = {
    "Opposition": label("opponent_label", "Keep original text. Strip only leading 'v ' for lookup."),
    "Ground": label("ground", "Exact ground label, including qualifiers."),
    "Match Date": Field("match_date", "date", "English day, month and year to ISO date."),
}
BOUNDARIES = {"4s": count("fours", "Fours hit."), "6s": count("sixes", "Sixes hit.")}
BATTING_SR = rate("batting_strike_rate", "Reported runs per 100 balls faced.")
FACED = count("balls_faced", "Deliveries faced by the batter.")
BATTING = {
    "Player": PLAYER,
    "Runs": label("runs_text", "Retain the star. Derive runs and star_present."),
    "Mins": count("minutes", "Reported innings duration in minutes."),
    "Balls": FACED, **BOUNDARIES, "SR": BATTING_SR, "Team": TEAM, **CONTEXT,
}
BAT_CAREER = {
    **CAREER, "NO": count("not_outs", "Not-out innings."),
    "Runs": count("runs", "Runs scored across the reported span."),
    "HS": label("high_score_text", "Derive highest_runs and high_score_star_present."),
    "Ave": rate("batting_average", "Reported runs per dismissal."),
    "BF": FACED, "SR": BATTING_SR, "100": count("hundreds", "Innings of 100 or more runs."),
    "50": count("fifties", "Innings of 50 to 99 runs."),
    "0": count("ducks", "Recorded ducks. The header is a literal zero."),
    "4s": BOUNDARIES["4s"],
}
BOWLING = {
    "Overs": OVER, "Mdns": count("maidens", "Maiden overs bowled."),
    "Runs": count("runs_conceded", "Runs conceded by the bowler."),
    "Wkts": count("wickets", "Wickets credited to the bowler."),
}
ECON = rate("economy", "Reported runs conceded per six legal balls.")
INNINGS = count("innings_number", "Innings order in the match, 1 or 2.")
TOTAL = {
    "Team": TEAM, "Score": label("score_text", "Derive team_runs and explicit wickets_lost only."),
    "Overs": OVER, "RR": rate("run_rate", "Reported team runs per over."),
    "Inns": INNINGS, "Opposition": CONTEXT["Opposition"], "Ground": CONTEXT["Ground"],
    "Result": label("result", "Outcome from this team's perspective."),
    "Match Date": CONTEXT["Match Date"],
}
# Only the exact city and short forms in the six T03 labels are used for matching.
CLUBS = ("Quetta Gladiators", "Karachi Kings", "Peshawar Zalmi",
         "Islamabad United", "Lahore Qalandars", "Multan Sultans")
CITY = {club.split()[0]: club for club in CLUBS}
SHORT = {club.split()[1]: club for club in CLUBS}
FIELDS = {
    "B01": BATTING, "B02": BAT_CAREER, "B03": {**BAT_CAREER, "6s": BOUNDARIES["6s"]},
    "B04": BATTING,
    "W01": {"Player": PLAYER, **BOWLING, "Econ": ECON, "Team": TEAM, "Inns": INNINGS, **CONTEXT},
    "W02": {
        **CAREER, "Balls": count("balls_bowled", "Reported legal deliveries bowled."), **BOWLING,
        "BBI": label("best_figures", "Best innings figures in wickets/runs format."),
        "Ave": rate("bowling_average", "Reported runs conceded per wicket."), "Econ": ECON,
        "SR": rate("bowling_strike_rate", "Reported balls per wicket."),
        "4": count("four_wicket_innings", "Reported four-wicket innings."),
        "5": count("five_wicket_innings", "Reported five-wicket hauls."),
    },
    "F01": {
        **CAREER, "Ct": count("catches", "Catches on the fielding list."),
        "Max": count("max_catches", "Most catches in an innings."),
        "Ct/Inn": rate("catches_per_innings", "Reported catches per innings."),
    },
    "F02": {
        **CAREER, "Dis": count("dismissals", "Wicketkeeper dismissals."),
        "Ct": count("keeper_catches", "Catches as wicketkeeper."),
        "St": count("stumpings", "Stumpings as wicketkeeper."),
        "Max Dis Inns": label("max_dismissals_text", "Maximum in an innings with catch/stumping split."),
        "Dis/Inn": rate("dismissals_per_innings", "Reported dismissals per keeping innings."),
    },
    "T01": TOTAL, "T02": TOTAL,
    "T03": {
        "Team": TEAM, "Span": CAREER["Span"], "Mat": CAREER["Mat"],
        "Won": count("wins", "Ordinary wins."), "Lost": count("losses", "Ordinary losses."),
        "Draw": count("draws", "Recorded draws."), "Tied": count("ties", "Recorded ties."),
        "Tie+W": count("tie_break_wins", "Tie-break wins."), "Tie+L": count("tie_break_losses", "Tie-break losses."),
        "NR": count("no_results", "Matches without a result."),
        "W/L": rate("win_loss_ratio", "Reported ratio of wins to losses."),
        "%W": rate("win_pct", "Reported win percentage."), "%L": rate("loss_pct", "Reported loss percentage."),
        "%D": rate("draw_pct", "Reported draw percentage."),
        "%": rate("reported_pct", "Source percentage. Formula remains unconfirmed."),
    },
    "L01": {
        "": label("step_label", "Unnamed header. Derive step_number from Match # n."),
        **{city: count(city.lower() + "_wins", "Cumulative wins for " + club + ".")
           for city, club in CITY.items()},
    },
}

DASH_FIELDS = {
    "B01": {"Mins", "6s"}, "B04": {"Mins", "4s"},
    "B02": {"NO", "100", "50", "0"}, "B03": {"NO", "100", "50", "0"},
    "W01": {"Mdns"}, "W02": {"Mdns", "4", "5"},
    "F02": {"Dis", "Ct", "St", "Max Dis Inns", "Dis/Inn"},
}

REASONS = {
    "minutes": "Duration is unreported. Keep minutes unknown.",
    "high_score": "Highest score is below the milestone threshold.",
    "best_figures": "Best innings wicket count is below the haul threshold.",
    "keeper": "Dismissals equal the other recorded component. One component is absent.",
    "unresolved": "No approved rule establishes a value. Preserve the marker for review.",
}
ZERO_CANDIDATES = {"high_score", "best_figures", "keeper"}


def dash_reason(table, column, row):
    """Classify a literal dash. The returned reason never changes the original value."""
    if column not in DASH_FIELDS.get(table, set()) or row.get(column) != "-":
        raise ValueError(f"Unexpected dash or column in {table}.{column}")
    if column == "Mins":
        return "minutes"
    if table in {"B02", "B03"} and column in {"50", "100"}:
        high = re.fullmatch(r"([0-9]+)\*?", row.get("HS", ""))
        if high and int(high[1]) < int(column):
            return "high_score"
    if table == "W02" and column in {"4", "5"}:
        best = re.fullmatch(r"([0-9]+)\/[0-9]+", row.get("BBI", ""))
        if best and int(best[1]) < int(column):
            return "best_figures"
    if table == "F02" and column in {"Ct", "St"}:
        other = row.get("St" if column == "Ct" else "Ct", "")
        total = row.get("Dis", "")
        if other.isdecimal() and total.isdecimal() and int(total) == int(other):
            return "keeper"
    return "unresolved"
