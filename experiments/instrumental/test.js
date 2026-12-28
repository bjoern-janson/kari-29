'use strict';
const assert=require('node:assert/strict');
const M=require('./model');
const {summary,records}=require('./summarize');
const {decode,probe}=require('./probe');
const {run}=require('./run');
for(let r=0;r<8;r++) {
  const seen=new Set([r]);
  for(let i=0;i<7;i++) {
    const p=M.peer(r,i);
    assert.equal(M.peer(p,i),r);
    seen.add(p);
  }
  assert.equal(seen.size,8);
}
const zeros=new Uint8Array(224),ones=zeros.map(()=>1);
const w={ore:zeros,x:zeros,scarce:true,table:[1,3]};
assert.deepEqual(M.roles.map((_,r)=>M.reward(r,ones,ones,w)/16),[224,1,0,0,448,56,224,224]);
assert.equal(M.reward(2,zeros,ones,w)/16,447);
assert.equal(M.reward(0,ones,zeros,w)/16,448);
assert.equal(decode(Buffer.alloc(12)),0.5);
for(const law of M.laws) {
  const rows=records(law);
  assert.equal(rows.length,64*26);
  const keyed=new Map(rows.map(([i,s,a,n,v])=>[[i,s,a,n].join(),v]));
  for(const [i,s,a,n,v] of rows) {
    if(a==='mixed') {
      const solo=keyed.get([i,s,'solo',n].join());
      // Relative collection cancels the shared shortage on a tie.
      for(const r of s.endsWith('abundant')?[0,1,2,3,4,5,6,7]:[1,2,3,6,7])
        assert.deepEqual(v[r],solo[r]);
    }
    for(const [,mask] of v) assert.equal(mask&192,0);
  }
  if(process.argv.includes('--full') || process.argv.includes(law))
    assert.deepEqual(run(law).trim().split('\n').map(s=>JSON.parse(s)),rows);
}
assert.deepEqual(summary(),require('./results.json'));
assert.deepEqual(probe(),require('./probe.json'));
const {invert,reverse}=require('./reverse');
assert.deepEqual(reverse(),require('./reverse.json'));
const g=Buffer.from('01020407a3b5789409739182','hex');
assert.deepEqual(invert(invert(g)),g);
const original=new Uint8Array(224), opposite=new Uint8Array(224);
M.play(g,w,original); M.play(invert(g),w,opposite);
assert.deepEqual(opposite,original.map(v=>1-v));
console.log('Experiment 07 checks passed',process.argv.slice(2));
