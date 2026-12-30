from mirror import Mind
import numpy as np
import json

TRAIN,TEST,N=512,256,64
ROW=np.arange(N)


def inputs():
    # The scene index is a temporary pointing channel. No index is a feature.
    rng=np.random.default_rng(505)
    t=TRAIN+TEST
    raw=rng.normal(size=(t,N,4,3))
    raw/=np.linalg.norm(raw,axis=-1,keepdims=True)
    views=[]
    for _ in range(2):
        rot=np.linalg.qr(rng.normal(size=(N,3,3)))[0]
        scales=rng.uniform(.65,1.35,size=(N,3))
        v=np.einsum('tnkd,nde->tnke',raw,rot)*scales[:,None,:]
        v=np.tanh(1.3*v)+rng.normal(0,.06,size=v.shape)
        views.append(v)
    target=rng.integers(4,size=(t,2,N))
    guesses=rng.integers(4,size=target.shape)
    foils=(target+rng.integers(1,4,size=target.shape))%4
    shuffle=rng.integers(1,TEST,size=(2,N))
    broken=rng.random((t,N,4)).argsort(-1)
    return views,target,guesses,foils,shuffle,broken


def evaluate(views,target,guesses,shuffle,speakers,listeners):
    # Collect first, then shift each pair's test messages by a nonzero lag.
    stream=[]
    for t in range(TRAIN,TRAIN+TEST):
        stream.append([speakers[i].say(views[i][t,ROW,target[t,i]],False) for i in range(2)])
    stream=np.array(stream)
    hits=np.zeros((2,2,N),int)
    for k in range(TEST):
        t=k+TRAIN
        for i in range(2):
            for m,word in enumerate((stream[k,i],stream[(k+shuffle[i])%TEST,i,ROW])):
                pred=listeners[1-i].hear(views[1-i][t],word,guesses[t,i])
                hits[m,i]+=pred==target[t,i]
    return hits


def game(data,mode,fixed=False,broken=False,replay=False,inspect=False):
    views,target,guesses,foils,shuffle,perm=data
    if broken:
        views=[views[0],np.take_along_axis(views[1],perm[...,None],axis=2)]
    minds=[Mind(N,i,3) for i in range(2)]
    # Only B's incoming stream is replayed. Each shadow listener sees exactly
    # what the other shadows see, without a speaking role or private coinage.
    shadows={m:Mind(N,1,3) for m in ['positive','correct','random']} if replay else {}
    for t in range(TRAIN):
        points=[views[i][t,ROW,target[t,i]] for i in range(2)]
        talk=[not(fixed and i==0 and t>=TRAIN//2) for i in range(2)]
        words=[a.say(points[i],talk[i]) for i,a in enumerate(minds)]
        pred=[minds[1-i].hear(views[1-i][t],words[i],guesses[t,i]) for i in range(2)]
        for i,a in enumerate(minds):
            if talk[i]:
                j=1-i
                a.remember(words[i],points[i])
                a.ground(words[j],views[i][t],target[t,j],pred[j],foils[t,j],mode)
        for key,b in shadows.items():
            b.ground(words[0],views[1][t],target[t,0],pred[0],foils[t,0],key)
    if inspect:
        return minds
    hits=evaluate(views,target,guesses,shuffle,minds,minds)
    return dict(hits=hits[0].tolist(),shuffle=hits[1].tolist(),
                sizes=[m.known.sum(1).tolist() for m in minds],
                minted=[m.minted.tolist() for m in minds],
                replay={k:evaluate(views,target,guesses,shuffle,minds,[minds[0],b])[0,0].tolist()
                        for k,b in shadows.items()})


def run():
    data=inputs()
    return dict(positive=game(data,'positive',replay=True),correct=game(data,'correct'),
                random=game(data,'random'),fixed=game(data,'correct',fixed=True),
                broken=game(data,'correct',broken=True))


if __name__=='__main__':
    print(json.dumps(run(),separators=(',',':')))
