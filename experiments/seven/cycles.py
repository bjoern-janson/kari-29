"""Enumerate primitive temporal pairs up to time translation."""
from pathlib import Path
E=[tuple(map(int,l.split())) for l in Path('../support/graph.txt').read_text().splitlines()]

def necklaces(p):
    # All words with isolated L zeros at even ticks (cyclic gaps >=4).
    # All ones has fundamental pair period two.
    if p==2: yield 3
    def rec(z,prev):
        word=((1<<p)-1)^z
        if all(word>((word>>i)|(word<<(p-i))&((1<<p)-1)) for i in range(2,p,2)):
            yield word
        for j in range(prev+4,p-2,2):
            yield from rec(z|(1<<j),j)
    if p>=4:yield from rec(1,0)

def accepts(l,p):
    seen=set();s=0
    while s not in seen:
        seen.add(s)
        for t in range(p):
            s=E[s][(l>>t)&1]
            if s<0:return False
    return True

def candidates(p):
    return [l for l in necklaces(p) if accepts(l,p)]

if __name__=='__main__':
    for p in range(2,53,2):
        a=candidates(p)
        for l in a:print(p,l,flush=True)
