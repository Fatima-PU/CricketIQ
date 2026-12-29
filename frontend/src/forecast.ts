import { address } from './api.ts'
import { predictPath } from './contract.ts'
import type { PredictBody, Forecast } from './contract.ts'

export function shares(p:number) {
  const tenths = Math.round(p*1000)
  return [(tenths/10).toFixed(1)+'%',((1000-tenths)/10).toFixed(1)+'%']
}

export async function matchup(body:PredictBody,signal:AbortSignal):Promise<Forecast> {
  const base=import.meta.env?.VITE_API_BASE_URL || 'http://127.0.0.1:8000'
  const resp=await fetch(address(base,predictPath,{}),{method:'POST',signal,
    headers:{'Content-Type':'application/json'},credentials:'omit',body:JSON.stringify(body)})
  if(!resp.ok) throw new Error(resp.status===503 ? 'Forecast unavailable. Restore the model snapshot and restart the API.' : 'Check the teams and the prediction API.')
  const data:Forecast=await resp.json()
  const a=data?.first, b=data?.second
  if(!a || !b || a.team!==body.first || b.team!==body.second || a.team===b.team ||
    ![a.probability,b.probability].every(n=>Number.isFinite(n)&&n>=0&&n<=1) ||
    Math.abs(a.probability+b.probability-1)>1e-8 || !data.importance?.length ||
    !data.evaluation?.forest?.n || !data.evaluation?.baseline?.n || !data.teams?.includes(a.team) ||
    !data.teams.includes(b.team) || !(data.trained_through<data.cutoff && data.cutoff<data.as_of))
    throw new Error('The forecast does not match this selection.')
  return data
}
