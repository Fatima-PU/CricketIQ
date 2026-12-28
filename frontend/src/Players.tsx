import { useRef, useState } from 'react'
import { ArrowLeftRight, ChartColumn, ChevronRight, Users } from 'lucide-react'
import { number, rate } from './api.ts'
import type { DetailParams, Player, Profile, Examples } from './contract.ts'
import { client, lists, metrics, sources, nameTag, label, type Source } from './explorer.ts'
import { Find, Pick, Load, Pager, Reset } from './Controls.tsx'

function Card({p,source}:{p:Player,source:Source}) {
  return <section className="player">
    <div className="identity"><i>{nameTag(p.label)}</i><div>
      <h3>{p.label}</h3><small>{p.span} · {source} row {p.source_row}</small>
    </div></div>
    {p.review_identity&&<p className="caution">Identity needs review. Matching names can refer to different records.</p>}
    <div className="samples">{number(p.matches)} matches · {number(p.innings)} innings</div>
    {lists[source].map(id=>{
      const stat=p.metrics.find(x=>x.metric_id===id)
      const value=stat?.value??null
      const unit=id==='bat_avg'?'dismissals':id==='bat_sr'?'balls faced':id==='bowl_economy'?'legal balls':''
      return <div className="stat" key={id}>
        <span>{metrics[id][0]}{unit&&<small>{number(stat?.denominator??null)} {unit}</small>}</span>
        <b>{unit?rate(value):number(value)}</b></div>
    })}
  </section>
}

function Performances({e}:{e:Examples}) {
  return <div className="examples">
    <h3>Selected performances · {e.source}</h3>
    {e.reason==='identity_review'?<p>Ambiguous label. Separate performances withheld.</p>:
      !e.points.length?<p>No matching performances in this list.</p>:<>
        <p>Exact display name only. These {e.points.length} entries do not establish identity or cover a career.</p>
        <div className="points">{e.points.map(x=><div key={x.source_row}>
          <b>{number(x.value)} {e.unit}</b><small>{x.day} · {x.venue}</small>
        </div>)}</div>
        {e.median_runs!==null&&<p>Median {number(e.median_runs)} runs · Interquartile range {number(e.iqr_runs)} runs</p>}
        {e.reason==='small_sample'&&<p>At least three selected scores are needed for a spread.</p>}
        {e.reason==='missing_input'&&<p>Incomplete scores prevent a spread calculation.</p>}
      </>}
  </div>
}

function Distribution({profile}:{profile:Profile}) {
  const d=profile.distribution
  const max=Math.max(1,...d.bins.map(b=>b.frequency))
  return <section className="distribution">
    <h3><ChartColumn size={17}/>Distribution of {d.unit}</h3>
    <p>{d.usable} of {d.total} spans in {profile.source} · Counts by range</p>
    {d.bins.map(b=><div key={b.low} className={'bin '+(b.selected?'chosen':'')}>
      <span>{number(b.low)}–{number(b.high)}{b.selected&&<span className="sr"> Selected span</span>}</span>
      <div><i style={{width:(100*b.frequency/max)+'%'}}/></div><b>{b.frequency}</b>
    </div>)}
    <p>{d.bins.some(x=>x.selected)?'The highlighted range contains this span.':'No usable total for this span.'}</p>
  </section>
}

export default function Players({initial}:{initial?:DetailParams}) {
  const [source,set]=useState<Source>(initial?.source??'B02')
  const [left,select]=useState(initial?.source_row??1)
  const [right,choose]=useState<number>()
  const [comparing,compare]=useState(false)
  const [search,find]=useState('')
  const [page,go]=useState(1)
  const view=useRef<HTMLElement>(null)
  const directory=useRef<HTMLElement>(null)
  function reset(s:Source) {
    set(s); select(1); choose(undefined); compare(false); find(''); go(1)
  }
  function mode(on:boolean) {
    choose(undefined); compare(on)
    if(on) requestAnimationFrame(()=>{
      const target=directory.current?.querySelector<HTMLButtonElement>('.entry:enabled')
      if(target) target.focus()
      else document.querySelector<HTMLInputElement>('.finder input')?.focus()
    })
  }
  function pick(id:number) {
    if(comparing) choose(id)
    else select(id)
    view.current?.focus()
  }
  const q={source,search,page,page_size:8,sort:'row'} as const
  return <div className="explore">
    <section className="box toolbar playerbar">
      <Pick title="Player list" value={source} options={sources} on={v=>reset(v as Source)}/>
      <Find title="Find a player" hint="Search name or team suffix" value={search} on={v=>{find(v);go(1)}}/>
      <Reset on={()=>reset('B02')}/>
    </section>
    <div className="directory">
      <section className="box sheet" ref={directory}>
        <h2><Users/>{comparing?'Choose a second player':'Player directory'}</h2>
        <p>{source} · {comparing?'First player locked. Search the same list.':'Select a row to view its profile.'}</p>
        <Load query={q} request={client.players} delay={search?220:0}>{r=><>
          {r.items.map(i=><button className="entry" key={i.source_row}
            aria-pressed={i.source_row===left||i.source_row===right}
            disabled={comparing&&i.source_row===left} onClick={()=>pick(i.source_row)}>
            <span>{label(i)}<small>{i.span} · Row {i.source_row}{i.review_identity?' · Check identity':''}</small></span>
            <ChevronRight size={15}/>
          </button>)}
          <Pager data={r} on={go}/>
        </>}</Load>
      </section>
      <section ref={view} tabIndex={-1} className="box sheet profile" aria-label="Selected players">
        <div className="headline"><h2>{comparing?'Side by side':'Player profile'}</h2>
          <button className="lite" onClick={()=>mode(!comparing)}><ArrowLeftRight size={15}/>{comparing?'End comparison':'Compare players'}</button></div>
        {comparing&&right!==undefined?
          <Load query={{source,left,right}} request={client.compare}>{c=>
            <div className="pair"><Card p={c.left} source={source}/><Card p={c.right} source={source}/></div>
          }</Load>:
          <Load query={{source,source_row:left}} request={client.profile}>{p=><>
            <div className="pair"><Card p={p.item} source={source}/>
              {comparing?<p className="band">Pick another row from the directory to compare with {label(p.item)}.</p>:
                <Distribution profile={p}/>}</div>
            {!comparing&&p.examples&&<Performances e={p.examples}/>}
          </>}</Load>}
        <p className="band">Each row covers its reported span. Dates and sample sizes can differ. Search only filters the directory. Team suffixes do not split a span. A dash means unavailable.</p>
        <div className="unavailable"><button disabled>Batter vs bowler</button>No delivery records for direct encounters.</div>
      </section>
    </div>
  </div>
}
