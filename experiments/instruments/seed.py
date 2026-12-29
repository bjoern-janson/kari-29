"""Exploratory follow-up. Enumerate canonical finite initial patterns."""
from itertools import product
import json
from pathlib import Path

def windows(seed):
    row='00'+seed+'00'
    return [int(row[i:i+3],2) for i in range(len(row)-2)]

def search():
    rows=[]
    for length in range(1,11):
        seeds=[''.join(p) for p in product('01',repeat=length) if p[0]==p[-1]=='1']
        winners=[s for s in seeds if len({0,*windows(s)})==8]
        rows.append(dict(length=length,tested=len(seeds),best=len(max(
            ({0,*windows(s)} for s in seeds),key=len)),winners=winners))
        if winners: break
    return rows

if __name__=='__main__':
    rows=search()
    print(rows)
    for s in rows[-1]['winners']:
        labels=[0]+windows(s)
        assert len({tuple((r>>v)&1 for v in labels) for r in range(256)})==256
        print(s,[format(key,'03b') for key in labels])
    Path('seeds.json').write_text(json.dumps(rows,indent=2)+'\n')
