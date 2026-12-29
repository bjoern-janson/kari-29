from simulate import samples
from synth import infer,query
from prove import certify,reflection,mirror
import json,time
from collections import Counter
from pathlib import Path

def search(rule):
    grid,center=samples(rule)
    record={'grid':{},'center':{}}
    machine=None
    for side in (64,256,1024):
        status,m,size=infer(grid[:side,:side],8)
        entry=dict(status=status,states_seen=size)
        if m:
            status,count=certify(rule,m)
            entry.update(status=status,product=count)
            if status=='proved':
                assert certify(reflection(rule),mirror(m))[0]=='proved'
                if machine is None: machine=m
        record['grid'][side]=entry
    for n in (256,1024,4096):
        status,m,size=infer(center[:n],16)
        entry=dict(status=status,states_seen=size)
        if m:
            wrong=next((t for t in range(4096,8192) if query(m,t)!=center[t]),None)
            entry.update(status='rejected' if wrong else 'survived',first_error=wrong)
        record['center'][n]=entry
    return record,machine

if __name__=='__main__':
    start=time.monotonic()
    report={};certs={}
    for rule in range(256):
        rec,m=search(rule)
        report[rule]=rec
        if m:certs[rule]=m
        if rule in [0,30,90,150,204]: print(rule,rec,flush=True)
        if rule%32==31: print(rule,len(certs),round(time.monotonic()-start,1),flush=True)
    for typ,keys in [('grid',(64,256,1024)),('center',(256,1024,4096))]:
        for n in keys:print(typ,n,Counter(r[typ][n]['status'] for r in report.values()))
    print('total',len(certs))
    Path('results.json').write_text(json.dumps(report,separators=(',',':'))+'\n')
    Path('machines.json').write_text(json.dumps(certs,separators=(',',':'))+'\n')
