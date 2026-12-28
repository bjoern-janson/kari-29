'use strict';
const {total,cues,fitness}=require('./run');
const base=require('./results.json');
const extended=require('./longer.json');
const counts={kept:0,lost:0,gained:0,neither:0};
const losses=[];
base.forEach(({law,rows},i)=>rows.forEach(({id,selected},j)=>{
  selected.forEach(([hex,score],founder)=>{
    const [later,n]=extended[i].rows[j].selected[founder];
    if(score===total && n<total) {
      const xs=cues(law,id);
      const fit=g=>fitness(Buffer.from(g,'hex'),xs);
      losses.push({law,id,founder,before:fit(hex),after:fit(later),exam:n});
    }
    const change=score===total?(n===total?'kept':'lost'):(n===total?'gained':'neither');
    counts[change]++;
  });
}));
console.log(counts);
console.table(losses);
