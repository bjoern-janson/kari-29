'use strict';
const assert=require('node:assert/strict');
const U=require('../../engine');
const N=1024, states=N*N;
const criteria=['tick3','by8','pulse','unbounded'];

// Check just one labelled partition, then transport all the successful
// ordered states through the site permutations. Every current target
// edge and every assignment of the other bits is considered.
function classify(m) {
  const edges=[m.bit(0,1),m.bit(0,2),m.bit(1,2)];
  const target=edges.reduce((a,b)=>a|b);
  const read=m.bit(3,4);
  const ports=Array.from({length:N},(_,i)=>i).filter(x=>!(x&target));
  function trace(a,b) {
    const bits=[];
    let s=[a,b];
    do {
      if((s[1]&target)!==((bits.length%2?a:b)&target)) return null;
      bits.push(+(!!(s[1]&read)));
      s=m.step(s);
    } while(s[0]!==a || s[1]!==b);
    if(bits.length%2 && (a&target)!==(b&target)) return null;
    return bits;
  }
  const pairs=m.edges.map(([i,j])=>{
    const p=[...[0,1,2,3,4].filter(k=>k!==i && k!==j),i,j];
    const to=m.edges.map(([a,b])=>m.bit(p[a],p[b]));
    return Array.from({length:N},(_,x)=>to.reduce((v,k,h)=>x&(1<<h)?v|k:v,0));
  });
  const marked=criteria.map(()=>new Uint16Array(states));
  let clean=0, asymmetricClean=0;
  const asymmetric=criteria.map(()=>0);
  const twins=x=>[0,1,2].every(j=>Boolean(x&m.bit(j,3))===Boolean(x&m.bit(j,4)));
  // Two periodic streams agreeing for p+q ticks agree permanently.
  // Checking the first p phases against a q-step shift proves this.
  function different(a,b) {
    for(let i=0;i<a.length+b.length;i++) if(a[i%a.length]!==b[i%b.length])return true;
    return false;
  }
  for(const current of edges) for(const prev of ports) for(const now of ports) {
    const b=now|current;
    const a=trace(prev|current,b);
    if(!a)continue;
    const alts=edges.filter(x=>x!==current).map(x=>trace(prev|x,b));
    if(!alts.every(Boolean))continue;
    clean++;
    const symmetric=twins(prev)&&twins(now);
    if(!symmetric)asymmetricClean++;
    const separates=t=>alts.every(x=>x[t%x.length]!==a[t%a.length]);
    const tests=[separates(3),[1,2,3,4,5,6,7,8].some(separates),
      alts.every(x=>x.includes(1)!==a.includes(1)),
      alts.every(x=>different(a,x))];
    for(let k=0;k<criteria.length;k++) if(tests[k]) {
      if(!symmetric)asymmetric[k]+=3;
      for(const x of edges) pairs.forEach((map,j)=>{
        marked[k][map[prev|x]*N+map[b]]|=1<<j;
      });
    }
  }
  return {clean,marked,asymmetric,asymmetricClean};
}

function stats() {
  return {assignments:0,passing:0,reachable:0,entries:0,exits:0,
    touchingCycles:0,alwaysCycles:0,fixedPairCycles:0,maxWait:null,witness:null};
}
function analyze(ids,marks,r) {
  let common=1023,first=-1,last=-1,passes=0;
  for(let i=0;i<ids.length;i++){
    const bits=marks[ids[i]];
    common&=bits;
    if(!bits)continue;
    if(first<0)first=i;
    passes++;
    r.assignments+=U.count(bits);
    if(!marks[ids[(i+ids.length-1)%ids.length]])r.entries++;
    if(!marks[ids[(i+1)%ids.length]])r.exits++;
    if(last>=0)gap(last,i);
    last=i;
  }
  if(first<0)return;
  gap(last,first+ids.length);
  r.passing+=passes;
  r.reachable+=ids.length;
  r.touchingCycles++;
  if(passes===ids.length)r.alwaysCycles++;
  if(common)r.fixedPairCycles++;
  function gap(left,right) {
    const wait=right-left-1;
    if(r.maxWait!==null && wait<=r.maxWait)return;
    const start=ids[(left+1)%ids.length],end=ids[right%ids.length];
    const unpack=x=>[Math.floor(x/N),x%N];
    r.maxWait=wait;
    r.witness={start:unpack(start),hit:unpack(end),period:ids.length,
      pair:Math.log2(marks[end]&-marks[end])};
  }
}
function survey(law) {
  const m=U.model(5,law);
  const {clean,marked,asymmetric,asymmetricClean}=classify(m);
  const F=Array.from({length:N},(_,x)=>m.force(x));
  const seen=new Uint8Array(states);
  const results=criteria.map(stats);
  let cycles=0;
  for(let id=0;id<states;id++)if(!seen[id]){
    const ids=[];
    let x=id;
    do{
      assert.equal(seen[x],0);
      seen[x]=1;
      ids.push(x);
      const b=x%N;
      x=b*N+(Math.floor(x/N)^F[b]);
    }while(x!==id);
    cycles++;
    for(let k=0;k<criteria.length;k++)analyze(ids,marked[k],results[k]);
  }
  results.forEach((r,i)=>{
    r.asymmetricAssignments=10*asymmetric[i];
    assert.equal(r.entries,r.exits);
  });
  return {law,states,cycles,cleanPerPair:clean,asymmetricCleanPerPair:asymmetricClean,...Object.fromEntries(criteria.map((c,k)=>[c,results[k]]))};
}
module.exports={survey,classify};
if(require.main===module)console.log(JSON.stringify(Object.keys(U.laws).map(survey),null,2));
