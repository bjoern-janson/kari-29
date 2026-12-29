"""Empirical C++20 specializer for a finite graph census. Standard library only."""
import argparse, hashlib, itertools, json, os, platform, shutil, statistics, subprocess, time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SRC = ROOT/'kernel.cpp'
OUT = ROOT/'.build'
EDGES = list(itertools.combinations(range(5), 2))
N = 1024
LAWS = {'odd':10,'one':2,'any':14,'even':5,'idle':0}
FLAGS = ['g++','-std=c++20','-O3']

def edge(i,j):
    return 1 << EDGES.index(tuple(sorted((i,j))))

def candidates(allowed):
    # Grow a nested chain of commuting subgroups, adding a swap only
    # when it joins two components. Connected swaps generate S(component).
    parts = [[i] for i in range(5)]
    mask = 0
    yield mask,parts
    for i,j in EDGES:
        a,b = (next(g for g in parts if v in g) for v in (i,j))
        if a != b and allowed & edge(i,j):
            parts = [g for g in parts if g != a and g != b]+[sorted(a+b)]
            mask |= edge(i,j)
            yield mask,parts

def header(mask,parts):
    if not mask:
        return 2*N+N*N//8, '''constexpr int needed=0,rows=1024;
constexpr int rep(int r){return r;}
constexpr int row(int a){return a;}
constexpr int offset(int){return 0;}
constexpr int weight(int){return 1;}
constexpr int moveSecond(int,int){return 0;}
'''
    maps=[]
    for blocks in itertools.product(*(itertools.permutations(g) for g in parts)):
        p={x:y for g,b in zip(parts,blocks) for x,y in zip(g,b)}
        moved=[edge(p[i],p[j]) for i,j in EDGES]
        tab=[0]*N
        for x in range(1,N):
            tab[x]=tab[x&(x-1)]|moved[(x&-x).bit_length()-1]
        maps.append(tab)
    canonical=[min(col) for col in zip(*maps)]
    reps=sorted(set(canonical))
    ids={a:i for i,a in enumerate(reps)}
    offsets=[0]
    indices=[]
    for a,c in enumerate(canonical):
        indices.extend(i for i,t in enumerate(maps) if t[a]==c)
        offsets.append(len(indices))
    arrays={'reps':reps,'which':[ids[c] for c in canonical],
            'weights':[canonical.count(c) for c in reps],
            'starts':offsets,'perms':indices,
            'lo':[v for t in maps for v in t[:32]],
            'hi':[v for t in maps for v in t[::32]]}
    assert max(map(max,arrays.values()))<65536
    size=2*N+len(reps)*N//8+2*sum(map(len,arrays.values()))
    lines=[f'constexpr int needed={mask},rows={len(reps)};']
    for name,values in arrays.items():
        lines.append('constexpr U '+name+'[]={'+','.join(map(str,values))+'};')
    lines.append('''constexpr int rep(int r){return reps[r];}
constexpr int row(int a){return which[a];}
constexpr int offset(int a){return starts[a];}
constexpr int weight(int r){return weights[r];}
constexpr int moveSecond(int h,int b){
    int i=32*perms[h];return lo[i+(b&31)]|hi[i+(b>>5)];
}''')
    return size,'\n'.join(lines)+'\n'

def invoke(cmd,**kw):
    return subprocess.run(cmd,check=True,text=True,**kw)

def build(law,cap=200000,pin=0,fresh=False):
    start=time.perf_counter()
    OUT.mkdir(exist_ok=True)
    ref=next(r['cycles'] for r in json.loads((ROOT/'../../results.json').read_text())['census']
             if r['n']==5 and r['law']==law)
    flags=FLAGS+[f'-DLAW={LAWS[law]}',f'-DPIN={pin}']
    cpu=next((x for x in Path('/proc/cpuinfo').read_text().splitlines() if 'model name' in x),platform.machine())
    env=[cpu,platform.machine(),invoke(['g++','--version'],capture_output=True).stdout.splitlines()[0]]
    key=hashlib.sha256(SRC.read_bytes()+Path(__file__).read_bytes()+str([flags,cap,env,ref]).encode()).hexdigest()
    memo=OUT/(key+'.json')
    hit=memo.exists() and not fresh
    if pin:
        raise ValueError('Pinned rule is only used by the compile-time safety test')
    if hit:
        info=json.loads(memo.read_text())
        allowed=info['allowed']
    else:
        invoke(flags+['-DINSPECT',str(SRC),'-o',str(OUT/'inspect')])
        allowed=int(subprocess.check_output([OUT/'inspect']))
    trials=[]
    for mask,parts in candidates(allowed):
        if hit and mask!=info['mask']: continue
        begin=time.perf_counter()
        size,code=header(mask,parts)
        if size>cap: continue
        folder=OUT/str(mask)
        folder.mkdir(exist_ok=True)
        (folder/'plan.hpp').write_text(code)
        binary=folder/'census'
        invoke(flags+['-I',str(folder),str(SRC),'-o',str(binary)])
        result=invoke([binary,'bench'],capture_output=True)
        got=dict((p,int(v)) for p,v in (l.split() for l in result.stdout.splitlines()))
        if got!=ref: raise RuntimeError(f'wrong histogram for {mask}')
        times=list(map(int,result.stderr.splitlines()))
        trials.append(dict(mask=mask,blocks=parts,index_bytes=size,median_ns=statistics.median(times),
                           samples_ns=times,build_and_test_s=round(time.perf_counter()-begin,4)))
    if not trials: raise ValueError('No verified candidate fits this index budget')
    winner=min(trials,key=lambda t:t['median_ns'])
    src=OUT/str(winner['mask'])
    for f in ['census','plan.hpp']: shutil.copy2(src/f,OUT/f)
    memo.write_text(json.dumps(dict(mask=winner['mask'],allowed=allowed)))
    return dict(law=law,cap=cap,environment=env,cache_hit=hit,allowed=allowed,
                selected=winner['mask'],trials=trials,seconds=round(time.perf_counter()-start,4))

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('law',choices=LAWS)
    p.add_argument('--cap',type=int,default=200000)
    p.add_argument('--fresh',action='store_true')
    a=p.parse_args()
    print(json.dumps(build(a.law,a.cap,fresh=a.fresh),indent=2))
