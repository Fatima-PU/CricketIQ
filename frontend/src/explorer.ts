import { get } from './api.ts'
import * as api from './contract.ts'
import type { DetailParams, Identity, MatchesParams, DuelParams, StatsParams, Statistic } from './contract.ts'

export type Source = DetailParams['source']
export const sources = { B02:'Batting · runs', B03:'Batting · sixes', W02:'Bowling', F01:'Fielding', F02:'Wicketkeeping' }
export const metrics = {
  bat_runs:['Runs','Total runs in the reported span.'],
  bat_sr:['Strike rate','Runs per 100 balls faced. Higher ranks first.'],
  bat_avg:['Batting average','Runs per dismissal. Unknown not-outs leave the average unavailable.'],
  bat_sixes:['Sixes','Total sixes in the reported span.'],
  bowl_wickets:['Wickets','Total wickets credited to the bowler.'],
  bowl_economy:['Economy','Runs conceded per six legal balls. Lower ranks first.'],
  field_catches:['Catches','Catches taken as a fielder.'],
  keeper_dismissals:['Dismissals','Total wicketkeeping dismissals.'],
  keeper_catches:['Keeper catches','Catches taken behind the stumps.'],
  keeper_stumpings:['Stumpings','Total stumpings.'],
}
export type Metric = keyof typeof metrics
export const lists: Record<Source, Metric[]> = {
  B02:['bat_runs','bat_sr','bat_avg'], B03:['bat_sixes','bat_runs','bat_sr','bat_avg'],
  W02:['bowl_wickets','bowl_economy'], F01:['field_catches'],
  F02:['keeper_dismissals','keeper_catches','keeper_stumpings'],
}
export function measure(items:Statistic[], id:Statistic['metric_id']) {
  return items.find(m=>m.metric_id===id)?.value ?? null
}
export function searchTerm(text:string) {
  const term=text.trim()
  if (term && !/^[a-zA-Z0-9()./ -]{1,60}$/.test(term)) throw new Error('Use letters A–Z, numbers, spaces, dots, brackets ( ), / or -.')
  return term || undefined
}
export function profileURL({source,source_row}:DetailParams) {
  if(!Object.hasOwn(sources,source) || !Number.isSafeInteger(source_row) || source_row<1 || source_row>1000000)
    throw new Error('Unknown player reference.')
  return api.detailPath.replace('{source}',source).replace('{source_row}',String(source_row))
}
export function pair(source:Source,left:number,right:number) {
  if (left===right) throw new Error('Choose two different source rows.')
  return {source,left,right}
}
export function sideQuery(s:DuelParams, reverse=false):StatsParams {
  return {source:'team_innings',metric_id:'team_run_rate',group_by:'year',venue:s.venue,
    team:reverse?s.opponent:s.team,opponent:reverse?s.team:s.opponent}
}
export function matchQuery(q:MatchesParams) {
  if(q.opponent && (!q.team || q.team===q.opponent)) throw new Error('Choose two different teams.')
  return {...q,search:searchTerm(q.search??'')}
}
export function label(i:Identity) { return i.label.split(' (')[0] }
export function nameTag(value:string) {
  return value.split(' (')[0].split(' ').map(w=>w[0]).join('').slice(0,2).toUpperCase()
}

export const client = {
  async teams(q:DuelParams,s:AbortSignal) {
    if(q.team===q.opponent) throw new Error('Choose different sides.')
    const [duel,left,right,summary] = await Promise.all([
      get<api.DuelResponse>(api.duelPath,q,s),
      get<api.StatsResponse>(api.statsPath,sideQuery(q),s),
      get<api.StatsResponse>(api.statsPath,sideQuery(q,true),s),
      get<api.TeamsResponse>(api.teamsPath,{},s),
    ])
    if (!duel.outcomes || [left,right,summary].some(x=>x.data_version!==duel.data_version))
      throw new Error('Check that the current API is running and retry.')
    return {duel,left,right,summary}
  },
  async ranking(q:api.LeaderboardsParams,s:AbortSignal) {
    return get<api.LeaderboardsResponse>(api.leaderboardsPath,{...q,search:searchTerm(q.search??'')},s)
  },
  async players(q:api.PlayersParams,s:AbortSignal) {
    return get<api.PlayersResponse>(api.playersPath,{...q,search:searchTerm(q.search??'')},s)
  },
  async profile(q:DetailParams,s:AbortSignal) {
    const p = await get<api.DetailResponse>(profileURL(q),{},s)
    if (!p.distribution || p.source!==q.source || p.item.source_row!==q.source_row)
      throw new Error('Check the API version and the selected player.')
    return p
  },
  async compare(q:api.ComparisonParams,s:AbortSignal) {
    return get<api.ComparisonResponse>(api.comparisonPath,pair(q.source,q.left,q.right),s)
  },
  async matches(q:MatchesParams,s:AbortSignal) {
    return get<api.MatchesResponse>(api.matchesPath,matchQuery(q),s)
  }
}
