"""Enumerate deterministic Mealy predictors. Python 3, no dependencies."""
from itertools import product
from collections import Counter
import json

LAWS = tuple(product(range(2), repeat=2))

def settle(table, law, x):
    """Earliest tick after which all forecasts are right, or None."""
    m = 0
    seen = {}
    last_error = -1
    while (m, x) not in seen:
        seen[m, x] = len(seen)
        m, guess = divmod(table[2*m+x], 2)
        x = law[x]
        if guess != x:
            last_error = len(seen)-1
    return None if last_error >= seen[m, x] else last_error+1

def census(n, laws):
    counts = Counter()
    best = None
    for table in product(range(2*n), repeat=2*n):
        worst = 0
        for law, x in product(laws, range(2)):
            delay = settle(table, law, x)
            if delay is None:
                break
            worst = max(worst, delay)
        else:
            counts[worst] += 1
            if best is None or worst < best[0]:
                best = (worst, table)
    return dict(states=n, tables=(2*n)**(2*n), by_worst_delay=dict(sorted(counts.items())), best=best)

if __name__ == '__main__':
    print(json.dumps({name:[census(n, laws) for n in range(1, limit+1)]
        for name,laws,limit in [('reversible',LAWS[1:3],2), ('all',LAWS,3)]},indent=2))
