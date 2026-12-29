"""Exploratory location sweep on clean histories, plus a matched replay schedule."""
from monitor import Monitor
from run import worlds
from random import Random
import json

def shared(tape,cut):
    return set(tape[:cut-1]) & set(tape[cut-1:])

def main():
    clean=worlds()['base'][0]
    rows=[]
    for seed in range(32):
        cut=Random(16000+seed).randint(225,288)
        row=dict(seed=seed,cut=cut,upper=cut-1)
        for policy in ['periodic','reactive','combined']:
            m=Monitor(seed,policy)
            tape=[]
            for _ in range(640):
                x,_=m.choose()
                assert not m.observe(x,clean[x])[0]
                tape.append(x)
            row[policy]=len(shared(tape,cut))
        order=list(range(1024))
        Random(seed).shuffle(order)
        tape=order[:320]*2
        row['repeat320']=len(shared(tape,cut))
        assert row['repeat320']==cut-1
        rows.append(row)
    for p in ['periodic','reactive','combined','repeat320']:
        print(p,sum(r[p] for r in rows)/32768)
    with open('coverage.json','w') as f: json.dump(rows,f,indent=2);f.write('\n')
if __name__=='__main__':main()
