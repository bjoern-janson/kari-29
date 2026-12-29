"""Audit the finite closure with whole temporal columns and no difference recurrence."""
from transfer import proof,base,H,mask,E
from pathlib import Path
import numpy as np
import json
assert all(max(r)>=0 for r in E)
def words(s,n):
    if n==0:yield 0;return
    for bit,q in enumerate(E[s]):
        if q>=0:
            for tail in words(q,n-1):yield bit+2*tail

def direct(c,m,x):
    # A and B store the actual columns at the center and nearest left.
    n=m+H
    a=sum(((t+c)&1)<<t for t in range(n))
    b=sum(base(1,t)<<t for t in range(m))+(x<<m)
    bits=0; key=None
    for i in range(n):
        if i==m:
            # At site -m take the window beginning at tick 1.
            key=((a>>1)&mask,b&mask)
        bits|=(b&1)<<i
        a,b=b,(b>>1)^(b|a)
    score=0;peak=0
    assert (bits%(1<<m))==sum(1<<j for j in range(0,m,7))
    for j in range(m,n):
        score+=1-7*((bits>>j)&1)
        if score< -6:return key,j-m,peak
        peak=max(peak,score)
    raise AssertionError('No exit')

# Check the tile in actual time, including the wrap.
for t in range(4):
    for j in range(7):
        assert base(j,t+1)==base(j+1,t)^(base(j,t)|base(j-1,t))
phase_one=[direct(1,0,w) for w in words(1,H)]
assert len(phase_one)==49 and max(z[1] for z in phase_one)==2
assert proof()==json.loads(Path('orbits.json').read_text())
s=0;keys=[];scores=[];branch=[]
for m in range(0,42+28*256+1,7):
    for x in words(s,H):
        if (x&1)==base(1,m):continue
        key,live,peak=direct(0,m,x)
        scores.append((live,peak))
        branch.append(m)
        if m>=42:keys.append((s,m%28,x,key))
    for t in range(m,m+7):
        s=E[s][base(1,t)]
        assert s>=0
assert branch==[0]*20+[14]+list(range(42,42+28*256+1,28))
assert keys[0]==keys[-1] and len(set(keys))==256
assert max(x for x,y in scores)==17 and max(y for x,y in scores)==8
print('Full-column orbit, phase-one exits, and departure bounds verified.')

# Exact charge checks on sampled reconstructions.
w=np.loadtxt('/tmp/rows29',dtype='<u8')
assert w.shape==(8192,65)
rows=np.unpackbits(w[:,1:].copy().view('u1'),axis=1,bitorder='little')
totals={b:0 for b in (0,4,8,12,16,17,18,24,32)}
for start in range(0,len(rows),128):
    d=np.zeros((128,4097),dtype=np.int32)
    d[:,1:]=1-7*rows[start:start+128].astype(np.int32)
    d=d.cumsum(axis=1,dtype=np.int32)
    assert d.max()<=14
    rises=(d-np.minimum.accumulate(d,axis=1)).max(axis=1)
    for b in totals:totals[b]+=int((rises>b+14).sum())
assert totals[16]>0 and totals[17]==0
print('False alarms by floor magnitude',totals)
Path('clipping.json').write_text(json.dumps(totals,indent=2)+'\n')

# A real 190-flip trajectory attains charge 8 and never goes below -6.
import sys,os
os.chdir('../inverse')
sys.path.insert(0,os.getcwd())
from witnesses import generate
sys.path.insert(0,str(Path('../support').resolve()))
from example import replay
l,r=next((x,y) for x,y in generate() if (x%(1<<190)).bit_count()==26)
assert replay(0,l,r,190)==190
assert min(t-7*(l%(1<<t)).bit_count() for t in range(191))==-6
print('Peak 8 attained.')
os.chdir('../guard')
survey=[list(map(int,l.split())) for l in Path('survey.txt').read_text().splitlines()]
final=[r for r in survey if r[:2]==[600,14]]
assert len(final)==2 and {r[2] for r in final}=={0,1}
assert sum(r[3] for r in final)==165815724
assert max(r[5] for r in final)==8 and max(r[8] for r in final)==-3
for r in json.loads(Path('frontier.json').read_text()):
    if r['horizon']==585: assert r['expanded']==675 and r['max_width']==3
print('Survey arithmetic passed.')
