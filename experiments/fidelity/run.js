'use strict';
const {model,laws,count}=require('../../engine');
const H=8, E=6, ALL=63, price=5*H;
const edges=model(4,'odd').edges;
const bits=edges.map((_,i)=>1<<i);
const masks=Array.from({length:64},(_,i)=>i);
const groups=Array.from({length:7},(_,k)=>masks.filter(x=>count(x)===k));
const around=edges.map(([a,b])=>edges.map(([i,j],k)=>
  [a,b].includes(i)!==[a,b].includes(j)?k:-1).filter(k=>k>=0));
const bit=(a,b)=>bits[edges.findIndex(e=>e.includes(a)&&e.includes(b))];
const wedges=edges.map(([a,b])=>[0,1,2,3].filter(i=>i!==a&&i!==b).map(i=>[bit(a,i),bit(b,i)]));
// Static wiring into a six-output selector. Each comparator moves a score and
// its associated link as one record. All 15 comparisons execute, including ties.
function order(scores){
  const ids=[0,1,2,3,4,5];
  for(let i=1;i<E;i++) for(let j=i;j>0;j--){
    const a=ids[j-1], b=ids[j];
    if(scores[b]>scores[a]) {ids[j-1]=b; ids[j]=a;}
  }
  return ids;
}
const charges={volatility:45+6,connectivity:45+18,risk:45+6,benefit:45+18+6+12};
function rank(a,b){
  const degree=around.map(ids=>ids.reduce((s,j)=>s+Number(!!(b&bits[j])),0));
  const risk=wedges.map(([[u,v]])=>Number(!!(b&u)&&!!(b&v)));
  return {volatility:order(bits.map(u=>Number(!!((a^b)&u)))),
    connectivity:order(degree), risk:order(risk),
    benefit:order(risk.map((v,i)=>v*(1+degree[i])))};
}
const take=(ids,k)=>ids.slice(0,k).reduce((s,i)=>s|bits[i],0);
const rotate=x=>((x<<1)&ALL)|(x>>5);
// Offline evaluator. The table amortizes scoring all counterfactuals.
// Implementations of the paid schedules can use localForce instead.
function localForce(b,mask,law){
  let out=law(0)?ALL:0;
  for(let j=0;j<E;j++) if(mask&bits[j]){
    const [[u,v],[w,z]]=wedges[j];
    const c=Number(!!(b&u)&&!!(b&v))+Number(!!(b&w)&&!!(b&z));
    if(law(c)!==law(0)) out^=bits[j];
  }
  return out;
}
function score(a,b,mask,F,truth,rolling=false){
  let loss=0;
  for(let t=0;t<H;t++){
    const c=a^F[0]^((F[b]^F[0])&mask);
    loss+=count(c^truth[t]); a=b; b=c;
    if(rolling) mask=rotate(mask);
  }
  return loss;
}
function diagnose(b,F,truth,loss){
  const damage=bits.map(u=>{
    let x=b,y=truth[0]^u,d=1;
    for(let i=1;i<H;i++){
      const z=x^F[y]; x=y; y=z; d+=count(z^truth[i]);
    }
    return d;
  });
  const top=Math.max(...damage), best=Math.min(...bits.map(u=>loss[u]));
  const options=bits.filter((_,i)=>damage[i]===top);
  return {unique:options.length===1, misses:options.every(u=>loss[u]>best),
    topLoss:options.reduce((s,u)=>s+loss[u],0)/options.length,
    bestLoss:best,randomLoss:bits.reduce((s,u)=>s+loss[u],0)/6};
}
function census(name){
  const m=model(4,name), F=masks.map(x=>m.force(x));
  const diagnostic={unique:0,misses:0,uniqueMisses:0,topLoss:0,bestLoss:0,randomLoss:0};
  const rows={};
  for(const budget of [2,3,4]) for(const scale of [0,0.5,1,2]){
    const policies={};
    for(const [key,c] of Object.entries({fixed:0,rotation:0,random:0,...charges})){
      const overhead=c*scale;
      const links=Math.floor((budget*price-overhead)/price);
      if(links>=0) policies[key]={links,overhead,unused:(budget-links)*price-overhead,total:0};
    }
    rows[budget+'/'+scale]={budget,scale,policies,oracle:0,zero:0};
  }
  for(const a of masks) for(const b of masks){
    const ranking=rank(a,b);
    let s=[a,b];
    const truth=Array.from({length:H},()=>{s=m.step(s);return s[1];});
    const loss=masks.map(mask=>score(a,b,mask,F,truth));
    if(loss[ALL]) throw Error('Full simulation mismatch');
    const d=diagnose(b,F,truth,loss);
    for(const k of Object.keys(d)) diagnostic[k]+=Number(d[k]);
    diagnostic.uniqueMisses+=Number(d.unique&&d.misses);
    for(const budget of [2,3,4]){
      const fixed=(1<<budget)-1;
      const base={fixed:loss[fixed],rotation:score(a,b,fixed,F,truth,true),
        random:groups[budget].reduce((s,u)=>s+loss[u],0)/groups[budget].length};
      const best=Math.min(...masks.filter(u=>count(u)<=budget).map(u=>loss[u]));
      for(const scale of [0,0.5,1,2]){
        const row=rows[budget+'/'+scale];
        row.oracle+=best; row.zero+=loss[0];
        for(const [key,p] of Object.entries(row.policies))
          p.total+=base[key]??loss[take(ranking[key],p.links)];
      }
    }
  }
  return {name,diagnostic,rows};
}
module.exports={census,rank,localForce,score,diagnose,charges,order};
if(require.main===module) console.log(JSON.stringify({H,snapshots:4096,price,
  laws:Object.keys(laws).map(census)},(k,v)=>typeof v==='number'?+v.toFixed(7):v,2));
