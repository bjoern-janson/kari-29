"""Replay witnesses on a shrinking cone by literal truth-table lookup."""
from pathlib import Path
import json
from witnesses import generate

def f(a,b,c):
    return (30>>(4*a+2*b+c))&1

def replay(p,l,r,n):
    row=[(l>>i)&1 for i in reversed(range(n))]+[p]+[(r>>i)&1 for i in range(n)]
    for t in range(n+1):
        assert row[n-t]==p^(t&1)
        row=[f(a,b,c) for a,b,c in zip(row,row[1:],row[2:])]

ring=[0]*6+[1]
for t in range(4):
    assert ring[0]==t%2
    ring=[f(ring[i-1],ring[i],ring[(i+1)%7]) for i in range(7)]
assert ring==[0]*6+[1]

for path in ('../edge/example.json','../support/example.json'):
    case=json.loads(Path(path).read_text())
    replay(case['phase'],int(case['left']),int(case['right']),case['updates'])

rows=generate()
for l,r in rows:
    replay(0,l,r,240)
    diff=l^rows[1][0]
    if diff:
        d=(diff&-diff).bit_length()
        assert d==1 or d%4==3
tests={}
for line in Path('test.txt').read_text().splitlines():
    n,p,b,visits,answer=line.split()
    assert answer=='-' and int(visits)>0
    tests[int(n),int(p)]=int(b)
out=[]
for n in range(1,241):
    mask=(1<<n)-1
    lower=max([0]+[v for (m,p),v in tests.items() if m<=n and p==0 and tests[m,1]==v])
    cost,i=min(((l&mask).bit_count(),i) for i,(l,r) in enumerate(rows))
    assert lower==cost
    out.append(dict(flips=n,minimum=cost,witness=i))
Path('results.json').write_text(json.dumps(out,indent=2)+'\n')
print('All 240 minima matched. Both prior examples and every constructed row replayed.')
print([(x['flips'],x['minimum']) for x in out if x['flips']%16==0])
print('exceptions', [x['flips'] for x in out if x['minimum']<(x['flips']+6)//7])
