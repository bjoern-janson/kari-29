'use strict';
const fs=require('node:fs');
const {gunzipSync}=require('node:zlib');
const {roles,laws,pop}=require('./model');
function records(law) {
  return gunzipSync(fs.readFileSync(law+'.jsonl.gz')).toString().trim().split('\n').map(s=>JSON.parse(s));
}
function summary() {
  const groups={}, matrix=roles.map(()=>Array(8).fill(0));
  const sources={}, removal=roles.map(()=>({eligible:0,restart:0,replace:0,both:0}));
  for(const law of laws) {
    sources[law]=Array(8).fill(0);
    const original=[];
    for(const [id,setting,arm,phase,cells] of records(law)) {
      const key=[setting,arm,phase].join('/');
      const g=groups[key]??=roles.map(()=>({broad:0,native:0,anyOther:0,totalOther:0,changedBits:0}));
      const primary=key==='changing-scarce/mixed/256';
      if(primary) original[id]=[];
      cells.forEach(([,mask,cost],r)=>{
        const native=(mask>>r)&1, others=pop[mask]-native, pass=others>=3;
        g[r].native+=native;
        g[r].broad+=+pass;
        g[r].anyOther+=+(others>0);
        g[r].totalOther+=others;
        g[r].changedBits+=cost;
        if(primary) {
          for(let j=0;j<8;j++) matrix[r][j]+=(mask>>j)&1;
          sources[law][r]+=+pass;
          original[id][r]={pass};
          removal[r].eligible+=+pass;
        }
        if(arm==='restart'||arm==='replace') {
          const base=original[id][r];
          base[arm]=pass;
          if(base.pass && pass) {
            removal[r][arm]++;
            if(base.restart && base.replace) removal[r].both++;
          }
        }
      });
    }
  }
  return {roles,matrix,sources,removal,groups};
}
module.exports={records,summary};
if(require.main===module) console.log(JSON.stringify(summary(),null,2));
