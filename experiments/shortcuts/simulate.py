"""Bit-parallel infinite-background simulation. Store differences from exterior."""
import numpy as np

def coefficients(rule,bg):
    vals=[((rule>>(i^(7 if bg else 0)))&1)^((rule>>(7*bg))&1) for i in range(8)]
    for bit in (1,2,4):
        for i in range(8):
            if i&bit: vals[i]^=vals[i^bit]
    names=['0','r','c','(c&r)','l','(l&r)','(l&c)','(l&c&r)']
    formula='^'.join(s for v,s in zip(vals,names) if v) or '0'
    return eval('lambda l,c,r: '+formula,{'__builtins__':{}})

def samples(rule,side=1024,ticks=8192):
    update=[coefficients(rule,bg) for bg in (0,1)]
    bg=0; row=1
    buf=bytearray()
    seq=bytearray()
    for t in range(ticks):
        if t<side:
            buf.extend((row<<(side-t)).to_bytes(side//4,'little'))
        seq.append(((row>>t)&1)^bg)
        row=update[bg](row<<2,row<<1,row)
        bg=(rule>>(7*bg))&1
    plane=np.unpackbits(np.frombuffer(buf,dtype=np.uint8).reshape(side,-1),axis=1,bitorder='little')
    center=np.frombuffer(seq,dtype=np.uint8)
    background=plane[:,side]^center[:side]
    grid=(plane[:,side:]|(plane[:,side:0:-1]<<1))^(background[:,None]*3)
    return grid,center
