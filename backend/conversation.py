"""Read-only tools for comparison, leaderboard and prediction turns."""
import re

import httpx

from backend import api_catalog as schema
from backend.api_models import Contract
from backend.assistant_route import METRICS, decline, ask, has
from backend.prediction import Forecast, ForecastRequest
from backend.prematch import TEAMS


class ChatTable(Contract):
    title: str
    headers: list[str]
    rows: list[list[str]]
    source: str
    note: str


LABELS = {"bat_runs":"Runs", "bat_sr":"Strike rate", "bat_avg":"Batting average",
          "bat_sixes":"Sixes", "bowl_economy":"Economy", "bowl_wickets":"Wickets",
          "decided_win_pct":"Win percentage"}


def norm(s):
    return " ".join(re.findall(r"[a-z0-9]+", s.lower().replace("’s", "").replace("'s", "")))


def roman(s):
    return re.search(r"\b(ka|ki|ke|mein|mai|kya|kon|kaun|batao|btao|dikhao|kitn[aeiy]|ne|jeet\w*|karo|kis|sabse|zyada|banay\w*)\b", s.lower())


def compact(s):
    s = norm(s)
    for phrase, word in (("head to head", "h2h"), ("sab se", "sabse"), ("sb se", "sabse"), ("sabse zada", "sabse zyada"), ("sab se zyada","sabse zyada"), ("winning percentage","win percentage"), ("win rate","win percentage"), ("jeet ka chance","prediction"),
                         ("runrate","run rate"), ("wicket takers","wickets"),
                         ("wicket taker","wickets"), ("run scorers","runs"), ("chakkay","sixes"),
                         ("chakke","sixes"), ("chhakke","sixes")):
        s = re.sub(r"\b"+phrase+r"\b",word,s)
    return s


def names(data, source, key):
    rows = list(data.tables[source].itertuples())
    exact = [r for r in rows if norm(r.player_display)==key]
    if exact or len(key)<4 or " " in key:
        return exact
    return [r for r in rows if norm(r.player_display).split()[0]==key]


def teams_in(s):
    found=[]
    for t in TEAMS:
        parts=t.lower().split()
        pattern=r"\b(?:"+"|".join([t.lower(), *parts, "".join(p[0] for p in parts) if len(parts)>1 else t.lower()])+r")\b"
        m=re.search(pattern,s)
        if m:
            found.append((m.start(),t))
            s=re.sub(pattern,lambda x:" "*len(x[0]),s)
    return [t for _,t in sorted(found)],s


def fmt(v):
    if v is None:
        return "—"
    return f"{v:,}" if isinstance(v,int) else f"{v:,.2f}"


def require(ok):
    if not ok:
        raise ValueError("Unexpected tool response")


async def invoke(app, path, params, model):
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app),
                                 base_url="http://localhost", trust_env=False) as c:
        if path=="predict":
            r=await c.post("/api/v1/predict",json=params.model_dump())
        else:
            r=await c.get("/api/v1/"+path,params=params.model_dump(exclude_none=True))
    r.raise_for_status()
    item=model.model_validate(r.json())
    if path!="predict":
        require(item.data_version=="v1")
    return item


async def ranking(app, metric, n, ur):
    source=METRICS[metric][2]
    params=schema.RankingQuery(source=source,metric_id=metric,page_size=n)
    result=await invoke(app,"leaderboards",params,schema.Ranking)
    require(result.source==source and result.metric_id==metric and result.page==1 and
            len(result.items)==min(n,result.eligible) and not result.filters and
            all(i.metric_id==metric and i.value is not None for i in result.items))
    rows=[[str(i.rank), i.label, fmt(i.value), f"{i.span} · #{i.source_row}"] for i in result.items]
    note=f"{result.eligible} qualified · minimum {result.minimum} {result.minimum_unit} · {result.unit}."
    if metric=="bowl_economy":
        note+=" Lower is better."
    if source=="T03":
        note+=" Quetta's T03 and L01 win counts differ."
    table=ChatTable(title=LABELS[metric],headers=["Rank","Team" if source=="T03" else "Player","Value","Span · row"],
                    rows=rows,source=f"Kaggle · v1 · {source} · /api/v1/leaderboards",note=note)
    lead=result.items[0].label if rows else None
    message=("Is list mein pehle number par "+lead+" hai." if ur else lead+" leads the qualifying entries.") if lead else "No qualifying entries."
    return dict(mode="ranking",route="ranking",message=message,table=table)


async def player_pair(app, source, people, metric, ur):
    a,b=people
    params=schema.PairQuery(source=source,left=int(a.source_row),right=int(b.source_row))
    res=await invoke(app,"comparison",params,schema.Comparison)
    x,y=res.left,res.right
    require(res.source==source and res.filters=={"left":params.left,"right":params.right} and
            (x.source_row,y.source_row,x.label,y.label)==(params.left,params.right,a.player_label,b.player_label))
    rows=[["Matches",fmt(x.matches),fmt(y.matches)],["Innings",fmt(x.innings),fmt(y.innings)]]
    values={z.metric_id:z.value for z in y.metrics}
    msg="Dono players ke recorded spans ka muqabla." if ur else "These figures cover each player’s recorded span."
    for m in x.metrics:
        key=m.metric_id
        other=values[key]
        rows.append([LABELS[key],fmt(m.value),fmt(other)])
        if key==metric and m.value is not None and other is not None:
            diff=m.value-other
            if diff==0:
                msg=f"{LABELS[key]} · {fmt(other)} each."
            elif metric in ("bat_runs","bat_sixes","bowl_wickets"):
                lead=a if diff>0 else b
                msg=(f"{lead.player_display} ke {fmt(abs(diff))} {LABELS[key].lower()} zyada hain." if ur
                     else f"{lead.player_display} recorded {fmt(abs(diff))} more {LABELS[key].lower()}.")
            else:
                msg=f"{LABELS[key]} · {a.player_display} {fmt(m.value)}, {b.player_display} {fmt(other)}."
    rows.append(["Span",x.span,y.span])
    table=ChatTable(title="Player comparison",headers=["Metric",a.player_display,b.player_display],rows=rows,
                    source=f"Kaggle · v1 · {source} rows {params.left}, {params.right} · /api/v1/comparison",
                    note="Spans can differ. A dash means unavailable.")
    return dict(mode="comparison",route="comparison",message=msg,table=table)


async def team_pair(app, pair, forecast, pct, ur):
    a,b=pair
    if forecast:
        f=await invoke(app,"predict",ForecastRequest(first=a,second=b),Forecast)
        require((f.first.team,f.second.team)==(a,b) and abs(f.first.probability+f.second.probability-1)<1e-8
                and f.evaluation.forest.n==f.evaluation.baseline.n>0 and f.trained_through<f.cutoff<f.as_of)
        msg="Toss se pehle ka andaza hai. Jeet ki guarantee nahi." if ur else "A hypothetical pre-toss estimate. The outcome is uncertain."
        return dict(mode="prediction",route="prediction",message=msg,forecast=f)
    if pct:
        allteams=await invoke(app,"teams",schema.TeamsQuery(),schema.Teams)
        require(allteams.source=="T03")
        items=[next((i for i in allteams.items if i.team==t),None) for t in pair]
        require(all(items))
        vals=[{m.metric_id:m.value for m in t.metrics} for t in items]
        rows=[[label,*[fmt(v[k]) for v in vals]] for k,label in (("decided_win_pct","Win %"),("decided_wins","Wins"))]
        rows.append(["Span",*[t.span for t in items]])
        note="Decided matches only. Includes recorded tie-break wins."
        if any(i.wins_disagree for i in items):
            note+=" Quetta’s win counts differ across T03 and L01."
        table=ChatTable(title="Team records",headers=["Metric",a,b],rows=rows,
                        source="Kaggle · v1 · T03 · /api/v1/teams",note=note)
        msg="Har team ka apna recorded span hai." if ur else "Each percentage uses the team’s full recorded span."
    else:
        res=await invoke(app,"teams/compare",schema.SidesQuery(team=a,opponent=b),schema.HeadToHead)
        require(res.filters=={"team":a,"opponent":b} and res.source=="team_innings" and
                [s.filters.get("team") for s in res.sides]==pair)
        o=res.outcomes
        rows=[["Listed wins",str(o.team_wins),str(o.opponent_wins)],
              ["Innings",*[fmt(s.selected_innings) for s in res.sides]],
              ["Runs",*[fmt(s.team_runs.value) for s in res.sides]],
              ["Run rate",*[fmt(s.team_run_rate.value) for s in res.sides]]]
        table=ChatTable(title="Head to head",headers=["Metric",a,b],rows=rows,
                        source="Kaggle · v1 · T01 + T02 · /api/v1/teams/compare",
                        note=f"Selected innings only · {o.tied} tied · {o.unresolved} unresolved · partial coverage.")
        msg=(f"Selected lists mein {res.candidate_fixtures} mumkin muqable mile." if ur else
             f"The selected score lists contain {res.candidate_fixtures} provisional meetings.")
    return dict(mode="comparison",route="comparison",message=msg,table=table,teams=pair)

RANK_WORDS=set("""show me list give tell please the who what are has hit scored took taken in of by for with is which player
players teams team psl a highest most best lowest top leading leaders ranks ranking rankings number batsmen batsman
batters batter bowlers bowler wicket takers taker all time runs scorer run scorers batting average strike rate wickets
economy sixes bowling win percentage decided recorded kitne kon kaun kis ne sabse zyada ziyada sab sey zada lagaye lagay
maare mare banaye banay liye li hain hai ke ki ka mein mai me batao btao dikhao mujhe aur one two three four five six seven eight nine ten""".split())
PAIR_WORDS=set("""and or vs versus v match up with to between the who win wins winning score chances chance will likely more is would
could has better which team teams psl compare comparison show please me what how do their head record h2h
prediction predict forecast match probability probabilities next this a against tell give decided percentage
aur ka ki ke ko se kis mein me kon kaun jeet jeetega jeetay jeetegi ga ge gi sakta hai hoga karo kro batao btao
muqabla muqable muqabla recorded dikhao kya zyada sabse hain""".split())


def metric_words(q):
    return [k for k,(pat,_,_) in METRICS.items() if k in LABELS and re.search(r"\b(?:"+pat+r")\b",q)]


async def extra(app,data,body):
    """Reject unsupported qualifiers before selecting a fixed, validated API tool."""
    s=compact(body.question)
    ur=bool(roman(s))
    if body.choice or re.search(r"\b(?:seasons?|editions?|psl\s*(?:\d+|[ivx]+)|ipl|live|toss|finals?|rules?|weather|international|world cup|standings|odds|points|net run rate)\b",s):
        return None
    prediction=re.search(r"\b(?:predict\w*|forecast|probabilit\w*|chances?|will win|likely to win|would win|jeet\w*)\b",s)
    prediction=prediction or (has(s,"will") and has(s,"win"))
    compare=re.search(r"\b(?:compare|comparison|vs|versus|head to head|h2h|muqabla|better|more runs)\b",s)
    top=re.search(r"\b(?:top|leading|rankings?|best|most|sabse (?:zyada|ziyada|zada)|highest|lowest)\b",s)
    if not compare and len(teams_in(s)[0])==2 and has(s,"win percentage"):
        compare=True
    if not (prediction or compare or top):
        return None
    if re.search(r"\b\d{4}\b",s) or re.search(r"\b(?:highest|lowest) totals\b",s):
        if prediction or compare:
            return ask("Use two names without a year, score list or venue for this comparison.")
        return None
    metrics=metric_words(s)
    if metrics==["decided_win_pct"] and not teams_in(s)[0] and "better" in s.split():
        s=s.replace("better","best")
        compare=False
        top=True
    if top and not prediction and not compare:
        for count,word in enumerate("one two three four five six seven eight nine ten".split(),1):
            s=re.sub(r"\btop "+word+r"\b","top "+str(count),s)
        digits=re.findall(r"\b\d+\b",s)
        n=int(digits[0]) if digits else (5 if re.search(r"\b(top|rankings?|list)\b",s) else 1)
        if len(digits)>1 or not 1<=n<=10 or (digits and not re.search(r"\btop \d+\b",s)):
            return ask("Choose a top list from 1 to 10.")
        if set(re.sub(r"\d+"," ",s).split())-RANK_WORDS or len(metrics)>1:
            return ask("Try one overall ranking such as Top 5 batters by runs.")
        if not metrics and re.search(r"\b(batsm[ae]n|batters?)\b",s):
            metrics=["bat_runs"]
        if not metrics and re.search(r"\bbowlers?\b",s):
            metrics=["bowl_wickets"]
        if not metrics:
            return ask("Choose runs, average, strike rate, wickets, economy, sixes or team win percentage.")
        metric=metrics[0]
        if (("lowest" in s and metric!="bowl_economy") or ("highest" in s and metric=="bowl_economy")
            or (re.search(r"\bteams?\b",s) and metric!="decided_win_pct")
            or (re.search(r"\bbowl(?:ers?|ing)\b",s) and not metric.startswith("bowl_"))):
            return ask("Try most runs, most wickets, best economy or team win percentage.")
        return await ranking(app,metric,n,ur)

    pair,remaining=teams_in(s)
    if pair or prediction:
        if len(pair)!=2 or set(remaining.split())-PAIR_WORDS:
            return ask("Use two different full team names. Try Compare Lahore Qalandars and Karachi Kings.")
        if prediction and "percentage" in s:
            return ask("Choose historical win percentage or a hypothetical prediction.")
        if not prediction and any(t not in data.options.teams for t in pair):
            return decline("This pair is outside the six-team analytics archive. Try the Prediction page.")
        if has(s,"win") and not prediction and "win percentage" not in s and not compare:
            return ask("Ask for head-to-head results or a pre-toss prediction.")
        return await team_pair(app,pair,bool(prediction),"win percentage" in s,ur)
    cleaned=re.sub(r"\b(?:compare|comparison|between|show|me|please|the|of|psl|batting|bowling|who|has|more|better|by|in|for|players?|ka|ki|ke|ko|se|karo|kro|batao|btao|muqabla)\b"," ",s)
    for m in metrics:
        cleaned=re.sub(r"\b(?:"+METRICS[m][0]+r")\b"," ",cleaned)
    keys=[k.strip() for k in re.split(r"\b(?:vs|versus|with|and|or|aur|to)\b"," ".join(cleaned.split())) if k.strip()]
    if len(keys)!=2 or len(metrics)>1:
        return ask("Compare two players on one list, for example Babar Azam vs Fakhar Zaman.")
    metric=metrics[0] if metrics else ("bowl_wickets" if "bowling" in s else "bat_runs")
    if metric=="decided_win_pct":
        return ask("Use team names for win percentage.")
    sources=[METRICS[metric][2]]
    if not metrics and "batting" not in s and "bowling" not in s:
        sources.append("W02")
    for source in sources:
        rows=[names(data,source,k) for k in keys]
        if all(rows):
            if any(len(r)!=1 for r in rows):
                return ask("A name has multiple entries. Choose the exact records on the Players page.")
            if rows[0][0].source_row==rows[1][0].source_row:
                return ask("Choose two different players.")
            return await player_pair(app,source,[r[0] for r in rows],"bowl_wickets" if source=="W02" and not metrics else metric,ur)
    return ask("Use two names from the same list. Try Babar Azam vs Fakhar Zaman.")
