import json,subprocess
from random import Random
from pathlib import Path
from statistics import median
from monitor import Monitor,POLICIES

def worlds():
    base,odd=json.loads(subprocess.check_output(['node','-e',"""
    const {model}=require('../../engine');
    console.log(JSON.stringify(['one','odd'].map(law=>{
        const m=model(5,law);return Array.from({length:1024},(_,i)=>m.force(i));
    })));"""]))
    extra=[v^(x&1) for x,v in enumerate(base)]
    rare=[v^(x==0) for x,v in enumerate(base)]
    return dict(base=(base,base),extra=(extra,extra),exception=(rare,rare),
                add=(base,extra),remove=(extra,base),odd=(base,odd),singleton=(base,rare))

def errors(core,truth):
    if not any(core.support):
        predicted=next(iter(core.seen.values()))
        return 1024-truth.count(predicted)
    for i,v in enumerate(truth):
        if core.predict(i)!=v: return -1
    return 0

def trial(seed,policy,world):
    before,after=world
    cut=Random(16000+seed).randint(225,288)
    m=Monitor(seed,policy)
    alarms=[]; history=[]; exact=None; misses=[]; rechecks=0
    error=None
    for t in range(1,641):
        x,reason=m.choose()
        truth=before if t<cut else after
        y=truth[x]
        ready=m.core.ready()
        alarm,miss=m.observe(x,y)
        history.append((x,y,reason,alarm))
        if alarm: alarms.append(t)
        if miss: misses.append(t)
        rechecks+=reason!='new'
        if not m.core.ready(): error=None
        elif not ready or t==cut or miss:
            error=errors(m.core,truth)
        if t>=cut and error==0 and exact is None: exact=t-cut+1
    final=sum(m.core.predict(i)!=v for i,v in enumerate(after)) if m.core.ready() else None
    assert (error==0)==(final==0)
    error=final
    changed=before is not after
    return dict(seed=seed,cut=cut,alarms=alarms[:4],alarm_count=len(alarms),miss_count=len(misses),rechecks=rechecks,
        false_alarm=any(not changed or t<cut for t in alarms),
        delay=next((t-cut+1 for t in alarms if changed and t>=cut),None),
        first_exact=exact,end_errors=error,zero_before=any(x==0 for x,*_ in history[:cut-1])),history

def summary(key,rows):
    def med(k):
        a=[r[k] for r in rows if r[k]!=None]
        return (len(a),median(a) if a else None)
    print(key,'false',sum(r['false_alarm'] for r in rows),'alarm',med('delay'),
          'exact',med('first_exact'),'end',sum(r['end_errors']==0 for r in rows),
          'rechecks',med('rechecks')[1],flush=True)

def main():
    report={}; traces={}
    for policy in POLICIES:
        control={}
        for name,world in worlds().items():
            key=name+'/'+policy
            rows=[]
            for seed in range(32):
                row,h=trial(seed,policy,world)
                if seed==0 and policy=='combined': traces[name]=h
                if name=='exception':control[seed]=h
                if name=='singleton':
                    row['same_as_static']=control[seed]==h
                    assert row['same_as_static']==(not row['zero_before'])
                rows.append(row)
            report[key]=rows
            summary(key,rows)
    for name,data in [('results',report),('traces',traces)]:
        Path(name+'.json').write_text(json.dumps(data,separators=(',',':'))+'\n')
if __name__=='__main__': main()
