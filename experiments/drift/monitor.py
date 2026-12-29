"""Public interface: pick an input, receive one ten-bit answer."""
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parent.parent/'revision'))
from learner import Learner

POLICIES=('mistake','grace','periodic','reactive','combined')

# The previous experiment maximizes coverage by scanning all inputs.
# Bit sets below compute the identical argmax in the same shuffled order.
from functools import lru_cache

@lru_cache(maxsize=32)
def positions(seed):
    order=Learner(seed).order
    return {v:1<<j for j,v in enumerate(order)}

@lru_cache(maxsize=2048)
def projected(seed,mask):
    cells={}
    for x,bit in positions(seed).items():
        cells[x&mask]=cells.get(x&mask,0)|bit
    return cells

class FastLearner(Learner):
    def __init__(self,seed):
        super().__init__(seed)
        self.seed=seed

    def choose(self):
        if len(self.seen)<16 or any(self.conflicts) or self.ready():
            return super().choose()
        candidates=(1<<1024)-1
        counts=[0]*4
        for s,c in zip(self.support,self.cells):
            if len(c)==1<<s.bit_count(): continue
            lookup=projected(self.seed,s)
            # Projected cells are disjoint, so addition is set union.
            carry=candidates ^ sum(lookup[v] for v in c)
            for i in range(4):
                counts[i],carry=counts[i]^carry,counts[i]&carry
        for plane in reversed(counts):
            if candidates&plane: candidates &= plane
        return self.order[(candidates&-candidates).bit_length()-1]

class Monitor:
    def __init__(self,seed,policy):
        if policy not in POLICIES: raise ValueError(policy)
        self.seed=seed
        self.policy=policy
        self.t=0
        self.reset()

    def reset(self):
        self.core=FastLearner(self.seed)
        self.pending=[]
        self.archive=[]
        self.cursor=0
        self.clean=0

    def choose(self):
        self.t+=1
        if self.pending: return self.pending.pop(0),'reactive'
        if self.policy in ('periodic','combined') and self.t%8==0 and self.archive:
            x=self.archive[self.cursor%len(self.archive)]
            self.cursor+=1
            return x,'periodic'
        return self.core.choose(),'new'

    def observe(self,x,y):
        m=self.core
        old=m.seen.get(x)
        miss=m.ready() and m.predict(x)!=y
        if self.policy=='mistake': alarm=miss
        elif self.policy=='grace': alarm=miss and self.clean>=32
        else: alarm=old is not None and old!=y
        self.clean=self.clean+1 if m.ready() and not miss else 0
        if alarm:
            self.reset()
        elif old is not None:
            return False,miss
        elif miss and self.policy in ('reactive','combined'):
            self.pending=sorted(self.archive,key=lambda v:(v^x).bit_count())[:8]
        self.core.observe(x,y)
        self.archive.append(x)
        return alarm,miss
