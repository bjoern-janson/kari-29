"""Exploratory design. New seeds, same change families."""
from run import targets,archive_for,score
from policies import schedule
from random import Random
import json

def variants(archive,prior,seed):
    xs=list(archive)
    Random(20000+seed).shuffle(xs)
    full=schedule(archive,prior,seed)
    yield 'random',full['random']
    yield 'density',full['density']
    yield 'coverage',full['coverage']
    for n in (16,32,64,128,256):
        available=set(xs[:n])
        hist=[s&available for s in prior]
        learned=schedule(archive,hist,seed)['coverage']
        # One selected verification, one uniformly shuffled distinct check.
        mixed=[x for ab in zip(learned[:16],full['random'][:16]) for x in ab]
        yield f'mixed{n}',mixed

def main():
    base,families=targets()
    totals={}
    for seed in range(32,64):
        archive=archive_for(base,seed)
        prior=[s&archive.keys() for s in families['familiar']]
        for policy,plan in variants(archive,prior,seed):
            for name,tests in families.items():
                dest=totals.setdefault(name,{}).setdefault(policy,[0]*4)
                for j,v in enumerate(score(plan,tests)): dest[j]+=v
    for name,rows in totals.items():
        print(name,[(p,round(100*a/n,2),round(d/n,2)) for p,(n,a,b,d) in rows.items()])
    with open('followup.json','w') as f: json.dump(totals,f,indent=2);f.write('\n')
if __name__=='__main__':main()
