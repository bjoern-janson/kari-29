'use strict';
const {model} = require('../../engine');

// For each labelled frame a, chain every permutation mapping a to its
// least representative. Split each permutation lookup into two small tables.
function indexFrames(m) {
  const N=m.size, P=Array.from({length:m.n},(_,i)=>i+1).reduce((a,b)=>a*b);
  const shift=Math.floor(m.edges.length/2), L=1<<shift, H=N/L;
  const lo=new Uint16Array(P*L), hi=new Uint16Array(P*H);
  let p=0;
  function visit(path) {
    if(path.length<m.n) {
      for(let i=0;i<m.n;i++) if(!path.includes(i)) visit([...path,i]);
      return;
    }
    const map=m.edges.map(([i,j])=>m.bit(path[i],path[j]));
    for(let i=1;i<L;i++) lo[p*L+i]=lo[p*L+(i&(i-1))]|map[31-Math.clz32(i&-i)];
    for(let i=1;i<H;i++) hi[p*H+i]=hi[p*H+(i&(i-1))]|map[shift+31-Math.clz32(i&-i)];
    p++;
  }
  visit([]);
  const head=new Int32Array(N).fill(-1), row=new Uint16Array(N), reps=[], weights=[];
  for(let a=0;a<N;a++) {
    let least=a;
    for(let j=0;j<P;j++) {
      const v=lo[j*L+(a&(L-1))]|hi[j*H+(a>>shift)];
      if(v<least) least=v;
    }
    if(least===a) { reps.push(a); weights.push(0); }
    row[a]=least===a ? reps.length-1 : row[least];
    weights[row[a]]++;
  }
  const link=new Int32Array(reps.length*P), perm=new Uint16Array(link.length);
  const cursor=new Uint32Array(reps.length);
  for(let a=0;a<N;a++) {
    const r=row[a];
    for(let j=0;j<P;j++) {
      if((lo[j*L+(a&(L-1))]|hi[j*H+(a>>shift)])!==reps[r]) continue;
      const k=r*P+cursor[r]++;
      link[k]=head[a]; head[a]=k; perm[k]=j;
    }
  }
  if(cursor.some(x=>x!==P)) throw Error('Incomplete orbit index');
  function transform(k,b) {
    const j=perm[k];
    return lo[j*L+(b&(L-1))]|hi[j*H+(b>>shift)];
  }
  const bytes=[lo,hi,head,row,link,perm,cursor].reduce((s,a)=>s+a.byteLength,0);
  return {head,row,reps,weights,link,transform,bytes};
}

function run(n,law) {
  if(!Number.isInteger(n)||n<2||n>6) throw Error('Use 2 to 6 sites');
  const m=model(n,law), N=m.size;
  const F=Uint16Array.from({length:N},(_,x)=>m.force(x));
  const idx=indexFrames(m);
  const rows=idx.reps.length;
  const seen=new Uint8Array(Math.ceil(rows*N/8));
  const cycles={};
  let states=0,longest=0,witness,witnessShapePeriod,steps=0;
  for(let r=0;r<rows;r++) for(let y=0;y<N;y++) {
    const id=r*N+y;
    if(seen[id>>3]&(1<<(id&7))) continue;
    const x=idx.reps[r];
    let a=x,b=y,t=0,mass=0,q=0;
    do {
      if(!q) {
        const j=idx.row[a];
        const first=j*N+idx.transform(idx.head[a],b);
        if(seen[first>>3]&(1<<(first&7))) q=t;
        else for(let h=idx.head[a];h!==-1;h=idx.link[h]) {
          const k=j*N+idx.transform(h,b);
          if(!(seen[k>>3]&(1<<(k&7)))) {
            seen[k>>3]|=1<<(k&7); mass+=idx.weights[j];
          }
        }
      }
      const c=a^F[b]; a=b; b=c; t++;
    } while(a!==x||b!==y);
    if(mass%t || (q && t%q)) throw Error('Nonintegral orbit');
    steps+=t; states+=mass;
    cycles[t]=(cycles[t]||0)+mass/t;
    if(t>longest) {longest=t; witness=[x,y]; witnessShapePeriod=q||t;}
  }
  if(states!==N*N) throw Error('Missing states');
  const result={n,law,states,longest,witness,cycles};
  result.witnessShapePeriod=witnessShapePeriod;
  return {result,steps,rows,bitmapBytes:seen.byteLength,typedBytes:seen.byteLength+F.byteLength+idx.bytes};
}
module.exports={run};
if(require.main===module) {
  const [law='one',n='6']=process.argv.slice(2);
  const start=performance.now(), data=run(Number(n),law);
  console.log(JSON.stringify({...data,ms:performance.now()-start,peakKiB:process.resourceUsage().maxRSS}));
}
