'use strict';
const assert=require('node:assert/strict');
const test=require('node:test');
const U=require('../../engine');
const {survey,classify}=require('./survey');
const control=require('./control');

test('regenerate formation and disturbance records',()=>{
  const results=Object.keys(U.laws).map(survey);
  assert.deepEqual(results,require('./results.json'));
  assert.deepEqual(Object.keys(U.laws).map(control),require('./control.json'));
  for(const row of results){
    for(const k of ['tick3','by8','pulse','unbounded']){
      assert.equal(row[k].asymmetricAssignments,0);
      assert.equal(row[k].entries,row[k].exits);
    }
  }
});
test('all passing detector pairs are exchangeable at both frames',()=>{
  for(const law of Object.keys(U.laws)){
    const m=U.model(5,law);
    const {marked}=classify(m);
    for(let id=0;id<1024*1024;id++){
      const mask=marked[3][id];
      assert.equal((marked[0][id]|marked[1][id]|marked[2][id])&~mask,0);
      if(!mask)continue;
      m.edges.forEach(([i,j],k)=>{
        if(!(mask&(1<<k)))return;
        for(const x of [id>>10,id%1024])for(let h=0;h<5;h++)if(h!==i&&h!==j){
          assert.equal(Boolean(x&m.bit(i,h)),Boolean(x&m.bit(j,h)));
        }
      });
    }
  }
});
test('any witness: detector first available at six, same state returns at fourteen',()=>{
  const m=U.model(5,'any'),start=require('./start.json'),read=require('./read.json');
  const marks=classify(m).marked[3];
  let s=U.parse(JSON.stringify(start));
  for(let i=0;i<14;i++){
    const hits=marks[s.state[0]*1024+s.state[1]];
    if(i<6)assert.equal(hits,0);
    if(i===6){
      assert.deepEqual(s.state,read.state);
      assert.equal(hits,m.bit(1,2));
    }
    s=U.advance(s,1);
  }
  assert.deepEqual(s.state,start.state);
  for(const p of [7,11,515]){
    const target=m.bit(0,3)|m.bit(0,4)|m.bit(3,4);
    let x=[p,20];
    for(let t=0;t<=6;t++){
      assert.equal(x[1]&target,(t%2?p:20)&target);
      x=m.step(x);
    }
    assert.equal(Boolean(x[0]&m.bit(1,2)),p===7);
  }
});
