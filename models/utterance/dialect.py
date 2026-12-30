"""Coin a shared abbreviation only when shortening past speech pays for it."""
from collections import Counter
from random import Random
from copy import deepcopy

from run import train, local


def shorten(history, fee):
    candidates = Counter()
    for phrase in history:
        for i in range(len(phrase)):
            for j in range(i+2, min(len(phrase),i+5)+1):
                candidates[phrase[i:j]] += 1
    # Charge for a definition and use nonoverlapping counts for realized savings.
    def gain(p):
        total = -fee - len(p)
        for sentence in history:
            i = 0
            while i <= len(sentence)-len(p):
                if sentence[i:i+len(p)] == p:
                    total += len(p)-1
                    i += len(p)
                else:
                    i += 1
        return total
    profitable = [(gain(p),p) for p,n in candidates.items() if n*(len(p)-1)>fee+len(p)]
    return max(profitable,default=(0,()))


def teach(agents, views, train_set, fee):
    a,b = agents
    history = [a.express(local(views[0], f)) for f in train_set]
    saving,phrase = shorten(history,fee)
    if saving<=0:
        return None
    meaning = a.parse(phrase,a.backwards)
    translated,_ = b.hear(phrase)
    word = a.fresh()
    a.learn(word,meaning)
    b.learn(word,translated)
    return dict(word=word,definition=phrase,estimated_net=saving)


def trial(seed,fee=12):
    agents,views,_,unseen = train(seed)
    rng=Random(seed+1000)
    rng.shuffle(unseen)
    pool=unseen[:8]
    past=rng.choices(pool,k=64)
    future=rng.choices(pool,k=64)
    novel=unseen[8:]
    def cost(fs):
        total=0
        for f in fs:
            phrase=agents[0].express(local(views[0],f))
            got,_=agents[1].hear(phrase)
            assert got==local(views[1],f)
            total+=len(phrase)
        return total
    before=cost(future)
    new_before=cost(novel)
    old=deepcopy(agents)
    entry=teach(agents,views,past,fee)
    bill=fee+len(entry['definition']) if entry else 0
    after,new_after=cost(future),cost(novel)
    agents=old
    if entry:
        n=len(entry['definition'])
        options=set()
        for f in past:
            sentence=agents[0].express(local(views[0],f))
            options.update(sentence[i:i+n] for i in range(len(sentence)-n+1))
        control=rng.choice(sorted(options))
        target=agents[0].parse(control,agents[0].backwards)
        translation,_=agents[1].hear(control)
        agents[0].learn(entry['word'],target)
        agents[1].learn(entry['word'],translation)
    return dict(seed=seed,entry=entry,before=before,after=after,bill=bill,
                novel_before=new_before,novel_after=new_after,
                random_after=cost(future),random_novel=cost(novel))


if __name__=='__main__':
    import json
    print(json.dumps([trial(i) for i in range(32)],indent=2))
