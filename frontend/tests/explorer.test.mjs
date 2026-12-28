import test from 'node:test'
import assert from 'node:assert/strict'
import { client, label, lists, matchQuery, measure, pair, profileURL, searchTerm, sideQuery } from '../src/explorer.ts'

function stub(t,response) {
  const seen=[]
  t.mock.method(globalThis,'fetch',async (url,options)=>{
    seen.push({url,options})
    return Response.json(response)
  })
  return seen
}
const signal=new AbortController().signal

test('both trends drop only the year and reverse the batting side',()=>{
  const q={team:'Multan Sultans',opponent:'Quetta Gladiators',venue:'Rawalpindi',year:2023}
  const left=sideQuery(q)
  assert.deepEqual(left,{team:q.team,opponent:q.opponent,venue:q.venue,source:'team_innings',group_by:'year',metric_id:'team_run_rate'})
  assert.deepEqual(sideQuery(q,true),{...left,opponent:q.team,team:q.opponent})
})
test('invalid pairs and conflicting filters stop before a request',async t=>{
  const seen=stub(t,{})
  assert.throws(()=>matchQuery({opponent:'A'}))
  assert.throws(()=>matchQuery({opponent:'A',team:'A'}))
  await assert.rejects(client.teams({team:'A',opponent:'A'},signal),/different/)
  await assert.rejects(client.compare({source:'W02',left:8,right:8},signal),/different/)
  assert.equal(seen.length,0)
})
test('same name never becomes a row ID',()=>{
  const a={source:'W02',source_row:9,label:'Mohammad Irfan (A)'}
  const b={...a,source_row:15}
  assert.equal(label(a),label(b))
  assert.notEqual(profileURL(a),profileURL(b))
  assert.throws(()=>profileURL({...a,source:'W01'}))
  assert.throws(()=>profileURL({...b,source_row:-2}))
})
test('the comparison uses one list and two keys without directory filters',async t=>{
  const seen=stub(t,{})
  await client.compare({...pair('B02',1,2),search:'Babar',year:2023},signal)
  assert.deepEqual(Object.fromEntries(seen[0].url.searchParams),{source:'B02',left:'1',right:'2'})
})
test('fixture requests retain sort, date search and pagination',async t=>{
  const seen=stub(t,{})
  await client.matches({search:' 2023-03-11 ',team:'Multan Sultans',sort:'oldest',page:3,page_size:8},signal)
  assert.deepEqual(Object.fromEntries(seen[0].url.searchParams),{search:'2023-03-11',team:'Multan Sultans',sort:'oldest',page:'3',page_size:'8'})
  assert.equal(seen[0].options.signal,signal)
  assert.equal(searchTerm('  '),undefined)
  assert.throws(()=>searchTerm('@@'))
})
test('ranking preserves qualification counts and server ranks after search',async t=>{
  const r={eligible:12,minimum:120,items:[{rank:5}]}
  const seen=stub(t,r)
  assert.deepEqual(await client.ranking({source:'W02',metric_id:'bowl_economy',search:'Khan'},signal),r)
  assert.equal(seen[0].url.searchParams.get('search'),'Khan')
  assert.ok(!lists.W02.includes('bat_avg'))
})
test('mismatched profile fails instead of displaying another row',async t=>{
  stub(t,{source:'B02',item:{source_row:2},distribution:{}})
  await assert.rejects(client.profile({source:'B02',source_row:1},signal),/API version/)
})
test('known zero remains distinct from a missing measure',()=>{
  const row=[{metric_id:'decided_wins',value:0}]
  assert.equal(measure(row,'decided_wins'),0)
  assert.equal(measure(row,'decided_win_pct'),null)
})
