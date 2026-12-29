"""Exploratory search of the restricted frontier beyond the certified horizon."""
from frontier import E
import json
from pathlib import Path

def probe(h,cut):
    live=[(p,0,p,0,None) for p in (0,1)]
    peak=0;record=0;widest=0;expanded=0;events=[]
    for n in range(h):
        new=[]
        expanded+=len(live)
        mask=(1<<(n+2))-1
        for s,prev,cur,d,start in live:
            v=((cur>>1)|prev)<<2
            j=1
            while j<n+2:
                v^=(v<<j)&mask
                j*=2
            for b,q in enumerate(E[s]):
                if q<0:continue
                z=v^(mask-1 if b else 0)^(1-(cur&1))
                bit=z>>(n+1)
                score=d+1-7*bit
                if score<cut:continue
                at=start
                if at is None and (bit!=int(n%7==0) or (n==0 and s==1)):at=n+1
                new.append((q,cur,z,score,at))
                length=0 if at is None else n+2-at
                if score>peak or length>record:
                    peak=max(peak,score);record=max(record,length)
                    events.append([n+1,at,score,length])
        if len(new)>widest:widest=len(new)
        live=new
    return dict(horizon=h,expanded=expanded,max_width=widest,leaves=len(live),peak=peak,
                longest_off_tile=record,record_events=events)
if __name__=='__main__':
    rows=[probe(h,-6) for h in (585,600,4096,32768)]
    Path('probe.json').write_text(json.dumps(rows,indent=2)+'\n')
    for r in rows:print({k:v if k!='record_events' else v[-5:] for k,v in r.items()})
