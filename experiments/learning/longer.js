'use strict';
// Exploratory follow-up. Extend the same mutation sequence eightfold.
// All three arms are extended. Never select on the exam.
const {cues,proposals,evolve,exam,summary}=require('./run');
const base=require('./results.json');
function longer() {
  return base.map(({law,rows})=>{
    const extended=rows.map(({id})=>{
      const xs=cues(law,id);
      const r={id};
      const bits=[0,1].map(f=>proposals(id,f,4096));
      for(const arm of ['selected','fixed','drift']) r[arm]=bits.map((seq,f)=>{
        const g=evolve(xs,f,seq,arm);
        return [g.toString('hex'),exam(g)];
      });
      return r;
    });
    return {law,selected:summary(extended,'selected'),fixed:summary(extended,'fixed'),drift:summary(extended,'drift'),rows:extended};
  });
}
module.exports={longer};
if(require.main===module) console.log(JSON.stringify(longer()).replaceAll('{"id":','\n{"id":'));
