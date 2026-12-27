'use strict';
const U = require('../../engine');
const assert = require('node:assert/strict');

// Sites 0..n-1 are the original system, n and n+1 the detector.
// Each detector site initially connects to all or none of the original sites.
function setup(n,law,past,current,previousEdge=[0,2]) {
  const m=U.model(n+2,law);
  const taps=[n,n+1].map(j=>Array.from({length:n},(_,i)=>m.bit(i,j)).reduce((a,b)=>a|b));
  const read=m.bit(n,n+1);
  const pack=k=>(k&1?taps[0]:0)|(k&2?taps[1]:0)|(k&4?read:0);
  const link=m.bit(0,1);
  const a=[pack(past)|link,pack(current)|link];
  const b=[pack(past)|m.bit(...previousEdge),pack(current)|link];
  return {m,read,a,b,mask:(m.size-1)^(taps[0]|taps[1]|read)};
}

// Exact periods. Compare the original induced frames with the isolated trajectory.
// Every isolated single-edge history repeats after at most two steps here.
function orbit(m,read,mask,start) {
  let s=start;
  const bits=[];
  let preserved=true;
  do {
    const expected=start[1-bits.length%2]&mask;
    if((s[1]&mask)!==expected) preserved=false;
    bits.push(Number(Boolean(s[1]&read)));
    s=m.step(s);
  } while(s[0]!==start[0] || s[1]!==start[1]);
  // If the original alternates, returning in an odd period cannot preserve it.
  if(bits.length%2 && (start[0]&mask)!==(start[1]&mask)) preserved=false;
  return {bits,preserved};
}

function run(law,past,current) {
  const {m,read,a,b,mask}=setup(3,law,past,current);
  const A=orbit(m,read,mask,a), B=orbit(m,read,mask,b);
  const x=A.bits.length, y=B.bits.length;
  // Equal prefixes of length x+y imply equality forever: the first sequence
  // then also has period y, by checking each of its x phases.
  let first=null;
  for(let t=0;t<x+y;t++) if(A.bits[t%x]!==B.bits[t%y]) {first=t;break;}
  return {law,past,current,periods:[x,y],first,preserved:A.preserved&&B.preserved,
    pulses:[A.bits.reduce((a,b)=>a+b),B.bits.reduce((a,b)=>a+b)]};
}

function survey() {
  const rows=[];
  for(const law of Object.keys(U.laws))
    for(let i=0;i<8;i++) for(let j=0;j<8;j++) rows.push(run(law,i,j));
  return rows;
}
function example(law,past,current) {
  const {m,a,b}=setup(3,law,past,current);
  return U.snapshot(m,a,b);
}
if(require.main===module) {
  const rows=survey();
  assert.equal(rows.length,320);
  console.log(
    '[\n'+rows.map(r=>'  '+JSON.stringify(r)).join(',\n')+'\n]');
}
module.exports={setup,run,survey,example};
