"""Finite check of an infinite space-time identity. R is bit 0, L is bit 1."""
def certify(rule,m,limit=200000):
    edge,out=m
    if not all(out[row[0]]==out[i] for i,row in enumerate(edge)): return 'padding',0
    def f(a,b,c): return (rule>>(4*a+2*b+c))&1
    # The five copies read (t,k), (t,k+1), (t,k+2), (t+1,k+1), (t+1,k).
    # Three additions inject initial carries 1,1,2. Flags test t=0 and k=0.
    init=(0,0,0,0,0,1,1,2,True,True)
    queue=[init]; seen={init}
    for a,b,c,d,e,u,v,w,t0,k0 in queue:
        if not (u or v or w):
            A,B,C,D,E=out[a],out[b],out[c],out[d],out[e]
            if t0 and A!=(3 if k0 else 0): return 'initial',len(seen)
            if k0 and (A not in (0,3) or E!=3*f(B>>1,A&1,B&1)):
                return 'origin',len(seen)
            if (D&1)!=f(A&1,B&1,C&1) or D>>1!=f(C>>1,B>>1,A>>1):
                return 'update',len(seen)
        for i,j in ((0,0),(0,1),(1,0),(1,1)):
            ti=i+u; j1=j+v; j2=j+w
            nxt=(edge[a][2*i+j],edge[b][2*i+(j1&1)],edge[c][2*i+(j2&1)],
                 edge[d][2*(ti&1)+(j1&1)],edge[e][2*(ti&1)+j],
                 ti>>1,j1>>1,j2>>1,t0 and not i,k0 and not j)
            if nxt not in seen:
                seen.add(nxt); queue.append(nxt)
                if len(seen)>limit: return 'limit',len(seen)
    return 'proved',len(seen)

def reflection(r):
    return sum(((r>>i)&1)<<((i&2)|((i&1)<<2)|(i>>2)) for i in range(8))

def mirror(m):
    return m[0],[2*(x&1)+(x>>1) for x in m[1]]
