from pathlib import Path
import numpy as np

def generate(n):
    row=1
    buf=bytearray()
    for t in range(n):
        buf.extend((((row<<63)>>t)&((1<<128)-1)).to_bytes(16,'little'))
        row=(row<<2)^((row<<1)|row)
    return np.frombuffer(buf,dtype='<u8').reshape(-1,2)

if __name__=='__main__':
    data=generate(1<<19)
    np.save('band.npy',data)
    assert (data[:,0]>>63).astype('u1').tobytes()==Path('../witnesses/center.bin').read_bytes()
    print('center matches')
