"""Finite right strips with a prescribed center and free exterior."""
import sys,json
from pathlib import Path
from math import gcd
from collections import Counter
sys.setrecursionlimit(50000)

def cycles(n):
    for p in range(1,n+1):
        for i in range(1<<p):
            w=f'{i:0{p}b}'
            if all(w<w[j:]+w[:j] for j in range(1,p)):
                yield w

def graph(w,k):
    n=1<<k
    adj=[]; labels=[]
    for j,c in enumerate(map(int,w)):
        base=((j+1)%len(w))*n
        for x in range(n):
            def step(b):
                return base+((((x<<1)|c)^(x|(x>>1)|(b<<(k-1))))&(n-1))
            a,b=step(0),step(1)
            adj.append((a,b) if a!=b else (a,))
            labels.append(int(w[(j+1)%len(w)])^(c|(x&1)))
    return adj,labels

def components(adj):
    index=[-1]*len(adj); low=index.copy()
    stack=[]; active=set(); counter=0
    def visit(x):
        nonlocal counter
        index[x]=low[x]=counter; counter+=1
        stack.append(x); active.add(x)
        for y in adj[x]:
            if index[y]<0:
                yield from visit(y)
                low[x]=min(low[x],low[y])
            elif y in active: low[x]=min(low[x],index[y])
        if index[x]==low[x]:
            part=[]
            while True:
                y=stack.pop(); active.remove(y); part.append(y)
                if y==x: break
            if len(part)>1 or x in adj[x]: yield part
    for v in range(len(adj)):
        if index[v]<0: yield from visit(v)

def variable(w,k):
    adj,labels=graph(w,k)
    for part in components(adj):
        # The gcd of edge depth discrepancies is the component period.
        inside=set(part)
        depth={part[0]:0}; queue=[part[0]]; period=0
        for x in queue:
            for y in adj[x]:
                if y in inside:
                    if y not in depth:
                        depth[y]=depth[x]+1; queue.append(y)
                    period=gcd(period,depth[x]+1-depth[y])
        colors={}
        for x in part:
            phase=depth[x]%period
            if colors.setdefault(phase,labels[x])!=labels[x]: return True
    return False

if __name__=='__main__':
    data={w:''.join(str(int(variable(w,k))) for k in range(1,13)) for w in cycles(10)}
    assert all('01' not in flags for flags in data.values())
    print(Counter(data.values()))
    print('excluded', [w for w,s in data.items() if s[-1]=='0'][:30])
    print('survive', [w for w,s in data.items() if s[-1]=='1'][:30])
    Path('results.json').write_text(json.dumps(data,indent=2)+'\n')
