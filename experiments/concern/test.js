'use strict';
const assert=require('node:assert/strict');
const {rows,saved}=require('./run');
const {summarize}=require('./summarize');
const {conflict}=require('./conflict');
const {Agent,link,production}=require('./model');
assert.deepEqual(link('hidden',256),[0,1]);
assert.deepEqual(link('sham',256),[1,0]);
assert.equal(production(1,0,1),4);
assert.equal(production(0,2,0),1);
const a=new Agent('boundary16');
for(let i=0;i<16;i++) a.observe(0,0,4,1);
assert.equal(a.choose(2,1,1,0),0);
assert.equal(a.choose(2,1,1,0,2),-1);
for(let i=0;i<8;i++) a.observe(0,0,4,0);
assert.equal(a.choose(2,1,1,0),-1);
const data=saved();
let count=0;
for(const row of rows()) {
  assert.deepEqual(row,data.next().value);
  count++;
}
assert.equal(count,11520);
assert.equal(data.next().done,true);
assert.deepEqual(summarize(),require('./results.json'));
assert.deepEqual(conflict(),require('./conflict.json'));
console.log('Replayed all 11,520 paired trials and both reports.');
