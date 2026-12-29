"""Exploratory design. Keep two adjacent probes, allow repeated preparation."""
from itertools import combinations
from pathlib import Path
import json

def experiment():
    # Four bits determine the two overlapping triples before one update.
    designs=[p for p in combinations(range(16),4)
             if len({k for v in p for k in (v>>1,v&7)})==8]
    chosen=min(designs,key=lambda p:(sum(x.bit_count() for x in p),p))
    decoded={}
    for rule in range(256):
        answers=tuple((rule>>k)&1 for v in chosen for k in (v>>1,v&7))
        assert answers not in decoded
        decoded[answers]=rule
    return dict(designs=len(designs),patterns=[f'{v:04b}' for v in chosen],
                inputs=[[v>>1,v&7] for v in chosen],identified=len(decoded))
if __name__=='__main__':
    data=experiment()
    print(data)
    Path('reset.json').write_text(json.dumps(data,indent=2)+'\n')
