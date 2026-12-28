'use strict';
// Exploratory readout. Teach all 16 maps once in every order. A decoder
// sees only final register contents. Fit on even permutations, test on odd.
const {roles,laws}=require('./model');
const {read,write}=require('../learning/run');
const {records}=require('./summarize');
function perm(xs) {
  return xs.length?xs.flatMap(x=>perm(xs.filter(y=>y!==x)).map(rest=>[x,...rest])):[[]];
}
const orders=perm([0,1,2,3]).map(xs=>{
  const parity=xs.reduce((s,x,i)=>s+xs.slice(i+1).filter(y=>y<x).length,0)%2;
  return {xs,parity};
});
function decode(g) {
  const counts=new Int16Array(64);
  let twiceCorrect=0;
  for(let phase=0;phase<2;phase++) for(const {xs,parity} of orders) if(parity===phase)
    for(let map=0;map<16;map++) {
      let m=0;
      for(const x of xs) {
        const hit=1^read(g,m,x)^((map>>x)&1);
        m=write(g,m,x,hit);
      }
      for(let x=0;x<4;x++) {
        const label=2*((map>>x)&1)-1, k=4*m+x;
        if(!phase) counts[k]+=label;
        else twiceCorrect+=1+Math.sign(counts[k])*label;
      }
    }
  return twiceCorrect/1536;
}
function probe() {
  const groups={};
  for(const law of laws) for(const [,setting,arm,phase,cells] of records(law)) {
    if(!setting.endsWith('scarce') || phase!==256 || !['mixed','drift'].includes(arm)) continue;
    const key=setting+'/'+arm;
    const group=groups[key]??=roles.map(()=>({sum:0,high:0,perfect:0}));
    cells.forEach(([hex],r)=>{
      const value=decode(Buffer.from(hex,'hex'));
      group[r].sum+=value;
      group[r].high+=+(value>=0.75);
      group[r].perfect+=+(value===1);
    });
  }
  for(const g of Object.values(groups)) for(const a of g) {
    a.mean=a.sum/384;
    delete a.sum;
  }
  return groups;
}
module.exports={decode,probe};
if(require.main===module) console.log(JSON.stringify(probe(),null,2));
