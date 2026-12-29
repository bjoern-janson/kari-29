"""Finite certificate for all cycles with odd runs of at least seven ones between zeros."""
def step(x,c,b):
    # Five bits numbered from the center outward.
    row=[c]+[(x>>i)&1 for i in range(5)]+[b]
    return sum((row[i]^(row[i+1]|row[i+2]))<<i for i in range(5))

def relation(c):
    return tuple(frozenset(step(x,c,b) for b in (0,1)) for x in range(32))

def compose(a,b):
    return tuple(frozenset(y for x in row for y in b[x]) for row in a)

def verify(z,o):
    r=[z]
    for _ in range(15):
        r.append(compose(r[-1],o))
    assert r[11]==r[15]
    union=tuple(frozenset().union(*(r[m][x] for m in (7,9,11,13))) for x in range(32))
    # Warshall transitive closure, paths of strictly positive length.
    reach=list(map(set,union))
    for j in range(32):
        for i in range(32):
            if j in reach[i]: reach[i].update(reach[j])
    recurrent=[x for x in range(32) if x in reach[x]]
    assert recurrent and all(x%2==0 for x in recurrent)
    print('Vertices on cycles:',recurrent)
    return union

if __name__=='__main__':
    a=verify(relation(0),relation(1))
    from run import graph
    assert a==verify(*(tuple(map(frozenset,graph(str(c),5)[0])) for c in (0,1)))
