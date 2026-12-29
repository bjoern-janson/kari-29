"""Lift only vertices on cycles, discarding the rest by projection."""
import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components

def lift(old,k,detail=False):
    # Interleave center phase in bit zero, then cells 1 through k.
    top=1<<k
    x=np.concatenate((old,old+top))
    y=(((x<<1) ^ (x | (x>>1))) & (2*top-2)) | (1-(x&1))
    v=np.stack([y,y^(top*(x<top))],axis=1).ravel()
    j=np.searchsorted(x,v)
    j[j==len(x)]=0
    valid=x[j]==v
    adj=csr_matrix((np.ones(valid.sum(),dtype=np.int8),j[valid],
                   np.r_[0,np.cumsum(valid.reshape(-1,2).sum(axis=1))]),shape=(len(x),len(x)))
    _,labels=connected_components(adj,directed=True,connection='strong')
    size=np.bincount(labels)
    keep=size[labels]>1 # phase flips on every step
    summary=dict(width=k,candidates=len(x),recurrent=int(keep.sum()),components=int((size>1).sum()),largest=int(size.max()))
    if detail: return x[keep],summary,(x,adj,labels,size)
    return x[keep],summary
