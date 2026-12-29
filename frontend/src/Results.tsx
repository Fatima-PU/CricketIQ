import { lazy, Suspense, useState } from 'react'
import { ChartNoAxesCombined, ChevronRight, Flag, Gauge, ListOrdered, Shield, Table2, TrendingUp, X } from 'lucide-react'
import type { Data, Selection } from './api.ts'
import { number, rate } from './api.ts'

function Stumps() {
  return <svg width="19" height="19" viewBox="0 0 24 24" stroke="currentColor" fill="none" strokeWidth="2" strokeLinecap="round">
    <path d="M5 6v15M12 6v15M19 6v15M4 3h6m4 0 6 -1"/></svg>
}

function Cards({data}: {data: Data}) {
  const {summary:s,ranking} = data
  const wickets = s.team_wickets_lost
  const partial = wickets.usable_rows > 0 && wickets.usable_rows < wickets.rows
  const wicketNote = wickets.usable_rows === 0 ? 'No counts reported'
    : partial ? `Partial · ${number(wickets.usable_rows)}/${number(wickets.rows)} innings`
    : wickets.rows === 1 ? '1 innings reported' : `All ${number(wickets.rows)} innings`
  const cards = [
    ['Total runs',number(s.team_runs.value),number(s.selected_innings)+' listed innings',ChartNoAxesCombined],
    ['Run rate (RPO)',rate(s.team_run_rate.value),number(s.team_run_rate.denominator)+' legal balls',Gauge],
    ['Wickets lost',number(partial ? s.reported_wickets_lost : wickets.value),wicketNote,Stumps],
    ['Fixtures',number(s.candidate_fixtures),'Provisional matches',Flag],
    ['Teams',number(ranking.length),'Batting sides',Shield],
  ] as const
  return <section className="cards" aria-label="Selection statistics" aria-live="polite">
    {cards.map(([title,value,description,Icon])=>
      <article className="box card" key={title}>
        <div><span>{title}</span><i aria-hidden><Icon size={18}/></i></div>
        <strong>{value}</strong><small>{description}</small>
      </article>)}
  </section>
}

const Chart = lazy(() => import('./Chart.tsx'))
type Point = Data['timeline'][number]

function Trend({points,year}: {points: Point[],year?: number|null}) {
  const [metric,setMetric]=useState<'rate'|'runs'>('rate')
  const [table,showTable]=useState(false)
  // Trim empty edges, preserving every internal gap and any single isolated year.
  const first = points.findIndex(p => p.innings > 0)
  const last = points.length - 1 - [...points].reverse().findIndex(p => p.innings > 0)
  const series = last > first ? points.slice(first, last+1) : points
  const isRate=metric==='rate'
  const label=isRate?'Runs per over':'Team runs'
  return <article className="box panel trend">
    <div className="heading"><div>
      <h2><TrendingUp/>Scoring trend</h2>
      <p>{label} · Calendar years {series[0].year}–{series.at(-1)?.year}</p>
    </div>
    <div className="switches">
      <div className="toggle">
        <button aria-pressed={isRate} onClick={()=>setMetric('rate')}>Run rate</button>
        <button aria-pressed={!isRate} onClick={()=>setMetric('runs')}>Runs</button>
      </div>
      <button className="tableButton" aria-label={table?'Show chart':'Show table'}
        title={table?'Show chart':'Show table'} onClick={()=>showTable(!table)}>
        {table ? <TrendingUp size={17}/> : <Table2 size={17}/>}
      </button>
    </div></div>
    {table ? <div className="scroll">
      <table><caption className="sr">Scoring trend by calendar year</caption>
        <thead><tr><th>Year</th><th>Innings</th><th>Runs</th><th>Legal balls</th><th>Rate</th></tr></thead>
        <tbody>{series.map(p=><tr key={p.year} className={p.year===year?'chosen':''}>
          <th>{p.year}</th><td>{p.innings}</td><td>{number(p.runs)}</td>
          <td>{number(p.balls)}</td><td>{rate(p.rate)}</td></tr>)}</tbody>
      </table></div> :
    <Suspense fallback={<div className="plot" role="status">Loading chart…</div>}>
      <Chart points={series} year={year} metric={metric}/>
    </Suspense>}
  </article>
}

function TeamBars({data,selection,change}: Props) {
  const max = Math.max(1,...data.ranking.map(t=>t.runs??0))
  return <article className="box panel teams">
    <div className="heading"><div><h2><ListOrdered/>Runs by team</h2>
      <p>{selection.team?'Clear the team to compare':'Choose a team to filter'}</p></div>
      {selection.team && <button className="clear" onClick={()=>change({...selection,team:undefined})}><X size={14}/>Clear</button>}
    </div>
    <div className="teamlist">
      {data.ranking.map(({name,runs,rows})=><button key={name} aria-pressed={selection.team===name}
        title={name+' · '+rows+' listed innings'} onClick={()=>change({...selection,team:selection.team===name?undefined:name})}>
        <span className="name">{name}</span><b>{number(runs)}</b><ChevronRight size={14}/>
        <span className="track"><span style={{width:((runs??0)/max*100)+'%'}}/></span>
      </button>)}
    </div>
    {selection.team && <div className="breakdown">
      <h3>Run rate calculation</h3>
      <p>{number(data.summary.team_runs.value)} runs × 6 ÷ {number(data.summary.team_run_rate.denominator)} legal balls</p>
      <strong>{rate(data.summary.team_run_rate.value)} runs per over</strong>
      <p>Only listed innings count. The chart keeps other calendar years for comparison.</p>
    </div>}
  </article>
}

type Props = { data: Data; selection: Selection; change: (selection: Selection) => void }
export function Results(props: Props) {
  return <>
    <Cards data={props.data}/>
    <section className="panels" aria-label="Scoring analysis">
      <Trend points={props.data.timeline} year={props.selection.year}/>
      <TeamBars {...props}/>
    </section>
  </>
}
