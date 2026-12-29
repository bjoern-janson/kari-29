"""Finite Boolean synthesis. Rows are indexed by the little-endian input vector."""
from functools import lru_cache
from itertools import combinations
from pathlib import Path
import json

def column(i,n):
    return sum(((x>>i)&1)<<x for x in range(1<<n))

def apply(op,x,y,mask):
    return {'&':x&y,'|':x|y,'^':x^y,'-':x&~y,'~':mask^x}[op]

@lru_cache(None)
def small(n,target):
    """Minimum tree gate count within a residual of at most three variables."""
    mask=(1<<(1<<n))-1
    expr={column(i,n):i for i in range(n)}
    expr.update({0:'0', mask:'1'})
    levels=[list(expr)]
    while target not in expr:
        cost=len(levels)
        fresh=[]
        def add(op,x,y):
            val=apply(op,x,y,mask)
            if val not in expr:
                expr[val]=(op,expr[x],expr[y])
                fresh.append(val)
        for x in levels[-1]: add('~',x,0)
        for k in range(cost):
            for x in levels[k]:
                for y in levels[cost-1-k]:
                    for op in ('&','|','^','-'): add(op,x,y)
        assert fresh
        levels.append(fresh)
    return expr[target]

def substitute(tree,args):
    if isinstance(tree,int): return args[tree]
    if isinstance(tree,str): return tree
    op,x,y=tree
    return (op,substitute(x,args),substitute(y,args))

def scatter(indices):
    return [sum(((v>>j)&1)<<i for j,i in enumerate(indices)) for v in range(1<<len(indices))]

def split(n,f,group):
    rest=[j for j in range(n) if j not in group]
    offsets=scatter(rest)
    rows=[]
    feature=0
    for v,a in enumerate(scatter(group)):
        row=sum(((f>>(a+b))&1)<<j for j,b in enumerate(offsets))
        if row not in rows:
            rows.append(row)
            if len(rows)>2: return None
        feature|=rows.index(row)<<v
    if len(rows)!=2: return None
    return rest,feature,rows[0]|(rows[1]<<len(offsets))

def gates(t):
    if not isinstance(t,tuple): return 0
    return 1+gates(t[1])+gates(t[2])

def recover(n,f):
    live=[i for i in range(n) if any(((f>>x)^(f>>(x^(1<<i))))&1 for x in range(1<<n))]
    f=sum(((f>>v)&1)<<i for i,v in enumerate(scatter(live)))
    args=live[:]
    groups=[]
    while len(args)>3:
        for pair in combinations(range(len(args)),2):
            found=split(len(args),f,pair)
            if found:
                rest,feature,f=found
                term=substitute(small(2,feature),[args[j] for j in pair])
                args=[args[j] for j in rest]+[term]
                groups.append(term)
                break
        else: raise ValueError('No two-input compression found')
    tree=substitute(small(len(args),f),args)
    return tree,dict(inputs=live,features=groups,residual=f,gates=gates(tree))

def emit(t):
    if isinstance(t,int): return f'x[{t}]'
    if isinstance(t,str): return '0ULL' if t=='0' else '~0ULL'
    op,a,b=t
    if op=='~': return f'(~{emit(a)})'
    return f'({emit(a)} {op if op!="-" else "& ~"} {emit(b)})'

def evaluate(t,n):
    if isinstance(t,int): return column(t,n)
    mask=(1<<(1<<n))-1
    if isinstance(t,str): return 0 if t=='0' else mask
    op,a,b=t
    return apply(op,evaluate(a,n),evaluate(b,n),mask)

def generate(table):
    n=(len(table)-1).bit_length()
    assert len(table)==1<<n
    lines=['inline void generated(const Word* x, Word* y){']
    records=[]
    for i in range(n):
        target=sum(((v>>i)&1)<<j for j,v in enumerate(table))
        t,record=recover(n,target)
        if evaluate(t,n)!=target: raise ValueError('rejected expression')
        lines.append(f'    y[{i}] = {emit(t)};')
        records.append(dict(record,expression=emit(t)))
    return '\n'.join(lines+['}'])+'\n',records

if __name__=='__main__':
    import sys
    code,records=generate(json.load(sys.stdin))
    Path('generated.hpp').write_text(code)
    Path('discovery.json').write_text(json.dumps(records,indent=2)+'\n')
