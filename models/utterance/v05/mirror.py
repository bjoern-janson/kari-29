"""Private prototype lexicons. Batch axis keeps independent communities apart."""
import numpy as np

LIMIT=24


class Mind:
    def __init__(self,n,role,d):
        self.row=np.arange(n)
        self.role=role
        self.mean=np.zeros((n,2*LIMIT,d))
        self.known=np.zeros((n,2*LIMIT),bool)
        self.minted=np.zeros(n,int)

    def store(self,word,value):
        self.known[self.row,word]=True
        self.mean[self.row,word]=value

    def say(self,x,coin):
        dist=((self.mean-x[:,None])**2).sum(-1)
        dist[~self.known]=np.inf
        word=dist.argmin(1)
        if coin:
            new=(dist.min(1)>.55)&(self.minted<LIMIT)
            word=np.where(new,self.role*LIMIT+self.minted,word)
            self.minted+=new
        return word

    def hear(self,scenes,word,guess):
        center=self.mean[self.row,word]
        best=((scenes-center[:,None])**2).sum(-1).argmin(1)
        return np.where(self.known[self.row,word],best,guess)

    def ground(self,word,scenes,target,pred,random_foil,mode):
        known=self.known[self.row,word]
        old=self.mean[self.row,word]
        x=scenes[self.row,target]
        change=.18*(x-old)
        if mode!='positive':
            foil=pred if mode=='correct' else random_foil
            contrast=x-scenes[self.row,foil]
            change+=.12*(pred!=target)[:,None]*contrast
        self.store(word,np.where(known[:,None],old+change,x))

    def remember(self,word,x):
        old=self.mean[self.row,word]
        self.store(word,np.where(self.known[self.row,word,None],old+.07*(x-old),x))
