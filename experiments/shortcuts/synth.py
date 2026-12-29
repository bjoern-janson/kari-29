"""Learn a finite transducer from a square of samples or a sequence."""
import numpy as np

def infer(data,window):
    n=len(data)
    width=4 if data.ndim==2 else 2
    reps=[]; ids={}; edges=[]
    def intern(view):
        key=(view[:window,:window] if width==4 else view[:window]).tobytes()
        if key not in ids:
            ids[key]=len(reps)
            reps.append(view)
        return ids[key]
    intern(data)
    for view in reps:
        if len(view)<2*window: return 'depth',None,len(reps)
        if width==4:
            edges.append([intern(view[a::2,b::2]) for a in range(2) for b in range(2)])
        else: edges.append([intern(view[a::2]) for a in range(2)])
    out=[int(v.flat[0]) for v in reps]
    m=(edges,out)
    # Reconstruct the entire prefix by recursively following residue states.
    def match(s,v):
        if len(v)==1: return int(v.flat[0])==out[s]
        if len(v)<=window:
            ref=reps[s]
            return np.array_equal(v,ref[:len(v),:len(v)] if width==4 else ref[:len(v)])
        if width==4:
            return all(match(edges[s][2*a+b],v[a::2,b::2]) for a in range(2) for b in range(2))
        return all(match(edges[s][a],v[a::2]) for a in range(2))
    # A matched key does not itself guarantee that the machine reconstructs
    # every entry of its representative. Check every representative window.
    for s,view in enumerate(reps):
        prefix=view[:window,:window] if width==4 else view[:window]
        for idx in np.ndindex(prefix.shape):
            if query(m,*idx,start=s)!=int(prefix[idx]): return 'fit',None,len(reps)
    if not match(0,data): return 'fit',None,len(reps)
    return 'candidate',m,len(reps)

def query(m,t,k=0,start=0):
    edges,out=m
    full=len(edges[0])==4
    s=start
    while t or k:
        s=edges[s][(2*(t&1)+(k&1)) if full else t&1]
        t>>=1; k>>=1
    return out[s]
