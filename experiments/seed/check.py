"""Combine independent exhaustive right cones with literal left evolution."""
from run import inverse,replay,left_failure
from optimize import solve,literal
import numpy as np
from pathlib import Path
import json

band=np.load('band.npy')
assert band.shape==(524288,2)
table=np.array([(30>>i)&1 for i in range(8)],dtype=np.uint8)
# Check literal evolution and packing before using 33 cells of each row.
row=np.zeros(641,dtype=np.uint8); row[320]=1
for t in range(256):
    assert np.packbits(row[257:385],bitorder='little').tobytes()==band[t].tobytes()
    row=np.pad(table[4*row[:-2]+2*row[1:-1]+row[2:]],1)

# Exhaust all target words through length 10 and all 8-bit onset halves.
for n in range(1,11):
    for word in range(1<<n):
        c=bytes((word>>i)&1 for i in range(n))
        seed=inverse(c)
        assert replay(seed,n)==c
for i in range(256):
    x=i<<56
    assert (solve(x,8) is not None)==any(literal(x,r,8) for r in range(128))

# Evolve columns from -33 through -1 with a prescribed alternating center.
c=(band[:,0]>>63).astype('u1')
row=((band[:,0,None]>>np.arange(30,63,dtype='u8'))&1).astype('u1')
sig=np.zeros(len(c),dtype='u8')
fail=np.zeros(len(c),dtype=int)
for t in range(33):
    center=c^(t%2)
    sig|=row[:,-1].astype('u8')<<t
    fail[(fail==0)&(center==1)&(row[:,-1]==0)]=t+1
    row=np.column_stack((row,center))
    row=table[4*row[:,:-2]+2*row[:,1:-1]+row[:,2:]]
assert np.array_equal(fail,left_failure(band))

cases=np.loadtxt('cones.txt',dtype='u8')
best=np.zeros(len(c),dtype=int)
report=[]
for phase in (0,1):
    _,values,freq=cases[cases[:,0]==phase].T
    assert freq.sum()==2**25
    assert len(set(map(int,values)))==len(values)
    ids=np.where(c==phase)[0]
    for n in range(1,26):
        mask=(1<<n)-1
        allowed=np.unique(values&mask)
        ok=np.isin(sig[ids]&mask,allowed,kind='sort')
        best[ids[ok]]=n
    report.append(dict(phase=phase,signatures=len(values),matching_starts=int(ok.sum())))
assert best.max()==24
hits=np.flatnonzero(best==24)
assert hits.tolist()==[s['start'] for s in json.loads(Path('optimum.json').read_text())[-1]['solutions']]
counts=[]
for i in hits:
    mask=(1<<24)-1
    total=cases[(cases[:,0]==c[i])&((cases[:,1]&mask)==(int(sig[i])&mask)),2].sum()
    assert total%2==0
    counts.append(dict(start=int(i),right_inputs_of_24_bits=int(total)//2))
result=dict(phases=report,maximum=int(best.max()+1),solutions=counts,
            histogram_by_bits=np.bincount(best+1).tolist())
print(result)
Path('audit.json').write_text(json.dumps(result,indent=2)+'\n')
