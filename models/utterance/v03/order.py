"""Exploratory sensitivity to the order in which partners are introduced."""
from experiment import population,world,evaluate
import json
from pathlib import Path
import numpy as np
plans,good=population()
reward=world()
programs=json.loads(Path('results.json').read_text())['training']['programs']
for mode in ('global','indexed'):
    records=[]
    for seed in range(16):
        r=evaluate(plans[64:],good[64:],reward,programs,mode,seed)
        records.append([r['new']['both_perfect']['hits'][2],r['new']['all']['grid'],
                        r['home_again']['all']['hits'][0],r['return']['all']['hits'][0]])
    a=np.array(records)
    print(mode,'third turn perfect sources, first grid, home return, stranger return')
    print('min',a.min(0),'max',a.max(0),'mean',a.mean(0))
