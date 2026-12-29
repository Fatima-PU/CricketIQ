import test from 'node:test'
import assert from 'node:assert/strict'
import {shares,matchup} from '../src/forecast.ts'

test('displayed shares sum to 100 even at rounding boundaries',()=>{
  for(const p of [0,.0005,.2475,.4999,.5,.5022,.68831,1]){
    const [a,b]=shares(p)
    assert.equal(parseFloat(a)+parseFloat(b),100)
  }
})
const pair={first:'A',second:'B'}
const data={teams:['A','B'],first:{team:'A',probability:.45},second:{team:'B',probability:.55},
  importance:[{}],evaluation:{baseline:{n:1},forest:{n:1}},trained_through:'2024',cutoff:'2025',as_of:'2026'}
test('only selected teams reach prediction API',async t=>{
  t.mock.method(globalThis,'fetch',async (url,opts)=>{
    assert.equal(url.pathname,'/api/v1/predict')
    assert.equal(opts.method,'POST')
    assert.deepEqual(JSON.parse(opts.body),pair)
    return Response.json(data)
  })
  assert.deepEqual(await matchup(pair,new AbortController().signal),data)
})
test('stale names, bad probabilities and unsupported dates are rejected',async t=>{
  for(const change of [{first:data.second},{first:{team:'A',probability:.3}},{cutoff:'2023'}]){
    t.mock.method(globalThis,'fetch',async()=>Response.json({...data,...change}))
    await assert.rejects(matchup(pair,new AbortController().signal),/selection/)
    t.mock.restoreAll()
  }
})
test('missing model gives a retryable error without estimates',async t=>{
  t.mock.method(globalThis,'fetch',async()=>new Response(null,{status:503}))
  await assert.rejects(matchup(pair,new AbortController().signal),/unavailable/)
})
