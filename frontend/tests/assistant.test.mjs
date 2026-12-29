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

import {resolveTurn, suggestions} from '../src/ask.ts'

const player={stats:{source:"B02",identity:{label:"Babar Azam (IU/KK/PZ)"},summary:{metric_id:"bat_runs"}}}
test('single-player context is explicit and does not overwrite an independent question',()=>{
  assert.equal(resolveTurn('What about his strike rate?',player),'Babar Azam strike rate?')
  assert.equal(resolveTurn('Uski average kya hai?',player),'Babar Azam average kya hai?')
  assert.equal(resolveTurn('Compare him with Fakhar Zaman',player),'Compare Babar Azam with Fakhar Zaman')
  assert.equal(resolveTurn('Aur Fakhar?',player),'Fakhar runs')
  assert.equal(resolveTurn('Top 5 wickets',player),'Top 5 wickets')
  assert.equal(resolveTurn('his runs?'),'his runs?')
  assert.equal(resolveTurn('his runs?',{mode:'notice'}),'his runs?')
  assert.ok(suggestions(player).some(s=>s.includes('Fakhar Zaman')))
})
test('a pair can switch tools without sending a transcript',()=>{
  const teams=['Lahore Qalandars','Karachi Kings']
  assert.equal(resolveTurn('Who will win?',{teams}),'Predict Lahore Qalandars vs Karachi Kings')
  assert.equal(resolveTurn('swap',{teams}),'Compare Karachi Kings vs Lahore Qalandars')
  assert.equal(teams[0],'Lahore Qalandars')
})
test('incomplete comparison or forecast responses cannot be rendered',async t=>{
  let mode='comparison'
  t.mock.method(globalThis,'fetch',async()=>Response.json({mode,message:'Test',citations:[],choices:[],stats:null}))
  for(mode of ['comparison','ranking','prediction'])
    await assert.rejects(ask({question:'Test'}, new AbortController().signal),/Incomplete/)
})

const rule={season:'PSL 8',topic:'equal',id:'psl8-equal-abc',dataset:'PSL archive',
  publisher:'Pakistan Cricket Board',path:'knowledge/editions.json',section:'16.10.2',
  url:'https://www.pcb.com.pk/downloads/PSL-8-Playing-Conditions-2023.pdf',
  text:'PSL 8 (2023) · Example',source_date:'2023'}
const archive={mode:'edition',message:rule.text,citations:[rule],choices:[]}
test('edition follow-ups keep only the last topic or edition',()=>{
  assert.equal(resolveTurn('And PSL 10?',archive),'PSL 10 standings on equal points')
  assert.equal(resolveTurn('What about 2026?',archive),'PSL 2026 standings on equal points')
  assert.equal(resolveTurn('Who won?',archive),'PSL 8 Who won?')
  assert.equal(resolveTurn('Babar Azam runs',archive),'Babar Azam runs')
  assert.ok(suggestions(archive).every(s=>s.startsWith('PSL 8 ')))
})
test('edition cards reject missing evidence, wrong years and unreviewed hosts',async t=>{
  let reply=archive
  t.mock.method(globalThis,'fetch',async()=>Response.json(reply))
  const send=()=>ask({question:'PSL 8 equal points'},new AbortController().signal)
  assert.equal((await send()).message,rule.text)
  for(const bad of [{url:'https://www.pcb.com.pk.example.org/'},{url:'javascript:void(0)'},
      {season:'PSL 11'},{text:'PSL 8 (2024) · Example'},{section:''}]){
    reply={...archive,citations:[{...rule,...bad}]}
    await assert.rejects(send(),/Incomplete/)
  }
  reply={...archive,citations:[]}
  await assert.rejects(send())
})
