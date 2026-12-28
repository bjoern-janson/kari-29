'use strict';
const {createHash}=require('node:crypto');
const U=require('../../engine');
const {world}=require('../convergence/evolve');
const train=[0,3,5,6,9,10,12,15];
const held=[1,2,4,7,8,11,13,14];
const total=8*16*24*4;
function orders(xs) {
  return xs.length ? xs.flatMap(x=>orders(xs.filter(y=>y!==x)).map(rest=>[x,...rest])) : [[]];
}
const permutations=orders([0,1,2,3]);
function bytes(key,n) {
  return createHash('shake256',{outputLength:n}).update('ug06/'+key).digest();
}
function cues(law,id) {
  if(law==='coin') return bytes('coin/'+id,512).map(x=>x&3);
  const m=U.model(8,law);
  let s=world(law,id).start;
  return Uint8Array.from({length:512},()=>{
    const x=s[1]&3;
    s=m.step(s);
    return x;
  });
}
function proposals(id,founder,n=512) {
  const b=bytes('mutations/'+id+'/'+founder,4*n);
  const result=[];
  // Reject the incomplete fourth group of 76.
  for(const x of b) if(x<228) {
    result.push(x%76);
    if(result.length===n) return result;
  }
  throw Error('mutation stream exhausted');
}
// Four 3-bit reads followed by eight 8-bit writes (mask low, value high).
function read(g,m,x) {
  return ((m>>(g[x]&3))&1)^(g[x]>>2);
}
function write(g,m,x,y) {
  const w=g[4+2*x+y];
  return (m & ~w) | ((w>>4)&w);
}
function fitness(g,xs,fixed=false) {
  let m=0,correct=0;
  for(let i=0;i<xs.length;i++) {
    const x=xs[i], key=fixed?6:train[(i>>4)&7], y=(key>>x)&1;
    if(read(g,m,x)===y) correct++;
    m=write(g,m,x,y);
  }
  return correct;
}
function flip(g,b) {
  if(b<12) g[Math.floor(b/3)]^=1<<(b%3);
  else g[4+((b-12)>>3)]^=1<<((b-12)%8);
}
function evolve(xs,founder,bits,arm) {
  const g=Buffer.alloc(12);
  g.fill(4*founder,0,4);
  const fixed=arm==='fixed';
  let best=fitness(g,xs,fixed);
  for(const b of bits) {
    flip(g,b);
    if(arm==='drift') continue;
    const candidate=fitness(g,xs,fixed);
    if(candidate<best) flip(g,b);
    else best=candidate;
  }
  return g;
}
function exam(g,mode='normal') {
  let correct=0;
  for(const key of held) for(const order of permutations) for(let start=0;start<16;start++) {
    let m=start;
    if(mode!=='blocked') for(const x of order) {
      m=write(g,m,x,((key>>x)&1)^Number(mode==='inverted'));
    }
    for(let x=0;x<4;x++) if(read(g,m,x)===((key>>x)&1)) correct++;
  }
  return correct;
}
function reference() {
  const g=Buffer.alloc(12);
  for(let x=0;x<4;x++) {
    g[x]=x;
    g[4+2*x]=1<<x;
    g[5+2*x]=17<<x;
  }
  return g;
}
// Express all transitions in coordinates defined by the four answers.
// A bijective readout removes register names and polarity conventions.
function signature(g) {
  const encode=m=>[0,1,2,3].reduce((v,x)=>v|(read(g,m,x)<<x),0);
  const states=Array.from({length:16},(_,m)=>encode(m));
  if(new Set(states).size!==16) return null;
  const table=[];
  for(let a=0;a<16;a++) for(let x=0;x<4;x++) for(let y=0;y<2;y++)
    table.push(encode(write(g,states.indexOf(a),x,y)));
  return table.join(',');
}
const arms=['selected','fixed','drift'];
function trial(law,id) {
  const xs=cues(law,id);
  const mutations=[0,1].map(f=>proposals(id,f));
  const result={id,coverage:new Set(xs).size};
  for(const arm of arms) result[arm]=mutations.map((bits,f)=>{
    const g=evolve(xs,f,bits,arm);
    return [g.toString('hex'),exam(g)];
  });
  return result;
}
function summary(rows,arm) {
  const pairs=rows.map(r=>r[arm]);
  const perfect=pairs.filter(p=>p.every(a=>a[1]===total));
  const winners=pairs.flat().filter(a=>a[1]===total).map(a=>a[0]);
  const genomes=new Set(winners);
  const functions=new Set([...genomes].map(s=>signature(Buffer.from(s,'hex'))));
  return {both:perfect.length,individual:winners.length,
    both90:pairs.filter(p=>p.every(a=>10*a[1]>=9*total)).length,
    distinctGenomes:genomes.size,functions:functions.size};
}
function experiment() {
  return [...Object.keys(U.laws),'coin'].map(law=>{
    const rows=Array.from({length:128},(_,id)=>trial(law,id));
    const full=rows.filter(r=>r.coverage===4).length;
    return {law,full,...Object.fromEntries(arms.map(a=>[a,summary(rows,a)])),rows};
  });
}
module.exports={cues,read,write,fitness,exam,reference,signature,experiment,total,flip,proposals,evolve,summary};
if(require.main===module) console.log(JSON.stringify(experiment()).replaceAll('{"id":','\n{"id":'));
