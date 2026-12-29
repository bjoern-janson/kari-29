from itertools import combinations
from pathlib import Path
import json,subprocess,sys
sys.path.append(str(Path('../drift').resolve()))
from monitor import FastLearner
from policies import schedule

def targets():
    base=json.loads(subprocess.check_output(['node','../synthesis/oracle.js']))
    edges=list(combinations(range(5),2))
    changes={k:[set() for _ in edges] for k in range(4)}
    for x,f in enumerate(base):
        adj=[[0]*5 for _ in range(5)]
        for i,(u,v) in enumerate(edges): adj[u][v]=adj[v][u]=(x>>i)&1
        for i,(u,v) in enumerate(edges):
            n=sum(a*b for a,b in zip(adj[u],adj[v]))
            assert (n==1)==bool(f>>i&1)
            changes[n][i].add(x)
    prior=changes[2]+changes[3]
    # Changes to distinct outputs cannot cancel. Changes on the same
    # output here require mutually exclusive neighbor counts.
    pairs=[s|t for s,t in combinations(prior,2)]
    return base,dict(familiar=prior,pairs=pairs,one=changes[1],zero=changes[0],
                     singleton=[{x} for x in range(1024)],stationary=[set()])

def archive_for(base,seed):
    learner=FastLearner(seed)
    for _ in range(256):
        x=learner.choose()
        learner.observe(x,base[x])
    assert len(learner.seen)==256
    return learner.seen

def score(plan,tests):
    # Pre-change observations match the archive. For each cut, the first
    # post-change mismatch is exactly the first reachable alarm.
    within=end=saved=0
    for test in tests:
        next_hit=100
        for i in range(31,-1,-1):
            if plan[i] in test: next_hit=i
            if i<16:
                delay=next_hit-i+1
                end+=next_hit!=100
                if delay<=8:
                    within+=1
                    saved+=9-delay
    trials=16*len(tests)
    return [trials,within,end,9*trials-saved]

def main():
    base,targets_by_family=targets()
    totals={}; sample={}
    for seed in range(32):
        archive=archive_for(base,seed)
        prior=[s.intersection(archive) for s in targets_by_family['familiar']]
        plans=schedule(archive,prior,seed)
        if seed==0:
            sample=dict(archive=list(archive.items()),prior=[sorted(t) for t in prior],plans=plans)
        for policy,plan in plans.items():
            assert len(plan)==32 and set(plan)<=archive.keys()
            for name,tests in targets_by_family.items():
                dest=totals.setdefault(name,{}).setdefault(policy,[0]*4)
                for j,v in enumerate(score(plan,tests)): dest[j]+=v
    for family,rows in totals.items():
        print(family)
        for method,(n,a,b,d) in rows.items():
            print(f'{method:10s} {100*a/n:6.2f} {100*b/n:6.2f} {d/n:.3f}')
    Path('results.json').write_text(json.dumps(totals,indent=2)+'\n')
    Path('example.json').write_text(json.dumps(sample,indent=1)+'\n')
if __name__=='__main__':main()
