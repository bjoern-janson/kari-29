"""Independent threshold check for both boundary arms, all announcements.
Only the supplied action counts are needed. No graph or JS replay used.
"""
import gzip
import json
from hashlib import shake_256
from pathlib import Path
from statistics import median

base = Path(__file__).parent
trials = 0
report = json.loads((base / 'conflict.json').read_text())
last = {key: [] for key in ('boundary16', 'boundaryAll')}
totals = dict.fromkeys(last, 0)


def inspect(samples, announced, result, price, weight):
    n = len(samples) or 1
    # Compare expected gross income from a wanted tool against price.
    yes = ((4-weight)*announced*n + weight*sum(samples)) > price*n
    # Maintenance alone cannot strictly cover a price >= 1.
    assert result == ([16, 0, 0, 4] if yes else [0]*4)


with gzip.open(base/'trials.jsonl.gz', 'rt') as f:
    for line in f:
        law, seed, arm, mode, trace, probes, weights = json.loads(line)
        if arm not in last:
            continue
        trials += 1
        draws = shake_256(f'ug08/{seed}'.encode()).digest(1024)
        for i in range(2):
            samples = []
            end = 0
            for t in range(513):
                coupled = t >= 64 and mode != 'never'
                real = coupled and (t < 256 or mode in ('linked', 'sham'))
                told = coupled and (t < 256 or mode in ('linked', 'hidden'))
                if t == 256:
                    for price, values in enumerate(probes[2][i], 1):
                        inspect(samples, coupled, values, price, 2)
                    if mode == 'erase':
                        samples.clear()
                if t in (0, 64, 256, 272, 320, 512):
                    j = (0, 64, -1, 256, 272, 320, 512).index(t)
                    for price, values in enumerate(probes[j][i], 1):
                        inspect(samples, False if t == 64 else told, values, price, 2)
                if t in (256, 512):
                    for w, values in enumerate(weights[int(t == 512)][i]):
                        inspect(samples, told, values, 1, w)
                if t == 512:
                    break
                code = divmod(ord(trace[t])-65, 5)[i]
                draw = draws[2*t+i]
                if draw % 8 == 0:
                    assert code == 3 + (draw//8 % 2)
                else:
                    refusal = t >= 256 and (t-256) % 5 == 0
                    active = told or 2*sum(samples) > len(samples)
                    assert code in ((1, 2) if active and not refusal else (0,))
                    if mode == 'cut' and t >= 256 and code:
                        end = t-255
                        totals[arm] += 1
                if code:
                    samples.append(real)
                    if arm == 'boundary16':
                        samples = samples[-16:]
            if mode == 'cut':
                last[arm].append(end)
assert trials == 4608
for arm, ends in last.items():
    assert report[arm]['last'] == [min(ends), median(ends), max(ends)]
    assert report[arm]['voluntary'] == totals[arm]
    assert report[arm]['override'] == 8*len(ends)
print('Boundary decisions to supply or abstain and probe thresholds verified in 4,608 paired trials.')
