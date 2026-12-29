"""Reconstruct the committed kernel using only its transcript, then audit."""
from pathlib import Path
import json,subprocess,sys,tempfile
from itertools import combinations
sys.path.insert(0,str(Path('../synthesis').resolve()))
from synth import generate
from learner import learn

trace=json.loads(Path('trace.json').read_text())
seen=dict(trace['samples'])
assert len(seen)==len(trace['samples'])
table=[0]*1024
for i in range(10):
    for k in (5,6):
        fits=[]
        for combo in combinations(range(10),k):
            mask=sum(1<<j for j in combo)
            observed={(x&mask,(y>>i)&1) for x,y in seen.items()}
            if len(observed)==len({x for x,v in observed}):
                fits.append(mask)
                if k==6:
                    assert len(observed)==64
                    values=dict(observed)
                    for x in range(1024): table[x]|=values[x&mask]<<i
        assert fits==([] if k==5 else trace['masks'][i])
        if k==6: assert len(fits)==1
assert generate(table)[0]==Path('learned.hpp').read_text()
assert learn(seen.__getitem__,6,0,True)[0]==table
print('Sample-only reconstruction passed. Every size-five support rejected.')
with tempfile.TemporaryDirectory() as d:
    name=Path(d)/'check'
    subprocess.run(['g++','-std=c++20','-O3','-Wall','-Wextra','check.cpp','-o',name],check=True)
    subprocess.run([name],input=' '.join(map(str,seen)),text=True,check=True)
bad=table.copy()
x=trace['exception_input']
assert x not in seen
bad[x]^=1
assert learn(bad.__getitem__,6,0,True)[1]==seen
assert not any(all((bad[v]&1)==(bad[v&m]&1) for v in range(1024))
               for m in range(1024) if m.bit_count()==6)
assert Path('learned.hpp').read_bytes()==Path('../synthesis/generated.hpp').read_bytes()
print('Off-class adversary reproduces the same transcript. Original kernel matches.')
