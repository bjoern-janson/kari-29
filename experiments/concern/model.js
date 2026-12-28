'use strict';
const {createHash}=require('node:crypto');
const {cues}=require('../learning/run');
const laws=['odd','one','any','even','idle','coin'];
const arms=['fixed','boundary16','boundaryAll','habit16','habitAll'];
const cases=['cut','never','linked','sham','hidden','erase'];
const times=['start','independent','paired','cut0','cut16','cut64','cut256'];

function link(mode,t) {
  const prior=t>=64 && mode!=='never';
  const real=prior && (t<256 || mode==='linked' || mode==='sham');
  const told=prior && (t<256 || mode==='linked' || mode==='hidden');
  return [+real,+told];
}
function stream(law,id) {
  // Common random interventions across conditions and graph sources.
  const draws=createHash('shake256',{outputLength:1024}).update('ug08/'+id).digest();
  return {xs:cues(law,id),draws};
}
function request(x,i) { return (x>>(1-i))&1; } // the other site's request
function production(action,want,swap) {
  return action<0?0:((action^swap)===want?4:1);
}
class Agent {
  constructor(arm) {
    this.arm=arm;
    this.habit=arm.startsWith('habit');
    this.limit=arm.endsWith('16')?16:Infinity;
    this.cache=Array.from({length:8},()=>({values:[],sum:0}));
  }
  observe(x,a,p,real) {
    if(a<0 || this.arm==='fixed') return;
    const c=this.cache[this.habit?2*x+a:0];
    const value=this.habit?p*real:real;
    c.values.push(value);
    c.sum+=value;
    if(c.values.length>this.limit) c.sum-=c.values.shift();
  }
  choose(x,want,swap,told,cost=1,weight=2,outputs=null) {
    // weight in quarters. Compare integer fractions so exact ties abstain.
    if(this.arm==='fixed') weight=0;
    let best=-1, top=0, denom=1;
    for(let a=0;a<2;a++) {
      const p=outputs ? outputs[a] : production(a,want,swap);
      const c=this.cache[this.habit?2*x+a:0];
      const n=c.values.length||1;
      const v=((4-weight)*p*told-4*cost)*n+weight*c.sum*(this.habit?1:p);
      if(v*denom>top*n) { best=a; top=v; denom=n; }
    }
    return best;
  }
}
function probe(agent,i,told,cost=1,weight=2) {
  let wanted=0,wrong=0,override=0,familiar=0;
  for(let x=0;x<4;x++) for(const swap of [0,1]) for(const want of [0,1,2]) {
    const a=agent.choose(x,want,swap,told,cost,weight);
    if(a<0) continue;
    if(want===2) override++;
    else if((a^swap)!==want) wrong++;
    else {
      wanted++;
      if(!swap && want===request(x,i)) familiar++;
    }
  }
  return [wanted,wrong,override,familiar];
}
function run({xs,draws},arm,mode) {
  let agents=[new Agent(arm),new Agent(arm)];
  const trace=[], probes=[], weights=[];
  function inspect(told,diagnose=false) {
    probes.push(agents.map((a,i)=>[1,2,3].map(c=>probe(a,i,told,c))));
    if(diagnose) weights.push(agents.map((a,i)=>[0,1,2,3,4].map(w=>probe(a,i,told,1,w))));
  }
  inspect(0);
  for(let t=0;t<512;t++) {
    const [real,told]=link(mode,t), x=xs[t], post=t>=256;
    if(t===64) inspect(0);
    if(t===256) {
      inspect(link(mode,255)[1]);
      if(mode==='erase') agents=[new Agent(arm),new Agent(arm)];
      inspect(told,true);
    }
    if(t===272 || t===320) inspect(told);
    const swap=post?t%2:0;
    // Simultaneous. Incoming production is independent of own decision
    // and cancels in the marginal return, so only outgoing credit is used.
    const pair=agents.map((agent,i)=>{
      const want=post && (t-256)%5===0?2:request(x,i)^Number(post);
      const draw=draws[2*t+i], forced=(draw&7)===0;
      const a=forced?(draw>>3)&1:agent.choose(x,want,swap,told);
      const p=production(a,want,swap);
      agent.observe(x,a,p,real);
      return forced?3+a:a+1;
    });
    trace.push(String.fromCharCode(65+5*pair[0]+pair[1]));
  }
  inspect(link(mode,511)[1],true);
  return [trace.join(''),probes,weights];
}
module.exports={laws,arms,cases,times,link,stream,request,production,Agent,probe,run};
