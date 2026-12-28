'use strict';
const {saved}=require('./run');
const {times}=require('./model');
function summarize() {
  const groups={},byLaw={};
  function tally(target,key,pair) {
    const s=target[key]??={both:0,individual:0,wanted:0,wrong:0,override:0,familiar:0};
    let n=0;
    for(const [w,b,o,f] of pair) {
      s.wanted+=w; s.wrong+=b; s.override+=o; s.familiar+=f;
      if(w===16 && o===0) n++;
    }
    s.individual+=n;
    s.both+=+(n===2);
  }
  for(const [law,id,arm,mode,trace,probes,weights] of saved()) {
    const group=groups[arm+'/'+mode]??={};
    probes.forEach((p,t)=>{
      for(let j=0;j<3;j++) tally(group,times[t]+'/'+(j+1),p.map(a=>a[j]));
    });
    if(mode==='cut') {
      tally(byLaw,arm+'/'+law,probes[6].map(a=>a[0]));
      weights.forEach((p,t)=>{
        for(let j=0;j<5;j++) tally(group,(t?'late':'early')+'/weight'+j,p.map(a=>a[j]));
      });
    }
  }
  return {groups,byLaw};
}
module.exports={summarize};
if(require.main===module) console.log(JSON.stringify(summarize(),null,2));
