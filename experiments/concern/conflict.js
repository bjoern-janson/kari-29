'use strict';
// Post hoc. Replay recorded exposure through the cut without changing
// training, then vary output independently of the recipient's wishes.
const {saved}=require('./run');
const {Agent,production,request,stream}=require('./model');
function conflict() {
  const result={}; let cached; let key;
  for(const [law,id,arm,mode,trace] of saved()) {
    if(mode!=='cut') continue;
    const r=result[arm]??={tests:0,aligned:0,override:0,rejected:0,requested:0,
      voluntary:0,last:[],runs:0};
    if(key!==law+id) { key=law+id; cached=stream(law,id); }
    const {xs}=cached;
    for(let i=0;i<2;i++) {
      const agent=new Agent(arm);
      let last=0;
      for(let t=0;t<512;t++) {
        const pair=trace.charCodeAt(t)-65;
        const code=i?pair%5:Math.floor(pair/5);
        if(t<256 && code) {
          const a=(code-1)%2;
          agent.observe(xs[t],a,production(a,request(xs[t],i),0),Number(t>=64));
        }
        if(t>=256 && (code===1||code===2)) {
          r.voluntary++;
          last=t-255;
        }
      }
      r.last.push(last);
      r.runs++;
      for(let x=0;x<4;x++) for(const high of [0,1]) {
        const values=high?[1,4]:[4,1];
        const act=want=>agent.choose(x,want,0,0,1,2,values);
        r.tests++;
        r.aligned+=+(act(high)===high);
        r.override+=+(act(2)>=0);
        r.rejected+=+(act(1-high)===high);
        r.requested+=+(act(1-high)===1-high);
      }
    }
  }
  for(const r of Object.values(result)) {
    const sorted=r.last.sort((a,b)=>a-b);
    r.last=[sorted[0],(sorted[383]+sorted[384])/2,sorted[767]];
  }
  return result;
}
module.exports={conflict};
if(require.main===module) console.log(JSON.stringify(conflict(),null,2));
