"""Forward simulation independent of the suffix scorer and target construction."""
import json
from itertools import combinations
from pathlib import Path
from statistics import median
from run import archive_for
from policies import schedule
from followup import variants

edges=list(combinations(range(5),2))
def counts(x):
    neighbors=[set() for _ in range(5)]
    for i,(a,b) in enumerate(edges):
        if x&(1<<i):
            neighbors[a].add(b)
            neighbors[b].add(a)
    return [len(neighbors[a]&neighbors[b]) for a,b in edges]

C=list(map(counts,range(1024)))
base=[sum((v==1)<<i for i,v in enumerate(row)) for row in C]
old=[(j,k) for k in (2,3) for j in range(10)]
groups=dict(familiar=[(p,) for p in old],pairs=list(combinations(old,2)),
            one=[((i,1),) for i in range(10)],zero=[((i,0),) for i in range(10)],
            stationary=[()])
def delta(x,rule):
    y=0
    for j,k in rule:
        if C[x][j]==k: y^=1<<j
    return y

def audit(file,first):
    saved=json.loads(Path(file).read_text())
    computed={name:{p:[0]*4 for p in row} for name,row in saved.items()}
    distinct=[]
    for seed in range(first,first+32):
        archive=archive_for(base,seed)
        prior=[{x for x in archive if delta(x,rule)} for rule in groups['familiar']]
        plans=schedule(archive,prior,seed) if first==0 else dict(variants(archive,prior,seed))
        if seed==0:
            s=json.loads(Path('example.json').read_text())
            assert list(map(tuple,s['archive']))==list(archive.items())
            assert plans==s['plans'] and [set(a) for a in s['prior']]==prior
        distinct.append(len(set(plans['coverage'])))
        for p,plan in plans.items():
            assert len(plan)==32 and all(x in archive for x in plan)
            for name,rules in groups.items():
                dest=computed[name][p]
                for rule in rules:
                    answers=[base[x]^delta(x,rule) for x in plan]
                    for cut in range(16):
                        for t in range(cut,32):
                            if answers[t]!=archive[plan[t]]:
                                dest[1]+=t-cut<8
                                dest[2]+=1
                                dest[3]+=min(9,t-cut+1)
                                break
                        else: dest[3]+=9
                        dest[0]+=1
            # Sum over all singleton locations. Only the first visit counts.
            dest=computed['singleton'][p]
            for cut in range(16):
                first_visit={}
                for j,x in enumerate(plan[cut:],1): first_visit.setdefault(x,j)
                dest[0]+=1024
                dest[1]+=len(set(plan[cut:cut+8]))
                dest[2]+=len(first_visit)
                dest[3]+=9*1024-sum(max(0,9-d) for d in first_visit.values())
    assert computed==saved
    print(file,'verified. Distinct coverage probes min/median/max:',min(distinct),median(distinct),max(distinct))
if __name__=='__main__':
    audit('results.json',0)
    audit('followup.json',32)
