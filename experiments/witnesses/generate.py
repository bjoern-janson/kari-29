from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'shortcuts'))
from bound import center,lower
from simulate import samples

if __name__=='__main__':
    n=2**19
    seq=center(n)
    print('first generator done',flush=True)
    assert samples(30,ticks=n)[1].tobytes()==seq
    Path('center.bin').write_bytes(seq)
    print('matched',len(seq))
