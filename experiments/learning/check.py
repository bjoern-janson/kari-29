"""Check exam scores by counting last writers, without simulating any learner."""
import json
from pathlib import Path


def correct(hex_string, mode='normal'):
    genome = bytes.fromhex(hex_string)
    assert len(genome) == 12 and max(genome[:4]) < 8
    score = 0
    for key in range(16):
        if key.bit_count() % 2 == 0:
            continue
        answers = [(key >> i) & 1 for i in range(4)]
        instructions = [genome[4 + 2*i + (a ^ (mode == 'inverted'))]
                        for i, a in enumerate(answers)]
        for read, answer in zip(genome[:4], answers):
            bit = 1 << (read % 4)
            writes = [int(bool((w >> 4) & bit)) for w in instructions if w & bit]
            if not writes or mode == 'blocked':
                score += 192  # half the 16 starts times 24 orders
            else:
                # Any cue writing this bit is equally likely to write last.
                score += (384 // len(writes)) * writes.count(answer ^ (read // 4))
    return score


for name in ['results', 'longer']:
    count = 0
    winners = set()
    for env in json.loads(Path(__file__).with_name(name + '.json').read_text()):
        for row in env['rows']:
            for arm in ['selected', 'fixed', 'drift']:
                for genome, observed in row[arm]:
                    assert correct(genome) == observed
                    assert correct(genome, 'blocked') == 6144
                    assert correct(genome, 'inverted') == 12288 - observed
                    if observed == 12288:
                        winners.add(genome)
                    count += 1
    print(name, count, 'scores verified, distinct perfect genomes', len(winners))
