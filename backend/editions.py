"""Resolve an explicit PSL edition and a supported documentary question."""
from dataclasses import dataclass
import re

SOURCE = "knowledge/editions.json"
# Pin the reviewed, LF-normalised local summaries, including the web destinations.
REVIEWED = "65d23e6cd6e1966d7432a9c32fdac382ffc1eaf7da5b72c1fe5937a527c45426"
ROMAN = "i ii iii iv v vi vii viii ix x xi".split()
RULES = {8, 9, 11}
TITLES = {
    "final": "Final result", "award": "Player of the Tournament",
    "points": "League points", "equal": "Teams level on points",
    "playoffs": "Playoff qualification", "reserve": "Final and reserve day",
    "nrr": "Net run rate", "super": "Super Over in league games",
    "lineup": "Team sheets at the toss",
}
TOPICS = {
    "lineup": r"team sheets?|line ?ups?|playing (?:xi|eleven)|two xis",
    "equal": r"(?:equal|same|tied|level|barabar) (?:on )?points|points (?:are |ho |are the )?(?:equal|tied|level|barabar|same)|tie ?break(?:er)?s?",
    "reserve": r"reserve day|final (?:is |was )?(?:washed out|abandoned)|rain in the final",
    "nrr": r"nrr|net run rate",
    "super": r"super overs?",
    "playoffs": r"play ?offs?|eliminator|qualifier|qualify|qualification",
    "award": r"(?:man|player) of (?:the )?(?:tournament|season)|mvp|best player|tournament (?:award|player)",
    "points": r"points? (?:system|rules?|awarded|per|for)|how many points|league points|kitn[ae]y? points",
    "summary": r"summar(?:y|ise|ize)|recap|highlight[s]?|overview",
    "final": r"(?:man|player) of (?:the )?match|finals?|winner[s]?|won|champions?|runner[s]? up|jeet(?:a|i|ay|e)|jeeta tha|jeeta hai",
}
WORDS = set("""a an the of at to and in on for by with me this that who which how what when where
are is was were if do does did it can you tell show give please about explain work decided sorted
determined happen happens decided decide determine ranked rank ranks ranking higher stood teams team match have get gets two finish happens
matches played league table standing standings based tied equal level same points point tie break
breaker breakers take priority first counts count results result more wins win winning won losing
loss no abandoned awarded per each how many system rule rules barabar hon ho tou to phir kya kia
hota hoti hotay hain hai hy ha kon kaun kis nay ne tha thi thay ka ki ke kisko ko se mein mai aur tha kya
milte miltay tarah distribute hote agar dono pe hain kitne kitna kitnay jeeti jeeta jeete jeetay batao btao mujhe dikhao kisnay
play off offs playoffs playoff qualify qualifies qualification format qualifier eliminator process
qualified final finals winner winners runner runners up champions champion cup title beat trophy
played venue city date margin man player award best tournament mvp stadium held year season
summary summarise summarize recap highlights highlight overview please hbl psl edition""".split())
EXTRA = {
    "lineup": "changed changes sheets sheet lineup lineups line ups playing xi eleven xis two before after toss submit captain",
    "reserve": "reserve day washed out rain washout",
    "nrr": "net run rate nrr calculate calculated calculation formula overs all super over included",
    "super": "super overs over maximum limit allowed tied",
    "equal": "net run rate nrr",
    "playoffs": "washed out rain washout four top",
}
TAG = re.compile(r"\b(?:psl|season|edition)\s*(?:season |edition )?(\d+|[ivxl]+)\b")
YEAR = re.compile(r"\b(?:19|20)\d{2}\b")


@dataclass(frozen=True)
class Request:
    number: int
    topics: tuple[str, ...] = ()
    error: str = ""


def number(token):
    if token in ROMAN:
        return ROMAN.index(token) + 1
    n = int(token) if token.isdigit() and len(token) <= 4 else 0
    return n - 2015 if n >= 1900 else n


def intent(question, season=None):
    """Keep calendar-year analytics out of the season archive."""
    q = " ".join(re.findall(r"[a-z0-9]+", question.lower())).replace("pakistan super league", "psl")
    q = q.replace("kisne", "kis ne")
    editions = [number(x) for x in TAG.findall(q)]
    if season is not None:
        value = str(season).lower().strip()
        editions.append(number(re.sub(r"^(?:psl|season|edition)[ -]*", "", value)))
    rest = TAG.sub(" ", q)
    years = [number(x) for x in YEAR.findall(rest)]
    rest = " ".join(YEAR.sub(" ", rest).split())
    explicit = bool(editions or re.search(r"\b(?:season|edition)\b", rest))
    topic = next((key for key, pattern in TOPICS.items()
                  if re.search(r"\b(?:" + pattern + r")\b", rest)), None)
    if not explicit and not (topic and years):
        return None
    if not explicit and topic == "final" and "final" not in rest and "psl" not in rest:
        return None
    ids = set(editions + years)
    if len(ids) > 1:
        return Request(0, error="Use one consistent edition and year. PSL 8 is 2023, for example.")
    if not ids or not 1 <= min(ids) <= 11:
        return Request(0, error="Choose one PSL edition from 1 to 11 (2016 to 2026).")
    n = min(ids)
    if not topic and set(rest.split()) <= {"hbl", "psl", "season", "edition", "about", "tell", "me"}:
        topic = "summary"
    if rest in {"points", "points kis tarah distribute hote hain"}:
        topic = "points"
    if rest in {"rules", "playing conditions"} and n in RULES:
        return Request(n, error=f"Choose a PSL {n} rule. Try league points, equal points, playoffs or reserve day.")
    if topic == "super" and re.search(r"\b(?:playoffs?|finals?)\b", rest):
        return Request(n, error="Ask about Super Overs in league games. Knockout rules need separate evidence.")
    if topic == "award" and re.search(r"\b(?:finals?|champions?|runner up)\b", rest):
        topic = "summary"
    if topic in {"equal", "points", "playoffs", "nrr", "lineup"} and re.search(
            r"\b(?:winner|champions?|award|tournament player|who won)\b", rest):
        return Request(n, error=f"Ask about one PSL {n} topic at a time.")
    extra = set(EXTRA.get(topic, "").split())
    unsupported = (not topic or set(rest.split()) - WORDS - extra
                   or re.search(r"\b(?:who|which teams?) (?:qualified|played in the playoffs)\b", rest))
    if unsupported:
        return Request(n, error=f"That detail is outside the PSL {n} notes. Try its final or tournament award.")
    if (topic not in {"final", "award", "summary"} and n not in RULES
            or topic == "super" and n == 11 or topic == "lineup" and n != 11):
        return Request(n, error=f"No reviewed rule for this question in PSL {n}. Rules from other editions cannot settle it.")
    return Request(n, ("final", "award") if topic == "summary" else (topic,))
