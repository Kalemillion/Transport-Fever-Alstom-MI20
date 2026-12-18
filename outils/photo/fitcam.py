import sys,json; sys.path.insert(0,'.'); from multi import *
import numpy as np
from scipy.optimize import least_squares
def fitcam(P3,P2,guess,out=None):
    P3=np.array(P3,float); P2=np.array(P2,float)
    def mk(v): return {'C':[float(a) for a in v[:3]],'yaw':float(v[3]),'pitch':float(v[4]),'roll':float(v[5]),'f':float(v[6]),'pp':[960,540]}
    def res(v): q,_=s.project(mk(v),P3); return (q-P2).ravel()
    best=None
    for g in guess:
        r=least_squares(res,g,x_scale=[.1,.1,.1,2,2,2,50],loss='soft_l1',f_scale=15)
        e=np.abs(r.fun).mean()
        if best is None or e<best[0]: best=(e,r.x)
    e,v=best; c=mk(v); print('erreur moyenne %.1f px'%e, json.dumps({k:(np.round(x,3).tolist() if isinstance(x,list) else round(x,3)) for k,x in c.items()}))
    print(np.round(res(v).reshape(-1,2),1).tolist())
    if out: json.dump(c,open(out,'w'))
    return c
