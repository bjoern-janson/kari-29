'use strict';
const U = require('../../engine');
const {classify} = require('../formation/survey');
const N = 1024;
const unpack = x => [x >>> 10, x & 1023];

function census(law) {
  const m = U.model(5, law);
  const marks = classify(m).marked[3];
  const force = Array.from({length:N}, (_,x) => m.force(x));
  const next = x => (x % N)*N + ((x >>> 10) ^ force[x % N]);
  const reachable = new Uint16Array(N*N);
  const orbit = new Uint32Array(N*N);
  let free = 0, gains = 0;
  for (let x=0; x<N*N; x++) {
    if (!orbit[x]) {
      let bits=0, y=x;
      do {
        orbit[y]=x+1;
        bits |= marks[y];
        y=next(y);
      } while (y!==x);
      do {
        reachable[y]=bits;
        y=next(y);
      } while (y!==x);
    }
    if (!marks[x]) {
      free++;
      if (reachable[x]) gains++;
    }
  }
  function permutations(xs) {
    return xs.length ? xs.flatMap(a => permutations(xs.filter(b=>b!==a)).map(p=>[a,...p])) : [[]];
  }
  const maps = permutations([0,1,2,3,4]).map(p=>{
    const bits=m.edges.map(([a,b])=>m.bit(p[a],p[b]));
    return Array.from({length:N},(_,x)=>bits.reduce((v,b,i)=>x&(1<<i)?v|b:v,0));
  });
  const stats = () => ({trials:0, absent:0, returns:0, same:0, shared:0,
    disjoint:0, disjointOutside:0, witness:null});
  const classes=new Map();
  const cross=stats(), internal=stats();
  let sources=0;
  for (let x=0; x<N*N; x++) {
    const pair = marks[x];
    if (!pair || pair & (pair-1)) continue;
    sources++;
    const sites=m.edges[Math.log2(pair)];
    const overlap=e=>e.filter(v=>sites.includes(v)).length;
    const masks=[0,0,0];
    m.edges.forEach((e,i)=>masks[overlap(e)] |= 1<<i);
    const [a,b]=unpack(x);
    let family;
    m.edges.forEach((e,i)=>{
      if (!overlap(e)) return;
      const r=overlap(e)===1 ? cross : internal;
      for (const shift of [0,10]) {
        r.trials++;
        const y=x^(1<<(i+shift));
        if (marks[y]) continue;
        r.absent++;
        const bits=reachable[y];
        if (!bits) continue;
        r.returns++;
        if (bits & pair) r.same++;
        if (bits & masks[1]) r.shared++;
        if (!(bits & masks[0])) continue;
        r.disjoint++;
        family ??= new Set(maps.map(p=>orbit[p[a]*N+p[b]]));
        if (family.has(orbit[y])) continue;
        r.disjointOutside++;
        if (r===cross) {
          const key=Math.min(...maps.map(p=>(p[a]*N+p[b])*2**20+p[y>>>10]*N+p[y%N]));
          const possible=m.edges.filter((e,j)=>!overlap(e) && bits&(1<<j));
          function twins([u,v],s) {
            return [0,1,2,3,4].every(w=>w===u || w===v ||
              unpack(s).every(f=>!!(f&m.bit(u,w))===!!(f&m.bit(v,w))));
          }
          if(!possible.every(e=>twins(e,y))) throw Error('missing branch symmetry');
          if(!classes.has(key)) classes.set(key,{key,count:0,allPreexisting:possible.every(e=>twins(e,x))});
          classes.get(key).count++;
        }
        if (!r.witness) {
          let z=y, tick=0;
          while (!(marks[z] & masks[0])) { z=next(z); tick++; }
          const hits=marks[z] & masks[0];
          r.witness={start:{format:'ug/1',law,n:5,tick:0,state:[a,b],branch:unpack(y)},
            sites,tick,hit:unpack(z),replacement:m.edges[Math.log2(hits & -hits)]};
        }
      }
    });
  }
  return {law, sources, free, gains, cross, internal, classes:[...classes.values()]};
}
module.exports={census};
if (require.main===module) console.log(JSON.stringify(Object.keys(U.laws).map(census),null,2));
