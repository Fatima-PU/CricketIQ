import { useState } from 'react'
import { ChevronDown, MapPin } from 'lucide-react'
import type { Options } from './api.ts'
import type { Fixture, MatchesParams } from './contract.ts'
import { number } from './api.ts'
import { client } from './explorer.ts'
import { Load, Pick, Find, Pager, Reset } from './Controls.tsx'

function Match({row}:{row:Fixture}) {
  const first=row.innings[0]
  return <details className="fixture">
    <summary>
      <span>{row.match_date}<small><MapPin size={13}/> {row.venue}</small></span>
      <b>{first.team} <em>vs</em> {first.opponent}</b>
      <strong>{row.innings.map(i=>number(i.team_runs)).join(' · ')}</strong>
      <span className={'pill '+(row.both_listed?'':'amber')}>{row.both_listed?'Both scores':'One score'}</span>
      <ChevronDown size={18}/>
    </summary>
    <div className="inns">{row.innings.map(r=><section key={r.innings_number}>
      <small>Innings {r.innings_number} · {r.source} row {r.source_row}</small>
      <h3>{r.team} · {r.team_runs}/{number(r.wickets_lost)}</h3>
      <p>{r.legal_balls} legal balls · Batting side {r.result}</p>
    </section>)}</div>
    <p>{!row.both_listed && 'The other innings is missing from these lists. '}A dash means wickets were unreported. The date, venue and team pair form a provisional key.</p>
  </details>
}

export default function Matches({options:o,initial}:{options:Options,initial:MatchesParams}) {
  const defaults={page:1,page_size:8,sort:'newest'} as const
  const [q,set]=useState<MatchesParams>({...defaults,...initial})
  const patch=(part:MatchesParams)=>set({...q,page:1,...part})
  return <div className="explore">
    <section className="box toolbar matchbar">
      <Find title="Find a fixture" hint="Team, venue or YYYY-MM-DD" value={q.search??''} on={search=>patch({search})}/>
      <Pick title="Calendar year" all="All years" value={q.year} options={o.years} on={x=>patch({year:x?Number(x):undefined})}/>
      <Pick title="Team" all="Either side" value={q.team} options={o.teams} on={x=>patch({team:x||undefined,opponent:undefined})}/>
      <Pick title="Opponent" disabled={!q.team} all={q.team?'All opponents':'Pick team first'} value={q.opponent}
        options={o.teams.filter(x=>x!==q.team)} on={x=>patch({opponent:x||undefined})}/>
      <Pick title="Venue" all="All venues" value={q.venue} options={o.venues} on={x=>patch({venue:x||undefined})}/>
      <Reset on={()=>set(defaults)}/>
    </section>
    <div className="box sheet">
      <div className="headline"><div><h2>Selected fixtures</h2><p>Open a row for the recorded innings and result. Years follow match dates.</p></div>
        <Pick title="Sort matches" options={{newest:'Newest first',oldest:'Oldest first'}} value={q.sort} on={x=>patch({sort:x==='oldest'?'oldest':'newest'})}/>
      </div>
      <Load query={q} request={client.matches} delay={q.search?220:0}>{m=><>
        <p className="band">{m.total} provisional {m.total===1?'fixture':'fixtures'} · {m.selected_innings} listed innings · T01 + T02</p>
        {m.items.map(f=><Match key={f.fixture_key} row={f}/>)}
        <Pager data={m} on={page=>patch({page})}/>
      </>}</Load>
    </div>
  </div>
}
