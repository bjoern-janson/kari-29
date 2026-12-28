'use strict';
// Post hoc. Transfer to the next seed, with no retraining.
// Genome 0xac stores the input and outputs the preceding input.
const {score,world}=require('./evolve');
function controls({law,rows}) {
  let inverse=0, lag=0, transfer=0;
  rows.forEach((r,i)=>{
    const data=world(law,r.id).data;
    const pass=g=>score(data,g,256,512)>=r.baseline+26;
    if(pass(0xac)) lag++;
    if(pass(0xa3)) inverse++;
    if(rows[(i+1)%rows.length].selected.genomes.every(pass)) transfer++;
  });
  return {law,lag,inverse,transfer};
}
module.exports={controls};
if(require.main===module) console.log(JSON.stringify(require('./evolution.json').map(controls),null,2));
