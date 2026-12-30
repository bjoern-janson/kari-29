"""One bit per contact. Program numbers encode gates and state transitions."""
import numpy as np

SIZE=1024
# A gate encodes its output at input zero in bit 0 and at one in bit 1.
def route(program, state, value, shift):
    return np.where(state, (program >> (shift+value)) & 1, value)

def learn(program, state, score):
    return (program >> (3*state+score)) & 1

def step(pa,pb,a,b,x,y,state_a,state_b,reward):
    sa=route(pa,state_a,a&1,6)
    sb=route(pb,state_b,b&1,6)
    u=(a >> (1+route(pa,state_a,sb,8)))&1
    v=(b >> (1+route(pb,state_b,sa,8)))&1
    points=reward[x,y,2*u+v]
    return points,learn(pa,state_a,points),learn(pb,state_b,points)

def search(plans, reward):
    """Precompute the four-by-four gate interactions, then test every program pair."""
    rng=np.random.default_rng(303)
    order=rng.permutation(64)
    peers=np.empty(64,int)
    peers[order]=np.roll(order,1)
    draws=rng.integers(16,size=(6,64,2))
    # Group programs by gate pair, state 0 always uses identity (binary 10).
    gate=np.arange(16)
    transitions=np.arange(64)
    scores=np.zeros((16,16,64,64),dtype=np.int16)
    for i,j in enumerate(peers):
        a=b=0
        for x,y in draws[:,i]:
            p,_,_=step(gate[:,None]<<6,gate[None,:]<<6,
                       plans[i,0,x],plans[j,1,y],x,y,1,1,reward)
            rows=np.where(a,gate[:,None,None,None],10)
            cols=np.where(b,gate[None,:,None,None],10)
            r=p[rows,cols]
            scores+=r
            a=learn(transitions[None,None,:,None],a,r).astype('uint8')
            b=learn(transitions[None,None,None,:],b,r).astype('uint8')
    scores=scores.transpose(0,2,1,3).reshape(SIZE,SIZE)
    winner=np.unravel_index(scores.argmax(),scores.shape)
    shared=int(scores.diagonal().argmax())
    return dict(programs=list(map(int,winner)),points=int(scores.max()),
                ties=int((scores==scores.max()).sum()),shared=shared,
                shared_points=int(scores[shared,shared]),possible=768)
