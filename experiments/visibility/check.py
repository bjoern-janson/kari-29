"""Independently verify the survey by generating explicit observation strings."""
from collections import Counter
from itertools import combinations, permutations
from pathlib import Path
import json

root = Path(__file__).parent
rows = json.loads((root / 'results.json').read_text())
assert [r['n'] for r in rows] == list(range(2, 6))
for row in rows:
    n = row['n']
    edges = list(combinations(range(n), 2))
    frames = range(2 ** len(edges))
    maps = []
    for p in permutations(range(n)):
        weights = [2**edges.index(tuple(sorted((p[i], p[j])))) for i,j in edges]
        maps.append([sum(w for k,w in enumerate(weights) if x & 2**k) for x in frames])
    shape = [min(f[x] for f in maps) for x in frames]
    assert len(set(shape)) == row['shapes']
    assert all(sum(f[x] == x for f in maps) > 1 for x in frames)
    # First fix a canonical previous frame. Only permutations preserving it
    # are eligible to simplify the second frame.
    reps = []
    rigid = []
    for a in sorted(set(shape)):
        fixes = [f for f in maps if f[a] == a]
        for b in frames:
            if min(f[b] for f in fixes) == b:
                reps.append((a,b))
                if sum(f[b] == b for f in fixes) == 1:
                    rigid.append([a,b])
    assert (len(reps),len(rigid)) == (row['pairs'],row['rigid'])
    assert row['rigidExample'] == (rigid[0] if rigid else None)
    tests = dict(odd=lambda k:k%2==1, one=lambda k:k==1, any=lambda k:k>0,
                 even=lambda k:k%2==0, idle=lambda k:False)
    assert sorted(x['law'] for x in row['laws']) == sorted(tests)
    for result in row['laws']:
        rule = tests[result['law']]
        flips = []
        for x in frames:
            adj = [set() for _ in range(n)]
            for k,(i,j) in enumerate(edges):
                if x & 2**k:
                    adj[i].add(j)
                    adj[j].add(i)
            flips.append(sum(2**k for k,(i,j) in enumerate(edges) if rule(len(adj[i]&adj[j]))))
        def trace(a,b):
            out = []
            for _ in range(len(result['counts'])+1):
                out.append(shape[a])
                a,b = b,a ^ flips[b]
            return tuple(out)
        freq = Counter(trace(a,b) for a,b in reps)
        assert [len({s[:i] for s in freq}) for i in range(1,len(result['counts'])+1)] == result['counts']
        assert len(freq) == result['counts'][-1]
        assert sum(k==1 for k in freq.values()) == result['singles']
        u,v = [trace(*x) for x in result['lastSplit']]
        assert u[:-2] == v[:-2] and u[-2] != v[-2]
        if n==5 and result['law']=='any':
            print('First 15 canonical masks',u,v)
            example = json.loads((root/'example.json').read_text())
            assert (example['n'],example['law'],example['tick']) == (5,'any',0)
            assert [example['state'],example['branch']] == result['lastSplit']
    print(n,'sites, all laws passed')

probe = json.loads((root/'probe.json').read_text())
assert probe == dict(format='ug/1', n=3, law='any', tick=0, state=[1,5], branch=[2,5])
