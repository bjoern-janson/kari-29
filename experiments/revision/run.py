from learner import Learner
from pathlib import Path
import json,subprocess,statistics

def targets():
    base=json.loads(subprocess.check_output(['node','../synthesis/oracle.js']))
    return {'base':base,'extra':[y^(x&1) for x,y in enumerate(base)],
            'exception':[y^(x==0) for x,y in enumerate(base)]}

def actual(table):
    return [sum(1<<j for j in range(10) if any((table[x]^table[x^(1<<j)])&(1<<i)
                for x in range(1024))) for i in range(10)]

def trial(truth,correct,seed,active):
    # The driver alone sees truth. Outcome metrics never enter choose().
    m=Learner(seed,active)
    row=dict(seed=seed,first_exact=None,first_support=None,freeze=None,
             freeze_errors=None,refuted=None,checks={})
    audit=0
    error=None
    for n in range(1,1025):
        x=m.choose()
        was=m.ready()
        prediction=m.predict(x) if was else None
        y=truth[x]
        m.observe(x,y)
        if x==0: row['zero_query']=n
        if row['first_support'] is None and m.support==correct: row['first_support']=n
        if was and prediction!=y and row['freeze'] and row['refuted'] is None:
            row['refuted']=n
        audit=audit+1 if was and prediction==y else 0
        ready=m.ready()
        if not ready: error=None
        elif not was or prediction!=y:
            error=sum(m.predict(v)!=t for v,t in enumerate(truth))
        if error==0 and row['first_exact'] is None: row['first_exact']=n
        if audit==32 and row['freeze'] is None:
            row.update(freeze=n,freeze_errors=error)
        if n in (128,256,512,1024):
            row['checks'][str(n)]=dict(support=m.support==correct,errors=error)
        if n==256 and seed==0 and active:
            row['trace']={'samples':list(m.seen.items()),'support':m.support[:],
                          'witness':m.witness[:]}
    assert m.support==correct and error==0
    return row

def main():
    report={}
    for name,truth in targets().items():
        correct=actual(truth)
        for active in (True,False):
            rows=[trial(truth,correct,s,active) for s in range(32)]
            if active:
                Path('trace-'+name+'.json').write_text(json.dumps(rows[0].pop('trace'))+'\n')
            key=name+('-active' if active else '-random')
            report[key]=rows
            print(key,'median exact/support',*[statistics.median(r[k] for r in rows) for k in ('first_exact','first_support')],
                'exact', [sum(r['checks'][str(n)]['errors']==0 for r in rows) for n in [128,256,512,1024]],
                'supports',[sum(r['checks'][str(n)]['support'] for r in rows) for n in [128,256,512,1024]],
                'freeze/wrong',sum(r['freeze']!=None for r in rows),sum(bool(r['freeze_errors']) for r in rows),flush=True)
    Path('results.json').write_text(json.dumps(report,indent=1)+'\n')
if __name__=='__main__': main()
