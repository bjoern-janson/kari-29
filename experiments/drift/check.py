"""Independently check the seven recorded seed-zero transcripts plus aggregates."""
import json
from itertools import combinations
from pathlib import Path
from statistics import median
from monitor import Monitor,Learner,POLICIES

def f(x,rule):
    edges=list(combinations(range(5),2))
    nbr=[set() for _ in range(5)]
    for i,(u,v) in enumerate(edges):
        if x>>i&1:
            nbr[u].add(v)
            nbr[v].add(u)
    counts=[len(nbr[u]&nbr[v]) for u,v in edges]
    out=sum(1<<j for j,c in enumerate(counts) if (c%2 if rule=='odd' else c==1))
    return out^int((rule=='extra' and x%2==1) or (rule=='exception' and x==0))

rules={'base':('base','base'),'extra':('extra','extra'),'exception':('exception','exception'),
       'add':('base','extra'),'remove':('extra','base'),'odd':('base','odd'),
       'singleton':('base','exception')}

def replay(name,trace,record):
    old,new=rules[name]
    cut=record['cut']
    assert cut==256 and len(trace)==640
    archive={}; alarms=[]; repeats=0
    m=Monitor(0,'combined')
    # Use the original exhaustive score calculation for replay.
    for t,(x,y,kind,alarm) in enumerate(trace,1):
        assert y==f(x,old if t<cut else new)
        if kind=='new': assert x==Learner.choose(m.core)
        assert m.choose()==(x,kind)
        assert m.observe(x,y)[0]==alarm
        assert (kind!='new')==(x in archive)
        assert alarm==(x in archive and archive[x]!=y)
        if kind!='new': repeats+=1
        if alarm:
            assert archive[x]!=y and t>=cut
            alarms.append(t)
            archive.clear()
        archive[x]=y
    assert alarms==record['alarms'] and repeats==record['rechecks']
    if m.core.ready():
        actual=sum(m.core.predict(v)!=f(v,new) for v in range(1024))
        assert actual==record['end_errors']
    else: assert record['end_errors'] is None

def main():
    report=json.loads(Path('results.json').read_text())
    traces=json.loads(Path('traces.json').read_text())
    assert len(report)==35
    for name in rules: replay(name,traces[name],report[name+'/combined'][0])
    assert traces['exception']==traces['singleton']
    for p in POLICIES:
        for name,(before,after) in rules.items():
            r=report[name+'/'+p]
            assert len(r)==32
            for i,z in enumerate(r):
                assert z['seed']==i and z['cut']==report['base/mistake'][i]['cut']
                assert 225<=z['cut']<=288
                if before==after: assert z['false_alarm']==bool(z['alarm_count'])
                if p in ('periodic','reactive','combined'):
                    assert not z['false_alarm'] and z['alarm_count']<=1
                    if z['alarms']: assert z['delay']==z['alarms'][0]-z['cut']+1
                if name=='singleton':
                    assert z['same_as_static']==(not z['zero_before'])
                    if p in ('periodic','reactive','combined') and z['delay']:
                        assert z['zero_before']
    print('All seven independent transcript checks and 1,120 trial record invariants passed.')
if __name__=='__main__': main()
