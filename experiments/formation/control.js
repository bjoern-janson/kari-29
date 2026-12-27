'use strict';
// Post hoc. Remove the preservation condition only. Count assignments
// per one fixed detector pair, over three choices of previous target link.
const U=require('../../engine');
function control(law) {
  const m=U.model(5,law);
  const F=Array.from({length:1024},(_,j)=>m.force(j));
  const links=[1,2,16], read=512;
  const wires=F.map((_,k)=>k).filter(x=>!(x&19));
  const twins=x=>[0,1,2].every(j=>Boolean(x&m.bit(j,3))===Boolean(x&m.bit(j,4)));
  function outcome(a,b) {
    for(let i=0;i<3;i++)[a,b]=[b,a^F[b]];
    return b&read;
  }
  let passes=0,asymmetric=0;
  for(const p of wires)for(const c of wires)for(const k of links){
    const same=outcome(p|k,c|k);
    if(links.every(j=>j===k||outcome(p|j,c|k)!==same)){
      passes+=3;
      if(!twins(p)||!twins(c))asymmetric+=3;
    }
  }
  return {law,passes,asymmetric};
}
module.exports=control;
if(require.main===module)console.log(JSON.stringify(Object.keys(U.laws).map(control),null,2));
