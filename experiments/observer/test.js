'use strict';
const test=require('node:test');
const assert=require('node:assert/strict');
const U=require('../../engine');
const {survey,setup,example}=require('./survey');
const scan=require('./scan');

test('survey and any wiring census match their saved records',()=>{
  assert.deepEqual(survey(),require('./results.json'));
  assert.deepEqual(scan(),require('./scan.json'));
});
test('both alternating histories give the same answer at the read tick',()=>{
  for(const [law,p,c,t] of [['one',0,3,3],['odd',3,3,3],['any',1,4,6]]) {
    if(law!=='any')assert.deepEqual(example(law,p,c),require('./'+law+'.json'));
    for(const edge of [[0,2],[1,2]]){
      const {m,a,b,read,mask}=setup(3,law,p,c,edge);
      let x=a,y=b;
      if(law==='any'){
        // Unlike the uniform survey, these two contacts both attach to site 0.
        const tap=m.bit(0,3)|m.bit(0,4);
        x=[tap|1,read|1]; y=[tap|m.bit(...edge),read|1];
        if(edge[0]===0)assert.deepEqual(U.snapshot(m,x,y),require('./any.json'));
      }
      for(let i=0;i<=t;i++){
        assert.equal(x[1]&mask,1);
        assert.equal(y[1]&mask,b[1-i%2]&mask);
        if(i===t){assert.equal(x[1]&read,read);assert.equal(y[1]&read,0);}
        x=m.step(x); y=m.step(y);
      }
    }
  }
});
test('removing the pulse changes later contacts without changing the target',()=>{
  const {m,a,mask}=setup(3,'one',0,3);
  const x=m.step(m.step(m.step(a)));
  assert.equal(x[1],621);
  const normal=m.step(x)[1], ablated=m.step(m.flip(x,3,4))[1];
  assert.equal(normal,385);
  assert.equal(ablated,493);
  assert.equal(normal&mask,ablated&mask);
});
test('odd: check parity identity and unchanged projection on arbitrary target pairs',()=>{
  let seed=13579;
  for(let n=2;n<=6;n++){
    const m=U.model(n+2,'odd');
    const target=U.model(n,'odd');
    const bits=target.edges.map(([i,j])=>m.bit(i,j));
    const embed=x=>bits.reduce((out,k,i)=>out|((x>>i&1)*k),0);
    const mask=embed(target.size-1);
    const read=m.bit(n,n+1);
    const ports=(m.size-1)^mask^read;
    const degrees=x=>{
      let d=0;
      target.edges.forEach(([i,j],k)=>{if(x&(1<<k))d^=(1<<i)|(1<<j);});
      return d;
    };
    const random=()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed>>>(32-target.edges.length);};
    for(let i=0;i<(n<=4?target.size**2:1000);i++){
      const a=n<=4?Math.floor(i/target.size):random(), b=n<=4?i%target.size:random();
      let s=[a,b], x=[embed(a)|ports,embed(b)|ports];
      for(let t=1;t<=6;t++){
        s=target.step(s);x=m.step(x);
        assert.equal(x[1]&mask,embed(s[1]));
        if(t===3)assert.equal(Number(Boolean(x[1]&read)),(n+U.count(degrees(a)&degrees(b)))%2);
      }
    }
  }
});
