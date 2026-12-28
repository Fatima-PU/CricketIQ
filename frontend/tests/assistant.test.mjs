import test from 'node:test'
import assert from 'node:assert/strict'
import {ask, scope, value} from '../src/ask.ts'

test('card keeps unavailable values separate from a real zero and rounds only on display',()=>{
  assert.equal(value({value:null,reason:'no_records'}),'No listed records')
  assert.equal(value({value:null,reason:'missing_input'}),'Not reported')
  assert.equal(value({value:0,metric_id:'bat_runs'}),'0')
  assert.equal(value({value:711*6/355,metric_id:'team_run_rate'}),'12.02')
})
test('visible scope includes row, source, version and player identity',()=>{
  const text=scope({source:'B02',data_version:'v1',filters:{source_row:1},identity:{label:'Babar Azam'},span:'2016-2024'})
  for(const part of ['B02','Babar Azam','source row 1','v1','2016-2024']) assert.ok(text.includes(part))
})
test('request body contains just the current turn and the selected entry',async t=>{
  t.mock.method(globalThis,'fetch',async (url,options)=>{
    assert.equal(url.pathname,'/api/v1/assistant')
    assert.equal(options.method,'POST')
    assert.deepEqual(JSON.parse(options.body),{question:'Mohammad Irfan wickets',choice:17})
    return Response.json({message:'Please clarify',mode:'notice',citations:[],choices:[],stats:null})
  })
  await ask({question:'Mohammad Irfan wickets',choice:17},new AbortController().signal)
})
test('missing source is never rendered as a retrieved answer',async t=>{
  t.mock.method(globalThis,'fetch',async()=>Response.json({message:'unverified',mode:'retrieval_only',citations:[],choices:[]}))
  await assert.rejects(ask({question:'strike rate'},new AbortController().signal))
})
test('a service failure gives a retryable error',async t=>{
  t.mock.method(globalThis,'fetch',async()=>new Response('',{status:503}))
  await assert.rejects(ask({question:'strike rate'},new AbortController().signal),/try again/)
})
