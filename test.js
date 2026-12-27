'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
const {execFileSync} = require('node:child_process');
const U = require('./engine');
const {survey,census} = require('./census');
const saved = require('./results.json');

// Independent definition via ordinary integer matrix multiplication.
function reference(n,law,x) {
  const A = Array.from({length:n},()=>Array(n).fill(0));
  let p=1;
  for(let i=0;i<n;i++) for(let j=i+1;j<n;j++,p*=2)
    A[i][j]=A[j][i]=Math.floor(x/p)%2;
  let result=0;
  p=1;
  for(let i=0;i<n;i++) for(let j=i+1;j<n;j++,p*=2) {
    let c=0;
    for(let k=0;k<n;k++) c+=A[i][k]*A[k][j];
    const on={odd:c%2,one:c===1,any:c!==0,even:!(c%2),idle:false};
    if(on[law]) result+=p;
  }
  return result;
}
test('matrix reference and both time directions for every state through five sites',()=>{
  let checked=0;
  for(let n=2;n<=5;n++) for(const law of Object.keys(U.laws)) {
    const m=U.model(n,law);
    const f=Array.from({length:m.size},(_,x)=>reference(n,law,x));
    for(let a=0;a<m.size;a++) for(let b=0;b<m.size;b++){
      const [x,y]=m.step([a,b]);
      const [r,t]=m.step([a,b],-1);
      if(x!==b || y!==(a^f[b]) || r!==(b^f[a]) || t!==a)
        assert.fail(JSON.stringify({n,law,a,b}));
      checked++;
    }
  }
  assert.equal(checked,5263700);
});
test('larger masks, relabelling and round trips',()=>{
  let rand=7931;
  for(let n=6;n<=8;n++) for(const law of Object.keys(U.laws)){
    const m=U.model(n,law);
    const reverse=x=>m.edges.reduce((y,[i,j],k)=>
      x&(1<<k)?y|m.bit(n-1-i,n-1-j):y,0);
    const sample=()=>{rand=(Math.imul(rand,1664525)+1013904223)>>>0;return rand%m.size;};
    for(let i=0;i<200;i++){
      const x=i===0?m.size-1:sample(),s=[sample(),x];
      assert.equal(m.force(x),reference(n,law,x));
      assert.equal(m.force(reverse(x)),reverse(m.force(x)));
      assert.deepEqual(m.step(m.step(s),-1),s);
      assert.deepEqual(m.step(m.step(s,-1)),s);
    }
  }
});
test('zero-neighbor rule is the exception to component isolation',()=>{
  for(const law of Object.keys(U.laws)){
    const m=U.model(4,law);
    const s=[m.bit(0,1),m.bit(2,3)];
    assert.equal(Boolean(m.step(s)[1]&m.bit(0,3)),law==='even');
  }
});
test('census, periods and intervention traces reproduce',()=>{
  assert.deepEqual(survey(),saved);
  for(const row of saved.census){
    const m=U.model(row.n,row.law);
    assert.equal(Object.entries(row.cycles).reduce((a,[p,k])=>a+Number(p)*k,0),m.size**2);
    let s=row.witness;
    for(let t=1;t<=row.longest;t++){
      s=m.step(s);
      assert.equal(s[0]===row.witness[0]&&s[1]===row.witness[1],t===row.longest);
    }
  }
  assert.deepEqual(saved.response4.find(r=>r.law==='idle').totalDifferentBits,Array(9).fill(24576));
});
test('snapshot round trip, nonmutating branch and hidden differences',()=>{
  const m=U.model(5,'any'), x=[21,157];
  const s=U.snapshot(m,x,m.flip(x,0,1));
  assert.deepEqual(x,[21,157]);
  assert.deepEqual(U.parse(JSON.stringify(s)),s);
  const a=U.advance(s,1);
  assert.deepEqual(a.state,[157,631]); assert.deepEqual(a.branch,[156,567]);
  assert.deepEqual(U.advance(a,-1),s);
  const both=U.advance(U.snapshot(m,[0,0],[0,1]),1);
  assert.equal(both.state[1],both.branch[1]);
  assert.equal(m.distance(both.state,both.branch),1);
});
test('invalid input fails closed',()=>{
  const m=U.model(4,'odd'),s=U.snapshot(m,[0,2]);
  for(const patch of [{format:'bad'},{tick:1.2},{n:9},{n:1},{law:'constructor'},
    {law:'__proto__'},{state:[0,64]},{state:[0,-1]},{state:[0]},{state:['0',0]},
    {branch:undefined},{branch:[1,2,3]}])
    assert.throws(()=>U.parse(JSON.stringify({...s,...patch})));
  assert.throws(()=>m.flip(s.state,0,0)); assert.throws(()=>m.step(s.state,0));
  assert.throws(()=>U.advance({...s,tick:Number.MAX_SAFE_INTEGER},1));
  assert.throws(()=>census(6,'odd'));
});
test('CLI pipes, negative ticks, trace and return',()=>{
  const run=(args,input)=>execFileSync(process.execPath,['cli.js',...args],{cwd:__dirname,input,encoding:'utf8'});
  const x=run(['new','5','any','21','157']);
  const y=run(['flip','0','1'],x);
  assert.equal(run(['step','1000'],run(['step','-1000'],y)),y);
  const rows=run(['trace','2'],y).trim().split('\n').map(l=>JSON.parse(l));
  assert.deepEqual(rows.map(r=>r.difference),[1,2,4]);
});
test('shape recurrence via independent canonical edge strings',()=>{
  function permutations(xs){
    return xs.length ? xs.flatMap(x=>permutations(xs.filter(y=>y!==x)).map(rest=>[x,...rest])) : [[]];
  }
  for(const row of saved.census){
    const m=U.model(row.n,row.law);
    const orders=permutations([...Array(m.n).keys()]).map(p=>
      m.edges.map(([a,b])=>m.bit(p[a],p[b])));
    function signature(pair,bits){
      return pair.map(x=>bits.map(b=>Number(Boolean(b&x))).join('')).join('/');
    }
    const original=signature(row.witness,orders[0]);
    let x=row.witness;
    for(let i=1;i<=row.witnessShapePeriod;i++){
      x=m.step(x);
      assert.equal(orders.some(bits=>signature(x,bits)===original),i===row.witnessShapePeriod);
    }
    assert.equal(row.longest%row.witnessShapePeriod,0);
  }
});
