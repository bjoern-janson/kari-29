"""Construct finite-sample predictors and replay all positive indices."""
from bisect import bisect_left
import json
from pathlib import Path
from run import responses, leaves, controls

def build(s,low):
    states=leaves(s,low)
    def extend(v):
        i=bisect_left(states,v)
        assert states[i].startswith(v)
        return i
    edges=[]
    for v in states:
        if low:
            parts=v[1::2],v[2::2]
        else:
            parts=[bytearray(),bytearray()]
            j=1
            while j<len(v):
                parts[0].extend(v[2*j-1:3*j-1])
                parts[1].extend(v[3*j-1:4*j-1])
                j*=2
        edges.append(tuple(extend(p) for p in parts))
    start=extend(next(responses(s,low))[1])
    return start,edges,[v[0] for v in states]

def replay(s,low):
    start,edges,out=build(s,low)
    stack=[(start,0 if low else 1,1)]
    while stack:
        i,p,a=stack.pop()
        assert out[i]==s[p+a if low else p]
        if 2*a<len(s):
            for bit in (0,1):
                stack.append((edges[i][bit],p+bit*a if low else 2*p+bit,2*a))
    return len(out)

def explicit(s,low):
    # Enumerate binary strings and all legal suffixes directly.
    table={}
    for i in range(1,len(s)):
        w=bin(i)[2:]
        if low: w=w[::-1]
        for j in (range(len(w)) if low else range(1,len(w)+1)):
            table.setdefault(w[:j],{})[w[j:]]=s[i]
    vectors=list(table.values())
    maximal={frozenset(v.items()) for v in vectors if not any(
        len(u)>len(v) and v.items()<=u.items() for u in vectors)}
    for v in maximal:
        for u in maximal:
            if u!=v: assert any((k,1-b) in u for k,b in v)
    return len(maximal)

if __name__=='__main__':
    report=json.loads(Path('results.json').read_text())
    seq=Path('center.bin').read_bytes()
    for name,s in [('rule30',seq),*controls(len(seq))]:
        for low,key in ((True,'low'),(False,'high')):
            for n in (2,4,8,16,32,64,128,256):
                assert replay(s[:n],low)==explicit(s[:n],low)
            for row in report[name]:
                assert replay(s[:row['ticks']],low)==row[key]
        print('passed',name,flush=True)
