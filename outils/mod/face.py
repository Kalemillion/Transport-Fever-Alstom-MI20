"""MI20 front end: skin cut along the real outlines (measured on the photos), mouth, coupler, lamps.
Outlines are given for one half as (y, z); d = distance from the front of the car."""
import numpy as np
from scipy.spatial import Delaunay
import outils.mod.geo as geo
from outils.mod.specs import *
X=lambda d:LEAD/2-d
def crv(p,n=12):
    Q=np.array([p[0]]+list(p)+[p[-1]],float); o=[]
    for a,b,c,d in zip(Q,Q[1:],Q[2:],Q[3:]):
        for u in np.linspace(0,1,n,endpoint=False): o.append(.5*(2*b+(c-a)*u+(2*a-5*b+4*c-d)*u*u+(3*b-a-3*c+d)*u**3))
    return np.array(o+[Q[-1]])
# black panel (windscreen and bonnet), from the bottom centre to the top centre
PANEL_=[(0,1.645),(.35,1.647),(.62,1.665),(.80,1.715),(.91,1.80),(.985,1.95),(1.055,2.15),(1.115,2.35),(1.16,2.56),(1.195,2.80),(1.205,3.0),(1.195,3.18),(1.17,3.36),(1.115,3.5),(1.03,3.6),(.90,3.69),(.70,3.75),(.4,3.795),(0,3.82)]
WIND=[(0,2.15),(.87,2.15),(.93,2.17),(.965,2.22),(1.0,2.36),(1.045,2.6),(1.085,2.9),(1.085,2.95),(1.06,2.98),(.36,2.98),(.34,3.01),(0,3.01)]
DISP=[(0,3.09),(.93,3.09),(.95,3.105),(.95,3.13),(.91,3.34),(.885,3.365),(0,3.365)]
LAMP=[(0,3.475),(.13,3.475),(.165,3.49),(.185,3.53),(.195,3.64),(.18,3.665),(0,3.67)]
def at_d(d,z):
    a,b=0,1
    for _ in range(40):
        m=(a+b)/2
        if nd(m,z)<d: a=m
        else: b=m
    return (a*wn(z),z)
POD=[(.845,1.612),(.93,1.638),(1.04,1.69),(1.15,1.762),(1.24,1.85),(1.292,1.95),(1.290,2.015),(1.245,2.065),(1.165,2.112),(1.06,1.96),(.96,1.80),(.88,1.68),(.83,1.625),(.832,1.612),(.845,1.612)]
LENS=[(.96,1.685),(1.05,1.728),(1.14,1.797),(1.215,1.88),(1.252,1.955),(1.245,2.0),(1.20,2.045),(1.175,2.045),(1.13,1.96),(1.06,1.84),(.985,1.735),(.945,1.69),(.96,1.685)]
MOUTH=[(0,1.425),(.6,1.432),(1.0,1.45),(1.10,1.447),(1.155,1.41),(1.172,1.34),(1.168,1.2),(1.145,1.02),(1.095,.85),(1.02,.72),(.92,.65),(.8,.615),(.5,.59),(0,.582)]
HOLE=[(0,1.37),(.36,1.37),(.48,1.345),(.555,1.27),(.585,1.15),(.60,.90),(.60,.72),(.57,.66),(.5,.635),(0,.625)]
BLUE_D=[(.56,1.98),(.67,2.07),(.71,2.15),(.76,2.24),(.86,2.42),(.96,2.60),(1.05,2.78),(1.16,2.96),(1.26,3.13),(1.39,3.31),(1.54,3.49),(1.62,3.55),(1.71,3.59)]
CRES=[(0,1.515),(.5,1.525),(.72,1.552),(.86,1.596)]
# ---- flattening: y,z <-> plane coordinates in metres (p along the plan section, q along the side section)
_u=np.linspace(0,1,801); _d=np.array([nd(u,2.4) for u in _u]); _s=np.r_[0,np.cumsum(np.hypot(np.diff(_u*1.5),np.diff(_d)))]
_z=np.r_[np.linspace(.4,3.88,500),np.linspace(3.88,4.05,200)[1:]]; _w=np.array([wn(z) for z in _z]); _x=np.array([xf(z) for z in _z])
_q=np.r_[0,np.cumsum(np.sqrt(np.diff(_z)**2+np.diff(_w)**2*.3+np.diff(_x)**2))]
WZ=lambda z:np.interp(z,_z,_w)
def flatp(yz): yz=np.asarray(yz,float); return np.stack([np.interp(np.clip(yz[:,0]/WZ(yz[:,1]),0,1),_u,_s),np.interp(yz[:,1],_z,_q)],1)
def back(pq):
    u=np.interp(pq[:,0],_s,_u); z=np.interp(pq[:,1],_q,_z); w=WZ(z); d=np.array([nd(a,b) for a,b in zip(u,z)])
    return np.stack([LEAD/2-d,u*w,z],1),d
def resamp(p,h):
    p=np.asarray(p,float); l=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]; n=max(2,int(np.ceil(l[-1]/h))+1); t=np.linspace(0,l[-1],n); return np.stack([np.interp(t,l,p[:,0]),np.interp(t,l,p[:,1])],1)
def offset(p,o):
    t=np.gradient(p,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]+1e-12; return p+o*np.stack([t[:,1],-t[:,0]],1)     # o>0: to the right of the path
def smooth(p): p=np.array(p); k=np.polyfit(p[:,1],p[:,0],3); return [(float(np.polyval(k,z)),z) for z in np.linspace(3.14,3.78,8)]
def within(poly,P):
    x,y=P.T; r=np.zeros(len(P),bool); a=poly; b=np.roll(poly,-1,0)
    for (x0,y0),(x1,y1) in zip(a,b):
        if y0==y1: continue
        c=((y0>y)!=(y1>y)); r^=c&(x<(x1-x0)*(y-y0)/(y1-y0)+x0)
    return r
def close0(p): return np.vstack([p,[[0,p[-1][1]],[0,p[0][1]]]])
_cache={}
def skin(far=False):
    """triangles of the left half : list of (3 points, 3 d, region)"""
    ck=(geo.HI,far)
    if ck in _cache: return _cache[ck]
    h=.024 if geo.HI else .05; g=.11 if geo.HI else .15
    if far: h,g=.25,1.1
    f=lambda p,n=12: flatp(crv(p,4 if far else n))      # far away: coarser outlines (the game wants the far model under 256 KB)
    pan=f(PANEL_); wi,di,la=(flatp(resamp(p,.06 if far else .01)) for p in (WIND,DISP,LAMP)); pod=f(POD); len_=f(LENS); mo=f(MOUTH); ho=f(HOLE); cr=f(CRES)
    qz=lambda z:np.interp(z,_z,_q); P1=_s[-1]; Q=lambda z:float(qz(z))
    # ring: follows the panel up to z=3.1, then straight on towards the roof
    low=pan[pan[:,1]<Q(2.6)][:]; low=low[:np.argmax(low[:,1])+1]
    up=flatp([(1.207,2.82),(1.221,3.0),(1.232,3.2),(1.238,3.35),(1.235,3.48),(1.215,3.59),(1.18,3.68),(1.13,3.76),(1.08,3.81)]); up=np.vstack([up,[[P1,Q(3.905)]]])
    ri=crv(np.vstack([low[::6],up]),6); ri=ri[:]; ri[0]=low[0]
    uo=flatp([(1.275,2.82),(1.292,3.0),(1.302,3.2),(1.307,3.35),(1.303,3.47),(1.285,3.57),(1.25,3.655),(1.205,3.725),(1.16,3.77)]); uo=np.vstack([uo,[[P1,Q(3.85)]]])
    ro=crv(np.vstack([offset(low,.068)[::6],uo]),6); ro[0,0]=0
    se=offset(ro,.013); se[0,0]=0; se[-1,0]=P1
    ring=np.vstack([ri,ro[::-1]]); seam=np.vstack([ro,se[::-1]])
    bz=np.array(BLUE_D); k=np.polyfit(bz[1:,1],bz[1:,0],4); zs=np.linspace(2.0,3.575,40)
    ub=[flatp([(1.25,1.94)])[0]]+list(flatp([at_d(float(np.polyval(k,z)),z) for z in zs])); be=np.vstack([ub,[[P1,Q(3.60)]]]); inner=se[se[:,1]>Q(1.7)]
    blue=np.vstack([be,inner[::-1]])
    cres=np.vstack([cr,se[(se[:,0]<cr[-1,0])&(se[:,1]<Q(1.9))][::-1]])
    fr=offset(pan,-.075); fr=np.vstack([[[0,Q(2.01)]],[[np.interp(Q(2.01),pan[:,1][:80],pan[:,0][:80])-.075,Q(2.01)]],fr[(fr[:,1]>Q(2.03))&(fr[:,0]>0)],[[0,fr[-1,1]]]])
    hood=np.array([[0,Q(2.01)],[float(np.interp(Q(2.01),low[:,1],low[:,0])),Q(2.01)]])
    # skirt lower edge
    def ud(d,z):
        a,b=0,1
        for _ in range(40):
            m=(a+b)/2
            if nd(m,z)<d: a=m
            else: b=m
        return a
    sk=[(0,.508),(.5,.505),(.9,.497)]; sk=[tuple(v) for v in flatp(sk)]+[(np.interp(ud(d,z),_u,_s),Q(z)) for d,z in ((.52,.48),(.72,.48),(.80,.54),(.88,.68),(.97,.78),(1.1,.815),(1.4,.82))]+[(P1,Q(.82))]
    sk=crv(sk); skp=np.vstack([sk,[[P1,0],[0,0]]])
    lines=[pan,ri,ro,se,pod,len_,mo,ho,cr,be,wi,di,la,sk,fr,hood]
    lines=[resamp(l,(h if l is not se and l is not ro else .018) if geo.HI else h) for l in lines]
    O=np.vstack(lines); O[:,0]=np.clip(O[:,0],0,P1); O[O[:,0]<h*.4,0]=0; O[O[:,0]>P1-h*.4,0]=P1
    rim=np.vstack([resamp([(0,Q(.45)),(0,_q[-1])],g),resamp([(P1,Q(.8)),(P1,_q[-1])],g),resamp([(0,_q[-1]),(P1,_q[-1])],g),resamp([(0,Q(.42)),(P1,Q(.42))],g)])
    gm=None
    if geo.HI and not far:
        a_,b_=np.meshgrid(np.arange(.4,1.2,.042),np.arange(.6,1.46,.042)); gm=flatp(np.stack([a_.ravel(),b_.ravel()],1)); gm=gm[within(close0(mo),gm)]
        a_,b_=np.meshgrid(np.arange(.08,1.0,.10),[1.70,1.78,1.86,1.92,1.953,1.985]); gh=flatp(np.stack([a_.ravel(),b_.ravel()],1)); gm=np.vstack([gm,gh[within(close0(pan),gh)],flatp([(0,z) for z in (1.70,1.78,1.86,1.92,1.953,1.985)])])
    gx,gy=np.meshgrid(np.arange(g/2,P1,g),np.arange(Q(.45),_q[-1],g)); gx[::2]+=g/3; Gd=np.stack([gx.ravel(),gy.ravel()],1); Gd=Gd[Gd[:,0]<P1-g*.3]
    from scipy.spatial import cKDTree
    T=cKDTree(O); Gd=Gd[T.query(Gd)[0]>.75*h]; rim=rim[T.query(rim)[0]>.5*h]
    P=np.vstack([O,rim,Gd]+([gm[T.query(gm)[0]>.75*h]] if gm is not None else [])); P=P[np.unique(np.round(P,3),axis=0,return_index=True)[1]]
    # merge points closer than 4 mm
    t2=cKDTree(P); kill=set()
    for a,b in t2.query_pairs(.004):
        if a not in kill: kill.add(b)
    P=np.delete(P,list(kill),0); D=Delaunay(P).simplices
    C=P[D].mean(1); e1,e2=P[D[:,1]]-P[D[:,0]],P[D[:,2]]-P[D[:,0]]; ar=np.abs(e1[:,0]*e2[:,1]-e1[:,1]*e2[:,0])/2; keep=ar>1e-6
    R=np.full(len(D),'white',dtype='U6')
    R[(C[:,1]>np.interp(C[:,0],ri[:,0],ri[:,1],left=9))&(C[:,1]>Q(2.6))]='dome'
    top=np.vstack([ri[ri[:,1]>Q(2.5)],[[P1,9],[0,9],[0,Q(2.5)]]]); R[within(top,C)]='dome'
    R[within(blue,C)]='blue'; R[within(cres,C)]='blue'; R[within(seam,C)]='seam'; R[within(ring,C)&(R!='seam')]='ring'
    ip=within(close0(pan),C); R[ip]='frame'; R[ip&within(fr,C)]='black'; R[ip&(C[:,1]<Q(2.01))]='hood'
    for p,n in ((wi,'glass'),(di,'glass'),(la,'glass')): R[within(close0(p) if p[0,0]==0 else p,C)]=n
    rs=np.isin(R,['ring','seam','frame','black','hood']); R[within(pod,C)&~rs]='pod'; R[within(len_,C)&~rs]='lens'; R[within(close0(mo),C)]='cheek'; R[within(close0(ho),C)]='hole'; R[within(skp,C)]='none'
    keep&=R!='none'
    V,d=back(P); cut=(d[D].mean(1)>1.40)&(C[:,1]>Q(3.4)); R[cut&np.isin(R,['ring','seam'])]='dome'
    r=(V,d,D[keep],R[keep]); _cache[ck]=r; return r
from scipy.interpolate import PchipInterpolator
_hd=PchipInterpolator([.60,.66,.72,.78,.84,1.02,1.09,1.14,1.20,1.28,1.36,1.45],[.40,.31,.24,.20,.19,.175,.155,.16,.18,.222,.275,.345])
MO_=crv(MOUTH)
sm=lambda v: float(np.clip(v,0,1)**2*(3-2*np.clip(v,0,1)))
def cheek_d(y,z,d0):
    """moulded black cowl round the mouth: flush with the white skin at its rim, bulging forwards over the anti-climbers"""
    hd=float(_hd(min(max(z,.6),1.45)))+.15*max(0,y-.6)
    w=sm(np.hypot(MO_[:,0]-y,MO_[:,1]-z).min()/.17)*sm((y-.38)/.2)
    return d0+(hd-d0)*w
def hood_b(y,z): return .07*max(0,1-(y/.985)**2)*min(float(np.clip((z-1.645)/.30,0,1))**.8,.15+.85*float(np.clip((2.012-z)/.06,0,1)))     # the bonnet juts out below the glass
H={'ring':.014,'seam':-.004,'frame':.006,'hood':.010,'pod':.004,'lens':.0,'cheek':-.03}
COL={'ring':'white','blue':'blue','dome':'cove','seam':'black','frame':'cove','black':'smoke','hood':'smoke','pod':'black','lens':'dark','cheek':'smoke'}
def const(n):
    a,b,c,d=sw_uv(n); u,v=(a+c)/2,(b+d)/2; e=(c-a)*.1; return ((u,v),(u+e,v),(u,v+e))
def nose(M,G=None,I=None):
    V,D_,T,R=skin(G is None); W=WZ(V[:,2])
    du=1e-3; N=np.zeros_like(V)                                    # outward normals
    fn=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]); sg=np.where((fn[:,0]+fn[:,1]*.8+fn[:,2]*.3)<0,-1,1); T=np.where(sg[:,None]<0,T[:,[0,2,1]],T); fn*=sg[:,None]
    for k in range(3): np.add.at(N,T[:,k],fn)
    N[:]=0
    for i,(x,y,z) in enumerate(V):                                  # exact normals
        f=lambda y,z: nd(min(1,abs(y)/wn(z)),z); e=.004; N[i]=(1,(f(y+e,z)-f(y-e,z))/(2*e) if y>1e-6 else 0,(f(y,z+e)-f(y,z-e))/(2*e))
        if y>.985*wn(z): N[i]=(.05,1,.1) if z<3.0 else (.1,1,.6)
    N/=np.linalg.norm(N,axis=1)[:,None]
    M.fix={}
    def base(i,h,r):
        p=V[i]+N[i]*h
        if r=='cheek': p=p.copy(); p[0]=LEAD/2-cheek_d(V[i][1],V[i][2],LEAD/2-p[0])
        if r=='hood': p=p.copy(); p[0]+=hood_b(V[i][1],V[i][2])
        return p
    NR={}
    for r in ('cheek','hood'):
        f=lambda y,z:(cheek_d(y,z,nd(min(1,y/wn(z)),z)+.03) if r=='cheek' else nd(min(1,y/wn(z)),z)-hood_b(y,z))
        for i in np.unique(T[R==r]):
            _,y,z=V[i]; e=.006; n=np.array([1,(f(y+e,z)-f(abs(y-e),z))/(2*e) if y>e else 0,(f(y,z+e)-f(y,z-e))/(2*e)]); NR[r,i]=n/np.linalg.norm(n)
    for m_ in (M,G):
        if m_ is not None: m_.fix=getattr(m_,'fix',{})
    edges={}
    for t,r in zip(T,R):
        for a,b in ((0,1),(1,2),(2,0)): edges.setdefault((min(t[a],t[b]),max(t[a],t[b])),[]).append((t[a],t[b],r))
    for side in (1,-1):
        def at(i,h,r=None):
            p=base(i,h,r); q=(p[0],side*p[1],p[2])
            if D_[i]<1.55:
                for m_ in (M,G):
                    if m_ is not None: m_.fix[tuple(np.round(q,3))]=NR.get((r,i),N[i])*(1,side,1)
            return q
        for t,r in zip(T,R):
            if r=='hole': continue
            h=H.get(r,0); p=[at(i,h,r) for i in t]; gl=r=='glass' and G is not None
            if r=='white': u=[geo.suv('lead',LEAD,D_[i],max(V[i][2],.53),side) for i in t]
            elif r=='glass' and gl: c=front_uv(0,2.6); u=[c,(c[0]+.002,c[1]),(c[0],c[1]+.002)]
            else: u=const(COL.get(r,'cove'))
            q=(0,1,2) if side>0 else (0,2,1)
            (G if gl else M).tri(*(p[k] for k in q),*(u[k] for k in q))
        for (a,b),l in (edges.items() if G is not None else ()):          # steps between regions (left out far away)
            if len(l)==2 and l[0][2]!=l[1][2]:
                (i,j,r0),(_,_,r1)=l
                if 'hole' in (r0,r1): h0,h1=H['cheek'],-.14; r0,r1=(r0,r1) if r1=='hole' else (r1,r0)
                else: h0,h1=H.get(r0,0),H.get(r1,0)
                if abs(h0-h1)<1e-4: continue
                if 'hole' not in (r0,r1) and h0<h1: (i,j,_),(h0,h1),(r0,r1)=l[1],(h1,h0),(r1,r0)
                if 'hole' in (r0,r1): i,j=(l[0] if l[0][2]!='hole' else l[1])[:2]; r0='cheek'
                q=[at(i,h0,r0),at(j,h0,r0),at(j,h1,r1),at(i,h1,r1)]
                if r1=='hole': q[2:]=[(X(.5),)+tuple(q[1][1:]),(X(.5),)+tuple(q[0][1:])]
                q=q[::-1] if side>0 else q
                c=const('smoke' if 'hood' in (r0,r1) and 'ring' not in (r0,r1) else 'black' if 'ring' not in (r0,r1) else 'white'); M.tri(q[0],q[1],q[2],*c); M.tri(q[0],q[2],q[3],*c)
            elif len(l)==1 and l[0][2]!='hole' and V[a][2]<.83:          # thickness of the skirt
                i,j,r=l[0]; q=[at(i,0),at(j,0),at(j,-.05),at(i,-.05)]; q=q[::-1] if side>0 else q
                c=const('white'); M.tri(q[0],q[1],q[2],*c); M.tri(q[0],q[2],q[3],*c)
    if I is not None:
        hi,geo.HI=geo.HI,False; Vi,Di,Ti,Ri=skin(); geo.HI=hi
        for side in (1,-1):
            for q,r in zip(Ti,Ri):
                if r in('hole','glass') or Vi[q,2].min()<1.1: continue
                p=[(Vi[i][0]-.035,side*Vi[i][1]*.97,Vi[i][2]) for i in q]; n=np.cross(np.subtract(p[1],p[0]),np.subtract(p[2],p[0]))
                if n[0]+side*n[1]*.8+n[2]*.3>0: p=p[::-1]
                I.tri(*p,*const('interior' if Di[q].mean()>1.25 and Vi[q,2].mean()>2.1 else 'ifloor_d'))
    # underside and bulkhead
    M.sw([(X(JOINT),-1.38,.6),(X(JOINT),1.38,.6),(X(JOINT),1.38,.83),(X(JOINT),-1.38,.83)],'dark',(-1,0,0))
    M.box(X(1.69),X(1.02),-1.2,1.2,.62,.86,'dark'); M.sw([(X(1.1),-1.0,.56),(X(.36),-1.0,.56),(X(.36),1.0,.56),(X(1.1),1.0,.56)],'dark',(0,0,-1))
    mouth(M); roof(M)
    if G is not None: pockets(M)
    if geo.HI: details(M)
def prism(M,foot,z0,z1,nm,foot1=None,top=None):
    """solid on a horizontal polygon (d,y); foot1 = polygon of the top"""
    a=[(X(d),y,z0) for d,y in foot]; b=[(X(d),y,z1) for d,y in (foot1 or foot)]; c=np.mean(a+b,0); n=len(a)
    for i in range(n): j=(i+1)%n; M.sw([a[i],a[j],b[j],b[i]],nm,np.mean([a[i],a[j],b[i],b[j]],0)-c)
    if n==4: M.sw(b,top or nm,(0,0,1)); M.sw(a,nm,(0,0,-1))
def mouth(M):
    d0,d1=.36,1.20; y,z0,z1=.60,.635,1.37                               # recess
    M.sw([(X(d1),-y,z0),(X(d1),y,z0),(X(d1),y,z1),(X(d1),-y,z1)],'black',(1,0,0))
    for s in (1,-1): M.sw([(X(d0),s*y,z0),(X(d1),s*y,z0),(X(d1),s*y,z1),(X(d0),s*y,z1)],'black',(0,-s,0))
    M.sw([(X(d0),-y,z0),(X(d0),y,z0),(X(d1),y,z0),(X(d1),-y,z0)],'dark',(0,0,1)); M.sw([(X(d0),-y,z1),(X(d0),y,z1),(X(d1),y,z1),(X(d1),-y,z1)],'black',(0,0,-1))
    for s in (1,-1):                                                   # anti-climbers on their black housings
        ya,yb=.625,1.03
        prism(M,[(.15,s*ya),(.21,s*yb),(.32,s*yb),(.28,s*ya)],.795,1.095,'dark')
        if not geo.HI: continue
        for k in range(4):
            z=.80+k*.0755; prism(M,[(.125,s*ya),(.185,s*yb),(.28,s*yb),(.24,s*ya)],z,z+.050,'grey',[(.085,s*ya),(.145,s*yb),(.28,s*yb),(.24,s*ya)]); prism(M,[(.085,s*ya),(.145,s*yb),(.28,s*yb),(.24,s*ya)],z+.050,z+.062,'grey',None,'lightgrey')
        if s<0:                                                        # air grille, train's right-hand side only
            for r in range(5):
                pass
                for c in range(4+(r%2)):
                    a=.14+(c+(0 if r%2 else .5))*.165; b=a+.10
                    if b>.93: continue
                    q=[]; z=1.135+r*.045; w_=.030
                    cy=lambda v:ya+.02+(yb-ya-.04)*v
                    for v,dz in ((a-.012,.009),(a,0),(b,0),(b+.012,.009),(b,.018),(a,.018)):
                        y=cy(v); q.append((X(cheek_d(y,z+dz,nd(y/wn(z),z)+.03))+.004,-y,z+dz))
                    u=const('black'); c0=np.mean(q,0)
                    for i in range(6): M.poly([tuple(c0),q[i],q[(i+1)%6]],list(u),(1,0,.3))
    # coupler: shank, plate with cone and cup, electric head, lever
    if not geo.HI:
        M.box(X(1.15),X(.12),-.14,.14,.78,1.0,'dark'); M.box(X(.12),X(.03),-.25,.25,.68,1.06,'olive'); M.box(X(.55),X(.08),-.26,.26,1.08,1.24,'lightgrey'); return
    M.tube([(X(1.2),0,.90),(X(.60),0,.90)],.11,'dark',14); M.tube([(X(.62),0,.90),(X(.12),0,.90)],.16,'grey',14); M.box(X(.95),X(.75),-.28,.28,.74,1.06,'dark')
    pl=[(-.25,.74),(-.19,.68),(.19,.68),(.25,.74),(.25,1.02),(.20,1.065),(-.20,1.065),(-.25,1.02)]; xa,xb=X(.12),X(.035)
    for i in range(8):
        (a,b),(c,e)=pl[i],pl[(i+1)%8]; M.sw([(xa,a,b),(xa,c,e),(xb,c,e),(xb,a,b)],'olive',(0,(a+c)/2,(b+e)/2-.87)); geo._tri(M,(xb,a,b),(xb,c,e),(xb,0,.87),'olive',1)
        u=sw_uv('olive'); p=[(xb,0,.87),(xb,a,b),(xb,c,e)]; n=np.cross(np.subtract(p[1],p[0]),np.subtract(p[2],p[0])); p=p if n[0]>0 else [p[0],p[2],p[1]]; M.tri(*p,(u[0],u[1]),(u[2],u[1]),(u[0],u[3]))
    def disc(x,y,z,r0,x1,r1,nm,n=20):
        for i in range(n):
            a,b=2*np.pi*i/n,2*np.pi*(i+1)/n; q=[(x,y+r0*np.cos(a),z+r0*np.sin(a)),(x,y+r0*np.cos(b),z+r0*np.sin(b)),(x1,y+r1*np.cos(b),z+r1*np.sin(b)),(x1,y+r1*np.cos(a),z+r1*np.sin(a))]
            M.sw(q,nm,(1,0,0) if x1<=x and r1<=r0 else (.4,np.cos((a+b)/2),np.sin((a+b)/2)))
    # cup on the train's left, cone on its right
    disc(xb+.004,.115,.87,.112,xb+.004,.085,'grey'); disc(xb+.005,.115,.87,.085,xb+.005,.0005,'black'); disc(xb+.002,-.115,.87,.115,xb+.004,.10,'grey'); disc(xb+.004,-.115,.87,.10,xb+.055,.07,'metal'); disc(xb+.055,-.115,.87,.07,xb+.06,.0005,'lightgrey')
    M.box(xb+.0,xb+.03,.08,.15,.85,.89,'metal'); M.box(xb+.055,xb+.085,-.14,-.09,.845,.895,'dark')
    for y,z in ((-.21,1.02),(.21,1.02),(-.21,.73),(.21,.73),(0,1.02),(0,.72)): disc(xb+.006,y,z,.018,xb+.006,.0005,'metal',8)
    # electric head: a mesh of its own (elec_head), moved forward by the model when the front is coupled
    for s in (1,-1): M.box(X(.36),X(.12),*sorted((s*.27,s*.31)),1.10,1.19,'grey'); M.tube(geo.fillet([(X(.2),s*.30,1.1),(X(.25),s*.36,1.0),(X(.3),s*.30,.9),(X(.2),s*.22,.82)],.08),.012,'black',8)
    M.tube(geo.fillet([(X(.10),.02,.70),(X(.11),.02,.60),(X(.02),.02,.54),(X(-.06),.05,.49)],.05),.016,'metal',10)       # uncoupling lever
    M.box(X(.20),X(.08),-.07,.07,.60,.69,'grey')
    # train's left: red hose, valve with its yellow handle, cables ; right: black cables
    M.tube(geo.fillet([(X(.30),.20,.86),(X(.24),.27,.70),(X(.27),.40,.69),(X(.42),.49,.86),(X(.50),.48,1.02)],.12,6),.032,'hose',12)
    M.tube([(X(.50),.48,1.0),(X(.50),.48,1.12)],.026,'white',12); M.tube([(X(.47),.48,1.06),(X(.40),.48,1.06)],.02,'white',10); M.tube([(X(.49),.445,1.08),(X(.42),.435,1.19)],.011,'yellow',8)
    M.tube(geo.fillet([(X(.5),.48,1.12),(X(.55),.46,1.26),(X(.9),.3,1.28)],.1),.018,'black',8)
    for y,z in ((.35,1.0),(.39,.95),(.42,1.1)): M.tube(geo.fillet([(X(.35),y-.1,z),(X(.3),y,z-.1),(X(.5),y+.05,z-.2),(X(.9),y,z-.1)],.1),.009,'red' if y==.39 else 'black',6)
    for k in range(3): M.tube(geo.fillet([(X(.4),-.33-k*.05,1.2),(X(.32),-.36-k*.05,1.0),(X(.45),-.38-k*.05,.8),(X(.9),-.4,.75)],.12),.014,'black' if k else 'hose',8)
    for s in (1,-1):
        M.box(X(1.0),X(.62),*sorted((s*.46,s*.58)),.75,1.2,'dark')
    for s in (1,-1): M.sw([geo.nose_pt(s*a,z,.003) for a,z in ((.626,.512),(.634,.512),(.634,.588),(.626,.588))],'black',(1,0,0))    # joints of the removable part of the lip
def roof(M):
    f=lambda d0,d1,w0,w1: None
    a=[(1.58,-.38),(1.58,.38),(2.35,.42),(2.35,-.42)]; b=[(1.72,-.27),(1.72,.27),(2.12,.30),(2.12,-.30)]
    prism(M,a,3.96,4.12,'cove',b)
    P=[(y,z) for y,z in geo.PROF_S if z>=3.2]                          # front of the roof fairing, behind the nose
    for s in (1,-1):
        for (y0,z0),(y1,z1) in zip(P,P[1:]): M.sw([(X(JOINT+.002),s*y0,z0),(X(JOINT+.002),0,z0),(X(JOINT+.002),0,z1),(X(JOINT+.002),s*y1,z1)],'cove',(1,0,0))
    if geo.HI: M.lathe([(.075,4.11),(.075,4.19),(.065,4.205),(0,4.207)],(X(2.07),0),'white')
    else: M.box(X(2.12),X(2.02),-.06,.06,4.11,4.2,'white')
def pockets(M):
    """headlight and destination display: boxes set back behind the flat glass"""
    for y1,z0,z1,db,nm in ((.215,3.465,3.675,1.275,'dark'),(.965,3.075,3.38,1.20,'black')):
        a0,a1=X(xf(z0))-.004,X(xf(z1))-.004; b=X(db)
        M.sw([(b,-y1,z0),(b,y1,z0),(b,y1,z1),(b,-y1,z1)],nm,(1,0,0))
        for s in (1,-1): M.sw([(b,s*y1,z0),(a0,s*y1,z0),(a1,s*y1,z1),(b,s*y1,z1)],'dark',(0,-s,0))
        M.sw([(b,-y1,z0),(b,y1,z0),(a0,y1,z0),(a0,-y1,z0)],'dark',(0,0,1)); M.sw([(b,-y1,z1),(b,y1,z1),(a1,y1,z1),(a1,-y1,z1)],'dark',(0,0,-1))
    x=X(1.275); n=20 if geo.HI else 8
    for i in range(n):
        a,b=2*np.pi*i/n,2*np.pi*(i+1)/n; f=lambda dx,r,t:(x+dx,r*np.cos(t),3.57+r*np.sin(t))
        M.sw([f(.05,.085,a),f(.05,.085,b),f(.012,.06,b),f(.012,.06,a)],'lightgrey',(1,0,0)); M.sw([f(.0,.088,a),f(.0,.088,b),f(.05,.085,b),f(.05,.085,a)],'black',(0,np.cos(a),np.sin(a)))
        M.tri(f(.012,0,0),f(.012,.06,a),f(.012,.06,b),*const('white'))
def details(M):
    pt=lambda y,z,o=.012: geo.nose_pt(y,z,o)
    # bolts of the windscreen frame
    p=offset(flatp(crv(PANEL_)),-.034); p=p[(p[:,1]>np.interp(2.0,_z,_q))]; p=resamp(p,.27)
    V,_=back(p)
    for v in V:
        for s in (1,-1):
            o=(v[0]+.012,s*v[1],v[2]); r=.009
            for i in range(6):
                a,b=i*np.pi/3,(i+1)*np.pi/3; q=[o]+[(geo.nose_pt(o[1]+r*np.cos(t),o[2]+r*np.sin(t),0)[0]+.011,o[1]+r*np.cos(t),o[2]+r*np.sin(t)) for t in (a,b)]; M.tri(*q,*const('lightgrey'))
    # wiper, parked upright
    P0=np.array(pt(.0,2.06,.05)); T1=np.array(pt(-.53,2.56,.07))
    M.lathe([(.05,2.01),(.05,2.055),(0,2.065)],(P0[0]-.04,0),'black'); M.box(P0[0]-.06,P0[0]+.0,-.14,.08,1.99,2.035,'black')
    for dy in (0,.055): M.tube([P0+(0,dy,-.02),T1+(0,dy,0)],.011,'black',8)
    M.tube([pt(-.55,2.12,.035),pt(-.545,2.55,.045),pt(-.54,2.98,.035)],.013,'black',8); M.tube([pt(-.55,2.3,.045),pt(-.545,2.55,.07),pt(-.54,2.8,.045)],.009,'black',6); M.tube([T1,T1+(-.01,.03,0)],.025,'black',8)
    # operators' logos on the bonnet
    a,b,c,e=sw_uv('hood'); n=16
    for i in range(n):
        for j in range(6):
            y0,y1=(-.75+1.5*k/n for k in (i,i+1)); z0,z1=(1.735+.21*k/6 for k in (j,j+1)); g=lambda y,z:(a+(c-a)*(.5+y/1.5),e-(e-b)*(z-1.735)/.21)
            M.quad([pt(y,z,.0165+hood_b(abs(y),z)) for y,z in ((y0,z0),(y1,z0),(y1,z1),(y0,z1))],[g(y0,z0),g(y1,z0),g(y1,z1),g(y0,z1)],(1,0,.3))
    for s in (1,-1):                                                   # lamps, unlit
        for c in (0,1): dots(M,s,c,.008,const('lightgrey' if c==0 else 'white'))
        for d in (1.858,2.711): M.tube(geo.fillet([(X(d),s*1.49,1.23),(X(d),s*1.545,1.26),(X(d),s*1.545,2.80),(X(d),s*1.49,2.83)],.04),.018,'lightgrey',8)
        M.box(X(2.70),X(2.62),*sorted((s*.60,s*.66)),3.98,4.02,'black')
# LEDs of one lamp: 12 round ones in a 3 x 4 diamond, 9 square ones in a pyramid (bottom row: the three inner ones)
CL=[[(1.160-.0125*a+.0175*b,2.005-.032*a-.030*b) for a in range(4) for b in range(3)],
    sorted([(1.085+(c-r/2)*.027,1.862-.026*r) for r in range(4) for c in range((1,2,3,3)[r])],key=lambda p:(round(p[0],3),p[1]))]
def dots(M,s,c,off,uv,rad=None,only=None):
    for k,(y,z) in enumerate(CL[c]):
        if only is not None and k!=only: continue
        r=rad or (.0125,.0115)[c]
        ang=2*np.pi*np.arange(8)/8 if c==0 else np.radians([45,135,225,315]); r=r if c==0 else r*1.414
        p=[geo.nose_pt(s*(y+r*np.cos(a)),z+r*np.sin(a),off) for a in ang]
        for i in range(1,len(p)-1):
            t=(p[0],p[i],p[i+1]); n=np.cross(np.subtract(t[1],t[0]),np.subtract(t[2],t[0])); t=t if n[0]>0 else (t[0],t[2],t[1]); M.tri(*t,*uv)
WUV=((.75,.25),(.78,.25),(.75,.28))
def leds(k=None):                     # lit pyramid: LED no. k on both sides, from the inside to the outside (None: all)
    M=geo.Mesh()
    for s in (1,-1): dots(M,s,1,.016,WUV,.0108,k)
    return M
def lights_far(red,c=0,uv=None,top=None):
    """far away: one plain disc per lamp instead of each LED (the game wants the far model under 256 KB)"""
    M=geo.Mesh(); uv=uv or (((.25,.75),(.28,.75),(.25,.78)) if red else ((.75,.25),(.78,.25),(.75,.28)))
    if top: return lights_top(6,uv)
    ys,zs=np.array(CL[c]).T; y0,z0=ys.mean(),zs.mean(); r=max(np.ptp(ys),np.ptp(zs))/2+.012
    for s in (1,-1):
        p=[geo.nose_pt(s*(y0+r*np.cos(a)),z0+r*np.sin(a),.016) for a in np.radians(np.arange(0,360,60))]
        for i in range(1,5):
            t=(p[0],p[i],p[i+1]); n=np.cross(np.subtract(t[1],t[0]),np.subtract(t[2],t[0])); t=t if n[0]>0 else (t[0],t[2],t[1]); M.tri(*t,*uv)
    return M
def lights_top(n=16,uv=((.75,.25),(.78,.25),(.75,.28))):
    """the upper headlight, above the windscreen: a mesh of its own (yellowish light)"""
    M=geo.Mesh(); x=X(1.275)+.02; r=.058
    for i in range(n):
        a,b=i*2*np.pi/n,(i+1)*2*np.pi/n; M.tri((x,0,3.57),(x,r*np.cos(a),3.57+r*np.sin(a)),(x,r*np.cos(b),3.57+r*np.sin(b)),*uv)
    return M
def lights(red):
    M=geo.Mesh(); u0,v0,u1,v1=(.1,.6,.4,.9) if red else (.6,.1,.9,.4); uv=((.25,.75),(.28,.75),(.25,.78)) if red else ((.75,.25),(.78,.25),(.75,.28))
    for s in (1,-1):
        dots(M,s,0,.016,uv,.0118)
    return M

ELEC=.07      # travel of the electric head: back when the front is free, forward against the other's when it is coupled
def elec_head():
    """electric head of the coupler: ribbed aluminium box, in its coupled place (its face at the plate's)"""
    M=geo.Mesh(); x0,x1=X(.50),X(.06)
    M.box(x0,x1,-.27,.27,1.085,1.20,'lightgrey'); M.sw([(x1,-.27,1.20),(x1,.27,1.20),(x1-.05,.27,1.245),(x1-.05,-.27,1.245)],'lightgrey',(1,0,.8)); M.box(x0,x1-.05,-.27,.27,1.20,1.245,'lightgrey')
    for k in range(5): M.box(x0,x1+.004,-.272,.272,1.098+k*.025,1.104+k*.025,'grey')
    for y,c in ((-.12,'yellow'),(0,'blue'),(.12,'yellow')): M.sw([(x1+.006,y-.018,1.135),(x1+.006,y+.018,1.135),(x1+.006,y+.018,1.165),(x1+.006,y-.018,1.165)],c,(1,0,0))
    return M
