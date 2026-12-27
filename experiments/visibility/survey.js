'use strict';
// An observer sees each graph exactly but cannot track names between frames.
const {model, laws} = require('../../engine');
const assert = require('node:assert/strict');

function permutations(xs) {
  if (!xs.length) return [[]];
  return xs.flatMap(x => permutations(xs.filter(y=>y!==x)).map(rest=>[x,...rest]));
}

function quotient(n) {
  const m = model(n,'idle');
  const N = m.size;
  const maps = permutations([...Array(n).keys()]).map(p => {
    const bits = m.edges.map(([a,b])=>m.bit(p[a],p[b]));
    const map = new Uint16Array(N);
    for(let i=1;i<N;i++) {
      const low = i & -i;
      map[i]=map[i-low] | bits[31-Math.clz32(low)];
    }
    return map;
  });
  const shape = Array.from({length:N},(_,x)=>Math.min(...maps.map(p=>p[x])));
  const classes = new Int32Array(N*N).fill(-1);
  const reps = [], sizes = [];
  for(let id=0;id<N*N;id++) {
    if(classes[id]!==-1) continue;
    const a=Math.floor(id/N), b=id%N;
    let size=0;
    for(const p of maps) {
      const key=p[a]*N+p[b];
      if(classes[key]===-1) size++;
      classes[key]=reps.length;
    }
    sizes.push(size);
    reps.push([a,b]);
  }
  assert.equal(sizes.reduce((a,b)=>a+b),N*N);
  return {shape,reps,sizes,classes,group:maps.length};
}

function refine(n,law,q) {
  const m=model(n,law);
  const next=q.reps.map(s=>{
    const [a,b]=m.step(s);
    return q.classes[a*m.size+b];
  });
  assert.equal(new Set(next).size,next.length);
  const output=q.reps.map(([a])=>q.shape[a]);
  let ids=output, counts=[new Set(output).size], last=null;
  for(;;) {
    // Refine by the previous partition and its one-step successor.
    const keys=new Map(), first=new Map();
    let split=null;
    const fresh=ids.map((x,i)=>{
      const key=x*next.length+ids[next[i]];
      if(!keys.has(key)) keys.set(key,keys.size);
      if(!first.has(x)) first.set(x,i);
      if(!split && ids[next[first.get(x)]]!==ids[next[i]]) split=[first.get(x),i];
      return keys.get(key);
    });
    if(keys.size===counts.at(-1)) break;
    assert.ok(split);
    last=split.map(i=>q.reps[i]);
    counts.push(keys.size);
    ids=fresh;
  }
  const freq=new Map();
  for(const x of ids) freq.set(x,(freq.get(x)||0)+1);
  const singles=ids.filter(x=>freq.get(x)===1).length;
  return {law,counts,singles,lastSplit:last};
}

function survey() {
  const rows=[];
  for(let n=2;n<=5;n++) {
    const q=quotient(n);
    const rigid=q.sizes.filter(x=>x===q.group).length;
    rows.push({n,shapes:new Set(q.shape).size,pairs:q.reps.length,rigid,
      rigidExample:rigid?q.reps[q.sizes.indexOf(q.group)]:null,
      laws:Object.keys(laws).map(law=>refine(n,law,q))});
  }
  return rows;
}
if(require.main===module) console.log(JSON.stringify(survey(),null,2));
module.exports={survey};
