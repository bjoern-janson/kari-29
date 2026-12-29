"""Standard-library direct check of both loops, including their closing edges."""
from pathlib import Path
import json

def rule(l,c,r):
    return (30>>(4*l+2*c+r))&1

def bits(x,k):
    return [(x>>i)&1 for i in range(k+1)]

def replay(path,k):
    outputs=[]
    for x,y in zip(path,path[1:]+path[:1]):
        assert 0<=x<2**(k+1)
        a,b=bits(x,k),bits(y,k)
        assert a[0]!=b[0]
        left,=[v for v in (0,1) if rule(v,a[0],a[1])==b[0]]
        outputs.append(left)
        for i in range(1,k):
            assert rule(*a[i-1:i+2])==b[i]
        assert any(rule(a[k-1],a[k],v)==b[k] for v in (0,1))
    return outputs

def failure(path,k):
    # All possible values of cell k+1, with cell k+2 completely free.
    possible={0,1}
    for t,(x,y) in enumerate(zip(path,path[1:]+path[:1])):
        a,b=bits(x,k),bits(y,k)
        possible={rule(a[k],v,w) for v in possible for w in (0,1)
                  if rule(a[k-1],a[k],v)==b[k]}
        if not possible: return t

def verify(filename):
    data=json.loads(Path(filename).read_text())
    a,b,k,d=(data[key] for key in ('first','second','width','distinguishing_tick'))
    assert a[0]==b[0]
    for width in range(1,k+1):
        mask=(1<<(width+1))-1
        u,v=[replay([x&mask for x in path],width) for path in (a,b)]
        assert u[d]!=v[d] and u+v!=v+u
    print('Widths 1 through',k,'passed. Common start',a[0],'lengths',len(a),len(b),'tick',d,'outputs',u[d],v[d])
    print('First impossible transition at width',k+1,failure(a,k),failure(b,k))
    assert d>=k
    if k==32: assert (failure(a,k),failure(b,k))==(11,24)

if __name__=='__main__':
    for k in (32,33):
        verify(f'loops{k}.json')
