"""Find equal-duration closed walks with different implied left output."""
from scan import lift
from scipy.sparse.csgraph import breadth_first_order
import numpy as np
from pathlib import Path
import json

def find(x,adj,labels,size):
    ids=np.flatnonzero(labels==size.argmax())
    g=adj[ids][:,ids]
    v=x[ids]
    order,par=breadth_first_order(g,0)
    _,back=breadth_first_order(g.T.tocsr(),0)
    seen={}
    dist=np.zeros(len(v),np.int32)
    for i in order[1:]:
        dist[i]=dist[par[i]]+1
        color=int(v[i]&3)==2
        d=int(dist[i])
        if (d,not color) in seen:
            def loop(i):
                prefix=[]
                j=i
                while j:
                    prefix.append(int(v[j]))
                    j=par[j]
                path=[int(v[0])]+prefix[::-1]
                j=back[i]
                while j:
                    path.append(int(v[j]))
                    j=back[j]
                return path
            a,b=loop(i),loop(seen[d,not color])
            return dict(first=a,second=b,distinguishing_tick=d)
        seen[d,color]=i
    raise ValueError('no equal-depth split in BFS tree')

if __name__=='__main__':
    old=np.arange(2,dtype=np.int64)
    rows=[]
    for k in range(1,34):
        if k<32:
            old,row=lift(old,k)
        else:
            old,row,graph=lift(old,k,True)
            result=find(*graph)
            del graph
            print(k,len(result['first']),len(result['second']),result['distinguishing_tick'],flush=True)
            Path(f'loops{k}.json').write_text(json.dumps(dict(width=k,**result),indent=2)+'\n')
        rows.append(row)
    Path('results.json').write_text(json.dumps(rows,indent=2)+'\n')
