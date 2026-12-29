'use strict';
// Direct traversal of labelled pairs. One bit per pair, no symmetry.
const {model}=require('../../engine');
const start=performance.now();
const law=process.argv[2]||'one', n=6, m=model(n,law), N=m.size;
const F=Uint16Array.from({length:N},(_,x)=>m.force(x));
const seen=new Uint8Array(N*N/8);
let states=0,longest=0,witness;
const cycles={};
for(let id=0;id<N*N;id++){
  if(seen[id>>>3]&(1<<(id&7))) continue;
  let k=id,t=0;
  do {
    seen[k>>>3]|=1<<(k&7);
    k=((k&32767)<<15)|((k>>>15)^F[k&32767]);
    t++;
  } while(k!==id);
  states+=t;
  cycles[t]=(cycles[t]||0)+1;
  if(t>longest){longest=t; witness=[id>>>15,id&32767];}
}
console.log(JSON.stringify({result:{n,law,states,longest,witness,cycles},typedBytes:F.byteLength+seen.byteLength,ms:performance.now()-start,peakKiB:process.resourceUsage().maxRSS}));
