"""Reconstruct all subset edges from the eight-entry rule table."""
import numpy as np
from collections import Counter
import sys
k=20
rows=np.arange(1<<k,dtype=np.int32)
truth=np.array([(30>>j)&1 for j in range(8)],dtype=np.int32)
maps={}
for phase in (0,1):
    for outside in (0,1):
        packed=phase+(rows<<1)+(outside<<(k+1))
        value=np.zeros_like(rows)
        for j in range(k):
            a,b,c=[(packed>>(i+j))&1 for i in range(3)]
            value+=truth[4*a+2*b+c]<<j
        maps[phase,outside]=value
table=np.loadtxt('graph.txt',dtype='i')
seen={}; todo=[(0,rows),(1,rows)]
for i,(c,x) in enumerate(todo):
    assert (c,x.tobytes()) not in seen
    seen[c,x.tobytes()]=i
    for bit,dest in enumerate(table[i]):
        y=x[truth[4*bit+2*c+(x&1)]==1-c]
        if len(y)==0:
            assert dest==-1
            continue
        v=np.union1d(maps[c,0][y],maps[c,1][y])
        if dest==len(todo):
            todo.append((1-c,v))
        else:
            assert 0<=dest<len(todo)
            assert todo[dest][0]==1-c and np.array_equal(v,todo[dest][1])
assert len(todo)==len(table)
print('Verified all',len(todo),'states and their successor sets')
