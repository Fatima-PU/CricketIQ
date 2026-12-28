import { useState } from 'react'
import { ChevronRight, Trophy } from 'lucide-react'
import { number, rate } from './api.ts'
import type { DetailParams } from './contract.ts'
import { client, metrics, lists, type Metric, type Source } from './explorer.ts'
import { Find, Load, Pager, Pick, Reset } from './Controls.tsx'

const groups = { Batting:[...lists.B02,'bat_sixes'], Bowling:lists.W02 } as const
type Group = keyof typeof groups
export default function Rankings({open}:{open:(p:DetailParams)=>void}) {
  const [group,setGroup]=useState<Group>('Batting')
  const [metric,choose]=useState<Metric>('bat_runs')
  const [search,find]=useState('')
  const [page,go]=useState(1)
  function start(g:Group) {
    setGroup(g); choose(groups[g][0]); find(''); go(1)
  }
  const source:Source=group==='Bowling'?'W02':metric==='bat_sixes'?'B03':'B02'
  const options=Object.fromEntries(groups[group].map(k=>[k,metrics[k][0]]))
  const q={source,metric_id:metric,search,page,page_size:10}
  return <div className="explore">
    <section className="box toolbar">
      <div className="toggle">{(['Batting','Bowling'] as const).map(g=>
        <button key={g} aria-pressed={g===group} onClick={()=>start(g)}>{g}</button>)}</div>
      <Pick title="Rank by" options={options} value={metric} on={v=>{choose(v as Metric);go(1)}}/>
      <Find title="Find a ranked player" hint="Search by name" value={search} on={v=>{find(v);go(1)}}/>
      <Reset on={()=>start('Batting')}/>
    </section>
    <Load request={client.ranking} query={q} delay={search?220:0}>{r=>{
      const unit=r.minimum_unit==='outs'?'dismissals':r.minimum_unit.replaceAll('_',' ')
      const count=unit==='record'
      return <section className="box sheet">
        <div className="headline"><div><h2><Trophy/>{group} · {metrics[metric][0]}</h2>
          <p>{metrics[metric][1]} Search keeps the full list ranks.</p></div>
          <span className="pill">{source} · Minimum {r.minimum} {unit}</span></div>
        <p className="band">{r.eligible} of {r.rows} spans qualify · {r.below_minimum} below minimum · {r.unavailable} unavailable</p>
        {r.items.length>0&&<div className="rankline caption"><span>Rank</span><span>Player &amp; span</span>
          <span>{metrics[metric][0]}</span><span/></div>}
        {r.items.map(i=><button key={i.source_row} className="rankline"
          onClick={()=>open({source,source_row:i.source_row})}>
          <span className="place">{i.rank}</span>
          <span>{i.label}<small>{i.span} · Row {i.source_row}{i.review_identity?' · Check identity':''}</small></span>
          <span>{count?number(i.value):rate(i.value)}{!count&&<small>{number(i.denominator)} {unit}</small>}</span>
          <ChevronRight size={16}/>
        </button>)}
        <Pager data={r} on={go}/>
      </section>
    }}</Load>
  </div>
}
