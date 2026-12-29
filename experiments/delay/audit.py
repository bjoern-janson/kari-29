"""Literal full-cone replay and sharpness checks independent of the strip."""
import sys
from pathlib import Path
sys.path.extend(['../support','../inverse'])
from example import replay
from witnesses import split, invert


def pad(r, k):
    return (r << (7*k)) | sum(1 << j for j in range(5,7*k,7))


def verify(r, m):
    assert split(r, m+1) == m
    n = m + 18
    left = invert(r,n)
    assert (left ^ sum(1 << j for j in range(0,n,7))) % (1 << (m+1)) == 1 << m
    assert replay(0,left,r,n) == n


# Short witnesses for every increment, ordered by unpadded delay.
for seed, k, m, extra in [(15,0,0,18),(2,0,2,12),(8,0,6,12),(64,0,10,12),
                           (2,1,14,32),(59,1,18,32),(18,1,22,32),(155,1,26,32),
                           (294,2,46,44)]:
    verify(pad(seed,k),m)
    verify(pad(seed,k+1),m+extra)
print('All nine increment bounds attained, including the recurring class.')

raw = sum(int(v,16) << (64*i) for i,v in enumerate(Path('candidate.txt').read_text().split()))
r = (raw >> 392) % (1 << 126)
assert r == 0x22e1920b588367f941dc542478eaeea6
delays = [split(pad(r,k),4096) for k in range(17)]
print('Padding counts 0 through 16, censored at 4096',delays)
assert delays[15] == 854
for k,m in enumerate(delays):
    if m < 4096:
        verify(pad(r,k),m)
print('Full lookup replay passed through 872 flips for the 854-tick delay.')
