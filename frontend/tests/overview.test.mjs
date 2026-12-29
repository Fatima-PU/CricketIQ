import assert from 'node:assert/strict'
import test from 'node:test'
import { address, dashboard, defaults, latest, number, options, queries, rate } from '../src/api.ts'

test('base path, spaces and optional filters survive URL construction', () => {
  const url = address('http://localhost:8000/test/', '/api/v1/overview',
    {source:'T01', team:'Multan Sultans', year:2023, venue:null, opponent:undefined})
  assert.equal(url.pathname, '/test/api/v1/overview')
  assert.deepEqual(Object.fromEntries(url.searchParams), {source:'T01',team:'Multan Sultans',year:'2023'})
  assert.throws(() => address('file:///temp', '/api', {}))
  assert.throws(() => address('http://a:b@localhost', '/api', {}))
})

test('ranking keeps the year while history keeps all other filters', () => {
  const filters = {source:'T01', team:'A', opponent:'B', venue:'C'}
  const args = queries({...filters, year:2023})
  assert.deepEqual(args.annual, {...filters, group_by:'year', metric_id:'team_run_rate'})
  assert.deepEqual(args.teams, {...filters, year:2023, group_by:'team', metric_id:'team_runs'})
  assert.deepEqual(defaults,{source:'team_innings'})
})

test('missing measures, zeroes and rates display differently', () => {
  assert.equal(number(null),'—')
  assert.equal(rate(null),'—')
  assert.equal(number(0),'0')
  assert.equal(rate(0),'0.00')
  assert.equal(rate(711*6/355),'12.02')
  assert.equal(rate(428*6/240),'10.70')
})

// Tiny synthetic responses for client behavior only.
function fixture(t, rows, version='v1') {
  const context = {source:defaults.source, data_version:'v1'}
  const measure = {rows, value:rows ? 0 : null}
  const annual = {key:2023, measure:{rows, value:0, numerator:0, denominator:6}}
  t.mock.method(globalThis, 'fetch', async url => {
    const group_by = url.searchParams.get('group_by')
    if (!group_by) return Response.json({...context, selected_innings:rows, team_runs:measure})
    const entry = group_by==='year' ? annual : {key:'A', measure}
    return Response.json({...context,data_version:version,group_by,summary:measure,groups:rows?[entry]:[]})
  })
  return dashboard({years:[2022,2023], data_version:'v1'}, defaults, new AbortController().signal)
}

test('a gap stays null while a recorded zero is plotted', async t => {
  const {timeline, ranking} = await fixture(t,1)
  assert.deepEqual(timeline.map(p=>p.rate),[null,0])
  assert.deepEqual(timeline.map(p=>p.balls),[null,6])
  assert.deepEqual(ranking, [{name:'A',rows:1,runs:0}])
})

test('empty selection does not become a zero total', async t => {
  const result = await fixture(t,0)
  assert.equal(result.summary.team_runs.value,null)
  assert.equal(result.ranking.length,0)
  assert.ok(result.timeline.every(p=>p.rate===null && p.runs===null))
})

test('mismatched snapshots are rejected', async t => {
  await assert.rejects(fixture(t,1,'v2'), /disagree/)
})

test('retry can load options after unavailability or invalid input', async t => {
  const choices = {years:[2023], teams:['A'], venues:['X'], sources:{team_innings:'Both'}}
  const responses = [new Response(null,{status:503}),new Response(null,{status:422}),
    Response.json({}),Response.json(choices)]
  t.mock.method(globalThis,'fetch',async()=>responses.shift())
  const load = ()=>options(new AbortController().signal)
  await assert.rejects(load(),/processed tables/)
  await assert.rejects(load(),/rejected/)
  await assert.rejects(load(),/incomplete/)
  assert.deepEqual(await load(),choices)
})

test('cancelled results and errors cannot replace a later success', async () => {
  const seen = []
  const record = value=>seen.push(value)
  const old = Promise.withResolvers()
  const other = Promise.withResolvers()
  const cancel = latest(()=>old.promise,record,record)
  const stop = latest(()=>other.promise,record,record)
  cancel()
  stop()
  latest(async()=>'new',record,record)
  old.resolve('old')
  other.reject(new Error('late failure'))
  await new Promise(resolve=>setImmediate(resolve))
  assert.deepEqual(seen,['new'])
})

test('hosted client keeps data and chat on the page origin', () => {
  const previous = globalThis.window
  try {
    globalThis.window = {location:{origin:'https://cricket.example'}}
    for (const path of ['/api/v1/overview','/api/v1/assistant','/api/v1/predict']) {
      assert.equal(address('same-origin', path, {}).href, 'https://cricket.example' + path)
    }
  } finally {
    if (previous === undefined) delete globalThis.window
    else globalThis.window = previous
  }
})
