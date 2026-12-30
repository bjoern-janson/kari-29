"""Finite response profiles. No identities, scene labels or partner policies."""
class Listener:
    def __init__(self):
        self.book = []
        self.start()

    def start(self):
        self.observed = {}

    def matches(self):
        return [row for row in self.book
                if all(row[k] == v for k,v in self.observed.items())]

    def choose(self):
        candidates = self.matches()
        remaining = [i for i in range(4) if i not in self.observed]
        if not remaining:
            return self.best()
        if not candidates or not self.observed:
            return remaining[0]
        if len(candidates) == 1:
            return self.best()
        # Prefer tests that split plausible memories, then high expected reward.
        def value(i):
            scores = [row[i] for row in candidates]
            return (-max(scores.count(s) for s in scores), sum(scores))
        return max(remaining,key=value)

    def best(self):
        candidates = self.matches()
        if candidates:
            return max(range(4),key=lambda i:sum(row[i] for row in candidates))
        return max(self.observed,key=self.observed.get) if self.observed else 0

    def observe(self, action, score):
        if action in self.observed and self.observed[action] != score:
            self.start()
        self.observed[action] = score
        if len(self.observed)==4:
            row = tuple(self.observed[i] for i in range(4))
            if row not in self.book:
                self.book.append(row)
