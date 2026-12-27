"""Cross-check every five-site test by direct set operations and joint periods."""
from itertools import combinations, product
from pathlib import Path
import json

root = Path(__file__).parent
def load(name):
    return json.loads((root / (name+'.json')).read_text())

edges = list(combinations(range(5), 2))
target = sum(1 << i for i,(a,b) in enumerate(edges) if b < 3)
def toggle(frame, law):
    links = [set() for _ in range(5)]
    for i,(a,b) in enumerate(edges):
        if frame & (1<<i):
            links[a].add(b)
            links[b].add(a)
    out = 0
    for i,(a,b) in enumerate(edges):
        n = len(links[a] & links[b])
        if dict(any=n>0, one=n==1, odd=n%2, even=n%2==0, idle=False)[law]:
            out |= 1<<i
    return out

def trace(p,c,limit=False):
    origin = (p,c)
    a,b = p,c
    bits = ''
    clean = True
    while True:
        if (b & target) != (c & target):
            clean = False
            if limit:
                return None
        bits += str(b >> 9)
        a,b = b,a ^ flips[b]
        p,c = c,p
        if (a,b) == origin:
            if len(bits)%2 and (p & target)!=(c & target):
                clean = False
            if limit:
                return bits if clean else None
            return bits,clean

def first(a,b):
    if not a or not b:
        return None
    return next((i for i in range(len(a)*len(b)) if a[i%len(a)]!=b[i%len(b)]),None)

rows=load('results')
assert len(rows)==320
for law in ('idle','odd','one','even','any'):
    flips=[toggle(x,law) for x in range(1024)]
    def ports(k):
        return 164*(k&1)+328*((k>>1)&1)+512*(k>>2)
    for i,j in product(range(8),repeat=2):
        a,x=trace(ports(i)+1,ports(j)+1)
        b,y=trace(ports(i)+2,ports(j)+1)
        assert dict(law=law,past=i,current=j,periods=[len(a),len(b)],
                    first=first(a,b),preserved=x and y,pulses=[a.count('1'),b.count('1')]) in rows
    if law in ('odd','one','any'):
        example=load(law)
        prev,cur=example['state']
        assert example['law']==law and example['n']==5 and example['tick']==0
        assert example['branch']==[prev+1,cur]
        traces=[trace(prev-1+k,cur,True) for k in (1,2,16)]
        print(law,traces)
        assert all(traces)
        if law=='any':
            assert [s[6%len(s)] for s in traces]==['1','0','0']
        else:
            assert [s[3] for s in traces]==['1','0','0']

# Last rule above is any. Inspect all settings independently of the JS scan order.
wires=[x for x in range(1024) if not x&target]
kept=both=0
hits=[]
robust=[]
for p,q in product(wires,repeat=2):
    a,b,c=(trace(p+k,q+1,True) for k in (1,2,16))
    if not (a and b):
        continue
    kept+=1
    both+=int(bool(c))
    if first(a,b) is not None:
        hits.append(dict(state=[p+1,q+1],branch=[p+2,q+1],a=a,b=b))
        if first(a,c) is not None:
            robust.append([p,q+1])
scan=load('scan')
assert (scan['total'],scan['preserved'],scan['preserveBothAlternatives'])==(len(wires)**2,kept,both)
assert sorted(scan['detectors'],key=lambda x:x['state'])==hits
assert sorted(scan['robust'])==robust
print('All 320 symmetric trials and 16384 labelled any setups matched.')
