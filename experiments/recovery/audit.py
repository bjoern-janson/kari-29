"""Check the transfer result with ordinary columns, and replay the real delay."""
from pathlib import Path
import sys
sys.path.insert(0, '../support')
from example import replay
sys.path.insert(0, '../inverse')
from witnesses import split, invert

E = [tuple(map(int, line.split())) for line in Path('../support/graph.txt').read_text().splitlines()]
assert len(E) == 29747 and all(max(row) >= 0 for row in E)

def continuations(q, m, h):
    # Tile neighbor signal is 1101 in chronological order.
    words = [(q, 0)]
    for i in range(h):
        words = [(s, w | (b << i)) for a,w in words for b,s in enumerate(E[a])
                 if s >= 0 and (i or b == int(m % 4 == 2))]
    return {w for _,w in words}

def direct(m, x, h):
    n = m + h
    a = sum(1 << t for t in range(1,n,2))
    b = sum(1 << t for t in range(m) if t % 4 != 2) | (x << m)
    d = 0
    trace = []
    for i in range(n):
        if i == m:
            key = ((a >> 1) & ((1 << h)-1), b & ((1 << h)-1))
        if i < m:
            assert b & 1 == int(i % 7 == 0)
        d += 1 - 7*(b & 1)
        if i >= m:
            trace.append(d)
        a,b = b,(b >> 1) ^ (b | a)
    return key,trace

q = 0
for m in range(69):
    if m == 40:
        entry = q
    if m == 68:
        assert q == entry
        break
    if m >= 40:
        assert continuations(q,m,18) == ({245743} if m % 4 == 2 else set())
    if m == 46:
        words = continuations(q,m,36)
    q = E[q][int(m % 4 != 2)]
    assert q >= 0

keys = []
returns = []
for k in range(257):
    m = 46 + 28*k
    key,trace = direct(m,245743,18)
    keys.append(key)
    assert trace[0] == -9
    if max(trace) >= 0:
        returns.append(m)
assert keys[0] == keys[-1] and len(set(keys)) == 256
assert returns == [2146]
assert len(words) == 10 and 50394284015 in words
_,trace = direct(2146,50394284015,36)
assert trace[:21] == [-9,-8,-7] + list(range(-13,5))
print('Checked 256 offsets and repeated endpoint. Unique returning offset', returns)

# A fixed initial right word, nearest cell first in the low bit.
r = 0x2d0aa84b4a6798e73594a9020408102040810204081020
assert split(r,695) == 694
left = invert(r,712)
assert replay(0,left,r,712) == 712
assert left % (1 << 694) == sum(1 << i for i in range(0,694,7))
assert (left >> 694) & 1 == 1
print('Genuine delay 694, verified 712 flips by neighborhood lookup.')

def records(path):
    return [list(map(int,l.split())) for l in Path(path).read_text().splitlines()[1:]]

for path,h,peak in [('short.txt',18,1),('windows.txt',36,4)]:
    rows = records(path)
    assert all(r[0] == h for r in rows)
    assert max(r[4] for r in rows) == 18
    assert max(r[5] for r in rows) == peak
    assert [r[1] for r in rows if r[5] >= 0] == [46]
    print(h, sum(r[3] for r in rows), 'cases')
survey = [list(map(int,l.split())) for l in Path('survey.txt').read_text().splitlines()]
assert [r[:3] for r in survey] == [[651,14,c] for c in range(2)]
assert sum(r[3] for r in survey) == 384525615
assert max(r[8] for r in survey) == -3 and max(r[5] for r in survey) == 8
