import json
from pathlib import Path
import numpy as np

def paired(a,b,k):
    d=np.subtract(a[k],b[k])
    return f'{d.mean():+.4f} ({d.std(ddof=1)/np.sqrt(len(d)):.4f}) [{(d>0).sum()}/{(d<0).sum()}]'

if __name__=='__main__':
    data=json.loads(Path('runs.json').read_text())
    for game,r in data.items():
        print(game,'weak starts',r['weak'])
        keys='pre first early late replaced retained divergent accuracy depth'.split()
        print('arm',*keys)
        for arm in 'ABCDEF':
            print(arm,*[f'{np.mean(r[arm][k]):.4f}' for k in keys])
        for a,b in [('D','C'),('E','C'),('E','D'),('E','F'),('E','D75'),('E','F75')]:
            print(a+'-'+b, ' '.join(k+' '+paired(r[a],r[b],k) for k in ['early','late','replaced','divergent']))
    r=json.loads(Path('feedback.json').read_text())
    print('Exploratory delayed imitation')
    keys='pre early late replaced retained divergent accuracy changes strength'.split()
    print('arm',*keys)
    for arm,values in r.items():
        print(arm,*[f'{np.mean(values[k]):.4f}' for k in keys])
    for a,b in [('E_refresh','D_refresh'),('E_refresh','F_refresh'),('E_refresh','E_repeat'),('E_refresh','E_yoked'),('E_refresh','C_once')]:
        print(a+'-'+b, ' '.join(k+' '+paired(r[a],r[b],k) for k in ['late','replaced','changes']))
