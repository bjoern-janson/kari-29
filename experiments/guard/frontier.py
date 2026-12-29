"""Explore above a hypothesized floor. This alone cannot justify dropping a branch."""
from pathlib import Path
import sys,json
sys.setrecursionlimit(3000)
E=[tuple(map(int,l.split())) for l in Path('../support/graph.txt').read_text().splitlines()]

def run(H,floor):
    live=[0]*(H+1)
    peak=[-10**9]*(H+1)
    exit_count=0
    longest=0
    witness=None
    def visit(n,s,x,c,d,start):
        nonlocal exit_count,longest,witness
        if d<floor:
            exit_count+=1
            return
        live[n]+=1
        peak[n]=max(peak[n],d)
        if start is not None and n-start+1>longest:
            longest=n-start+1
            witness=[c,start,n]
        if n==H:return
        # Compute next label for white padding via direct time evolution.
        y=x
        for t in range(n):
            y=(y>>1)^(y|(y<<1)|(c^(t&1)))
        for b,q in enumerate(E[s]):
            if q<0:continue
            bit=(y&1)^b
            first=start
            if first is None and (c or bit!=int(n%7==0)):first=n+1
            visit(n+1,q,x|(bit<<n),c,d+1-7*bit,first)
    for c in range(2):visit(0,c,0,c,0,None)
    return dict(horizon=H,floor=floor,expanded=sum(live[:-1]),leaves=live[-1],discarded=exit_count,
                max_width=max(live),peak=max(peak),first_peak=peak.index(max(peak)),
                longest_off_tile=longest,witness=witness)

if __name__=='__main__':
    rows=[]
    for h in (256,511,585,596,600):
        r=run(h,-6)
        print(r,flush=True)
        rows.append(r)
    Path('frontier.json').write_text(json.dumps(rows,indent=2)+'\n')
