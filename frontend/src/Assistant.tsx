import { useEffect, useRef, useState } from 'react'
import { ArrowUp, ArrowUpRight, BookOpen, MessageCircle, RotateCcw } from 'lucide-react'
import { ask, labels, prompts, scope, value } from './ask.ts'
import type { Answer, Stats } from './contract.ts'
import './assistant.css'

function NumberCard({stats}: {stats: Stats}) {
  const s = stats.summary
  return <section className="answerStat">
    <small>{scope(stats)}</small>
    <div><strong>{value(s)}</strong> {s.value !== null && s.unit}</div>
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

type Turn = {question:string; choice?:number; answer?:Answer; error?:boolean}
export default function Assistant() {
  const [turns, set] = useState<Turn[]>([])
  const [draft, type] = useState('')
  const [pending,busy] = useState(false)
  const log = useRef<HTMLDivElement>(null)
  const active = useRef<AbortController | null>(null)
  const input = useRef<HTMLInputElement>(null)
  useEffect(()=>()=>active.current?.abort(),[])
  useEffect(()=>{
    const p=log.current
    if(p) p.scrollTop=p.scrollHeight
  },[turns])
  function clear() {
    active.current?.abort()
    active.current=null
    set([]); busy(false); type(''); input.current?.focus()
  }
  async function send(question:string, choice?:number) {
    question=question.trim()
    if (!question || active.current) return
    const controller=new AbortController()
    active.current=controller
    const turn={question,choice}
    const prior=turns.slice(-19)
    set([...prior,turn]); busy(true); type('')
    try {
      const answer=await ask(turn,controller.signal)
      if(!controller.signal.aborted) set([...prior,{...turn,answer}])
    } catch {
      if (!controller.signal.aborted) set([...prior,{...turn,error:true}])
    } finally {
      if (active.current===controller) { active.current=null; busy(false) }
    }
  }
  return <div className="askGrid">
    <section className="box conversation" aria-label="CricketIQ conversation">
      <div className="chatTitle"><MessageCircle size={20}/> <h2>Assistant</h2>
        <button onClick={clear} disabled={!turns.length && !draft}><RotateCcw size={15}/>Clear</button></div>
      <div className="history" role="log" aria-live="polite" ref={log} tabIndex={0}>
        {!turns.length && <div className="welcome">
          <img src="/mark.svg" alt=""/>
          <h2>What would you like to know?</h2>
          <p>Ask about one player or team at a time. Check the source behind each result.</p>
          <button disabled={pending} onClick={()=>send(prompts[0])}>{prompts[0]} <ArrowUpRight size={16}/></button>
        </div>}
        {turns.map(({question,choice,answer:a,error},i)=><article key={i}>
          <div className="question">{question}{choice && ' · row '+choice}</div>
          {a ? <div className="response">
            <b><img src="/mark.svg" alt=""/>{labels[a.mode]}</b>
            <p>{a.message}</p>
            {a.stats && <NumberCard stats={a.stats}/>}
            {a.citations.map(c=><details key={c.id} onToggle={e=>{
              const p=log.current
              if(p && e.currentTarget.open) p.scrollTop=p.scrollHeight
            }}><summary><BookOpen size={14}/> {c.title}</summary>
              <p>{c.text}</p>
              <small>{c.publisher} · {c.dataset} · {c.season || 'No verified edition'} · reviewed {c.review_date}</small>
              <small>{c.path} · {c.section} · line {c.line}</small>
            </details>)}
            {a.choices.map(x=><button className="pick" key={x.row} disabled={pending}
              onClick={()=>send(question,x.row)}>{x.label} · {x.span} · {x.source} row {x.row}</button>)}
          </div> : error ? <div role="alert">No reply. Check the API or rephrase your question. <button className="pick" disabled={pending} onClick={()=>send(question,choice)}>Retry</button></div>
              : <p role="status">Checking the records…</p>}
        </article>)}
      </div>
      <form onSubmit={e=>{e.preventDefault();void send(draft)}}>
        <div><input ref={input} aria-label="Ask CricketIQ" value={draft} maxLength={320}
          placeholder="Ask about selected PSL records…" onChange={e=>type(e.target.value)}/>
          <button aria-label="Send question" disabled={pending||!draft.trim()}><ArrowUp size={20}/></button></div>
        <small>Each question stands alone. Leaving this page clears the chat.</small>
      </form>
    </section>
    <aside className="box suggestions">
      <h2>Try a question</h2>
      {prompts.map(q=><button disabled={pending} key={q} onClick={()=>send(q)}>{q}<ArrowUpRight size={16}/></button>)}
      <p>Player data covers reported spans. Use a calendar year with team totals. Official season rules are unavailable.</p>
    </aside>
  </div>
}
