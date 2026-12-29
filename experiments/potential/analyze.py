import numpy as np
from pathlib import Path
import json
words=np.loadtxt('/tmp/rows29',dtype='<u8')
assert words.shape==(8192,65)
rows=np.unpackbits(words[:,1:].copy().view('u1'),axis=1,bitorder='little')
results={}
for metric,scale in [('white',4097),('segment',7),('prefix',7)]:
    best=-1
    for start in range(0,len(rows),256):
        block=rows[start:start+256]
        d=np.zeros((len(block),4097),dtype=np.int32)
        d[:,1:]=1-scale*block.astype(np.int32)
        d=np.cumsum(d,axis=1,dtype=np.int32)
        rise=d if metric=='prefix' else d-np.minimum.accumulate(d,axis=1)
        i,j=np.unravel_index(rise.argmax(),rise.shape)
        if rise[i,j]>best:
            best=int(rise[i,j])
            k=int(d[i,:j+1].argmin()) if metric!='prefix' else 0
            results[metric]=dict(trial=int(start+i),start=k,end=int(j),charge=best,black=int(block[i,k:j].sum()))
results['distinct']=len(set(row.tobytes() for row in rows))
print(results)
Path('statistics.json').write_text(json.dumps(results,indent=2)+'\n')
