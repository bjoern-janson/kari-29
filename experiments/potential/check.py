"""Reconstruct selected left words independently and test artificial loops."""
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path('../inverse').resolve()))
from witnesses import invert
sys.path.insert(0,str(Path('../support').resolve()))
from example import replay

edges=[tuple(map(int,l.split())) for l in Path('../support/graph.txt').read_text().splitlines()]
def reject(left,n,phase=0):
    state=phase
    for i in range(n):
        state=edges[state][left&1]
        if state<0:return i+1
        left=(left>>1)^(left|(left<<1)|(phase^(i%2)))
    return None

stats=json.loads(Path('statistics.json').read_text())
records={}
for line in Path('witnesses.txt').read_text().splitlines():
    trial,*limbs=map(int,line.split())
    right=sum(x<<(64*j) for j,x in enumerate(limbs))
    left=invert(right,4096)
    assert replay(0,left,right,4096)==4096 and reject(left,4096) is None
    records[trial]=left
for mode in ('prefix','white','segment'):
    rec=stats[mode]
    i,j=rec['start'],rec['end']
    dark=((records[rec['trial']]>>i)%(1<<(j-i))).bit_count()
    assert dark==rec['black'] and j-i-7*dark==rec['charge']

def deficit(x,n):return n-7*(x%(1<<n)).bit_count()

x=records[13]
assert (x>>3762)&1 and not (x>>3763)%2**31 and (x>>3794)&1
print('Deficits around the white segment:',deficit(x,3763),deficit(x,3794))
pumped=x%(1<<3794)
print('Padded continuation first rejected at flip',reject(pumped,8192))
assert reject(pumped,8192) is not None

# Test the fixed-time projection on the exact seven-site control.
# Keep h ticks, erase all sites left of -h, and verify that the
# reconstructed column pair eventually becomes the all-zero self-loop.
def rule(l,c,r):return (30>>(4*l+2*c+r))&1
def test_projection(h):
    rows=[[int(i>=-h and i%7==6) for i in range(-4*h,2*h+1)]]
    for _ in range(h-1):
        a=rows[-1]
        rows.append([0]+[rule(*a[j:j+3]) for j in range(len(a)-2)]+[0])
    cols=[tuple(a[4*h-j] for a in rows) for j in range(2*h+2)]
    assert cols[0]==tuple(i%2 for i in range(h))
    assert cols[1]==tuple(int(i%4!=2) for i in range(h))
    assert not any(cols[-1]+cols[-2])
    for a,b,c in zip(cols,cols[1:],cols[2:]):
        assert all(c[t]==(b[t+1]^(a[t]|b[t])) for t in range(h-1))
    return reject(sum(1<<j for j in range(0,h,7)),4*h+32)
print('Truncated tile first rejection:',[(h,test_projection(h)) for h in (1,2,4,8,16,32,64,128)])

# Compare every cyclic charge to the independent column counts from 28.
periods={}
for line in Path('../seven/periods.txt').read_text().splitlines():
    p,l,*fields=line.split()
    if int(p)<=48:
        pre,k,*counts=map(int,fields)
        periods[int(p),int(l)]=(pre,k,k-7*min(counts))
peaks=[]
for line in Path('charges.txt').read_text().splitlines():
    p,l,pre,k,net,peak=map(int,line.split())
    assert periods.pop((p,l))==(pre,k,net) and net<=0
    peaks.append(peak)
assert not periods and len(peaks)==15 and max(peaks)==2
assert reject(pumped,8192)==3795
print('All 15 charge records matched Experiment 28.')
