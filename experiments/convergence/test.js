'use strict';
const assert=require('node:assert/strict');
const U=require('../../engine');
const {experiment,world,score,walk}=require('./evolve');
const {controls}=require('./controls');
const {census}=require('./census');
const rows=require('./evolution.json');
const counts=require('./census.json');
assert.deepEqual(experiment(),rows);
assert.deepEqual(rows.map(controls),require('./controls.json'));
assert.deepEqual(Object.keys(U.laws).map(census),counts);
assert.deepEqual(counts[0].cross.witness.start,require('./example.json'));
for(const r of counts) {
  assert.equal(r.cross.trials,12*r.sources);
  assert.equal(r.internal.trials,2*r.sources);
  assert.equal(r.classes.reduce((n,c)=>n+c.count,0),r.cross.disjointOutside);
  for(const a of [r.cross,r.internal]) if(a.witness) {
    const {start,tick,hit}=a.witness;
    let s=start.branch;
    const m=U.model(5,r.law);
    for(let i=0;i<tick;i++) s=m.step(s);
    assert.deepEqual(s,hit);
  }
}
assert.deepEqual(walk(0,[0,1],[1,0,1,1]),[2,3]);
for(const {law,rows:trials} of rows) for(const r of trials) {
  const {data}=world(law,r.id);
  // Independently count the optimal current-bit-only decisions.
  const table=[[0,0],[0,0]];
  let lag=0;
  for(let i=256;i<768;i++) {
    table[data[i]][data[i+1]]++;
    lag+=Number(data[i+1]===(i===256?0:data[i-1]));
  }
  assert.equal(table.reduce((n,t)=>n+Math.max(...t),0),r.baseline);
  assert.equal(score(data,0xac,256,512),lag);
  assert.equal(score(data,0xa3,256,512),512-lag);
  for(const arm of [r.selected,r.neutral]) arm.genomes.forEach((g,j)=>{
    const bits=g.toString(2).padStart(8,'0').split('').reverse().map(Number);
    let s=0,hits=0;
    for(let i=256;i<768;i++) {
      const k=2*s+data[i];
      if(bits[k]===data[i+1]) hits++;
      s=bits[k+4];
    }
    assert.equal(hits,arm.correct[j]);
  });
}
console.log('Experiment 05 replay and controls passed');
