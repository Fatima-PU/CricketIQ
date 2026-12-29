import {useEffect, useRef, useState} from 'react'
import {ArrowUp, ArrowUpRight, MessageCircle, Plus, Trophy, Users, ChartNoAxesCombined, Sparkles} from 'lucide-react'
import {ask, prompts, resolveTurn, suggestions} from './ask.ts'
import {Reply} from './ChatCards.tsx'
import type {Answer} from './contract.ts'
import './assistant.css'

type Turn={id:number;question:string;resolved:string;choice?:number;answer?:Answer;error?:boolean}
const ideas=[
  [Users,'Compare players','Compare Babar Azam and Fakhar Zaman'],
  [ChartNoAxesCombined,'Head to head','Lahore Qalandars vs Karachi Kings'],
  [Trophy,'See rankings','Top 5 wicket takers'],
  [Sparkles,'Predict a match','Predict Multan Sultans vs Quetta Gladiators'],
] as const

export default function Assistant(){
  const [edition,setEdition]=useState(8)
  const [turns,set]=useState<Turn[]>([])
  const [draft,type]=useState('')
  const [pending,busy]=useState(false)
  const log=useRef<HTMLDivElement>(null)
  const active=useRef<AbortController|null>(null)
  const input=useRef<HTMLInputElement>(null)
  const next=useRef(0)
  const last=turns.at(-1)?.answer
  useEffect(()=>()=>active.current?.abort(),[])
  useEffect(()=>{
    const p=log.current, item=p?.querySelector<HTMLElement>('article:last-of-type')
    if(p && item)p.scrollTop=Math.min(p.scrollHeight-p.clientHeight,item.offsetTop-14)
  },[turns])
  function clear(){
    active.current?.abort()
    active.current=null
    setEdition(8);set([]); busy(false); type(''); input.current?.focus()
  }
  async function send(question:string,choice?:number,resolved=resolveTurn(question,last)){
    question=question.trim()
    if(!question || active.current)return
    const controller=new AbortController()
    active.current=controller
    const turn={id:++next.current,question,choice,resolved}
    const prior=turns.slice(-19)
    set([...prior,turn]);busy(true);type('')
    try{
      const answer=await ask({question:resolved,choice},controller.signal)
      if(!controller.signal.aborted)set([...prior,{...turn,answer}])
    }catch{
      if(!controller.signal.aborted)set([...prior,{...turn,error:true}])
    }finally{
      if(active.current===controller){active.current=null;busy(false)}
    }
  }
  return <div className="askGrid">
    <section className="box conversation" aria-label="CricketIQ conversation">
      <div className="chatTitle"><MessageCircle size={20}/><h2>Assistant</h2>
        <button aria-label="Clear" onClick={clear}><Plus size={16}/>New chat</button></div>
      <div className="history" role="log" aria-live="polite" ref={log} tabIndex={0}>
        {!turns.length && <div className="welcome">
          <img src="/mark.svg" alt=""/><h2>What would you like to explore?</h2>
          <p>Ask in English or Roman Urdu. Try “Babar ne kitne runs banaye?”</p>
          <div className="chatIdeas">{ideas.map(([Icon,title,q])=>
            <button key={title} onClick={()=>send(q)}><Icon size={19}/>{title}<ArrowUpRight size={15}/></button>)}</div>
        </div>}
        {turns.map(({id,question,resolved,choice,answer,error})=><article key={id}>
          <div className="question">{question}{choice && ' · row '+choice}
            {resolved!==question && <small>Using · {resolved}</small>}</div>
          {answer?<Reply a={answer} onPick={row=>send(question,row,resolved)} busy={pending}/>:
            error?<div role="alert">Couldn’t verify that answer. Check the API and data files. <button className="pick" disabled={pending}
              onClick={()=>send(question,choice,resolved)}>Retry</button></div>:
            <p role="status" className="chatThinking"><i/><i/><i/>Checking the records…</p>}
        </article>)}
        {last && <div className="chatChips">{suggestions(last).filter(q=>q!==turns.at(-1)?.resolved).map(q=>
          <button key={q} onClick={()=>send(q)}>{q}</button>)}</div>}
      </div>
      <form onSubmit={e=>{e.preventDefault();void send(draft)}}>
        <div><input ref={input} aria-label="Ask CricketIQ" value={draft} maxLength={320}
          placeholder="Ask about PSL records…" onChange={e=>type(e.target.value)}/>
          <button aria-label="Send question" disabled={pending||!draft.trim()}><ArrowUp size={20}/></button></div>
        <small>Follow-ups use the last answer. Leaving this page clears the chat.</small>
      </form>
    </section>
    <aside className="box suggestions">
      <div className="archiveSelect">
        <label htmlFor="edition">PSL archive</label>
        <select id="edition" value={edition} onChange={e=>setEdition(Number(e.target.value))}>
          {Array.from({length:11},(_,i)=>11-i).map(n=>
            <option value={n} key={n}>PSL {n} · {2015+n}</option>)}
        </select>
        <div>
          <button disabled={pending} onClick={()=>send('PSL '+edition+' summary')}>Season recap</button>
          <button disabled={pending} onClick={()=>send('PSL '+edition+' final result')}>Final</button>
          {[8,9,11].includes(edition) && <>
            <button disabled={pending} onClick={()=>send('PSL '+edition+' playoff format')}>Playoffs</button>
            <button disabled={pending} onClick={()=>send('PSL '+edition+' standings on equal points')}>Equal points</button>
          </>}
        </div>
        <small>Finals and awards for PSL 1–11. Selected rules for 8, 9 and 11.</small>
      </div>
      <h2>Try a question</h2>
      {prompts.map(q=><button disabled={pending} key={q} onClick={()=>send(q,undefined,q)}>{q}<ArrowUpRight size={16}/></button>)}
      <p>Statistics use Kaggle lists. Forecasts use Cricsheet. Season notes link to PCB and PSL sources.</p>
    </aside>
  </div>
}
