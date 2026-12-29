"""Matrix-based independent audit of principal results. No JS or imported engine."""
from itertools import combinations, product
from pathlib import Path
import json
root = Path(__file__).parent
rows = json.loads((root/'results.json').read_text())['laws']
extra = json.loads((root/'compiled.json').read_text())
edges = list(combinations(range(4),2))
masks = range(64)
bits = [1<<j for j in range(6)]
pop = [i.bit_count() for i in masks]
def matrix(b):
    A = [[0]*4 for _ in range(4)]
    for (i,j), u in zip(edges,bits):
        A[i][j] = A[j][i] = int(bool(b&u))
    return A
def force(b, name):
    A = matrix(b)
    value = 0
    for (i,j),u in zip(edges,bits):
        c = sum(A[i][r]*A[r][j] for r in range(4))
        if dict(one=c==1,odd=c%2,even=c%2==0,any=c>0,idle=False)[name]:
            value += u
    return value
def check(row, ext):
    name=row['name']
    F=[force(i,name) for i in masks]
    table=[[sum(u for u in bits if (F[b] if mask&u else F[0])&u)
            for b in masks] for mask in masks]
    def trace(a,b,mask,drop=False):
        seq=[]
        for t in range(8):
            if drop and t==7: mask -= mask&-mask
            a,b=b,a^table[mask][b]
            seq.append(b)
        return seq
    triples=[u for u in masks if pop[u]==3]
    eligible=[u for u in masks if pop[u]<=3]
    totals=[0]*64
    misses=unique=only=best=compiled=free=paid=0
    for a,b in product(masks,repeat=2):
        truth=trace(a,b,63)
        def distance(seq):
            return sum(pop[u^v] for u,v in zip(truth,seq))
        loss={u:distance(trace(a,b,u)) for u in eligible}
        for u,v in loss.items(): totals[u]+=v
        best+=min(loss.values())
        damage={u:distance([truth[0]^u]+trace(b,truth[0]^u,63)[:7]) for u in bits}
        top=[u for u in bits if damage[u]==max(damage.values())]
        miss=min(loss[u] for u in top)>min(loss[u] for u in bits)
        misses+=miss
        unique+=len(top)==1
        only+=miss and len(top)==1
        A=matrix(b)
        def degree(i):
            x,y=edges[i]
            return sum(A[x])+sum(A[y])-2*A[x][y]
        ids=sorted(range(6),key=degree,reverse=True)
        mask=sum(bits[j] for j in ids[:3])
        free+=loss[mask]
        paid+=loss[bits[ids[0]]]
        compiled+=distance(trace(a,b,mask,True))
    diag=row['diagnostic']
    assert (misses,unique,only)==(diag['misses'],diag['unique'],diag['uniqueMisses'])
    main=row['rows']['3/1']
    assert best==main['oracle'] and totals[7]==main['policies']['fixed']['total']
    assert sum(totals[u] for u in triples)/20==main['policies']['random']['total']
    assert free==row['rows']['3/0']['policies']['connectivity']['total']
    assert paid==main['policies']['connectivity']['total']
    assert min(totals[u] for u in eligible)==ext['staticBest']
    assert compiled==ext['compiledLoss'] and ext['exactLoss']==0 and name==ext['law']
    print(name,'passed', flush=True)
assert len(rows)==len(extra)==5
for row,ext in zip(rows,extra): check(row,ext)
F = [force(x,'even') for x in masks]
def example(mask, flip=0):
    a,b=3,5
    seq=[]
    for t in range(8):
        a,b=b,a^(F[b]&mask)^(F[0]&(63^mask))^(flip if t==0 else 0)
        seq.append(b)
    return seq
def error(seq):
    return sum(pop[x^y] for x,y in zip(example(63),seq))
assert [error(example(63,u)) for u in bits]==[25,16,18,20,16,27]
assert [error(example(u)) for u in bits]==[21,15,17,17,13,21]
assert error(example(0))==17
