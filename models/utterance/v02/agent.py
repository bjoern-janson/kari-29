"""One private sensor table. No world model or access to the other policy."""
import numpy as np


class Agent:
    def __init__(self, rng):
        self.code = rng.permutation(16)
        # Three bits per local state: emit, act if hearing 0, act if hearing 1.
        self.plan = rng.integers(8, size=16)
        self.rng = rng

    def send(self, reading):
        return self.plan[reading] & 1

    def act(self, reading, pulse):
        return (self.plan[reading] >> (1 + pulse)) & 1

    def improve(self, reading, trial):
        # The arena provides the same reset batch for each candidate.
        scores = np.stack([np.bincount(reading, weights=trial(p), minlength=16)
                           for p in range(8)])
        winners = scores == scores.max(axis=0)
        keep = winners[self.plan, np.arange(16)]
        proposed = (winners * self.rng.random(scores.shape)).argmax(axis=0)
        self.plan = np.where(keep, self.plan, proposed)
