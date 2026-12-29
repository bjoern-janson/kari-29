"""Only inputs are a point oracle, a support bound, a seed and a policy."""
from itertools import combinations
from random import Random

def supports(k):
    return [sum(1<<j for j in c) for c in combinations(range(10),k)]

def learn(query,k,seed,active,chooser=None):
    # A candidate stores only labels seen at projected inputs. A smaller
    # dependency set is represented by every size-k superset.
    spaces=[{s:{} for s in supports(k)} for _ in range(10)]
    order=list(range(1024))
    Random(seed).shuffle(order)
    seen={}
    unique=None
    for _ in range(1024):
        if chooser is not None:
            x=chooser(order,spaces)
            order.remove(x)
        elif active and unique is not None:
            cells=[next(iter(space.items())) for space in spaces]
            x=max(order,key=lambda v:sum((v&s) not in tab for s,tab in cells))
            order.remove(x)
        else:
            x=order.pop(0)
        y=query(x)
        seen[x]=y
        for i,space in enumerate(spaces):
            label=(y>>i)&1
            invalid=[]
            for s,table in space.items():
                key=x&s
                if table.setdefault(key,label)!=label:
                    invalid.append(s)
            for s in invalid: del space[s]
            if not space: raise ValueError(f'No compatible support at output {i}')
        if unique is None and all(len(space)==1 for space in spaces):
            unique=len(seen)
        if all(len(tab)==1<<k for space in spaces for tab in space.values()):
            answer=[0]*1024
            for i,space in enumerate(spaces):
                s0,t0=next(iter(space.items()))
                if any(t[v&s]!=t0[v&s0] for s,t in space.items() for v in range(1024)):
                    break
                for v in range(1024): answer[v]|=t0[v&s0]<<i
            else:
                return answer,seen,unique,[list(space) for space in spaces]
    raise RuntimeError('Full table did not give agreement')
