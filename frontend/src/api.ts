import { filtersPath, overviewPath, statsPath } from './contract.ts'
import type { FiltersResponse, OverviewParams, OverviewResponse, StatsParams, StatsResponse } from './contract.ts'

export type Selection = OverviewParams & { source: NonNullable<OverviewParams['source']> }
export const defaults: Selection = { source: 'team_innings' }
export type Data = Awaited<ReturnType<typeof dashboard>>
export type Options = FiltersResponse

export function address(base: string, path: string, params: Record<string, string | number | null | undefined>) {
  if (base === 'same-origin') base = window.location.origin
  const url = new URL(base.replace(/\/+$/, '') + path)
  if (!['https:', 'http:'].includes(url.protocol) || url.username || url.password || url.hash || url.search) {
    throw new Error('Check the public API address.')
  }
  for (const [key, value] of Object.entries(params)) {
    if (value != null && value !== '') url.searchParams.set(key, String(value))
  }
  return url
}

export async function get<T>(path: string, query: Record<string, string | number | null | undefined>, signal: AbortSignal): Promise<T> {
  const base = import.meta.env?.VITE_API_BASE_URL || 'http://127.0.0.1:8000'
  const response = await fetch(address(base, path, query), {
    signal, credentials: 'omit', cache: 'no-store', headers: { Accept: 'application/json' },
  })
  if (!response.ok) {
    if (response.status === 503) throw new Error('The API could not load the processed tables. Check v1 and restart FastAPI.')
    if (response.status === 422) throw new Error('The API rejected this selection. Reset the filters and try again.')
    throw new Error('The API returned HTTP ' + response.status + '. Check the server and retry.')
  }
  return response.json()
}

export async function options(signal: AbortSignal) {
  const result = await get<FiltersResponse>(filtersPath, {}, signal)
  if (!result?.years?.length || !result.venues?.length || !result.teams?.length || !result.sources?.team_innings) {
    throw new Error('The API returned incomplete filter choices.')
  }
  return result
}

export function queries(selection: Selection) {
  // A selected year narrows the cards and ranking. Preserve historical context in the chart.
  const { year: _year, ...history } = selection
  const annual = { ...history, group_by: 'year', metric_id: 'team_run_rate' } satisfies StatsParams
  const teams = { ...selection, group_by: 'team', metric_id: 'team_runs' } satisfies StatsParams
  return { annual, teams }
}

export async function dashboard(filters: Options, selection: Selection, signal: AbortSignal) {
  const args = queries(selection)
  const [summary, annual, teams] = await Promise.all([
    get<OverviewResponse>(overviewPath, selection, signal),
    get<StatsResponse>(statsPath, args.annual, signal),
    get<StatsResponse>(statsPath, args.teams, signal),
  ])
  if ([summary, annual, teams].some(x => x.data_version !== filters.data_version || x.source !== selection.source)
      || annual.group_by !== 'year' || teams.group_by !== 'team' || !annual.groups || !teams.groups
      || teams.summary.rows !== summary.selected_innings || teams.summary.value !== summary.team_runs.value) {
    throw new Error('The API responses disagree. Refresh the data and retry.')
  }
  const timeline = filters.years.map(year => {
    const entry = annual.groups?.find(g => g.key === year)?.measure
    return { year, rate: entry?.value ?? null, runs: entry?.numerator ?? null,
      balls: entry?.denominator ?? null, innings: entry?.rows ?? 0 }
  })
  const ranking = teams.groups.map(({ key, measure }) => ({
    name: String(key), runs: measure.value, rows: measure.rows,
  })).sort((a, b) => (b.runs ?? -1) - (a.runs ?? -1) || a.name.localeCompare(b.name))
  return { summary, timeline, ranking }
}

// An older response cannot commit after a change, even when a transport ignores abort.
export function latest<T>(load: (signal: AbortSignal) => Promise<T>,
  success: (value: T) => void, failure: (reason: string) => void) {
  const controller = new AbortController()
  const { signal } = controller
  const timeout = setTimeout(() => {
    controller.abort()
    failure('The API is taking too long. Check the server and retry.')
  }, 15000)
  load(signal).then(value => {
    if (!signal.aborted) success(value)
  }).catch(error => {
    if (signal.aborted) return
    failure(error instanceof TypeError || error instanceof SyntaxError
      ? 'Start the CricketIQ API, then retry. Check the API address if it is already running.'
      : error.message)
    controller.abort()
  }).finally(() => clearTimeout(timeout))
  return () => { clearTimeout(timeout); controller.abort() }
}

export const number = (n: number | null) => n == null ? '—' : n.toLocaleString('en-US')
export const rate = (n: number | null) => n == null ? '—' : n.toFixed(2)
