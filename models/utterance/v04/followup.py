"""Exploratory confirmation and simultaneous learning tests."""
from experiment import load,world,payoffs,Listener,play
from collections import Counter
import json
import numpy as np


class Confirm(Listener):
    def __init__(self, threshold):
        self.threshold=threshold
        self.votes=Counter()
        super().__init__()

    def start(self):
        super().start()
        self.voted=False

    def observe(self, action, score):
        # One vote per meeting. A conflicting score can clear the local
        # evidence, but it does not mark a new encounter.
        voted=self.voted
        super().observe(action,score)
        self.voted=voted
        if len(self.observed)==4 and not self.voted:
            self.voted=True
            row=tuple(self.observed[i] for i in range(4))
            self.votes[row]+=1
            if self.votes[row]<self.threshold and row in self.book:
                self.book.remove(row)


def confirm(plans,table,threshold):
    hits=np.zeros((2,6),int)
    full=[0,0]
    for role in range(2):
        for i in range(64):
            rng=np.random.default_rng(4000+100*role+i)
            who=Confirm(threshold)
            for t in range(2):
                for j in rng.permutation(64):
                    grid=payoffs(plans[i,role],plans[j,1-role],role,table)
                    scores,_=play(who,grid,rng.integers(256,size=6))
                    hits[t]+=np.array(scores)==2
                    full[t]+=int(np.all(grid[who.best()]==2))
    return dict(hits=hits.tolist(),perfect=full)


def simultaneous(plans,ids,table):
    # Both run the same deterministic procedure and each receives only team points.
    # A's input flip and B's output flip act on the same wire, and vice versa.
    rng=np.random.default_rng(404)
    hits=np.zeros(6,int)
    exact=0
    left={i:Listener() for i in ids}
    right={j:Listener() for j in ids}
    order=rng.permutation(ids)
    for k in range(len(ids)):
        for i,j in zip(order,np.roll(order,k)):
            a,b=left[i],right[j]
            a.start()
            b.start()
            grid=payoffs(plans[i,0],plans[j,1],0,table)
            for t,c in enumerate(rng.integers(256,size=6)):
                u,v=a.choose(),b.choose()
                act=u^((v>>1)|((v&1)<<1))
                score=int(grid[act,c])
                hits[t]+=score==2
                a.observe(u,score)
                b.observe(v,score)
            u,v=a.best(),b.best()
            exact+=int(np.all(grid[u^((v>>1)|((v&1)<<1))]==2))
    return dict(meetings=len(ids)**2,hits=hits.tolist(),perfect=exact)


if __name__=='__main__':
    plans,ok=load()
    table=world()
    print(json.dumps(dict(confirm={n:confirm(plans,table,n) for n in (1,2,3)},
                          simultaneous=simultaneous(plans,np.where(ok)[0],table)),indent=2))
