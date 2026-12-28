"""Independently rescore every saved transfer exam using NumPy."""
import gzip
import hashlib
import json
from pathlib import Path
import numpy as np


def stream(key, n):
    return hashlib.shake_256(('ug07/' + key).encode()).digest(n)


def score(id_, genomes):
    table = [x % 4 for x in stream(f'pay/{id_}', 8)]
    n = len(genomes)
    # Include every memoryless baseline in the same vector.
    fixed = [[4*((i >> j) & 1) for j in range(4)] + [0]*8 for i in range(16)]
    g = np.array([list(bytes.fromhex(h)) for h in genomes] + fixed, dtype=int)
    index = np.arange(len(g))
    size = len(g)
    total = np.zeros((8, size), dtype=int)
    changes = np.zeros(size, dtype=int)
    pop = np.array([i.bit_count() for i in range(16)])
    for k in range(4):
        key = f'test/{id_}/{k}'
        cues = stream(key+'/cues', 224)
        maps = stream(key+'/maps', 14)
        peer = stream(key+'/partner', 224)
        state = np.zeros(size, dtype=int)
        visits = [None]*4
        previous = None
        safe = False
        bank = np.zeros(size, dtype=int)
        for t, raw in enumerate(cues):
            x = raw % 4
            ore = maps[t//16] >> x & 1
            act = ((state >> (g[:, x] % 4)) & 1) ^ (g[:, x] // 4)
            hit = (act == ore).astype(int)
            other = int(peer[t] % 2 == ore)
            split = hit * other * int(k < 2)
            own, theirs = 2*hit - split, 2*other - split
            bank += own
            total[0] += own
            total[1] += 1 if visits[x] is None else act != visits[x]
            total[2] += (1-hit)*(1+safe)
            total[3] += own - theirs
            total[4] += own + theirs
            total[6] += 1 if previous is None else act == previous
            total[7] += np.where(act, table[2*x+1], table[2*x])
            visits[x] = previous = act
            safe = 1-hit
            instruction = g[index, 4+2*x+hit]
            delta = (instruction % 16) & (state ^ (instruction // 16))
            changes += pop[delta]
            state ^= delta
        total[5] += bank // 4
    # Blocked reads start at zero and give a fixed cue policy, so the
    # optimum fixed policy always weakly dominates the blocked score.
    margin = (total[:, :n] - total[:, n:].max(axis=1)[:, None])*16 - changes[:n]
    masks = (1 << np.arange(8)) @ (20*margin >= 16*896)
    return list(zip(masks, changes[:n]))


records = [{} for _ in range(64)]
adapt = [[] for _ in records]
count = 0
for law in ('odd', 'one', 'any', 'even', 'idle', 'coin'):
    with gzip.open(Path(__file__).with_name(law+'.jsonl.gz'), 'rt') as f:
        for line in f:
            i, setting, arm, phase, cells = json.loads(line)
            if setting == 'changing-scarce' and arm in ('mixed', 'drift') and phase == 256:
                for r, t in [(2, 0), (0, 2)]:
                    genome, mask, cost = cells[r]
                    data = bytearray.fromhex(genome)
                    for j in range(4):
                        data[j] ^= 4
                    flip = data.hex()
                    data[4::2], data[5::2] = data[5::2], data[4::2]
                    adapt[i].append((arm, r, t, mask, cost, flip, data.hex()))
            for genome, mask, cost in cells:
                assert records[i].setdefault(genome, (mask, cost)) == (mask, cost)
                count += 1
for i, genomes in enumerate(records):
    assert list(genomes.values()) == score(i, genomes), i
assert count == 79872
print(count, 'exam records verified')
totals = {}
for i, trials in enumerate(adapt):
    exams = dict(zip((g for row in trials for g in row[-2:]),
                     score(i, [g for row in trials for g in row[-2:]])))
    for arm, r, t, mask, cost, flip, adapted in trials:
        key = 'defendTogather' if r == 2 else 'gatherTodefend'
        group = totals.setdefault(arm, {}).setdefault(key, dict(
            direct=0, flipOnly=0, adapted=0, fromNative=0, native=0))
        assert exams[adapted][1] == cost
        group['direct'] += (mask >> t) & 1
        group['flipOnly'] += (exams[flip][0] >> t) & 1
        group['adapted'] += (exams[adapted][0] >> t) & 1
        group['native'] += (mask >> r) & 1
        group['fromNative'] += (mask >> r) & (exams[adapted][0] >> t) & 1
assert totals == json.loads(Path(__file__).with_name('reverse.json').read_text())
print('Reversal results verified')
