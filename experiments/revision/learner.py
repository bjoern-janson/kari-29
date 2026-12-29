"""Stationary bit-vector oracle. All supports start empty."""
from random import Random

def bits(x):
    while x:
        yield x & -x
        x &= x-1

class Learner:
    def __init__(self,seed,active=True):
        self.order=list(range(1024))
        Random(seed).shuffle(self.order)
        self.active=active
        self.seen={}
        self.support=[0]*10
        self.witness=[]
        self.cells=[{} for _ in range(10)]
        self.conflicts=[None]*10

    def add_cell(self,i,x):
        key=x & self.support[i]
        a=self.cells[i].setdefault(key,x)
        if ((self.seen[x]^self.seen[a])>>i)&1:
            old=self.conflicts[i]
            if old is None or (x^a).bit_count()<(old[0]^old[1]).bit_count():
                self.conflicts[i]=(a,x)

    def observe(self,x,y):
        if x in self.seen or not (0<=x<1024 and 0<=y<1024):
            raise ValueError('invalid observation')
        self.seen[x]=y
        changed=0
        for bit in bits(1023):
            a=x^bit
            if a not in self.seen: continue
            for out in bits(y^self.seen[a]):
                i=out.bit_length()-1
                if self.support[i]&bit: continue
                self.witness.append((len(self.seen),i,a,x))
                self.support[i]|=bit
                changed|=out
        for i in range(10):
            if changed>>i&1:
                self.cells[i]={}
                self.conflicts[i]=None
                for a in self.seen: self.add_cell(i,a)
            else:
                self.add_cell(i,x)

    def ready(self):
        return not any(self.conflicts) and all(len(c)==1<<s.bit_count()
            for s,c in zip(self.support,self.cells))

    def predict(self,x):
        return sum(self.seen[c[x&s]]&(1<<i) for i,(s,c) in
                   enumerate(zip(self.support,self.cells)))

    def choose(self):
        unseen=(x for x in self.order if x not in self.seen)
        if not self.active or len(self.seen)<16 or self.ready(): return next(unseen)
        for i,pair in enumerate(self.conflicts):
            if not pair: continue
            a,b=pair
            while True:
                diff=list(bits(a^b))
                assert len(diff)>1
                mid=a^sum(diff[:len(diff)//2])
                if mid not in self.seen: return mid
                if ((self.seen[a]^self.seen[mid])>>i)&1: b=mid
                else: a=mid
        missing=[(s,c) for s,c in zip(self.support,self.cells) if len(c)<1<<s.bit_count()]
        return max(unseen,key=lambda x:sum((x&s) not in c for s,c in missing))
