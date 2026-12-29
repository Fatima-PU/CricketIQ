import {useRef,useState} from 'react'
import {BookOpen, Check, Copy, TriangleAlert} from 'lucide-react'
import {labels,scope,value} from './ask.ts'
import {shares} from './forecast.ts'
import type {Answer, ChatTable, Forecast, Stats} from './contract.ts'

function NumberCard({stats}: {stats: Stats}) {
  const s=stats.summary
  return <section className="answerStat">
    <small>{scope(stats)}</small>
    <strong>{value(s)}</strong> {s.value!==null && s.unit}
    <span>{s.usable_rows} of {s.rows} rows usable
      {s.metric_id==='team_run_rate' && s.value!==null && <> · {s.numerator} runs from {s.denominator} legal balls</>}
    </span>
    <details><summary>Calculation and scope</summary>
      <p>{stats.scope}</p>
      <p>GET /api/v1/stats · {s.metric_id}</p>
      <p>API value {s.value ?? s.reason} {s.value!==null && s.unit}</p>
    </details>
  </section>
}

function Matrix({t}:{t:ChatTable}){
  return <div className="chatMatrix">
    <table><caption>{t.title}</caption>
      <thead><tr>{t.headers.map((h,i)=><th key={i} scope="col">{h}</th>)}</tr></thead>
      <tbody>{t.rows.map((r,i)=><tr key={i}>{r.map((cell,j)=><td key={j}>{cell}</td>)}</tr>)}</tbody>
    </table>
    <small>{t.note}</small><small>{t.source}</small>
  </div>
}

function Odds({f}:{f:Forecast}){
  const [x,y]=shares(f.first.probability)
  const {forest,baseline}=f.evaluation
  return <div className="chatOdds">
    <section>
      <div>{f.first.team}<strong>{x}</strong></div><div>{f.second.team}<strong>{y}</strong></div>
      <i><span style={{width:x}}/></i>
      <small>{f.first.meetings} previous meetings · as of {f.as_of}</small>
    </section>
    <small><TriangleAlert size={14}/> Uncalibrated estimates. On {forest.n} held-out matches the forest scored {(100*forest.accuracy).toFixed(1)}% and the baseline {(100*baseline.accuracy).toFixed(1)}%.</small>
    <small><a href="https://cricsheet.org/downloads/">Cricsheet</a> · <a href="https://opendatacommons.org/licenses/by/1-0/">ODC-By 1.0</a> · {f.version} · /api/v1/predict</small>
  </div>
}

export function Reply({a,onPick,busy}:{a:Answer;onPick:(row:number)=>void;busy:boolean}){
  const ref=useRef<HTMLDivElement>(null)
  const [copied,set]=useState('')
  async function copy(){
    const answer=ref.current?.innerText??''
    const refs=a.citations.map(c=>c.url?c.title+' · '+c.section+' · '+c.url:c.path+' · '+c.section+' · line '+c.line)
    try{
      await navigator.clipboard.writeText([answer,...refs].join('\n'))
      set('Copied')
    }catch{set('Select text to copy')}
    setTimeout(()=>set(''),1800)
  }
  return <div className="response">
    <b><img src="/mark.svg" alt=""/>{labels[a.mode]}
      <button type="button" className="copyTurn" aria-label="Copy answer" onClick={copy}>
        {copied==='Copied'?<Check size={15}/>:<Copy size={15}/>}{copied||'Copy'}
      </button>
    </b>
    <div ref={ref}>
      {a.mode==='edition'?a.citations.map(c=><section key={c.id} className="archiveAnswer">
        <h3>{c.title} · {Number(c.season?.slice(4))+2015}</h3>
        <p>{c.text.split(' · ').slice(1).join(' · ')}</p>
        <a href={c.url!} target="_blank" rel="noopener noreferrer">{c.publisher} ↗</a>
        <small>{c.section} · {c.source_date}</small>
      </section>):<p>{a.message}</p>}
      {a.stats && <NumberCard stats={a.stats}/>}
      {a.table && <Matrix t={a.table}/>}
      {a.forecast && <Odds f={a.forecast}/>}
    </div>
    {a.mode!=='edition' && a.citations.map(c=><details key={c.id} onToggle={e=>{
      if(e.currentTarget.open)e.currentTarget.scrollIntoView({block:'nearest'})
    }}><summary><BookOpen size={14}/> {c.title}</summary>
      <p>{c.text}</p>
      <small>{c.publisher} · {c.dataset} · {c.season || 'No verified edition'} · reviewed {c.review_date}</small>
      <small>{c.path} · {c.section} · line {c.line}</small>
    </details>)}
    {a.choices.map(x=><button key={x.row} disabled={busy} className="pick" onClick={()=>onPick(x.row)}>
      {x.label} · {x.span} · {x.source} row {x.row}</button>)}
  </div>
}
