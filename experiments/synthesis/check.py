from pathlib import Path
from itertools import combinations
import json, random, subprocess, tempfile
from synth import generate, scatter, small, evaluate

table=json.loads(subprocess.check_output(['node','oracle.js']))
code,records=generate(table)
assert code==Path('generated.hpp').read_text()
assert json.loads(json.dumps(records))==json.loads(Path('discovery.json').read_text())
edges=list(combinations(range(5),2))
def verify(records,inputs,outputs):
    for i,rec in enumerate(records):
        a,b=edges[outputs[i]]
        expected={frozenset(edges.index(tuple(sorted((v,k)))) for v in (a,b))
                  for k in range(5) if k not in (a,b)}
        actual={frozenset([inputs[p],inputs[q]]) for op,p,q in rec['features'] if op=='&'}
        assert actual==expected
verify(records,range(10),range(10))
rng=random.Random(13)
for _ in range(10):
    inputs=rng.sample(range(10),10)
    outputs=rng.sample(range(10),10)
    scrambled=[sum(((table[x]>>i)&1)<<j for j,i in enumerate(outputs)) for x in scatter(inputs)]
    _,record=generate(scrambled)
    verify(record,inputs,outputs)
print('Original and ten independent input/output permutations passed.')
for target in range(256):
    assert evaluate(small(3,target),3)==target
print('All 256 residual truth tables passed.')
with tempfile.TemporaryDirectory() as d:
    p=Path(d)
    (p/'bench.cpp').write_text(Path('bench.cpp').read_text())
    (p/'generated.hpp').write_text(code.replace('y[0] = ','y[0] = ~0ULL ^ ',1))
    subprocess.run(['g++','-std=c++20','-O2','bench.cpp','-o','bad'],cwd=d,check=True)
    bad=subprocess.run(['./bad'],cwd=d,capture_output=True)
    assert bad.returncode and b'pair check failed' in bad.stderr and not bad.stdout
print('Corrupted implementation rejected before timing.')
