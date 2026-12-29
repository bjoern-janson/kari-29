"""Audit saved certificates, simulation and finite state bounds."""
import json
from bound import center
from prove import certify,mirror,reflection
from query import cell
from simulate import samples

machines=json.load(open('machines.json'))
results=json.load(open('results.json'))
assert set(machines)=={r for r,v in results.items() if any(
    a['status']=='proved' for a in v['grid'].values())}
assert len(machines)==241
histories=set()
for r in range(256):
    m=machines.get(str(r))
    grid,seq=samples(r,64,64)
    if m:
        histories.add(grid.tobytes())
        assert certify(r,m)[0]=='proved'
        assert certify(reflection(r),mirror(m))[0]=='proved'
        assert certify(r,(m[0],[0]+m[1][1:]))[0]!='proved'
    # Direct table lookup on a fixed interval padded well beyond the cone.
    row=[0]*128+[1]+[0]*128
    for t in range(64):
        assert seq[t]==row[128]
        for k in range(64):
            assert grid[t,k]==row[128+k]+2*row[128-k]
            if m:
                assert cell(m,t,k)==row[128+k] and cell(m,t,-k)==row[128-k]
        row=[(r>>(4*a+2*b+c))&1 for a,b,c in zip([row[0]]+row,row,row[1:]+[row[-1]])]
assert len(histories)==len({json.dumps(x) for x in machines.values()})==128
for t in (10**12,2**512+33,2**1024-1):
    for x in (-t-2,-t,-1,0,1,2,t,t+2):
        j=(t+x)//2
        assert cell(machines['90'],t,x)==int((t+x)%2==0 and 0<=j<=t and j&t==j)
s=center(65536)
for row in json.load(open('bounds.json')):
    n=row['ticks']
    low={tuple(s[(u<<d)|p] for u in range(1,16))
         for d in range(13) if 16<<d<=n for p in range(1<<d)}
    high={tuple(s[(p<<4)|u] for u in range(16)) for p in range(1,n//16)}
    assert (len(low),len(high))==(row['low_first'],row['high_first'])
print('Passed all 256 simulations, 241 certificates and mirrors, fault injection, Rule 90 and bounds.')
