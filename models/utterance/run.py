"""Training and exhaustive evaluation. Coordinates are translated only by the arena."""
import json
from collections import Counter
from random import Random
from model import Agent, SPACE, SCENES, IDENTITY, ground, inverse, then


def local(view, f):
    return then(then(inverse(view), f), view)


def train(seed):
    rng = Random(seed)
    views = rng.sample(SPACE, 2)
    agents = [Agent(rng.getrandbits(64)) for _ in views]
    lessons = list(SPACE)
    rng.shuffle(lessons)
    log = []
    for i, f in enumerate(lessons):
        a, b = i % 2, 1 - i % 2
        speaker, listener = agents[a], agents[b]
        target, expected = local(views[a], f), local(views[b], f)
        meaning, observations = ground(SPACE, target.__getitem__, speaker.rng)
        phrase = speaker.express(meaning)
        new = len(phrase) == 1 and phrase[0] not in listener.lexicon
        got, evidence = listener.hear(phrase, expected.__getitem__)
        assert got == expected
        log.append(dict(speaker=a, phrase=phrase, coined=new,
                        observations=observations, demonstrations=evidence,
                        coverage=len(speaker.paths), orders_left=len(listener.peer_orders),
                        physical_effect=f))
        if all(len(x.paths) == len(SPACE) and len(x.peer_orders) == 1 for x in agents):
            break
    assert all(len(x.paths) == len(SPACE) and len(x.peer_orders) == 1 for x in agents)
    return agents, views, log, lessons[len(log):]


def evaluate(seed):
    agents, views, log, unseen = train(seed)
    assert unseen
    counts = Counter()
    example = None
    for a in range(2):
        speaker, listener = agents[a], agents[1-a]
        words = list(listener.lexicon)
        rotated = dict(zip(words, words[1:] + words[:1]))
        for f in unseen:
            phrase = speaker.express(local(views[a], f))
            expected = local(views[1-a], f)
            got, evidence = listener.hear(phrase)
            assert not evidence and got == expected
            wrong, _ = listener.hear(phrase[::-1])
            swapped, _ = listener.hear(tuple(rotated[w] for w in phrase))
            counts.update(dict(exact=int(got == expected), reversed=int(wrong == expected),
                               rotated=int(swapped == expected), single=int(len(phrase) <= 1),
                               tokens=len(phrase), scenes=len(SCENES)))
            if example is None and len(phrase) == 2 and got != wrong:
                x = next(x for x in SCENES if got[x] != wrong[x])
                example = dict(speaker=a, phrase=phrase, listener_scene=x,
                               output=got[x], reversed_output=wrong[x])
    return dict(seed=seed, lessons=len(log), words=len(agents[0].lexicon),
                speaker_examples=sum(len(e['observations']) for e in log),
                listener_examples=sum(len(e['demonstrations']) for e in log),
                held_out=len(unseen), counts=dict(counts)), dict(
                    views=views, log=log, orders=[a.backwards for a in agents], example=example)


def exception_test():
    # A reversible exchange of two scenes is outside this transformation class.
    seen = []
    ground(SPACE, lambda x: seen.append(x) or x, Random(0))
    i, j = [x for x in SCENES if x not in seen][:2]
    unusual = list(IDENTITY)
    unusual[i], unusual[j] = j, i
    guess, evidence = ground(SPACE, unusual.__getitem__, Random(0))
    assert guess == IDENTITY
    return dict(evidence=evidence, exchanged=[i,j], wrong_scenes=sum(
        a != b for a,b in zip(guess, unusual)))


if __name__ == '__main__':
    runs, transcripts = zip(*(evaluate(s) for s in range(32)))
    print(json.dumps(dict(runs=runs, sample=transcripts[0], exception=exception_test()), indent=2))
