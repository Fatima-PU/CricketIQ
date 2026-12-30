import { lazy, Suspense, useEffect, useRef, useState } from 'react'
import { createRoot } from 'react-dom/client'
import { BookOpen, ChevronDown, CircleAlert, FilterX, RotateCcw, X, Layers3, CalendarDays, MapPin, Shield, Swords } from 'lucide-react'
import { dashboard, defaults, latest, options } from './api.ts'
import type { Data, Options, Selection } from './api.ts'
import { Results } from './Results.tsx'
import Stadium from './Stadium.tsx'
import '@fontsource-variable/manrope'
import './style.css'
import './explorer.css'
import Prediction from './Prediction.tsx'
import Assistant from './Assistant.tsx'
import type { DetailParams, MatchesParams } from './contract.ts'
import Rankings from './Rankings.tsx'
import Players from './Players.tsx'
import Matches from './Matches.tsx'
import Welcome from './Welcome.tsx'

const Teams=lazy(()=>import('./Teams.tsx'))
const pages={Overview:'Performance overview',Teams:'Team comparison',Rankings:'Player rankings',Players:'Player profiles',Matches:'Match explorer',Prediction:'Match prediction',Assistant:'Ask CricketIQ'}
type Page=keyof typeof pages

function Guide({version}: {version?: string}) {
  const ref = useRef<HTMLDialogElement>(null)
  return <>
    <button className="guide" onClick={() => ref.current?.showModal()}><BookOpen size={17}/>Data guide</button>
    <dialog ref={ref} aria-labelledby="guide-title">
      <button className="close" aria-label="Close guide" onClick={() => ref.current?.close()}><X size={20}/></button>
      <h2 id="guide-title">How to read these numbers</h2>
      <dl>
        <dt>Data source{version && ' · '+version}</dt>
        <dd><a href="https://www.kaggle.com/datasets/muhammadkhalid/pakistan-super-league-datasets" target="_blank" rel="noopener noreferrer">Muhammad Khalid, Kaggle</a> · ESPNcricinfo · <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. CricketIQ cleans the fields, links provisional fixtures and calculates rates.</dd>
        <dt>Coverage</dt><dd>The score lists cover selected innings. Calendar years are incomplete, and player records can span different periods.</dd>
        <dt>Prediction</dt><dd>Forecasts on the Prediction page and in chat use PSL matches from 2016 through 3 May 2026. Data from <a href="https://cricsheet.org/downloads/">Cricsheet</a> (<a href="https://opendatacommons.org/licenses/by/1-0/">ODC-By 1.0</a>).</dd>
        <dt>PSL archive</dt><dd>PCB and PSL sources cover finals and awards for PSL 1–11 and selected rules for PSL 8, 9 and 11.</dd>
        <dt>Assistant</dt><dd>Follow-ups use the previous answer. Leaving this page clears the chat.</dd>
        <dt>Forecast method</dt><dd>Estimates use past results for a hypothetical meeting on 4 May 2026. No live score, toss or lineup enters the model. Win rates start with one win and one loss. Feature importance measures average impurity reduction across the forest.</dd>
        <dt>Score lists</dt><dd>The highest and lowest totals lists omit the scores between them. Compare only the innings shown.</dd>
        <dt>Candidate fixtures</dt><dd>One date, ground and team pair counts once, even when both batting scores appear. The source has no official match ID.</dd>
        <dt>Teams and runs</dt><dd>Each team contributes its own listed batting innings, including extras. Team counts cover batting sides in your selection.</dd>
        <dt>Run rate (RPO)</dt><dd>Runs per over. Six times the total runs divided by total legal balls. Short innings contribute fewer balls.</dd>
        <dt>Wickets lost</dt><dd>The card adds only reported wicket counts. Partial shows how many selected innings provided a count. A dash means none did. A recorded zero stays zero.</dd>
        <dt>Calendar years</dt><dd>The chart keeps other calendar years for comparison. A gap means no listed score for that combination.</dd>
        <dt>Team results</dt><dd>Each listed fixture counts once. Conflicting result markers leave it unresolved. Team records cover all T03 spans regardless of pair filters. Wins include tie-breaks. No-results are excluded. T03 and L01 report separate win counts.</dd>
        <dt>Player records</dt><dd>Search preserves overall ranks. Lower economy ranks first. Each player row covers its own period, including all listed teams. Selected performances match display names only.</dd>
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
  const [page,show]=useState<Page>('Overview')
  const [match,setMatch]=useState<MatchesParams>({})
  const [player,setPlayer]=useState<DetailParams>()
  function visit(next:Page,fixture:MatchesParams={},row?:DetailParams) {
    if(next===page) return
    show(next); setMatch(fixture); setPlayer(row)
    if(filters) { setError(''); setResult(undefined) }
    window.scrollTo(0,0)
    requestAnimationFrame(()=>document.querySelector<HTMLElement>('#dashboard')?.focus({preventScroll:true}))
  }
  const [filters,setFilters] = useState<Options>()
  const [selection,setSelection] = useState<Selection>(defaults)
  const [result,setResult] = useState<Data>()
  const [error,setError] = useState('')
  const [attempt,retry] = useState(0)
  useEffect(()=> latest(options,setFilters,setError), [attempt])
  useEffect(()=>{
    if (!filters || page!=='Overview') return
    return latest(signal => dashboard(filters,selection,signal), setResult, setError)
  }, [filters,selection,page])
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
    <a href="#dashboard" className="skip">Skip to content</a>
    <header>
      <div className="bar wrap">
        <a className="brand" href="#welcome" aria-label="CricketIQ welcome page"><img alt="" src="/mark.svg"/>Cricket<span>IQ</span></a>
        <nav aria-label="CricketIQ">{(Object.keys(pages) as Page[]).map(k=>
          <button key={k} aria-current={page===k?'page':undefined} onClick={()=>visit(k)}>{k}</button>)}</nav>
        <div className="tools">
          {page==='Overview'&&<span className={'connection '+(error?'offline':filters?'ready':'')}><i/>
            {error?'Data unavailable':filters?'API connected':'Connecting'}</span>}
          <Guide version={filters?.data_version}/>
        </div>
      </div>
      <div className="hero"><Stadium/><div className="wrap">
        <div className="league">Pakistan Super League{page!=='Rankings'&&page!=='Players'&&page!=='Assistant'&&page!=='Prediction'&&filters && <span>{filters.years[0]}–{filters.years.at(-1)}</span>}</div>
        <h1>{pages[page]}</h1>
      </div></div>
    </header>
    <main id="dashboard" className="wrap" tabIndex={-1}>
      {page==='Prediction' ? <Prediction/> : page==='Assistant' ? <Assistant/> : filters && page!=='Overview' ?
        <Suspense fallback={<div className="box notice" role="status">Loading explorer…</div>}>
          {page==='Teams'?<Teams options={filters} open={q=>visit('Matches',q)}/>:
            page==='Rankings'?<Rankings open={p=>visit('Players',{},p)}/>:
            page==='Players'?<Players initial={player}/>:<Matches options={filters} initial={match}/>}
        </Suspense> : <>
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
      </>}
    </main>
  </>
}

function Entry() {
  const [dashboardOpen, setDashboardOpen] = useState(() => location.hash === '#dashboard')
  const previous = useRef(dashboardOpen)

  useEffect(() => {
    const sync = () => setDashboardOpen(location.hash === '#dashboard')
    window.addEventListener('hashchange', sync)
    return () => window.removeEventListener('hashchange', sync)
  }, [])

  useEffect(() => {
    document.title = dashboardOpen ? 'PSL overview | CricketIQ' : 'CricketIQ | University of the Punjab'
    if (previous.current === dashboardOpen) return
    previous.current = dashboardOpen
    window.scrollTo(0, 0)
    document.getElementById(dashboardOpen ? 'dashboard' : 'project-name')?.focus({preventScroll:true})
  }, [dashboardOpen])

  return dashboardOpen ? <App/> : <Welcome/>
}

createRoot(document.getElementById('root')!).render(<Entry/>)
