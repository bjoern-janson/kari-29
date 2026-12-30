"""Replay seed zero with scalar distances, private labels and display-only names."""
from experiment import inputs,game,TRAIN,TEST
import json
from pathlib import Path
import sys
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from model import Agent

def nearest(point,choices):
    return min(choices,key=lambda w:sum((float(a)-float(b))**2 for a,b in zip(point,choices[w])))

data=inputs()
views,targets,guess,_,_,_=data
record=json.loads(Path('results.json').read_text())
minds=game(data,'correct',inspect=True)
assert np.array_equal(minds[0].known,minds[1].known)
assert np.array_equal(minds[0].known.sum(1),minds[0].minted+minds[1].minted)
known=np.flatnonzero(minds[0].known[0]).tolist()
names={}
namer=Agent(505)
for w in known:
    name=namer.fresh()
    while name in names.values():
        name=namer.fresh()
    names[w]=name

print('Seed 0. Display names only. Counts show uses and correct interpretations.')
print('word origin A_uses A_hits B_uses B_hits')
counts={w:[0]*4 for w in known}
for i in range(2):
    centers={w:minds[i].mean[0,w] for w in known}
    for t in range(TRAIN,TRAIN+TEST):
        k=targets[t,i,0]
        w=nearest(views[i][t,0,k],centers)
        j=nearest(minds[1-i].mean[0,w],dict(enumerate(views[1-i][t,0])))
        counts[w][2*i]+=1
        counts[w][2*i+1]+=int(j==k)
    assert sum(row[2*i+1] for row in counts.values())==record['correct']['hits'][i][0]
for w in known:
    print(names[w], 'A' if w<24 else 'B', *counts[w])
for key in ('positive','correct','random','fixed'):
    assert np.mean(record[key]['hits'])/TEST>.75
for values in record.values():
    assert abs(np.mean(values['shuffle'])/TEST-.25)<.02
assert abs(np.mean(record['broken']['hits'])/TEST-.25)<.02
