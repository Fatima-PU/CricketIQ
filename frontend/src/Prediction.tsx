import { useState } from 'react'
import { ArrowLeftRight, ChartNoAxesColumn, CircleAlert, History, Swords, Trophy } from 'lucide-react'
import { Load, Pick } from './Controls.tsx'
import { matchup, shares } from './forecast.ts'
import type { Forecast } from './contract.ts'
import './forecast.css'

const initial={first:'Multan Sultans',second:'Quetta Gladiators'}
const marks:Record<string,string>={'Multan Sultans':'MS','Quetta Gladiators':'QG','Peshawar Zalmi':'PZ',
  'Islamabad United':'IU','Karachi Kings':'KK','Lahore Qalandars':'LQ','Hyderabad Kingsmen':'HK','Rawalpindiz':'RP'}
const percent=(n:number)=>(100*n).toFixed(1)+'%'
const date=(s:string)=>new Date(s+'T00:00:00Z').toLocaleDateString('en-GB',{day:'numeric',month:'short',year:'numeric',timeZone:'UTC'})

function Result({data:d}:{data:Forecast}) {
  const {first:a,second:b,evaluation:{forest,baseline}}=d
  const pct=shares(a.probability)
  const rows=[
    ['Decided games',a.games,b.games],['Overall win rate',percent(a.wins/a.games),percent(b.wins/b.games)],
    ['Wins in last 5',a.last5,b.last5],['Wins in last 10',a.last10,b.last10],
    ['Current winning run',a.streak,b.streak],['Head-to-head wins',a.h2h,b.h2h]]
  return <div className="fcgrid" aria-live="polite">
    <section className="box fcscore">
      <div className="fckicker"><Swords size={16}/> Estimated win probability <span>Before the toss</span></div>
      <div className="fcduo">{[a,b].map((t,i)=><div key={t.team}>
        <span className="fcmark">{marks[t.team]}</span><h3>{t.team}</h3><strong>{pct[i]}</strong>
      </div>)}</div>
      <div className="fcbar"><i style={{width:pct[0]}}/></div>
      <div className="fcsub">{a.meetings} previous meetings · {d.sample} decided games in the archive</div>
    </section>
    <section className="box fctest">
      <h2><Trophy/>Model performance</h2>
      <p>Accuracy on {forest.n} held-out matches in 2025–2026</p>
      {([['Random Forest',forest],['Majority baseline',baseline]] as const).map(([name,s])=>
        <div className="fctally" key={name}><b>{name}</b><span>{s.tp+s.tn} / {s.n}</span><strong>{percent(s.accuracy)}</strong></div>)}
      <div className="fcwarn"><CircleAlert size={17}/><div>The forest trailed the baseline. These estimates are uncalibrated and may be unreliable.</div></div>
    </section>
    <section className="box fcwhy">
      <h2><History/>Why this prediction?</h2>
      <p>Prior results through {date(d.cutoff)}. The model compares the two teams before the toss.</p>
      <table><thead><tr><th>Match history</th><th>{a.team}</th><th>{b.team}</th></tr></thead>
        <tbody>{rows.map(([label,x,y])=><tr key={label}><th scope="row">{label}</th><td>{x}</td><td>{y}</td></tr>)}</tbody>
      </table>
      <p>Win fractions start with one win and one loss. A pair with no history starts even. Counts start at zero.</p>
    </section>
    <section className="box fcimp">
      <h2><ChartNoAxesColumn/>Global feature importance</h2>
      <p>Average reduction in impurity across the forest. These weights describe the whole model.</p>
      {d.importance.map(i=><div className="fcfactor" key={i.label}><span>{i.label}</span>
        <div><i style={{width:percent(i.value/d.importance[0].value)}}/></div><b>{percent(i.value)}</b></div>)}
      <p>Trained on {d.training_games} results through {date(d.trained_through)}. No lineup, toss or current score is used.</p>
    </section>
    <div className="fcfoot">Hypothetical matchup as of {date(d.as_of)} · Fixed snapshot {d.version} · No live fixture feed</div>
  </div>
}

export default function Prediction() {
  const [pair,set]=useState(initial)
  return <div className="explore forecast">
    <div className="box toolbar">
      <Pick title="First team" options={Object.keys(marks).filter(x=>x!==pair.second)} value={pair.first}
        on={first=>set({...pair,first})}/>
      <button className="swap" aria-label="Swap teams" title="Swap teams" onClick={()=>set({first:pair.second,second:pair.first})}><ArrowLeftRight size={18}/></button>
      <Pick title="Second team" options={Object.keys(marks).filter(x=>x!==pair.first)} value={pair.second}
        on={second=>set({...pair,second})}/>
      <button className="lite" onClick={()=>set(initial)}>Reset</button>
    </div>
    <Load query={pair} request={matchup}>{data=><Result data={data}/>}</Load>
  </div>
}
