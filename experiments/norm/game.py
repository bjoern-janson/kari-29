"""Finite-depth signaling game. Leading array axes are trial, agent, then sound."""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'models/utterance'))
from model import Agent

N, K, PRE, POST = 16, 5, 40, 48
T = PRE+POST
speaker = Agent(34)
WORDS = []
while len(WORDS)<K:
    w = speaker.fresh()
    if w not in WORDS:
        WORDS.append(w)

def soft(x):
    p = np.exp(x - x.max(axis=-1,keepdims=True))
    return p / p.sum(axis=-1,keepdims=True)

def schedule(seeds):
    # Independent random streams by seed. The two groups play locally 7/8 of rounds.
    out=[]
    for seed in seeds:
        rng=np.random.default_rng(seed)
        contacts=[]
        for t in range(T):
            perm=rng.permutation(N) if t%8==7 else np.r_[rng.permutation(N//2),N//2+rng.permutation(N//2)]
            mate=np.empty(N,int)
            mate[perm]=perm[::-1]
            contacts.append(mate)
        roles=np.tile([0,1],N//2)
        rng.shuffle(roles)
        out.append((contacts,rng.integers(2,size=(T,N)),rng.random((T,N)),roles,
                    rng.normal(0,.27,size=(N,K))))
    return tuple(np.stack(a) for a in zip(*out))

def gap(words,types):
    axes=tuple(range(1,types.ndim))
    def freq(kind):
        keep=types==kind
        return (np.eye(K)[words]*keep[...,None]).sum(axis=axes)/keep.sum(axis=axes)[...,None].clip(1)
    return freq(1)-freq(0)

def stats(words,types):
    return gap(words,types).argmax(-1)

def policy(p,bias,imitate):
    high=soft(6*p+bias)
    low=soft(-6*p+bias)
    return high, low*(1-imitate)+high*imitate

def update(base,p,bias,imitate):
    # Listener blends remembered evidence with expected next traffic.
    high,low=policy(p,bias,imitate)
    return (base[...,1,:]+4*high)/(base.sum(axis=-2)+4*(high+low))

def levels(counts,report,bias,imitate,q,deep,depth):
    private=counts
    informed=counts+report
    def posterior(c):
        return c[...,1,:]/c.sum(axis=-2)
    u=posterior(private)
    p=posterior(informed)
    yield p
    if not depth:return
    # Inner beliefs are computed first. At the outer step use the direct
    # probability q, deeper steps use deep. The unaware branch has no report.
    inner=p
    for level in range(1,depth+1):
        yield update(informed,q*inner+(1-q)*u,bias,imitate)
        if level<depth:
            inner=update(informed,deep*inner+(1-deep)*u,bias,imitate)
            u=update(private,u,bias,imitate)

def play(inputs,arm,pressure,cap=4,prior=.25,mode='once',switch=False,yoked=None):
    contacts,types,noise,roles,style=inputs
    B=len(types)
    idx=np.arange(B)[:,None]
    history=np.zeros_like(types)
    counts=np.ones((B,N,2,K))
    counts[:,:,1,0]+=3
    counts[:,:,0,1]+=3
    exposures=np.ones_like(style)
    logweights=np.zeros((cap+1,B,N))
    report=np.zeros((B,1,2,K))
    q,deep={'D':(prior,prior),'E':(1.,1.),'F':(1.,prior)}.get(arm,(0.,0.))
    depth_used=[]
    accuracy=[]
    for t in range(T):
        intensity=0 if switch and t<PRE else pressure
        if t==PRE or (mode=='refresh' and t>PRE and (t-PRE)%12==0):
            delta=gap(history[:,t-12:t],types[:,t-12:t])
            leader=delta.argmax(-1)
            if arm in 'DEF':
                # The exact gap is publicized. Its positive magnitude determines
                # how much extra evidence each learner assigns the leader.
                report.fill(0)
                report[np.arange(B),0,1,leader]=12*delta.max(-1)
                original=report.copy()
        if mode=='repeat' and t>PRE and (t-PRE)%12==0:
            report=original.copy()
        if mode=='yoked' and t>=PRE and (t-PRE)%12==0:
            # Replay the refresh arm's evidence weight, always naming the initial word.
            report.fill(0)
            report[np.arange(B),0,1,leader]=12*yoked[(t-PRE)//12]
        bias=.55*np.log(exposures)
        ps=np.stack(list(levels(counts,report,bias,.5*intensity,q,deep,cap)))
        weights=soft(logweights.transpose(1,2,0)).transpose(2,0,1)
        depth_used.append((weights*np.arange(cap+1)[:,None,None]).sum(0).mean(1))
        p=(weights[...,None]*ps).sum(0)
        high,low=policy(p,bias+style,roles[...,None]*intensity)
        probs=np.where(types[:,t,:,None]==1,high,low)
        sent=(noise[:,t,:,None]>probs.cumsum(-1)).sum(-1).clip(max=K-1)
        history[:,t]=sent
        partner=contacts[:,t]
        heard=sent[idx,partner]
        truth=types[:,t][idx,partner]
        accuracy.append(((p[idx,np.arange(N),heard]>=.5)==truth).mean(1))
        # Depths earn weight by predicting labeled partners' actual words.
        hi,lo=policy(ps,bias,.5*intensity)
        forecasts=np.where(truth[None,:,:,None]==1,hi,lo)
        likelihood=forecasts[:,idx,np.arange(N),heard]
        logweights=.94*logweights+np.log(likelihood)-.025*np.arange(cap+1)[:,None,None]
        counts=1+.9*(counts-1)
        counts[idx,np.arange(N),truth,heard]+=1
        local=np.eye(K)[sent].reshape(B,2,N//2,K).mean(2).repeat(N//2,axis=1)
        if arm=='A':traffic=np.eye(K)[heard]
        elif arm=='B':traffic=local
        else:traffic=(local+local.mean(1,keepdims=True))/2
        exposures=1+.9*(exposures-1)+traffic
        report*=.93
    return history,np.array(accuracy).T,np.array(depth_used).T

def summary(run,types,leader):
    words,acc,depth=run
    idx=np.arange(len(words))
    def window(a,b):
        return gap(words[:,a:b],types[:,a:b])[idx,leader]
    def persistent(section):
        def winner(start,end):
            d=gap(words[:,start:end,section],types[:,start:end,section])
            return np.where(d.max(-1)>=.1,d.argmax(-1),-1)
        x,y=winner(-12,-6),winner(-6,None)
        return np.where(x==y,x,-1)
    final=persistent(slice(None))
    l,r=persistent(slice(N//2)),persistent(slice(N//2,None))
    return dict(pre=window(PRE-12,PRE),first=window(PRE,PRE+1),early=window(PRE,PRE+12),
                late=window(-12,None),replaced=((final>=0)&(final!=leader)).astype(int),
                retained=(final==leader).astype(int),
                divergent=((l>=0)&(r>=0)&(l!=r)).astype(int),
                accuracy=acc[:,PRE:].mean(1),depth=depth[:,PRE:].mean(1))
