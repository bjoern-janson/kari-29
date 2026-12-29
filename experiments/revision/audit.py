"""Audit transcript evidence independently, emit and test standalone C++."""
from pathlib import Path
import json,subprocess,tempfile
from statistics import median
from learner import Learner

def reference(x):
    from itertools import combinations
    e=list(combinations(range(5),2))
    nbr=[set() for _ in range(5)]
    for i,(u,v) in enumerate(e):
        if x>>i&1:
            nbr[u].add(v)
            nbr[v].add(u)
    return sum(1<<i for i,(u,v) in enumerate(e) if len(nbr[u]&nbr[v])==1)

def emit(name):
    trace=json.loads(Path('trace-'+name+'.json').read_text())
    samples=trace['samples']
    seen=dict(samples)
    assert len(seen)==len(samples)==256
    observed=[0]*10
    for t,i,a,b in trace['witness']:
        assert samples[t-1][0]==b and a in dict(samples[:t-1])
        assert (a^b).bit_count()==1 and (seen[a]^seen[b])>>i&1
        assert not observed[i]&(a^b)
        observed[i]|=a^b
    assert observed==trace['support']
    lines=['inline unsigned '+name+'(unsigned x){','    unsigned out=0;']
    for i,s in enumerate(observed):
        coords=[j for j in range(10) if s>>j&1]
        cells={}
        for x,y in samples:
            v=sum(((x>>j)&1)<<k for k,j in enumerate(coords))
            assert cells.setdefault(v,(y>>i)&1)==(y>>i)&1
        assert len(cells)==1<<len(coords)
        data=','.join(str(cells[j]) for j in range(len(cells)))
        index=' | '.join(f'(((x>>{j})&1)<<{k})' for k,j in enumerate(coords))
        lines+= [f'    static constexpr unsigned char c{i}[]={{'+data+'};',
                  f'    out |= unsigned(c{i}[{index}]) << {i};']
    return '\n'.join(lines+['    return out;','}'])+'\n'

def replay(base):
    old=json.loads(Path('../partial/trace.json').read_text())
    m=Learner(0)
    for x,y in old['samples']: m.observe(x,y)
    assert 0 not in m.seen
    # Rebuild the prior predictor from its projected cells, without new queries.
    prior=[0]*1024
    for i,(s,) in enumerate(old['masks']):
        cells={}
        for x,y in old['samples']:
            assert cells.setdefault(x&s,(y>>i)&1)==(y>>i)&1
        for x in range(1024): prior[x]|=cells[x&s]<<i
    assert prior==base
    before=m.support[0]
    m.observe(0,base[0]^1)
    after=m.support[0]
    assert after!=before and not m.ready()
    for j in range(10):
        x=1<<j
        if x not in m.seen:m.observe(x,base[x])
    assert m.support[0]==1023 and len(m.seen)==129
    # Exception patch is exploratory. A further unseen exception defeats it.
    patched=prior.copy()
    patched[0]^=1
    assert all(patched[x]==v for x,v in m.seen.items())
    another=next(x for x in range(1024) if x not in m.seen)
    alternative=patched.copy()
    alternative[another]^=1
    assert all(alternative[x]==v for x,v in m.seen.items())
    assert sum(y!=(base[x]^(x==0)) for x,y in enumerate(patched))==0
    return dict(pre=before,after=after,after_neighbors=m.support[0],queries=len(m.seen),
                second_exception=another,patch_errors=0,alternative_errors=1)

def main():
    report=json.loads(Path('results.json').read_text())
    base=[reference(x) for x in range(1024)]
    audit={'forced':replay(base)}
    for key,rows in report.items():
        assert len(rows)==32
        assert all(r['checks']['1024']=={'support':True,'errors':0} for r in rows)
        assert all((not r['freeze_errors']) == (r['refuted'] is None) for r in rows)
        if key.startswith('exception'):
            assert all(r['zero_query']==r['refuted'] if r['freeze']<r['zero_query']
                       else r['freeze_errors']>1 for r in rows if r['freeze'])
            assert all(r['first_exact']==1024 for r in rows)
            audit[key]=dict(median_zero_query=median(r['zero_query'] for r in rows),
                range=[min(r['zero_query'] for r in rows),max(r['zero_query'] for r in rows)])
        if key.startswith('base'):
            # Every possible singleton exception outside the frozen transcript
            # yields exactly that transcript by induction up to the freeze.
            assert all(r['freeze_errors']==0 for r in rows)
            audit[key]=dict(missed_locations=sum(1024-r['freeze'] for r in rows),
                            total_locations=32*1024)
    # Reconstruct each frozen active model through its first refutation.
    patched=[]
    for r in report['exception-active']:
        m=Learner(r['seed'])
        for t in range(1,r['refuted']+1):
            x=m.choose()
            y=base[x]^(x==0)
            if t==r['refuted']:
                assert frozen[x]!=y
                frozen[x]=y
                break
            m.observe(x,y)
            if t==r['freeze']:
                assert m.ready()
                frozen=[m.predict(v) for v in range(1024)]
                assert sum(frozen[v]!=(base[v]^(v==0)) for v in range(1024))==r['freeze_errors']
        patched.append(sum(frozen[v]!=(base[v]^(v==0)) for v in range(1024)))
    audit['patch_errors_by_seed']=patched
    header=emit('base')+emit('extra')
    Path('learned.hpp').write_text(header)
    with tempfile.TemporaryDirectory() as d:
        path=Path(d)/'kernel'
        subprocess.run(['g++','-std=c++20','-O3','-Wall','-Wextra','check.cpp','-o',path],check=True)
        subprocess.run([path],input=' '.join(map(str,base)),text=True,check=True)
    Path('audit.json').write_text(json.dumps(audit,indent=2)+'\n')
    print(audit)
if __name__=='__main__':main()
