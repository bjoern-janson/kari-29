'use strict';
// Export physical observations and both possible local interventions from the actual engine.
const m = require('../../../engine.js').model(4,'odd');
const rows=[];
for(let a=0;a<64;a++) for(let b=0;b<64;b++){
  const [last,next]=m.step([a,b]);
  const bit=(x,i,j)=> Number(Boolean(x & m.bit(i,j)));
  const pack=(...v)=>v.reduceRight((s,c)=>s*2+c,0);
  const x=pack(bit(a,0,1),bit(b,0,2),bit(b,1,2),bit(b,0,1));
  const y=pack(bit(a,0,2),bit(b,0,3),bit(b,1,3),bit(b,2,3));
  const rewards=[];
  for(let u=0;u<2;u++)for(let v=0;v<2;v++){
    let world=[last,next];
    if(u)world=m.flip(world,0,2);
    if(v)world=m.flip(world,0,1);
    rewards.push(2-bit(world[1],0,2)-bit(world[1],0,1));
  }
  rows.push([x,y,...rewards]);
}
console.log(JSON.stringify(rows));
