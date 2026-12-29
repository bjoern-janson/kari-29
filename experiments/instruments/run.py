"""Finite experiment design by exact backward induction on center prefixes."""
from collections import defaultdict, Counter
from functools import lru_cache
import json
from pathlib import Path

H=32
RULES=tuple(range(256))
PLACES=tuple(d*s for d in range(1,H+1) for s in (1,-1))
PRICES=(0,1,4,8,16,32)

def evolve(rule):
    # At t<=H, the boundary at distance 2H+1 cannot affect any sensor.
    width=4*H+3
    mask=(1<<width)-1
    row=1<<(width//2)
    rows=[]
    for _ in range(H):
        new=0
        for key in range(8):
            if rule>>key&1:
                a=row<<1; b=row; c=row>>1
                new|=(a if key&4 else ~a)&(b if key&2 else ~b)&(c if key&1 else ~c)
        row=new&mask
        # Include one more site to detect the background outside the cone.
        rows.append((row>>H)&((1<<(2*H+3))-1))
    return rows

W=[evolve(r) for r in RULES]
def bit(r,t,x):
    return W[r][t-1]>>(H+1+x)&1

def partition(group,read):
    parts=defaultdict(list)
    for r in group: parts[read(r)].append(r)
    return [tuple(g) for g in parts.values()]

@lru_cache(None)
def installed(group,t,x):
    """Sum of absolute capped identification times after buying at tick t."""
    if t>H: return (H+1)*len(group)
    return sum(t if len(g)==1 else installed(g,t+1,x)
               for g in partition(group,lambda r:bit(r,t,0)*2+bit(r,t,x)))

@lru_cache(None)
def best_probe(group,t):
    return min(((installed(group,t,x),x) for x in PLACES),key=lambda p:p[0])

@lru_cache(None)
def plan(group,t,price):
    """Return total score, total purchases, and current action (0 = wait)."""
    if t>H: return (len(group)*(H+1),0,0)
    cost=count=0
    for g in partition(group,lambda r:bit(r,t,0)):
        v,k,_=(t,0,0) if len(g)==1 else plan(g,t+1,price)
        cost+=v; count+=k
    time,x=best_probe(group,t)
    return min((cost,count,0),(time+price*len(group),len(group),x),key=lambda v:v[:2])

def play(rule,price=4,fixed=None,prefix=0):
    # The hidden index is used only to read observations after each decision.
    group=RULES
    x=start=0
    for t in range(1,H+1):
        if not x and t>prefix:
            x=fixed if fixed is not None else plan(group,t,price)[2]
            if x: start=t
        center=bit(rule,t,0)
        extra=bit(rule,t,x) if x else None
        group=tuple(r for r in group if bit(r,t,0)==center and
                    (not x or bit(r,t,x)==extra))
        if len(group)==1:break
    return (t if len(group)==1 else H+1,start,x,len(group))

def summarize(runs,price):
    n=len(runs)
    purchases=sum(bool(t) for _,t,_,_ in runs)
    total=sum(r[0] for r in runs)
    return dict(cases=n,identified=sum(r[0]<=H for r in runs),purchases=purchases,
                time=total/n,score=(total+price*purchases)/n)

def all_rows():
    times=[H+1]*256
    groups=[RULES]
    for t in range(1,H+1):
        groups=[p for g in groups for p in partition(g,lambda r:W[r][t-1])]
        for g in groups:
            if len(g)==1:times[g[0]]=min(t,times[g[0]])
    return dict(histories=len(groups),singleton=sum(t<=H for t in times),
                sizes=dict(sorted(Counter(map(len,groups)).items())),last=max(t for t in times if t<=H))

def main():
    fixed={x:[play(r,fixed=x) for r in RULES] for x in (0,)+PLACES}
    best=min(PLACES,key=lambda x:installed(RULES,1,x))
    summary={'center':summarize(fixed[0],4),'right':summarize(fixed[1],4),
             'random':summarize([row for x in PLACES for row in fixed[x]],4),
             'best_fixed':dict(summarize(fixed[best],4),offset=best)}
    adaptive={}
    for price in PRICES:
        runs=[play(r,price) for r in RULES]
        s=summarize(runs,price)
        assert plan(RULES,1,price)[:2]==(int(s['score']*256),s['purchases'])
        adaptive[price]=s
        if price==4:
            main_runs=runs
            s['where']=dict(Counter(x for _,_,x,_ in runs if x))
            s['when']=dict(Counter(t for _,t,_,_ in runs if t))
    report=dict(summary=summary,adaptive=adaptive,full=all_rows(),
                demo={r:dict(free_start=main_runs[r],forced_prefix=play(r,prefix=6)) for r in (30,86)})
    print(json.dumps(report,indent=2))
    Path('results.json').write_text(json.dumps(report,indent=2)+'\n')
    Path('trials.json').write_text(json.dumps(main_runs)+'\n')
    Path('policy.json').write_text(json.dumps(export(RULES,1))+'\n')

def export(g,t):
    if t>H or len(g)==1:return None
    x=plan(g,t,4)[2]
    if x:return x
    return {str(bit(p[0],t,0)):export(p,t+1) for p in partition(g,lambda r:bit(r,t,0))}

if __name__=='__main__':main()
