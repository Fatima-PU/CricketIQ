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
    || (a.mode==='statistics' && !a.stats)
    || (['retrieval_only','local_extract'].includes(a.mode) && !a.citations.length))
    throw Error('Incomplete assistant response.')
  return a
}
