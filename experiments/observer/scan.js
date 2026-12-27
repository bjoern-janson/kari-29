'use strict';
const U=require('../../engine');
// All labelled settings of the six cross-links and one detector link in each
// frame. Keep the wiring fixed across the standing and two alternating worlds.
function scan(){
  const m=U.model(5,'any');
  const read=m.bit(3,4), links=[0,1,2].flatMap(i=>[m.bit(i,3),m.bit(i,4)]).concat(read);
  const target=m.bit(0,1)|m.bit(0,2)|m.bit(1,2);
  const pack=x=>links.reduce((value,bit,k)=>x&(1<<k)?value|bit:value,0);
  function cleanTrace(start){
    const bits=[];
    let s=start;
    do{
      if((s[1]&target)!==(start[1-bits.length%2]&target)) return null;
      bits.push(Number(Boolean(s[1]&read)));
      s=m.step(s);
    }while(s[0]!==start[0] || s[1]!==start[1]);
    return bits.join('');
  }
  function distinguishes(a,b){
    for(let i=0;i<a.length+b.length;i++) if(a[i%a.length]!==b[i%b.length])return true;
    return false;
  }
  const result={total:0,preserved:0,detectors:[],preserveBothAlternatives:0,robust:[]};
  for(let i=0;i<128;i++) for(let j=0;j<128;j++){
    result.total++;
    const p=pack(i), c=pack(j)|1;
    const a=cleanTrace([p|1,c]);
    if(!a)continue;
    const b=cleanTrace([p|2,c]);
    if(!b)continue;
    result.preserved++;
    const alt=cleanTrace([p|16,c]);
    if(alt)result.preserveBothAlternatives++;
    if(distinguishes(a,b)){
      result.detectors.push({state:[p|1,c],branch:[p|2,c],a,b});
      if(alt && distinguishes(a,alt))result.robust.push([p,c]);
    }
  }
  return result;
}
if(require.main===module)console.log(JSON.stringify(scan(),null,2));
module.exports=scan;
