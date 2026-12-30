from game import *
from pathlib import Path
import json

x=schedule(range(128))
for t in range(T):
    mates=x[0][:,t]
    assert np.all(mates!=np.arange(N))
    assert np.all(mates[np.arange(len(mates))[:,None],mates]==np.arange(N))
for regime in [0,1]:
    def identical(arms,cap):
        histories=[play(x,arm,regime,cap=cap) for arm in arms]
        for other in histories[1:]:
            assert all(np.array_equal(a,b) for a,b in zip(histories[0],other))
    identical('DEF',0)
    identical('EF',1)
    data=json.loads(Path('runs.json').read_text())[['cooperative','imitation'][regime]]
    for arm in ['D','E','F','D75','F75']:
        for metric in ['leader','pre']:
            assert data[arm][metric]==data['C'][metric]
        assert all(r+s<=1 for r,s in zip(data[arm]['retained'],data[arm]['replaced']))
    for arm in 'DEF':
        replay=play(x,arm,regime,prior=1.)
        if arm=='D': reference=replay
        else: assert all(np.array_equal(a,b) for a,b in zip(reference,replay))
print('Pairing, matched reports, disjoint outcomes, depth 0, depth 1 and full awareness controls passed.')
follow=json.loads(Path('feedback.json').read_text())
a,b=follow['E_refresh'],follow['E_yoked']
assert a['leaders'][29]==[0,0,0,3,3] and b['leaders'][29]==[0,0,0,3,0]
assert [WORDS[j] for j in (0,3)]==['zune','kari']
assert a['replaced'][29]==1 and b['replaced'][29]==0
for i,path in enumerate(a['leaders']):
    for j in range(1,len(path)):
        if len(set(path[:j]))==1:
            assert b['leaders'][i][j]==path[j]
assert sum(a['replaced'])==12 and sum(b['replaced'])==6
print('Feedback example, initial leader agreement and counts verified.')
