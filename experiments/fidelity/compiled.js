'use strict';
// Exploratory follow-up. Both tables use one byte per current mask.
// One table retains a choice. The other retains the entire force.
const {model,laws,count}=require('../../engine');
const {rank}=require('./run');
const degree=Uint8Array.from({length:64},(_,b)=>
  rank(0,b).connectivity.slice(0,3).reduce((s,i)=>s|1<<i,0));
const list=Array.from({length:64},(_,i)=>i);
function compare(law){
  const m=model(4,law), force=Uint8Array.from(list,b=>m.force(b));
  const totals=list.map(()=>0);
  let compiledLoss=0,exactLoss=0;
  for(const a of list) for(const b of list){
    let s=[a,b],x=a,y=b;
    const truth=list.slice(0,8).map(()=>{
      s=m.step(s);
      const z=x^force[y]; x=y; y=z;
      exactLoss+=count(z^s[1]);
      return s[1];
    });
    function loss(mask,drop){
      let x=a,y=b,d=0;
      for(let t=0;t<8;t++){
        const active=drop&&t===7 ? mask&(mask-1) : mask;
        const z=x^force[0]^((force[y]^force[0])&active);
        x=y;y=z; d+=count(z^truth[t]);
      }
      return d;
    }
    compiledLoss+=loss(degree[b],true);
    for(const mask of list) if(count(mask)<=3) totals[mask]+=loss(mask,false);
  }
  const staticBest=Math.min(...totals.filter((_,i)=>count(i)<=3));
  return {law,staticBest,staticMasks:list.filter(i=>count(i)<=3&&totals[i]===staticBest),
    compiledLoss,exactLoss};
}
if(require.main===module) console.log(JSON.stringify(Object.keys(laws).map(compare),null,2));
module.exports={compare};
