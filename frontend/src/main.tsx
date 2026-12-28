import { useEffect, useRef, useState } from 'react'
import { createRoot } from 'react-dom/client'
import { BookOpen, ChevronDown, CircleAlert, FilterX, RotateCcw, X, Info, Layers3, CalendarDays, MapPin, Shield, Swords } from 'lucide-react'
import { dashboard, defaults, latest, options } from './api.ts'
import type { Data, Options, Selection } from './api.ts'
import { Results } from './Results.tsx'
import Stadium from './Stadium.tsx'
import '@fontsource-variable/manrope'
import './style.css'

function Guide() {
  const ref = useRef<HTMLDialogElement>(null)
  return <>
    <button className="guide" onClick={() => ref.current?.showModal()}><BookOpen size={17}/>Data guide</button>
    <dialog ref={ref} aria-labelledby="guide-title">
      <button className="close" aria-label="Close guide" onClick={() => ref.current?.close()}><X size={20}/></button>
      <h2 id="guide-title">How to read these numbers</h2>
      <dl>
        <dt>Score lists</dt><dd>The highest and lowest totals lists cover selected innings. Scores between the two lists are missing. These records cannot describe a whole season.</dd>
        <dt>Candidate fixtures</dt><dd>One date, ground and team pair counts once, even when both batting scores appear. The source has no official match ID.</dd>
        <dt>Teams and runs</dt><dd>Each team contributes its own listed batting innings, including extras. Team counts cover batting sides in your selection.</dd>
        <dt>Run rate (RPO)</dt><dd>Runs per over. Six times the total runs divided by total legal balls. Short innings contribute fewer balls.</dd>
        <dt>Wickets lost</dt><dd>A dash means at least one score lacks a wicket count. A recorded zero is shown as zero.</dd>
        <dt>Calendar years</dt><dd>The chart keeps other calendar years for comparison. A gap means no listed score for that combination.</dd>
      </dl>
      <div className="unavailable"><button disabled>Season</button><button disabled>Toss</button> No verified season IDs or toss choices.</div>
    </dialog>
  </>
}

function Controls({values, selected, change}: {values: Options, selected: Selection, change: (s: Selection)=>void}) {
  const controls = [
    ['source','Score list',Layers3, Object.entries(values.sources).map(([k,v])=>[k,k==='team_innings'?'Both lists':v])],
    ['year','Calendar year',CalendarDays,[['','All years'],...values.years.map(y=>[String(y), String(y)])]],
    ['team','Batting team',Shield,[['','All teams'],...values.teams.filter(t=>t!==selected.opponent).map(t=>[t,t])]],
    ['opponent','Opponent',Swords,[['','All opponents'],...values.teams.filter(t=>t!==selected.team).map(t=>[t,t])]],
    ['venue','Venue',MapPin,[['','All venues'],...values.venues.map(v=>[v,v])]],
  ] as const
  return <section className="filters box" aria-label="Overview filters">
    {controls.map(([key,label,Icon,choices])=>
      <label key={key}><span>{label}</span><div className="select">
        <Icon aria-hidden size={17}/>
        <select aria-label={label} value={selected[key]??''} onChange={e=>{
          const value = e.target.value
          change({...selected,[key]:value === '' ? undefined : key==='year' ? Number(value) : value})
        }}>
          {choices.map(([key,display])=><option key={key} value={key}>{display}</option>)}
        </select><ChevronDown aria-hidden size={15}/>
      </div></label>)}
    <button className="reset" onClick={()=>change(defaults)}><RotateCcw size={15}/>Reset</button>
  </section>
}

function App() {
  const [filters,setFilters] = useState<Options>()
  const [selection,setSelection] = useState<Selection>(defaults)
  const [result,setResult] = useState<Data>()
  const [error,setError] = useState('')
  const [attempt,retry] = useState(0)
  useEffect(()=> latest(options,setFilters,setError), [attempt])
  useEffect(()=>{
    if (!filters) return
    return latest(signal => dashboard(filters,selection,signal), setResult, setError)
  }, [filters,selection])
  function change(next: Selection) {
    setResult(undefined)
    setError('')
    setSelection({...next})
  }
  function reconnect() {
    setFilters(undefined)
    setError('')
    setResult(undefined)
    retry(n=>n+1)
  }
  const empty = result?.summary.selected_innings === 0
  return <>
    <a href="#dashboard" className="skip">Skip to filters</a>
    <header>
      <div className="bar wrap">
        <div className="brand"><img alt="" src="/mark.svg"/>Cricket<span>IQ</span></div>
        <div className="tools">
          <span className={'connection '+(error?'offline':filters?'ready':'')}><i/>
            {error?'Data unavailable':filters?'API connected':'Connecting'}</span>
          <Guide/>
        </div>
      </div>
      <div className="hero"><Stadium/><div className="wrap">
        <div className="league">Pakistan Super League{filters && <span>{filters.years[0]}–{filters.years.at(-1)}</span>}</div>
        <h1>Performance overview</h1>
      </div></div>
    </header>
    <main id="dashboard" className="wrap" tabIndex={-1}>
      {filters&&<Controls values={filters} selected={selection} change={change}/>}
      {error ? <section role="alert" className="box message">
        <CircleAlert/><h2>Couldn’t load the dashboard</h2><p>{error}</p>
        <div><button className="action" onClick={reconnect}>Retry</button>
          {filters&&<button className="reset" onClick={()=>change(defaults)}>Reset filters</button>}</div>
      </section> : !filters || !result ? <section className="box message" role="status">
        <span className="spinner"/>Loading selected innings…</section> :
      empty ? <section className="box message" role="status">
        <FilterX/><h2>No listed innings</h2>
        <p>No records match these filters. Try a different year, team or score list.</p>
        <button className="action" onClick={()=>change(defaults)}>Reset filters</button>
      </section> : <Results data={result} selection={selection} change={change}/>}
      <footer>
        <span><Info size={15}/>Selected scores only. Calendar years have incomplete coverage.</span>
        <span>Source · <a href="https://www.kaggle.com/datasets/muhammadkhalid/pakistan-super-league-datasets" target="_blank" rel="noreferrer">Muhammad Khalid, Kaggle</a>
        {filters&&' · '+filters.data_version}</span>
      </footer>
    </main>
  </>
}

createRoot(document.getElementById('root')!).render(<App/>)
