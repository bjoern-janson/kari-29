import sys,subprocess
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path('../horizon').resolve()))
from scan import lift

def reduce_graph(g):
    colors=g[:,0].copy()
    while True:
        a,b=colors[g[:,1:]].T
        keys=(colors.astype('int64')*len(g)+np.minimum(a,b))*len(g)+np.maximum(a,b)
        _,idx,new=np.unique(keys,return_index=True,return_inverse=True)
        if len(idx)==colors.max()+1:
            return np.column_stack((g[idx,0],new[g[idx,1:]])).astype('i')
        colors=new

def generate(k,detail):
    x,adj,labels,size=detail
    data=bytearray()
    for z in np.flatnonzero(size>1):
        ids=np.flatnonzero(labels==z)
        a=adj[ids][:,ids]
        v=a.indices[a.indptr[:-1]]
        w=a.indices[a.indptr[1:]-1]
        g=np.column_stack(((x[ids]&3)!=2,v,w)).astype('i')
        g=reduce_graph(g)
        data+=np.int32(len(g)).tobytes()+g.tobytes()
    out=subprocess.run(['/tmp/u26'],input=data,capture_output=True,check=True).stdout
    Path(f'{k}.graph').write_bytes(out)
    print(k,len(data)//12,len(out)//8,flush=True)

if __name__=='__main__':
    old=np.arange(2,dtype=np.int64)
    for k in range(1,int(sys.argv[1])+1):
        old,row,detail=lift(old,k,True)
        if len(sys.argv)<3 or k>=int(sys.argv[2]): generate(k,detail)
        del detail
