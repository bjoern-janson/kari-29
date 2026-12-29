"""Exploratory finite distinguishability bounds for ordinary binary input."""
import json
from pathlib import Path

def center(n):
    # Cell j has index t+j. Exterior remains white for Rule 30.
    row=1
    seq=bytearray()
    for t in range(n):
        seq.append((row>>t)&1)
        row=(row<<2)^((row<<1)|row)
    return bytes(seq)

def lower(seq):
    # Prefix of d low bits p, followed by the binary digits of u (u>0).
    # All words end with a genuine most significant 1, never padding.
    n=len(seq)
    depth=n.bit_length()-5
    signatures={seq[p+(1<<d):16*(1<<d):1<<d]
                for d in range(depth+1) for p in range(1<<d)}
    assert all(len(s)==15 for s in signatures)
    # Opposite direction: any positive prefix p followed by four bits.
    high={seq[16*p:16*(p+1)] for p in range(1,n//16)}
    return dict(ticks=n,low_first=len(signatures),high_first=len(high))

if __name__=='__main__':
    seq=center(65536)
    # Independent implementation from the repository's original study.
    import sys
    sys.path.insert(0,str(Path('../instruments').resolve()))
    from run import W
    assert list(seq[1:33])==[(v>>33)&1 for v in W[30]]
    from simulate import samples
    assert samples(30,ticks=len(seq))[1].tobytes()==seq
    rows=[lower(seq[:1<<d]) for d in (8,10,12,14,16)]
    print(rows)
    Path('bounds.json').write_text(json.dumps(rows,indent=2)+'\n')
