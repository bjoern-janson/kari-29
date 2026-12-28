'use strict';
const U = require('../../engine');
const {createHash} = require('node:crypto');
const train=256, test=512;
function bytes(key,n) {
  return createHash('shake256',{outputLength:n}).update('ug05/'+key).digest();
}
function world(law,id) {
  const b=bytes('world/'+id,8);
  const start=[0,4].map(i=>b.readUInt32LE(i) & 0xfffffff);
  if (law==='coin') return {start:null, data:bytes('coin/'+id,train+test+1).map(x=>x&1)};
  const m=U.model(8,law);
  let s=start;
  const data=Array.from({length:train+test+1},()=>{
    const bit=s[1]&1;
    s=m.step(s);
    return bit;
  });
  return {start,data};
}
// Low nibble predicts, high nibble updates memory. Index = 2*memory + input.
function score(data,g,offset,length,trace) {
  let memory=0, correct=0;
  for(let i=offset;i<offset+length;i++) {
    const index=memory*2+data[i];
    const out=(g>>index)&1;
    memory=(g>>(4+index))&1;
    if(trace) trace.push(out);
    correct+=+(out===data[i+1]);
  }
  return correct;
}
function walk(founder,mutations,fitness) {
  let selected=founder, neutral=founder;
  for(const byte of mutations) {
    const mask=1<<(byte&7);
    const candidate=selected^mask;
    if(fitness[candidate]>=fitness[selected]) selected=candidate;
    neutral^=mask;
  }
  return [selected,neutral];
}
function run(law,id) {
  const {start,data}=world(law,id);
  const scores=(a,n)=>Array.from({length:256},(_,g)=>score(data,g,a,n));
  const fitness=scores(0,train), held=scores(train,test);
  const baseline=Math.max(...held.slice(0,4));
  const walks=[0,15].map(g=>walk(g,bytes(law+'/'+id+'/'+g,64),fitness));
  function outcome(i) {
    const genomes=walks.map(w=>w[i]);
    const predictions=genomes.map(g=>{
      const trace=[];
      score(data,g,train,test,trace);
      return trace.join('');
    });
    return {genomes,correct:genomes.map(g=>held[g]),different:predictions[0]!==predictions[1]};
  }
  return {id,start,baseline,ceiling:Math.max(...held),selected:outcome(0),neutral:outcome(1)};
}
function summarize(rows) {
  const pass=(r,v)=>v-r.baseline>=Math.ceil(test/20);
  function stats(key) {
    const both=rows.filter(r=>r[key].correct.every(v=>pass(r,v)));
    return {both:both.length,identicalGenome:both.filter(r=>r[key].genomes[0]===r[key].genomes[1]).length,
      distinctPredictions:both.filter(r=>r[key].different).length};
  }
  return {worlds:rows.length,feasible:rows.filter(r=>pass(r,r.ceiling)).length,
    selected:stats('selected'),neutral:stats('neutral')};
}
function experiment() {
  return [...Object.keys(U.laws),'coin'].map(law=>{
    const rows=Array.from({length:128},(_,i)=>run(law,i));
    return {law,...summarize(rows),rows};
  });
}
module.exports={experiment,score,walk,world};
if(require.main===module) console.log(JSON.stringify(experiment(),(k,v)=>v,0));
