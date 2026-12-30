"""Verify the identification bound and score tables by factoring graph equations."""
import json
from collections import Counter
import numpy as np
from experiment import load,world,payoffs
from learner import Listener

plans,good=load()
table=world()
r=json.load(open('results.json'))
f=json.load(open('followup.json'))
assert good.sum()==60
ids=np.where(good)[0]
z=np.arange(16)
# Task at A is private A term XOR B's contribution and conversely.
local=[(z>>3)&(z>>2)&1,(z>>1)&(z>>2)&1]
contribution=[(z&1)^((z>>1)&(z>>2)&1),(z&1)^((z>>1)&(z>>3)&1)]
for role in range(2):
    duplicates=Counter(map(tuple,plans[ids,role]))
    assert sorted(duplicates.values())==r['classes'][role]==[10,15,17,18]
    for i in ids:
        p=plans[i,role]
        assert len(np.unique((p&1)^contribution[role]))==1
        for bit in (0,1):
            assert len(np.unique(((p>>(1+bit))&1)^local[role]^bit))==1
        assert np.all(((p>>1)&1)!=(p>>2))

perfect=Counter()
physical=Counter()
for role in range(2):
    for i in range(64):
        for j in range(64):
            grid=payoffs(plans[i,role],plans[j,1-role],role,table)
            attainable=bool(np.any(np.all(grid==2,axis=1)))
            assert attainable==bool(good[i] and good[j])
            if not attainable:continue
            assert np.all(grid==grid[:,:1])
            row=tuple(map(int,grid[:,0]))
            assert sorted(row)==[0,1,1,2]
            perfect[row]+=1
            if i==j:physical['home']+=1
            # A change in the old partner's emitted bit exactly duplicates
            # another individual's physical behavior, including the response map.
            other=plans[j,1-role]^1
            assert any(np.array_equal(plans[k,1-role],other) for k in ids if k!=j)
            assert np.array_equal(payoffs(plans[i,role],other,role,table),grid[[1,0,3,2]])
assert len(perfect)==4 and sum(perfect.values())==7200
assert physical['home']==120
totals=np.zeros(6,int)
for row,count in perfect.items():
    a=Listener()
    a.book=list(perfect)
    for t in range(6):
        k=a.choose()
        totals[t]+=count*int(row[k]==2)
        a.observe(k,row[k])
assert r['perfect']['memory'][1]['hits']==totals.tolist()
assert r['perfect']['profiles_after_each_tour']==[{'4':120}]*2
assert r['change']['hits'][2:]==[7200]*4
assert f['confirm']['1']['hits']==[v['hits'] for v in r['all']['memory']]
assert f['confirm']['1']['perfect']==[v['perfect_grid'] for v in r['all']['memory']]
print('Full-grid optimum 7200 of 8192. Profile counts',sorted(perfect.items()))
print('Exact individual identification ceiling per role under a uniform independent draw: 4/60.')
print('All changed policies have observationally equal replacements. Return and confirmation checks passed.')
