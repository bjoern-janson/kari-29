"""Private lexicons for describing changes. Only demonstrations and sounds cross the channel."""
from collections import Counter, deque
from itertools import permutations
from random import Random

SCENES = range(16)
IDENTITY = tuple(SCENES)


def then(f, g):
    return tuple(g[y] for y in f)


def inverse(f):
    return tuple(f.index(x) for x in SCENES)


def display(order, mask):
    return tuple(mask ^ sum(((x >> i) & 1) << j for j, i in enumerate(order))
                 for x in SCENES)


SPACE = tuple(display(p, m) for p in permutations(range(4)) for m in SCENES)


class OutsideLanguage(ValueError):
    pass


def ground(options, show, rng):
    """Choose a scene minimizing the largest remaining class, then observe its outcome."""
    options = list(options)
    evidence = []
    while len(options) > 1:
        scenes = list(SCENES)
        rng.shuffle(scenes)
        x = min(scenes, key=lambda x: max(Counter(f[x] for f in options).values()))
        y = show(x)
        evidence.append((x, y))
        options = [f for f in options if f[x] == y]
        if not options:
            raise OutsideLanguage(evidence)
    return options[0], evidence


class Agent:
    def __init__(self, seed):
        self.rng = Random(seed)
        self.backwards = bool(self.rng.getrandbits(1))
        self.peer_orders = {True, False}
        self.lexicon = {}
        self.paths = {IDENTITY: ()}

    def learn(self, sound, meaning):
        if sound in self.lexicon:
            raise ValueError('sound already assigned')
        self.lexicon[sound] = meaning
        # Find shortest sentences in execution order.
        self.paths = {IDENTITY: ()}
        queue = deque([IDENTITY])
        while queue:
            f = queue.popleft()
            for word, g in self.lexicon.items():
                target = then(f, g)
                if target not in self.paths:
                    self.paths[target] = self.paths[f] + (word,)
                    queue.append(target)

    def express(self, meaning):
        if meaning in self.paths:
            path = self.paths[meaning]
            return path[::-1] if self.backwards else path
        sound = self.fresh()
        self.learn(sound, meaning)
        return (sound,)

    def fresh(self):
        while True:
            sound = ''.join(self.rng.choice(alphabet) for alphabet in
                            ('ptkmbzls', 'aeiou', 'nrs', 'aeiou'))
            if sound not in self.lexicon:
                return sound

    def parse(self, phrase, backwards):
        f = IDENTITY
        for word in (phrase[::-1] if backwards else phrase):
            f = then(f, self.lexicon[word])
        return f

    def hear(self, phrase, show=None):
        if len(phrase) == 1 and phrase[0] not in self.lexicon:
            if show is None:
                raise ValueError('unknown sound')
            f, evidence = ground(SPACE, show, self.rng)
            self.learn(phrase[0], f)
            return f, evidence
        readings = {order: self.parse(phrase, order) for order in self.peer_orders}
        if len(set(readings.values())) == 1:
            return next(iter(readings.values())), []
        if show is None:
            raise ValueError('ambiguous order')
        f, evidence = ground(readings.values(), show, self.rng)
        self.peer_orders = {order for order in readings if readings[order] == f}
        return f, evidence
