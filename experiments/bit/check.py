"""Independent finite-horizon verification and intervention test."""
from itertools import product
from collections import Counter
import json
from pathlib import Path

report = json.loads(Path(__file__).with_name('results.json').read_text())
laws = [(0,0),(0,1),(1,0),(1,1)]
for name, rows in report.items():
    for row in rows:
        n = row['states']
        traces = []
        for f, x in product(laws if name == 'all' else laws[1:3], range(2)):
            trace = []
            for t in range(4*n):
                trace.append((x, f[x]))
                x = f[x]
            traces.append(trace)
        # At most 2n joint states. Second half contains a full cycle.
        winners = {}
        for table in product(range(2*n), repeat=2*n):
            delay = 0
            for trace in traces:
                m = 0
                for t, (x, y) in enumerate(trace):
                    code = table[m*2+x]
                    m = code >> 1
                    if code & 1 != y:
                        delay = max(delay, t+1)
                if delay > 2*n:
                    break
            else:
                winners[table] = delay
        assert Counter(map(str,winners.values())) == row['by_worst_delay']
        assert row['tables'] == (2*n)**(2*n)
        assert row['best'] == (list(min((d,list(k)) for k,d in winners.items())) if winners else None)
        if n == 2:
            assert set(winners) == {(0,2,1,3),(3,1,2,0)}
# A passive observer sees 000 under either law. Force the next input to 1.
for table in [(0,2,1,3),(3,1,2,0)]:
    m = 0
    for x in (0,0,0,1):
        m, guess = divmod(table[2*m+x],2)
    assert guess == 0
    assert [f[1] for f in laws[:2]] == [0,1]
print('All five censuses and both intervention checks passed.')
