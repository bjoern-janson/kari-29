'use strict';
(() => {
  const U=Universe, el=id=>document.getElementById(id);
  let m,s,start,timer=null;
  for(let n=2;n<=8;n++) el('sites').add(new Option(n,n));
  function draw(id,[a,b],[c,d]) {
    const svg=el(id), locations=Array.from({length:m.n},(_,i)=>{
      const angle=2*Math.PI*i/m.n;
      return [180+122*Math.sin(angle),147-122*Math.cos(angle)];
    });
    let content='';
    m.edges.forEach(([i,j],k)=>{
      const bit=1<<k;
      if (!((a|b)&bit)) return;
      const [x,y]=locations[i], [u,v]=locations[j];
      const solid=b&bit;
      const changed=solid ? (b^d)&bit : (a^c)&bit;
      const color=changed?'#ffb36b':solid?'#70e6d3':'#8199ab';
      content+='<line x1="'+x+'" y1="'+y+'" x2="'+u+'" y2="'+v+'" stroke="'+color+
        '" stroke-width="'+(solid?2.4:1.6)+'" stroke-dasharray="'+(solid?'none':'5 6')+'"/>';
    });
    locations.forEach(([x,y],i)=>{
      content+='<circle cx="'+x+'" cy="'+y+'" r="14" fill="#192d39" stroke="#d8e5e9"/>'+
        '<text x="'+x+'" y="'+(y+5)+'" text-anchor="middle" fill="white" font-size="14">'+i+'</text>';
    });
    svg.innerHTML=content;
    el(id+'Stat').textContent=a+' → '+b;
    svg.setAttribute('aria-label',id+' current links: '+(m.edges.filter((_,k)=>b&(1<<k)).map(e=>e.join(' to ')).join(', ')||'none'));
  }
  function show() {
    const y=s.branch??s.state;
    draw('left',s.state,y);draw('right',y,s.state);
    el('tick').textContent=s.tick;
    el('now').textContent=U.count(s.state[1]^y[1]);
    el('past').textContent=U.count(s.state[0]^y[0]);
    el('full').textContent=m.distance(s.state,y)+' / '+2*m.edges.length;
  }
  function pause() {
    clearInterval(timer);timer=null;el('play').textContent='Play';
  }
  function begin(next,msg) {
    pause();
    s=next;m=U.model(s.n,s.law);start=JSON.stringify(s);
    el('sites').value=s.n;el('law').value=s.law;
    el('link').replaceChildren(...m.edges.map(([a,b],k)=>new Option(a+' – '+b,k)));
    el('status').textContent=msg;
    show();
  }
  function move(dir) {
    try {s=U.advance(s,dir);show();}
    catch(e){pause();el('status').textContent=e.message;}
  }
  function play() {
    pause(); el('play').textContent='Pause';
    timer=setInterval(()=>move(+el('dir').value),1000/+el('rate').value);
  }
  function demo() {
    const model=U.model(5,'any'), x=[21,157];
    begin(U.snapshot(model,x,model.flip(x,0,1)),'The reference repeats its shape in 168 ticks and its labels in 840. The branch starts with link 0–1 toggled.');
  }
  function fresh() {
    const model=U.model(+el('sites').value,el('law').value);
    const x=Array.from({length:2},()=>Math.floor(Math.random()*model.size));
    begin(U.snapshot(model,x,model.flip(x,0,1)),'New frames. The branch differs at link 0–1.');
  }
  el('new').onclick=el('sites').onchange=fresh;
  el('demo').onclick=demo;
  el('law').onchange=()=>begin(U.snapshot(U.model(s.n,el('law').value),s.state,s.branch),'New law. Using the displayed frames as the start.');
  el('play').onclick=()=>timer===null?play():pause();
  el('rate').onchange=()=>{if(timer!==null) play();};
  el('back').onclick=()=>{pause();move(-1);};
  el('next').onclick=()=>{pause();move(1);};
  el('jump').onclick=()=>{pause();try {
    let next=s;
    for(let i=0;i<168;i++) next=U.advance(next,1);
    s=next;show();
  }catch(e){el('status').textContent=e.message;}};
  el('home').onclick=()=>begin(U.parse(start),'Restored the starting snapshot.');
  el('flip').onclick=()=>{
    const edge=m.edges[+el('link').value];
    begin(U.snapshot(m,s.state,m.flip(s.branch??s.state,...edge),s.tick),
      'Edited link '+edge.join('–')+' at tick '+s.tick+'. This is the new starting snapshot.');
  };
  el('copy').onclick=()=>begin(U.snapshot(m,s.state,s.state,s.tick),'Both histories now match.');
  el('save').onclick=()=>{
    pause();const a=document.createElement('a');
    a.href=URL.createObjectURL(new Blob([JSON.stringify(s,null,2)],{type:'application/json'}));
    a.download='universe-'+s.tick+'.json';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000);
  };
  el('load').onclick=()=>{pause();el('file').click();};
  el('file').onchange=async e=>{
    const f=e.target.files[0];if(!f)return;
    try {
      if(f.size>65536)throw Error('Snapshot exceeds 64 KiB.');
      begin(U.parse(await f.text()),'Snapshot loaded. A missing branch mirrors the reference.');
    }catch{el('status').textContent='Cannot load snapshot. Check the ug/1 format and 64 KiB size limit.';}
    finally{e.target.value='';}
  };
  demo();
})();
