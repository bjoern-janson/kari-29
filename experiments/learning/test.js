'use strict';
const assert=require('node:assert/strict');
const R=require('./run');
const base=require('./results.json');
const extended=require('./longer.json');
const reference=R.reference();
assert.equal(R.exam(reference),R.total);
assert.equal(R.exam(reference,'blocked'),R.total/2);
assert.equal(R.exam(reference,'inverted'),0);
const mutants=new Set();
for(let b=0;b<76;b++) {
  const g=Buffer.alloc(12);
  R.flip(g,b);
  mutants.add(g.toString('hex'));
  R.flip(g,b);
  assert.deepEqual(g,Buffer.alloc(12));
}
assert.equal(mutants.size,76);
for(const founder of [0,1]) {
  const g=Buffer.alloc(12);
  g.fill(4*founder,0,4);
  assert.equal(R.exam(g),R.total/2);
  assert.deepEqual(R.proposals(0,founder),R.proposals(0,founder,4096).slice(0,512));
}
for(const env of [...base,...extended]) for(const r of env.rows) {
  for(const [hex,n] of r.selected) if(n===R.total) {
    const g=Buffer.from(hex,'hex');
    assert.equal(R.exam(g,'blocked'),R.total/2);
    assert.equal(R.exam(g,'inverted'),0);
    assert.equal(R.signature(g),R.signature(reference));
  }
}
assert.deepEqual(R.experiment(),base);
if(process.argv.includes('--long')) assert.deepEqual(require('./longer').longer(),extended);
console.log('Experiment 06 checks passed');
