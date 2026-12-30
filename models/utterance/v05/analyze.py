import json
from pathlib import Path
import numpy as np
from experiment import TEST

d=json.loads(Path('results.json').read_text())
def paired(a,b):
    delta=a-b
    print('difference, paired SE, wins/ties/losses',
          f'{delta.mean():+.5f}',f'{delta.std(ddof=1)/np.sqrt(len(delta)):.5f}',
          int(sum(delta>0)),int(sum(delta==0)),int(sum(delta<0)))

def acc(key):
    return np.mean(d[key]['hits'],axis=0)/TEST

for name,r in d.items():
    print(name,'accuracy shuffled mean words worst best',
          *[f'{x:.5f}' for x in (acc(name).mean(),np.mean(r['shuffle'])/TEST,
                                  np.mean(r['sizes']),acc(name).min(),acc(name).max())])
for other in ('positive','random','fixed'):
    print('correct vs',other)
    paired(acc('correct'),acc(other))

r=d['positive']['replay']
for k,v in r.items():
    print('replay',k,f'{np.mean(v)/TEST:.5f}')
for k in ('positive','random'):
    print('replay correct vs',k)
    paired(np.array(r['correct'])/TEST,np.array(r[k])/TEST)
