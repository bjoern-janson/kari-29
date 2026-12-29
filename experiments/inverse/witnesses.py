"""Generate challenge lengths where a known attainable cost increases."""
from pathlib import Path

def split(r,n):
    for t in range(n):
        if t%2==0 and (r&1) != t//2%2: return t
        r=((r<<1)|(t%2))^(r|(r>>1))
    return n


def invert(r,n):
    c=right=0
    for t in range(n):
        c|=(t%2)<<t
        right|=(r&1)<<t
        r=((r<<1)|(t%2))^(r|(r>>1))
    w=0
    for i in range(n):
        right,c=c,(c>>1)^(c|right)
        w|=(c&1)<<i
    return w

def generate():
    n=240
    rows=[1,sum(1<<j for j in range(5,n,7))]
    r=int(Path('delayed.txt').read_text().splitlines()[-1].split()[-1],16)
    j=next(i for i in range(240) if split(r^(1<<i),300)==262)
    r^=1<<j
    for t in range(263):
        if t%4==0:rows.append(r%2**n)
        r=((r<<1)|(t%2))^(r|(r>>1))
    return [(invert(r,n),r) for r in rows]

if __name__=='__main__':
    rows=generate()
    bounds=[]
    for n in range(1,241):
        w,i=min(((l%(1<<n)).bit_count(),i) for i,(l,r) in enumerate(rows))
        if w and (not bounds or w>bounds[-1][1]):bounds.append((n,w,i))
    print(bounds)
    Path('challenges.txt').write_text(''.join(f'{n} {w} {i}\n' for n,w,i in bounds))
