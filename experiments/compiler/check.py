"""Check compile-time guards, generated executables and the experimental record."""
from build import *
import tempfile

def guard():
    # Flip the output for edge 01. Only swaps preserving {0,1} remain legal.
    with tempfile.TemporaryDirectory() as tmp:
        folder=Path(tmp)
        flags=FLAGS+['-DLAW=2','-DPIN=1',str(SRC),'-I',tmp,'-o',str(folder/'probe')]
        invoke(flags+['-DINSPECT'])
        allowed=int(subprocess.check_output([folder/'probe']))
        assert allowed==sum(edge(i,j) for i,j in [(0,1),(2,3),(2,4),(3,4)])
        def compile_plan(plan):
            (folder/'plan.hpp').write_text(header(*plan)[1])
            return subprocess.run(flags,text=True,capture_output=True)
        invalid=compile_plan(list(candidates(1023))[-1])
        assert invalid.returncode and 'static assertion failed' in invalid.stderr
        legal=compile_plan(list(candidates(allowed))[-1])
        legal.check_returncode()
        reduced=subprocess.check_output([folder/'probe'])
        compile_plan(next(candidates(allowed))).check_returncode()
        assert reduced==subprocess.check_output([folder/'probe'])
        print('Pinned edge: 4/10 swaps valid, stale plan rejected, legal plan matches direct.')

def records():
    cold,warm,small=(json.loads((ROOT/f).read_text()) for f in ('cold.json','warm.json','bounded.json'))
    assert not cold['cache_hit'] and warm['cache_hit'] and not small['cache_hit']
    assert cold['selected']==warm['selected'] and len(warm['trials'])==1
    assert {t['mask'] for t in cold['trials']}=={0,1,3,7,15}
    for r in cold,warm,small:
        assert r['selected']==min(r['trials'], key=lambda t:t['median_ns'])['mask']
        for t in r['trials']:
            assert t['median_ns']==statistics.median(t['samples_ns'])
            assert header(t['mask'],t['blocks'])[0]==t['index_bytes']<=r['cap']
    assert 0 not in [t['mask'] for t in small['trials']]
    print('Recorded budgets, search and reuse passed.')

if __name__=='__main__':
    records()
    guard()
