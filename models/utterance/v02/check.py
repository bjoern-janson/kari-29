"""Audit the engine export, frozen policies and a post-hoc stranger repair."""
import json
from collections import Counter
import numpy as np
from run import world, split


def oracle():
    # Order in raw x: previous 01, current 02, 12, 01.
    # Order in raw y: previous 02, current 03, 13, 23.
    x,y=np.indices((16,16))
    def bit(v,k):
        return (v>>k)&1
    a=bit(y,0) ^ (bit(x,3)&bit(x,2)) ^ (bit(y,1)&bit(y,3))
    b=bit(x,0) ^ (bit(x,1)&bit(x,2)) ^ (bit(y,1)&bit(y,2))
    return a,b


def read(agent):
    # Decode the raw truth tables without calling the learner.
    p=np.asarray(agent['plan'])[agent['code']]
    assert sorted(agent['code'])==list(range(16))
    actions=np.stack([(p//2)%2,p//4],axis=1)
    assert np.sum(actions[:,0]!=actions[:,1])==agent['sensitive']
    return p%2,actions


def outcomes(A,B,fa=0,fb=0):
    sa,aa=A
    sb,ab=B
    return (aa[:,sb^fa]==goal_a).astype(int)+(ab[:,sa^fb].T==goal_b)


def repair(A,B):
    # Try default wiring, then reverse only A's input if exactly one action failed.
    # Use only the total number correct on a single resettable context.
    first=outcomes(A,B)[0,0]
    if first==1:
        second=outcomes(A,B,1,0)[0,0]
        fa,fb=(1,0) if second==2 else (0,1)
    else:
        fa=fb=int(first==0)
    return 1+int(first==1),outcomes(A,B,fa,fb)


if __name__=='__main__':
    goal_a,goal_b=oracle()
    table=world()
    for i in range(4):
        assert np.array_equal(table[:,:,i],(goal_a==i//2).astype(int)+(goal_b==i%2))
    rows=json.load(open('runs.json'))
    assert len(rows)==128
    good=[]
    signs=Counter()
    for i,r in enumerate(rows):
        assert r['seed']==i
        held=split(np.random.default_rng(i))
        assert np.all(held.sum(0)==4) and np.all(held.sum(1)==4)
        pair=tuple(map(read,r['agents']))
        live=outcomes(*pair)
        for mode,values in [('live',live[held]),('full',live),('invert',outcomes(*pair,1,1)[held])]:
            assert r['tests'][mode]==[np.mean(values==2),values.mean()/2]
        signs_here=tuple(a['polarity'] for a in r['agents'])
        for (send,_),g,s in zip(pair,[goal_b[:,0],goal_a[0,:]],signs_here):
            d=np.unique(send^g)
            assert s==(int(d[0]) if len(d)==1 else None)
        if np.all(live[held]==2):
            assert np.all(live==2) and None not in signs_here
            assert all(a['sensitive']==16 for a in r['agents'])
            signs[signs_here]+=1
            good.append(i)
    print('perfect pairs',len(good),'of',len(rows))
    print('polarity choices',sorted(signs.items()))
    for mode in rows[0]['tests']:
        print(mode,*np.mean([r['tests'][mode] for r in rows],axis=0))
    print('stranger',*np.mean([r['stranger'] for r in rows],axis=0))
    totals=[]
    for i,r in enumerate(rows):
        A=read(r['agents'][0])
        cross=[]
        for j,s in enumerate(rows):
            if i==j:continue
            B=read(s['agents'][1])
            base=outcomes(A,B)
            cross.append([np.mean(base==2),base.mean()/2])
            probes,fixed=repair(A,B)
            if i in good and j in good:
                assert np.all(fixed==2)
            totals.append([i in good and j in good,probes,np.all(base==2),
                           np.all(fixed==2),np.mean(fixed.ravel()[1:]==2)])
        assert np.allclose(np.mean(cross,axis=0),r['stranger'])
    t=np.array(totals)
    for label,v in [('all',t),('perfect sources',t[t[:,0]==1])]:
        print(label,len(v),'one probe',sum(v[:,1]==1),'perfect before/after',
              int(v[:,2].sum()),int(v[:,3].sum()),'other-scene accuracy',v[:,4].mean())
