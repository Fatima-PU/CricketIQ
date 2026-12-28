import { useState } from 'react'
import { ArrowLeftRight, ArrowRight, ChartNoAxesCombined, Trophy } from 'lucide-react'
import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import type { Options } from './api.ts'
import type { DuelParams, Stats, Summary } from './contract.ts'
import { rate, number } from './api.ts'
import { client, measure, nameTag } from './explorer.ts'
import { Load, Pick, Reset } from './Controls.tsx'

function Trend({q,years,a,b}:{q:DuelParams,years:number[],a:Stats,b:Stats}) {
  const [table,toggle]=useState(false)
  const at=(s:Stats,y:number)=>s.groups?.find(g=>g.key===y)?.measure.value??null
  const data=years.map(y=>({year:String(y),a:at(a,y),b:at(b,y)}))
  return <article className="box panel">
    <div className="heading"><div><h2><ChartNoAxesCombined/>Scoring by year</h2>
      <p>Runs per over · Selected pair at {q.venue||'all venues'} · All calendar years</p></div>
      <button className="lite" onClick={()=>toggle(!table)}>{table?'Chart':'Table'}</button></div>
    <div className="key"><span>{q.team}</span><span>{q.opponent}</span></div>
    {table ? <div className="xscroll"><table><thead><tr><th>Year</th><th>{q.team}</th><th>{q.opponent}</th></tr></thead>
      <tbody>{data.map(d=><tr key={d.year} className={Number(d.year)===q.year?'chosen':''}>
        <th>{d.year}</th><td>{rate(d.a)}</td><td>{rate(d.b)}</td></tr>)}</tbody></table></div> :
      <div className="versusplot"><ResponsiveContainer width="100%" height="100%" minWidth={0}>
        <BarChart data={data} margin={{right:8,top:12,bottom:0,left:0}} accessibilityLayer>
          <CartesianGrid strokeDasharray="3 4" vertical={false} stroke="#d8e2e1"/>
          <YAxis width={34} axisLine={false} tickLine={false} tick={{fontSize:11}}/>
          <XAxis dataKey="year" axisLine={false} tickLine={false} tick={{fontSize:11}}/>
          <Tooltip cursor={{fill:'#f1f7f6'}} filterNull={false} content={({active,label})=>{
            const row=data.find(r=>r.year===String(label))
            return active&&row?<div className="tooltip"><b>{row.year} · Runs per over</b>
              <span>{q.team} · {rate(row.a)}</span><span>{q.opponent} · {rate(row.b)}</span></div>:null
          }}/>
          <Bar dataKey="a" name={q.team} fill="#007e65" radius={[4,4,0,0]} isAnimationActive={false}/>
          <Bar dataKey="b" name={q.opponent} fill="#415eac" radius={[4,4,0,0]} isAnimationActive={false}/>
        </BarChart></ResponsiveContainer></div>}
    <p>Gaps indicate missing innings. The year filter narrows the cards above.</p>
  </article>
}

function Summaries({rows}:{rows:Summary[]}) {
  return <article className="box panel"><h2><Trophy/>Team records</h2>
    <p>All T03 spans · Independent of the pair filters</p>
    <div className="xscroll"><table><thead><tr><th>Team</th><th>Wins / decided</th><th>Win %</th></tr></thead>
      <tbody>{rows.map(r=>{
        const pct=r.metrics.find(m=>m.metric_id==='decided_win_pct')
        return <tr key={r.source_row}><th>{r.team}<small>{r.span}</small></th>
          <td>{number(measure(r.metrics,'decided_wins'))} / {number(pct?.denominator??null)}</td>
          <td><b>{rate(pct?.value??null)}</b></td></tr>
      })}</tbody></table></div>
    <p>Wins include tie-breaks. No-results are excluded.</p>
    {rows.filter(r=>r.wins_disagree).map(r=><p className="caution" key={r.source_row}>{r.team} · T03 lists {measure(r.metrics,'decided_wins')} wins. L01 ends at {r.timeline_wins.value}.</p>)}
  </article>
}

export default function Teams({options:o,open}:{options:Options,open:(q:DuelParams)=>void}) {
  const start={team:o.teams[0],opponent:o.teams[1]}
  const [q,set]=useState<DuelParams>(start)
  return <div className="explore">
    <section className="box toolbar">
      <Pick title="Team" value={q.team} options={o.teams.filter(x=>x!==q.opponent)} on={team=>set({...q,team})}/>
      <button className="swap" aria-label="Swap teams" onClick={()=>set({...q,team:q.opponent,opponent:q.team})}><ArrowLeftRight size={18}/></button>
      <Pick title="Opponent" value={q.opponent} options={o.teams.filter(x=>x!==q.team)} on={opponent=>set({...q,opponent})}/>
      <Pick title="Calendar year" all="All years" value={q.year} options={o.years} on={x=>set({...q,year:x?Number(x):undefined})}/>
      <Pick title="Venue" all="All venues" value={q.venue} options={o.venues} on={x=>set({...q,venue:x||undefined})}/>
      <Reset on={()=>set(start)}/>
    </section>
    <Load query={q} request={client.teams}>{({duel:d,left,right,summary})=><>
      <div className="box matchup">
        <div className="headline"><h2>Head to head</h2>
          <button className="lite" onClick={()=>open(q)}>View matches <ArrowRight size={15}/></button></div>
        {d.candidate_fixtures ? <>
          <div className="pair">{d.sides.map((s,i)=>
            <article key={i} className="side">
              <div className="identity"><i>{nameTag(i?q.opponent:q.team)}</i>
                <div><h3>{i?q.opponent:q.team}</h3><small>{s.selected_innings} listed innings</small></div>
                <strong>{i?d.outcomes.opponent_wins:d.outcomes.team_wins} <small>{(i?d.outcomes.opponent_wins:d.outcomes.team_wins)===1?'win':'wins'}</small></strong></div>
              <div className="digits">
                <div>Total runs<b>{number(s.team_runs.value)}</b></div>
                <div>Runs / over<b>{rate(s.team_run_rate.value)}</b></div>
                <div>Wickets lost<b>{number(s.team_wickets_lost.value)}</b></div>
              </div>
              <small>{number(s.team_run_rate.denominator)} legal balls · {s.team_wickets_lost.usable_rows} innings with wickets reported</small>
            </article>)}</div>
          <p>{d.candidate_fixtures} provisional {d.candidate_fixtures===1?'fixture':'fixtures'} · {d.paired_innings} with both scores · {d.single_innings} with one score · {d.outcomes.tied} tied · {d.outcomes.unresolved} unresolved. Results use recorded markers only.</p>
        </> : <p role="status">No listed fixtures for these filters. Try another year or venue.</p>}
      </div>
      <div className="two"><Trend q={q} years={o.years} a={left} b={right}/><Summaries rows={summary.items}/></div>
    </>}</Load>
  </div>
}
