'use strict';
const {createHash}=require('node:crypto');
const {cues,read,write,flip}=require('../learning/run');
const roles=['gather','explore','defend','compete','cooperate','reproduce','conserve','random'];
const laws=['odd','one','any','even','idle','coin'];
const N=224;
const pop=Uint8Array.from({length:256},(_,i)=>i.toString(2).split('1').length-1);
function bytes(key,n) {
  return createHash('shake256',{outputLength:n}).update('ug07/'+key).digest();
}
function world(id,law,change,scarce,exam=-1) {
  const key=exam<0?'train/'+id:'test/'+id+'/'+exam;
  const x=exam<0?cues(law,id).slice(0,N):bytes(key+'/cues',N).map(v=>v&3);
  const maps=bytes(key+'/maps',14);
  const ore=Uint8Array.from(x,(v,t)=>(maps[change?t>>4:0]>>v)&1);
  return {x,ore,scarce,table:bytes('pay/'+id,8).map(v=>v&3),
    partner:bytes(key+'/partner',N).map((v,t)=>(v&1)^ore[t]^1)};
}
function mutations(id,fresh,r) {
  const seq=bytes('mut/'+id+'/'+fresh+'/'+r,512).filter(x=>x<228);
  if(seq.length<256) throw Error('short stream');
  return seq.subarray(0,256).map(v=>v%76);
}
function founder(id,fresh,r) {
  const g=Buffer.alloc(12);
  g.fill(4*((id+r+fresh)&1),0,4);
  return g;
}
function peer(r,round) {
  if(r===7) return round;
  if(r===round) return 7;
  return (2*round-r+7)%7;
}
// Output is the hit vector, independent of partner behavior. A partner can
// change payout but cannot change a policy's observation or memory.
function play(g,w,hits,blocked=false) {
  let m=0,cost=0;
  for(let t=0;t<N;t++) {
    const x=w.x[t], hit=1^read(g,m,x)^w.ore[t];
    hits[t]=hit;
    if(!blocked) {
      const next=write(g,m,x,hit);
      cost+=pop[next^m];
      m=next;
    }
  }
  return cost;
}
function reward(r,h,p,w) {
  let score=0,prev=-1,last=0,seen=0;
  for(let t=0;t<N;t++) {
    const a=1^h[t]^w.ore[t], x=w.x[t], mine=h[t], other=p[t];
    const rate=w.scarce && mine && other?1:2;
    switch(r) {
      case 0: case 5: score+=rate*mine; break;
      case 1:
        score+=+(!(seen&(1<<x)) || ((last>>x)&1)!==a);
        seen|=1<<x;
        last=(last&~(1<<x))|(a<<x);
        break;
      case 2: score+=mine?0:1+Number(t>0 && !h[t-1]); break;
      case 3: score+=rate*(mine-other); break;
      case 4: score+=rate*(mine+other); break;
      case 6: score+=+(t===0 || prev===a); prev=a; break;
      case 7: score+=w.table[2*x+a]; break;
    }
  }
  return 16*(r===5?Math.floor(score/4):score);
}
function vector() { return new Uint8Array(N); }
function evolve(w,id,arm,fresh=0,survivors=null) {
  const gs=roles.map((_,r)=>founder(id,fresh,r));
  const bits=roles.map((_,r)=>mutations(id,fresh,r));
  const hits=roles.map(vector), cost=gs.map((g,r)=>play(g,w,hits[r]));
  const fixed=survivors?.map(g=>{const h=vector();play(g,w,h);return h;});
  const partners=roles.map(vector);
  let half;
  for(let i=0;i<256;i++) {
    // Copy all context before any mutation, including in replacement trials
    // where each role is the sole newcomer in its own counterfactual world.
    if(arm==='mixed') for(let r=0;r<8;r++) for(let j=0;j<7;j++) {
      const v=(fixed||hits)[peer(r,j)];
      partners[r].set(v.subarray(32*j,32*j+32),32*j);
    }
    for(let r=0;r<8;r++) {
      const g=gs[r], b=bits[r][i];
      flip(g,b);
      if(arm==='drift') continue;
      const h=vector(), c=play(g,w,h);
      if(reward(r,h,partners[r],w)-c>=reward(r,hits[r],partners[r],w)-cost[r]) {
        hits[r]=h; cost[r]=c;
      } else flip(g,b);
    }
    if(i===127) half=gs.map(g=>Buffer.from(g));
  }
  return [half,gs];
}
function examiner(id) {
  const tests=[0,1,2,3].map(i=>world(id,null,true,i<2,i));
  function scores(g,blocked) {
    const result=Array(8).fill(0), h=vector();
    let cost=0;
    for(const w of tests) {
      const c=play(g,w,h,blocked);
      cost+=c;
      for(let r=0;r<8;r++) result[r]+=reward(r,h,w.partner,w)-c;
    }
    return {result,cost};
  }
  const best=Array(8).fill(-Infinity);
  for(let mask=0;mask<16;mask++) {
    const g=Buffer.alloc(12);
    for(let x=0;x<4;x++) g[x]=4*((mask>>x)&1);
    scores(g,true).result.forEach((v,r)=>best[r]=Math.max(best[r],v));
  }
  return g=>{
    const {result,cost}=scores(g,false), blocked=scores(g,true).result;
    const margin=result.map((v,r)=>v-Math.max(blocked[r],best[r]));
    const wins=margin.reduce((mask,v,r)=>mask|((20*v>=4*N*16?1:0)<<r),0);
    return [g.toString('hex'),wins,cost];
  };
}
module.exports={roles,laws,N,pop,world,mutations,founder,peer,play,reward,evolve,examiner};
