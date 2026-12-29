"""Finite samples of positive integers, no leading zero padding."""
import json, random
from math import isqrt
from pathlib import Path
from generate import lower

def responses(s,low):
    n=len(s)
    assert n>=2 and n&(n-1)==0
    # All low prefixes including empty, or all high prefixes starting in 1.
    for d in range(n.bit_length()-1):
        a=1<<d
        for p in range(a):
            if low:
                yield (d,p),s[a+p::a]
            else:
                q=a+p
                yield (d,p),b''.join(s[q<<j:(q+1)<<j] for j in range(n.bit_length()-1-d))

def leaves(s,low):
    ordered=sorted(set(res for _,res in responses(s,low)))
    return [v for i,v in enumerate(ordered)
            if i+1==len(ordered) or not ordered[i+1].startswith(v)]

def controls(n):
    yield 'rule90',bytes([1])+bytes(n-1)
    yield 'rule150',bytes([1])*n
    yield 'thue_morse',bytes(i.bit_count()%2 for i in range(n))
    yield 'squares',bytes(isqrt(i)**2==i for i in range(n))
    yield 'random',bytes(random.Random(20).choices([0,1],k=n))

def census(seq):
    report={}
    for name,s in [('rule30',seq),*controls(len(seq))]:
        rows=[]
        for k in (8,10,12,14,16,18,19):
            v=s[:1<<k]
            old=lower(v)
            rows.append(dict(ticks=len(v),low=len(leaves(v,True)),high=len(leaves(v,False)),
                             old_low=old['low_first'],old_high=old['high_first']))
        report[name]=rows
        print(name,rows[-1],flush=True)
    return report

if __name__=='__main__':
    seq=Path('center.bin').read_bytes()
    assert len(seq)==2**19
    Path('results.json').write_text(json.dumps(census(seq),indent=2)+'\n')
