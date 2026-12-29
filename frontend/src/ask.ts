import { address } from './api.ts'
import { assistantPath } from './contract.ts'
import type { AssistantBody, Answer, Statistic, Stats } from './contract.ts'

export const prompts = [
  'What is batting strike rate?',
  'How many runs did Babar Azam score?',
  'Explain bowling economy and show Rashid Khan’s economy',
  'Multan Sultans run rate in Rawalpindi 2023 T01',
  'Mohammad Irfan wickets',
  'PSL 8 standings on equal points',
]
export const labels = {
  retrieval_only: 'Retrieved passage · partial',
  local_extract: 'Local model · excerpt',
  statistics: 'Verified statistics',
  comparison: 'Comparison',
  ranking: 'Rankings',
  prediction: 'Pre-toss forecast',
  notice: 'CricketIQ',
}

export function value(s: Statistic) {
  if (s.value == null) return s.reason === 'no_records' ? 'No listed records' : 'Not reported'
  return ['team_run_rate','bat_sr','bat_avg','bowl_economy','decided_win_pct'].includes(s.metric_id)
    ? s.value.toFixed(2) : s.value.toLocaleString('en-US')
}
export function scope(s: Stats) {
  return [s.identity?.label, s.span, s.source, s.data_version,
    ...Object.entries(s.filters).map(([k,v])=> k.replaceAll('_',' ')+' '+v)].filter(Boolean).join(' · ')
}
export async function ask(body: AssistantBody, signal: AbortSignal): Promise<Answer> {
  const base = import.meta.env?.VITE_API_BASE_URL || 'http://127.0.0.1:8000'
  const result = await fetch(address(base,assistantPath,{}), {
    method:'POST', signal, headers:{'Content-Type':'application/json'}, credentials:'omit',
    cache:'no-store', body:JSON.stringify(body),
  })
  if (!result.ok) throw Error(result.status === 422 ? 'Check your question and try again.' :
    'Could not reach the assistant. Check the API and try again.')
  const a: Answer = await result.json()
  if (!a?.message || !Object.hasOwn(labels,a.mode) || !Array.isArray(a.citations)
    || !Array.isArray(a.choices) || (a.stats && (a.stats.data_version!=='v1' || !a.stats.summary))
    || (['comparison','ranking'].includes(a.mode) && (!a.table?.source || !a.table.headers.length ||
        !a.table.rows.every(r=>r.length===a.table!.headers.length)))
    || (a.mode==='prediction' && !validForecast(a.forecast))
    || (a.mode!=='prediction' && a.forecast)
    || (a.mode==='statistics' && !a.stats)
    || (['retrieval_only','local_extract'].includes(a.mode) && !a.citations.length))
    throw Error('Incomplete assistant response.')
  return a
}

function validForecast(f:Answer['forecast']){
  return f && f.first?.team && f.second?.team && f.first.team!==f.second.team &&
    [f.first,f.second].every(t=>Number.isFinite(t.probability)&&t.probability>=0&&t.probability<=1) &&
    Math.abs(f.first.probability+f.second.probability-1)<1e-8 &&
    f.evaluation?.forest?.n>0 && f.evaluation.baseline?.n===f.evaluation.forest.n &&
    f.trained_through<f.cutoff && f.cutoff<f.as_of
}

// Only send one resolved question. Never send transcripts or guessed row IDs.
export function resolveTurn(raw:string,a?:Answer){
  const q=raw.trim()
  const name=a?.stats?.identity?.label.split(' (')[0]
  if(name){
    const follow=q.replace(/\b(he|his|him|uska|uski|uske|usko|usay|usne)\b/gi,name)
      .replace(/^what about /i,'').replace(/^aur /i,'')
    if(follow!==q && follow.includes(name))return follow
    if(/^(?:and |aur |what about )?(?:strike rate|batting average|average|sixes|runs|economy|wickets)\s*\??$/i.test(q))
      return name+' '+follow.replace(/^and /i,'')
    if(/^(and |aur |what about )[\w -]+\??$/i.test(q)){
      const metric=({bat_runs:'runs',bat_sr:'strike rate',bat_avg:'average',bat_sixes:'sixes',
        bowl_wickets:'wickets',bowl_economy:'economy'} as Record<string,string>)[a!.stats!.summary.metric_id]
      if(metric)return q.replace(/^(and |aur |what about )/i,'').replace(/\?$/,'')+' '+metric
    }
  }
  const pair=a?.forecast?[a.forecast.first.team,a.forecast.second.team]:a?.teams
  if(pair?.length===2){
    if(/^(who will win|predict|predict this match|kon jeetay ga|kaun jeetega|prediction)\??$/i.test(q))return 'Predict '+pair.join(' vs ')
    if(/^(compare them|head[ -]to[ -]head|h2h)\??$/i.test(q))return 'Compare '+pair.join(' and ')
    if(/^swap( teams)?\??$/i.test(q))return (a?.forecast?'Predict ':'Compare ')+[...pair].reverse().join(' vs ')
  }
  return q
}

export function suggestions(a:Answer){
  const name=a.stats?.identity?.label.split(' (')[0]
  if(name && !a.stats?.identity?.review_identity){
    if(a.stats?.source==='W02')return [name+' wickets',name+' economy','Top 5 wicket takers']
    return [name+' runs',name+' strike rate','Compare '+name+' and '+(name==='Babar Azam'?'Fakhar Zaman':'Babar Azam')]
  }
  if(a.teams?.length===2)return ['Predict '+a.teams.join(' vs '),'Compare '+a.teams.join(' and ')+' win percentage']
  if(a.forecast)return ['Predict '+a.forecast.second.team+' vs '+a.forecast.first.team]
  if(a.mode==='ranking')return ['Top 5 wickets','Top 5 sixes','Best bowling economy']
  return []
}
