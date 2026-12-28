import { useEffect, useState } from 'react'
import type { ReactNode } from 'react'
import { ArrowLeft, ArrowRight, ChevronDown, RotateCcw, Search } from 'lucide-react'
import { latest } from './api.ts'

// The request key also guards the render before the next effect starts.
export function Load<Q,T>({query,request,children,delay=0}:{
  query:Q, request:(q:Q,s:AbortSignal)=>Promise<T>, children:(value:T)=>ReactNode, delay?:number
}) {
  const [attempt,setAttempt]=useState(0)
  const key=JSON.stringify([query,attempt])
  const [state,set]=useState<{key:string,data?:T,error?:string}>()
  useEffect(()=>{
    let stop:(()=>void)|undefined
    const timer=setTimeout(()=>{
      stop=latest(signal=>request(query,signal), data=>set({key,data}),error=>set({key,error}))
    },delay)
    return ()=>{clearTimeout(timer);stop?.()}
  },[key,request,delay])
  if (state?.key!==key) return <div role="status" className="box notice">Loading records…</div>
  if (state.error || !state.data) return <div role="alert" className="box notice">
    {state.error || 'No response.'} <button className="action" onClick={()=>setAttempt(i=>i+1)}>Retry</button>
  </div>
  return <>{children(state.data)}</>
}

export function Pick({title,options,value,on,all,disabled}:{
  title:string, options:readonly (string|number)[]|Record<string,string>, value?:string|number|null,
  on:(value:string)=>void, all?:string, disabled?:boolean
}) {
  const entries=Array.isArray(options)?options.map(x=>[String(x),String(x)]):Object.entries(options)
  return <label>{title}<span className="picker">
    <select value={value??''} onChange={e=>on(e.target.value)} disabled={disabled}>
      {all && <option value="">{all}</option>}
      {entries.map(([key,name])=><option value={key} key={key}>{name}</option>)}
    </select><ChevronDown size={15}/></span></label>
}
export function Find({title,value,on,hint}:{title:string,value:string,on:(s:string)=>void,hint:string}) {
  return <label className="finder">{title}<span className="picker">
    <input type="search" placeholder={hint} maxLength={60} value={value} onChange={e=>on(e.target.value)}/>
    <Search size={16}/></span></label>
}
export function Reset({on}:{on:()=>void}) {
  return <button className="reset" onClick={on}><RotateCcw size={15}/>Reset</button>
}
export function Pager({data,on}:{data:{page:number,page_size:number,total:number},on:(p:number)=>void}) {
  const {page,page_size,total}=data
  if(!total) return <div role="status" className="notice">No matching records. Change the filters or reset.</div>
  const pages=Math.ceil(total/page_size)
  return <div className="pager">
    <span aria-live="polite">{(page-1)*page_size+1}–{Math.min(total,page*page_size)} of {total}</span>
    <button disabled={page<=1} onClick={()=>on(page-1)} aria-label="Previous page"><ArrowLeft size={17}/></button>
    <b>{page} / {pages}</b>
    <button disabled={page>=pages} onClick={()=>on(page+1)} aria-label="Next page"><ArrowRight size={17}/></button>
  </div>
}
