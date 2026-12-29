'use strict';
const assert=require('node:assert/strict');
const {model,laws}=require('../../engine');
const {census,rank,localForce,charges,order}=require('./run');
const {compare}=require('./compiled');
const results=require('./results.json'), compiled=require('./compiled.json');
const round=v=>JSON.parse(JSON.stringify(v,(k,x)=>typeof x==='number'?+x.toFixed(7):x));
for(let i=0;i<5;i++){
  const row=results.laws[i], name=row.name;
  const m=model(4,name);
  for(let b=0;b<64;b++) for(let mask=0;mask<64;mask++){
    const expected=(m.force(b)&mask)|(m.force(0)&~mask);
    assert.equal(localForce(b,mask,laws[name]),expected);
  }
  for(const r of Object.values(row.rows)){
    for(const [key,p] of Object.entries(r.policies)){
      assert.equal(p.overhead,(charges[key]||0)*r.scale);
      assert.equal(p.overhead+p.links*40+p.unused,40*r.budget);
      assert(p.unused>=0 && p.unused<40);
      if(key!=='rotation') assert(p.total>=r.oracle);
    }
  }
  assert.deepEqual(round(census(name)),row);
  assert.deepEqual(compare(name),compiled[i]);
}
for(let a=0;a<64;a++) for(let b=0;b<64;b++){
  for(const ids of Object.values(rank(a,b))) assert.deepEqual(ids.slice().sort(),[0,1,2,3,4,5]);
}
assert.deepEqual(order([1,1,2,1,2,1]),[2,4,0,1,3,5]);
console.log('All masks, accounting, rankings and saved results passed.');
