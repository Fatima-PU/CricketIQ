"""One pre-toss history function for training, walk-forward evaluation and serving."""
from dataclasses import dataclass
from datetime import date
import hashlib
import json
from pathlib import Path
from zipfile import ZipFile

SOURCE = "59222dd5bec34d7a1d4510f49bbfad3a98bed21582865afe061c91defeeabef0"
ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = ROOT / "data/supplement/psl_json.zip"
MODEL = ROOT / "data/processed/forecast/forest.json"
VERSION = "psl-2026.1"
TEAMS = ("Hyderabad Kingsmen", "Islamabad United", "Karachi Kings", "Lahore Qalandars",
         "Multan Sultans", "Peshawar Zalmi", "Quetta Gladiators", "Rawalpindiz")
FEATURES = ("Overall win rate", "Last five form", "Head-to-head", "Games played",
            "Current winning run", "Last ten form")
VALIDATION = "2024-01-01"
TEST = "2025-01-01"


@dataclass(frozen=True)
class Game:
    key: str
    day: str
    a: str
    b: str
    winner: str

    @property
    def y(self):
        return int(self.winner == self.a)


def pair(first, second):
    if first not in TEAMS or second not in TEAMS or first == second:
        raise ValueError("Choose two different teams in the PSL register.")
    return tuple(sorted((first, second)))


def audit(path=ARCHIVE):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SOURCE:
        raise ValueError("Cricsheet snapshot changed. Audit before rebuilding.")
    seen, dates, games, excluded, ties = set(), set(), [], [], []
    with ZipFile(path) as z:
        for member in z.namelist():
            if not member.endswith(".json"):
                continue
            info = json.loads(z.read(member))["info"]
            if info["event"]["name"] != "Pakistan Super League" or info["match_type"] != "T20":
                raise ValueError("Wrong competition")
            key = member[:-5]
            day, = info["dates"]
            a, b = pair(*info["teams"])
            if (date.fromisoformat(day).isoformat() != day or not key.isdecimal()
                    or key in seen or (day, a, b) in dates):
                raise ValueError("Ambiguous date or duplicate match")
            seen.add(key)
            dates.add((day, a, b))
            result = info["outcome"]
            winner = result.get("winner")
            if result.get("result") == "tie" and result.get("eliminator"):
                winner = result["eliminator"]
                ties.append(key)
            elif result.get("result") in ("tie", "no result", "draw"):
                excluded.append(key)
                continue
            if winner not in (a, b):
                raise ValueError("Unresolved outcome")
            games.append(Game(key, day, a, b, winner))
    if (len(seen), len(games), len(ties)) != (357, 354, 4):
        raise ValueError("Check snapshot coverage")
    return sorted(games, key=lambda g: (g.day, g.key)), sorted(excluded), sorted(ties)


def stats(history, team, rival):
    games = [g for g in history if team in (g.a, g.b)]
    wins = [g.winner == team for g in games]
    meetings = [g.winner == team for g in games if rival in (g.a, g.b)]
    streak = 0
    for win in reversed(wins):
        if not win:
            break
        streak += 1
    return dict(team=team, games=len(games), wins=sum(wins), last5=sum(wins[-5:]),
                last10=sum(wins[-10:]), meetings=len(meetings), h2h=sum(meetings), streak=streak)


def vector(games, first, second, day):
    """Only dates strictly before day. Equal dates never see one another."""
    a, b = pair(first, second)
    earlier = sorted((g for g in games if g.day < day), key=lambda g: (g.day, g.key))
    left, right = stats(earlier, a, b), stats(earlier, b, a)

    def inputs(t):
        n = t["games"]
        # One prior win and one prior loss give a neutral start.
        return ((t["wins"]+1)/(n+2), (t["last5"]+1)/(min(5,n)+2),
                (t["h2h"]+1)/(t["meetings"]+2), n, t["streak"],
                (t["last10"]+1)/(min(10,n)+2))

    return [x-y for x,y in zip(inputs(left), inputs(right))], left, right


def split(day):
    return "train" if day < VALIDATION else "validation" if day < TEST else "test"
