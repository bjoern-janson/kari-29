from scan import lift
import sys
import numpy as np
from pathlib import Path
sys.path.insert(0,str(Path('../tails').resolve()))
from run import graph,components,variable

old=np.arange(2,dtype=np.int64)
for k in range(1,13):
    old,row=lift(old,k)
    adj,_=graph('01',k)
    parts=list(components(adj))
    expected=sorted(2*(i%(1<<k))+(i>>k) for part in parts for i in part)
    assert old.tolist()==expected and len(parts)==row['components']
    assert variable('01',k)
print('All recurrent states and classifications agree through width 12')
