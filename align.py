"""RGB-only correction for a laterally displaced wrist camera. Wraps Brian's main.policy."""
import numpy as np
from main import policy as original

def center(im):
    dark=im.max(2)<55
    edges=[]
    tops=[]
    for a in (dark, dark[:,::-1]):
        y,x=np.where(a[195:206,76:116])
        edge=int(np.median([x[y==k].max(initial=0) for k in range(11)]))+76
        edges.append(edge)
        v=a[162:202,edge-11:edge-2]
        tops.append(int(np.argmax(v.sum(1)>3))+162)
    return int(np.rint((180-max(tops))*.49)),int(np.rint((edges[1]-edges[0])*.245))

def policy():
    p=original()
    reply=None
    while True:
        try: req=p.send(reply)
        except StopIteration:return
        reply=yield req
        if type(req)==int and req:
            y,x=center(reply)
            reply=reply[np.clip(np.arange(240)-y,0,239)[:,None],np.clip(np.arange(320)-x,0,319)]
