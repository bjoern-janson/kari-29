"""Close the near-tile frontier for unbounded start position by a finite orbit."""
from frontier import E
from pathlib import Path
import json
H=18
mask=(1<<H)-1
tile=['0000001','1000011','0100110','1111101']
def base(j,t):return int(tile[t%4][-j%7])

def alternatives(s,m):
    # First neighbor label opposite the tile. All continuation words of length H.
    b=base(1,m)^1
    if E[s][b]<0:return []
    paths=[(E[s][b],b)]
    for i in range(1,H):
        paths=[(r,x|(v<<i)) for q,x in paths for v,r in enumerate(E[q]) if r>=0]
    return [x for q,x in paths]

def start(m,x):
    return 0,x^sum(base(1,m+u)<<u for u in range(H))
def move(pair,j,m):
    prev,cur=pair
    a,b=background[m%4,j%28]
    new=cur^(a|b)^((a^(cur<<1))|(b^(prev<<2)))
    return cur,new&mask
background={(m,j):tuple(sum(base(k,m-j+u)<<u for u in range(H)) for k in (j,j-1))
            for j in range(28) for m in range(4)}

def score(pair,m):
    d=0; bits='';live=0;peak=0
    for u in range(H):
        j=m+1+u
        bit=base(j,0)^((pair[1]>>u)&1)
        if not u:assert bit==0
        bits+=str(bit)
        d+=1-7*bit
        if d< -6:break
        peak=max(d,peak)
        live+=1
        pair=move(pair,j,m)
    return live,peak,bits

def orbit(m,x,repeat):
    pair=start(m,x)
    for j in range(1,m+1):pair=move(pair,j,m)
    seen={}; longest=peak=0;example=None
    while pair not in seen:
        seen[pair]=m
        live,value,bits=score(pair,m)
        if live>longest:longest=live;example=[m,bits]
        peak=max(peak,value)
        if not repeat:break
        for j in range(m+1,m+29):pair=move(pair,j,m)
        m+=28
    return dict(first=min(seen.values()),word=x,states=len(seen),repeat_from=seen[pair] if repeat else None,
                longest=longest,peak=peak,example=example)

def proof():
    s=0;seen={};results=[]
    for m in range(0,10000,7):
        if (s,m%4) in seen:break
        seen[s,m%4]=m
        for t in range(m,m+7):
            s=E[s][base(1,t)]
            assert s>=0
    assert (seen[s,m%4],m)==(42,70)
    for (q,_),n in seen.items():
        for x in alternatives(q,n):results.append(orbit(n,x,n>=42))
    return results

if __name__=='__main__':
    r=proof()
    print(len(r),r[-2:],max(d['peak'] for d in r),max(d['longest'] for d in r))
    Path('orbits.json').write_text(json.dumps(r,indent=2)+'\n')
