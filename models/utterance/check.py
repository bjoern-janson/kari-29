"""Rerun the saved trials and check all physical scenes."""
import json
from pathlib import Path
from model import SPACE
from run import train, evaluate, exception_test
from dialect import trial

data=json.loads(Path('results.json').read_text())
dialects=json.loads(Path('dialect.json').read_text())
assert len(SPACE)==len(set(SPACE))==384
assert len(dialects)==len(data['runs'])==32
assert json.loads(json.dumps(exception_test()))==data['exception']
for seed in range(32):
    pair,views,log,held=train(seed)
    scores,sample=evaluate(seed)
    assert scores==data['runs'][seed]
    if seed==0:
        assert json.loads(json.dumps(sample))==data['sample']
    assert json.loads(json.dumps(trial(seed)))==dialects[seed]
    assert set(held).isdisjoint(e['physical_effect'] for e in log)
    for i,agent in enumerate(pair):
        other=pair[1-i]
        assert agent.peer_orders=={other.backwards}
        assert len(agent.paths)==384
        for f in held:
            # Infer local goal directly by reindexing all physical pairs.
            v=views[i]
            key=tuple(v[f[v.index(x)]] for x in range(16))
            phrase=agent.express(key)
            w=views[1-i]
            out=list(w)
            for word in (phrase[::-1] if agent.backwards else phrase):
                out=[other.lexicon[word][x] for x in out]
            assert out==[w[y] for y in f]
    assert trial(seed,fee=10**6)['entry'] is None
print('32 pairs verified, including physical replay, summaries, and high-price control.')
