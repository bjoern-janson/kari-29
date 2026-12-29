"""Finite strip upper bound on the propagation speed of a tile mismatch."""
import numpy as np


def step(rows, t, width):
    # Low bit is site +1. Allow both values at site width+1.
    zero = ((rows << 1) ^ (rows | (rows >> 1)) ^ (t & 1)) & ((1 << width)-1)
    high = 1 << (width-1)
    return np.unique(np.concatenate((zero, zero[rows < high] ^ high)))


def fail(rows, t):
    return (rows & 1) != (t//2 % 2)


def crossing(rows, m):
    # At first mismatch the seven prepended cells are still the tile.
    s = (rows << 7) | (32 if m % 4 == 0 else 25)
    for u in range(46):
        if u % 2 == 0 and fail(s, m+u).any():
            return u, np.unique(s[fail(s,m+u)] % (1 << 15))
        s = step(s, m+u, 22)
    raise AssertionError('No crossing in window')


def certify():
    rows = np.arange(1 << 15, dtype=np.int32)
    inc = {}
    print('tick reachable first_fail minimum_extra')
    for t in range(33):
        if t == 28:
            saved = rows
        if t == 32:
            assert np.array_equal(saved, rows)
            break
        if t % 2 == 0:
            bad = fail(rows,t)
            if bad.any():
                u, end = crossing(rows[bad], t)
                inc[t] = u
                print(t,len(rows),bad.sum(),u)
                if t == 30:
                    assert len(end) == 11
                    u2, end2 = crossing(end, t+u)
                    assert u2 == u and np.array_equal(end, end2)
            rows = rows[~bad]
        rows = step(rows,t,15)
    assert inc == {0:18, 2:12, 6:12, 10:12, 14:32, 18:32, 22:32, 26:32, 30:44}
    print('Exact strip recurrence at 28 and 32. Fastest relaxed crossing repeats on 11 states.')


if __name__ == '__main__':
    certify()
