'use strict';
const assert=require('node:assert/strict');
const {execFileSync}=require('node:child_process');
const {run}=require('./census');
const {model,laws}=require('../../engine');
const saved=require('../../results.json');
for(const row of saved.census) assert.deepEqual(run(row.n,row.law).result,row);
const data={node:process.version,platform:process.platform,arch:process.arch,rows:[]};
function child(file,law) {
  return JSON.parse(execFileSync(process.execPath,[file,law],{cwd:__dirname,encoding:'utf8'}));
}
for(const law of Object.keys(laws)) {
  const z=child('census.js',law);
  const {witnessShapePeriod,...plain}=z.result;
  const {witness,longest,cycles}=plain;
  assert.equal(Object.entries(cycles).reduce((s,[t,c])=>s+t*c,0),2**30);
  const m=model(6,law);
  let s=witness;
  for(let t=1;t<=longest;t++) {
    s=m.step(s);
    assert.equal(s[0]===witness[0] && s[1]===witness[1],t===longest);
  }
  if(process.argv.includes('--full')) {
    const {result,...stats}=child('direct.js',law);
    assert.deepEqual(result,plain);
    z.direct=stats;
  } else if(process.argv.includes('--sample') && ['one','idle'].includes(law)) {
    const {result,...stats}=child('direct.js',law);
    assert.deepEqual(result,plain);
    z.direct=stats;
  }
  console.error(law,longest,z.steps,z.ms,z.direct?.ms);
  data.rows.push(z);
}
console.log(JSON.stringify(data,null,2));
