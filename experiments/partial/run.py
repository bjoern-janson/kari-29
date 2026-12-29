import json, sys, subprocess
from pathlib import Path
from statistics import median
from learner import learn
sys.path.insert(0,str(Path('../synthesis').resolve()))
from synth import generate

def trial(truth,k,seed,active):
    calls=[]
    def query(x):
        calls.append(x)
        return truth[x]
    answer,seen,unique,masks=learn(query,k,seed,active)
    assert calls==list(seen)
    assert all(answer[x]==y for x,y in seen.items())
    errors=[x for x in range(1024) if x not in seen and answer[x]!=truth[x]]
    return dict(seed=seed,queries=len(seen),unique=unique,held_out=1024-len(seen),
                errors=len(errors)),answer,seen,masks

def main():
    truth=json.loads(subprocess.check_output(['node','../synthesis/oracle.js']))
    rows={}
    for k,active in [(6,False),(6,True),(7,False),(7,True)]:
        key=str(k)+('-active' if active else '-random')
        results=[]
        for seed in range(32):
            result,answer,seen,masks=trial(truth,k,seed,active)
            results.append(result)
            if (k,active,seed)==(6,True,0):
                code,_=generate(answer)
                Path('learned.hpp').write_text(code)
                x=next(i for i in range(1024) if i not in seen)
                changed=truth.copy()
                changed[x]^=1
                bad,other,history,_=trial(changed,k,seed,active)
                assert history==seen and other==answer and bad['errors']==1
                Path('trace.json').write_text(json.dumps(dict(samples=list(seen.items()),
                    masks=masks,exception_input=x),indent=1)+'\n')
        rows[key]=results
        q=[r['queries'] for r in results]
        print(key,min(q),median(q),max(q),[sum(n<=b for n in q) for b in (128,256)],
              'errors',sum(r['errors'] for r in results),flush=True)
    Path('results.json').write_text(json.dumps(rows,indent=2)+'\n')
if __name__=='__main__': main()
