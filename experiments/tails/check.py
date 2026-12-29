"""Cross-check via literal truth tables, SciPy SCCs and successor merging."""
import json,sys
from pathlib import Path
from functools import lru_cache
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components
from run import cycles

@lru_cache(None)
def transitions(k,c):
    def f(a,b,d): return (30>>(4*a+2*b+d))&1
    rows=[]
    for x in range(1<<k):
        row=[c]+[(x>>i)&1 for i in range(k)]
        def out(bit):
            r=row+[bit]
            return sum(f(*r[i:i+3])<<i for i in range(k))
        rows.append((out(0),out(1)))
    return rows

def audit(w,k):
    n=1<<k
    edges=[]; labels=[]
    for j,c in enumerate(map(int,w)):
        nc=int(w[(j+1)%len(w)])
        base=((j+1)%len(w))*n
        for x,(a,b) in enumerate(transitions(k,c)):
            edges.append((base+a,base+b))
            labels.append(next(l for l in (0,1) if (30>>(4*l+2*c+(x&1)))&1==nc))
    size=len(edges)
    matrix=csr_matrix(([1]*(2*size),[v for pair in edges for v in pair],range(0,2*size+1,2)),shape=(size,size))
    _,group=connected_components(matrix,directed=True,connection='strong')
    parent=list(range(size)); follow=[None]*size; todo=[]
    for i,(a,b) in enumerate(edges):
        if group[i]==group[a]:
            follow[i]=a
            if a!=b and group[i]==group[b]: todo.append((a,b))
        elif group[i]==group[b]: follow[i]=b
    def root(x):
        while parent[x]!=x:
            parent[x]=parent[parent[x]]
            x=parent[x]
        return x
    while todo:
        a,b=map(root,todo.pop())
        if a==b: continue
        if labels[a]!=labels[b]: return True
        parent[a]=b
        todo.append((follow[a],follow[b]))
    return False

if __name__=='__main__':
    data=json.loads(Path('results.json').read_text())
    assert set(data)==set(cycles(10)) and len(data)==226
    for w,s in data.items():
        assert len(s)==12 and '01' not in s
        # Check both sides of each threshold, or the largest surviving width.
        for k in {s.count('1'),s.count('1')+1,12}&set(range(1,13)):
            assert audit(w,k)==bool(int(s[k-1])),(w,k)
    print('Independent classification passed')
    sys.path.insert(0,str(Path('../witnesses').resolve()))
    from importlib.util import spec_from_file_location,module_from_spec
    spec=spec_from_file_location('exp20',Path('../witnesses/run.py'))
    module=module_from_spec(spec); spec.loader.exec_module(module)
    s=Path('../witnesses/center.bin').read_bytes()
    assert len(s)==524288
    fake=s+bytes(1024)
    for row in json.loads(Path('../witnesses/results.json').read_text())['rule30']:
        for low,key in ((True,'low'),(False,'high')):
            assert len(module.leaves(fake[:row['ticks']],low))==row[key]
    assert not audit('0',1)
    print('All Experiment 20 counts reproduced before the artificial all-zero tail')
