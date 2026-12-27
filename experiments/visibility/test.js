'use strict';
const assert = require('node:assert/strict');
const test = require('node:test');
const U = require('../../engine');
const {survey} = require('./survey');

test('reproduce visibility partitions',()=>{
  assert.deepEqual(survey(),require('./results.json'));
});

test('three sites: one never-used link turns a hidden difference into a visible one',()=>{
  const m=U.model(3,'any');
  const a=[1,1], b=[2,1];
  assert.deepEqual(m.step(a),a);
  assert.deepEqual(m.step(b),[1,2]);
  assert.deepEqual(m.step(m.step(b)),b);
  const edit=U.snapshot(m,m.flip(a,1,2),m.flip(b,1,2));
  assert.deepEqual(edit,require('./probe.json'));
  const next=U.advance(edit,1);
  assert.deepEqual(next.state,[5,3]);
  assert.deepEqual(next.branch,[5,0]);
  assert.deepEqual(m.step(m.flip(a,0,2)),[3,5]);
  assert.deepEqual(m.step(m.flip(b,0,2)),[3,6]);
});

test('frame fourteen has six links in both histories but only one has a leaf',()=>{
  const m=U.model(5,'any');
  let s=require('./example.json');
  for(let i=0;i<12;i++) s=U.advance(s,1);
  const degrees=x=>[0,1,2,3,4].map(i=>m.edges.filter((e,k)=>e.includes(i)&&(x&(1<<k))).length).sort();
  assert.deepEqual(degrees(s.state[1]),[1,2,3,3,3]);
  assert.deepEqual(degrees(s.branch[1]),[2,2,2,3,3]);
});
