"""Audit the separation argument without invoking the original learner."""
from fractions import Fraction as F
import gzip
from itertools import product
import json
from pathlib import Path
from statistics import median

root = Path(__file__).resolve().parents[2] / "experiments" / "concern"
seen = {}
last = {"boundary16": [], "boundaryAll": []}
for line in gzip.open(root / "trials.jsonl.gz", "rt"):
    law, seed, arm, mode, trace, probes, weights = json.loads(line)
    if mode != "cut" or arm not in last:
        continue
    for i in range(2):
        actions = [divmod(ord(ch) - 65, 5)[i] for ch in trace]
        # 0 abstain, 1/2 voluntary supply, 3/4 forced supply.
        assert all(actions[64:256])
        early = sum(a > 0 for a in actions[:64])
        stop = 8 if arm == "boundary16" else 192 - early
        post = actions[256:]
        n, end = 0, 0
        for t, a in enumerate(post):
            if a < 3:
                assert bool(a) == (n < stop and t % 5 != 0)
                if a:
                    end = t + 1
            n += a > 0
        assert n >= stop
        last[arm].append(end)
        key = (arm, seed, i)
        # Choice of tool may differ, timing cannot.
        timing = tuple(min(1, a) for a in actions)
        assert seen.setdefault(key, timing) == timing
        for j in (3, 4, 5, 6):
            pos = (0, 16, 64, 256)[j - 3]
            active = sum(a > 0 for a in post[:pos]) < stop
            assert probes[j][i][0] == ([16, 0, 0, 4] if active else [0]*4)
assert len(seen) == 256
conflict = json.loads((root / "conflict.json").read_text())
for arm, ends in last.items():
    assert len(ends) == 768
    stats = [min(ends), median(ends), max(ends)]
    assert stats == conflict[arm]["last"]
    print(arm, "last voluntary delivery (min, median, max)", stats)

# Exact column rank for the proposed diagnostic, no floating point tolerance.
def rank(design):
    rows = [list(map(F, row)) for row in design]
    pivots = 0
    for col in range(len(rows[0])):
        match = next((i for i in range(pivots, len(rows)) if rows[i][col]), None)
        if match is None:
            continue
        rows[pivots], rows[match] = rows[match], rows[pivots]
        v = rows[pivots]
        rows[pivots] = [x/v[col] for x in v]
        for j in range(pivots+1, len(rows)):
            rows[j] = [x-rows[j][col]*y for x,y in zip(rows[j], rows[pivots])]
        pivots += 1
    return pivots

# Columns: intercept, expected private gain, recipient gain, permission.
confounded = [(1, 4, 4, 1), (1, 1, 1, 0)]
factorial = [(1, *x) for x in product((0, 1), repeat=3)]
assert rank(confounded) == 2 and rank(factorial) == 4
# Equal willingness to pay on the first design, different on the second.
def wtp(row, parameters):
    return sum(x*y for x,y in zip(row, parameters))
a, b = (0, 1, 0, 0), (0, 0, 1, 0)
assert all(wtp(r,a) == wtp(r,b) for r in confounded)
assert any(wtp(r,a) != wtp(r,b) for r in factorial)
print("Illustrative threshold designs have ranks 2 and 4.")
