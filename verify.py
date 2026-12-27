"""Optional independent census verifier. Python 3 standard library."""
from collections import Counter
from itertools import combinations
import json
from pathlib import Path


def validate(record):
    n = record['n']
    edges = list(combinations(range(n), 2))
    size = 2 ** len(edges)
    valid = dict(idle=set(), even=set(range(0,n,2)), odd=set(range(1,n,2)),
                 any=set(range(1,n)), one={1})[record['law']]
    flips = []
    for frame in range(size):
        neighbors = [set() for _ in range(n)]
        for bit, (i, j) in enumerate(edges):
            if (frame >> bit) & 1:
                neighbors[i].add(j)
                neighbors[j].add(i)
        flips.append(sum(2**k for k,(i,j) in enumerate(edges)
                         if len(neighbors[i] & neighbors[j]) in valid))

    # Traverse in reverse, packing the current frame into the high bits.
    seen = bytearray(size**2)
    periods = Counter()
    for start in range(size**2):
        if seen[start]:
            continue
        pos, steps = start, 0
        while not seen[pos]:
            seen[pos] = 1
            now, prev = divmod(pos, size)
            pos = prev*size + (now ^ flips[prev])
            steps += 1
        if pos != start:
            raise ValueError('Orbit collision')
        periods[str(steps)] += 1
    if dict(periods) != record['cycles'] or max(map(int,periods)) != record['longest']:
        raise ValueError((n, record['law'], 'Census differs'))
    return sum(seen)


if __name__ == '__main__':
    data = json.loads(Path(__file__).with_name('results.json').read_text())
    rows = data['census']
    if len(rows) != 20 or len({(r['n'],r['law']) for r in rows}) != 20:
        raise ValueError('Expected twenty different surveys')
    total = sum(map(validate, rows))
    if total != 5263700:
        raise ValueError('Wrong number of states')
    print('Independent reverse census matched all', total, 'state-law pairs.')
