'use strict';
const fs=require('node:fs');
const {gzipSync}=require('node:zlib');
const {laws,world,evolve,examiner}=require('./model');
function run(law) {
  const lines=[];
  for(let id=0;id<64;id++) {
    const exam=examiner(id), cache=new Map();
    function save(setting,arm,phase,gs) {
      const cells=gs.map(g=>{
        const k=g.toString('hex');
        if(!cache.has(k)) cache.set(k,exam(g));
        return cache.get(k);
      });
      lines.push(JSON.stringify([id,setting,arm,phase,cells]));
    }
    for(const change of [true,false]) for(const scarce of [true,false]) {
      const setting=(change?'changing':'static')+'-'+(scarce?'scarce':'abundant');
      const w=world(id,law,change,scarce);
      for(const arm of ['mixed','solo','drift']) {
        const [half,final]=evolve(w,id,arm);
        save(setting,arm,128,half);
        save(setting,arm,256,final);
        if(arm==='mixed' && change && scarce) {
          save(setting,'restart',256,evolve(w,id,'mixed',1)[1]);
          save(setting,'replace',256,evolve(w,id,'mixed',1,final)[1]);
        }
      }
    }
  }
  return lines.join('\n')+'\n';
}
module.exports={run};
if(require.main===module) {
  const law=process.argv[2];
  if(!laws.includes(law)) throw Error('choose '+laws.join(', '));
  fs.writeFileSync(law+'.jsonl.gz',gzipSync(run(law),{level:9}));
}
