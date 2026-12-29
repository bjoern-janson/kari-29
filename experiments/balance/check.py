"""Verify every collision independently by local updates and strip transitions."""
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path('../inverse').resolve()))
from witnesses import invert

graph=[tuple(map(int,s.split())) for s in Path('../support/graph.txt').read_text().splitlines()]
right={}
for line in Path('witnesses.txt').read_text().splitlines():
    i,*limbs=map(int,line.split())
    right[i]=sum(v<<(64*j) for j,v in enumerate(limbs))

def direct(left,r,n):
    # Literal truth-table evolution on the exact cone.
    row=[left>>i&1 for i in reversed(range(n))]+[0]+[r>>i&1 for i in range(n)]
    states=[0]
    for t in range(n):
        assert row[n-t]==t%2
        q=graph[states[-1]][row[n-t-1]]
        assert q>=0
        states.append(q)
        row=[(30>>(4*a+2*b+c))&1 for a,b,c in zip(row,row[1:],row[2:])]
    assert row==[n%2]
    return states

def forcing(x,n):
    # Evolve the prefix padded with white on the left under forced center.
    x%=1<<n
    for t in range(n):
        x=(x>>1)^(x|(x<<1)|(t%2))
    return x&1

cases=[]
for line in Path('hits.txt').read_text().splitlines():
    step,mode,m,n,i,j=map(int,line.split())
    end=n+step+1
    pair=[]
    for trial in (i,j):
        x=invert(right[trial],end)
        q=direct(x,right[trial],end)
        z=[];bits=[]
        for t in range(n,end):
            z.append(forcing(x,t))
            bits.append(x>>t&1)
            label=z[-1]^bits[-1]
            assert graph[q[t]][label]==q[t+1]
            assert graph[q[t]][label^1]==-1
            if t%2:assert label==1
        pair.append(dict(trial=trial,charge=n-7*(x%(1<<n)).bit_count(),q=q[n],
                         suffix=format((x>>(n-m))%(1<<m),f'0{m}b')[::-1],
                         correction=z,next_bits=bits))
    a,b=pair
    assert a['suffix']==b['suffix']
    if mode&1: assert a['charge']==b['charge']
    if mode&2: assert a['q']==b['q']
    if step: assert a['next_bits'][0]==b['next_bits'][0]
    assert a['next_bits'][-1]!=b['next_bits'][-1]
    if mode==3:
        assert a['correction'][:-1]==b['correction'][:-1]
        assert a['correction'][-1]!=b['correction'][-1]
        print(n,pair,flush=True)
    cases.append(dict(step=step+1,mode=mode,n=n,m=m,pair=pair))
assert len(cases)==8
Path('cases.json').write_text(json.dumps(cases,indent=2)+'\n')

# Compare the entire recorded state trajectory before the strongest split.
def history(trial):
    x=invert(right[trial],1078)
    q=direct(x,right[trial],1078)
    return [(t,t-7*(x%(1<<t)).bit_count(),q[t],forcing(x,t),x>>t&1)
            for t in range(1053,1078)]
a,b=history(1891),history(5539)
assert a[:-1]==b[:-1] and a[-1][:3]==b[-1][:3]
assert a[-1][3:] == (1,0) and b[-1][3:] == (0,1)
print('24 consecutive identical updates, then opposite requirements.')
