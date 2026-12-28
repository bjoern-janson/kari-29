'use strict';
// Post hoc adapter. The opposite action complements the hit signal.
// Swap feedback indices to preserve the original internal trajectory.
const {records}=require('./summarize');
const {examiner,laws,roles}=require('./model');
function invert(g,correct=true) {
  const out=Buffer.from(g);
  for(let i=0;i<4;i++) out[i]^=4;
  if(correct) for(let i=4;i<12;i++) out[i]=g[i^1];
  return out;
}
function reverse() {
  const exams=Array.from({length:64},(_,i)=>examiner(i));
  const result={};
  for(const law of laws) for(const [id,s,a,n,cells] of records(law)) {
    if(s!=='changing-scarce'||n!==256||!['mixed','drift'].includes(a)) continue;
    const group=result[a]??={};
    for(const [r,t] of [[2,0],[0,2]]) {
      const row=group[roles[r]+'To'+roles[t]]??={direct:0,flipOnly:0,adapted:0,fromNative:0,native:0};
      const [hex,mask,cost]=cells[r],g=Buffer.from(hex,'hex');
      const [,flip]=exams[id](invert(g,false));
      const [,adapted,changes]=exams[id](invert(g));
      if(changes!==cost) throw Error('trajectory cost mismatch');
      row.direct+=(mask>>t)&1;
      row.flipOnly+=(flip>>t)&1;
      row.adapted+=(adapted>>t)&1;
      row.native+=(mask>>r)&1;
      row.fromNative+=(mask>>r)&(adapted>>t)&1;
    }
  }
  return result;
}
module.exports={invert,reverse};
if(require.main===module) console.log(JSON.stringify(reverse(),null,2));
