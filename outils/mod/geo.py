from outils.mod.specs import *
import os, sys, json
PROF_S=[(1.38,.82),(1.5,1.0),(1.5,1.15),(1.5,2.9),(1.47,3.2),(1.43,3.41),(1.28,3.72),(1.06,3.91),(.80,3.99),(0,4.05)]
PROF_D=[(1.36,.24),(1.5,.85),(1.5,1.15),(1.5,2.95),(1.46,3.2),(1.40,3.41),(1.22,3.85),(1.02,4.1),(.75,4.26),(0,4.32)]
def wz(z,P=PROF_S): return float(np.interp(z,[p[1] for p in P],[p[0] for p in P]))

HI=True      # detailed geometry (near view); False = light version seen from farther away
def fillet(path,rad,k=4):
    P=[np.array(p,float) for p in path]; o=[P[0]]
    for a,b,c in zip(P,P[1:],P[2:]):
        u,v=a-b,c-b; lu,lv=np.linalg.norm(u),np.linalg.norm(v); r=min(rad,lu*.45,lv*.45); p,q=b+u/lu*r,b+v/lv*r
        if not HI: o.append(b); continue
        o+=[(1-t)**2*p+2*t*(1-t)*b+t*t*q for t in np.linspace(0,1,min(k,3)+1)]
    return o+[P[-1]]
class Mesh:
    def __init__(s): s.t=[]; s.u=[]
    def tube(s,path,r,name,n=10):
        P=[np.array(p,float) for p in path]; n=(max(n,12) if getattr(s,'fine',False) and r>.02 else min(n,10 if r>.05 else 6 if r>.0125 else 5)) if HI else 4; R=[]; h=None
        for i in range(len(P)):
            d=P[min(i+1,len(P)-1)]-P[max(i-1,0)]; d/=np.linalg.norm(d)
            if h is None:
                h=np.cross(d,(0,1,0)); h=h if np.linalg.norm(h)>.1 else np.cross(d,(1,0,0))
            h=h-d*(h@d); h/=np.linalg.norm(h); k=np.cross(d,h); R.append([(P[i]+r*(np.cos(a)*h+np.sin(a)*k),np.cos(a)*h+np.sin(a)*k) for a in 2*np.pi*(np.arange(n)+.5)/n])
        for A,B in zip(R,R[1:]):
            for i in range(n):
                j=(i+1)%n; s.sw([A[i][0],A[j][0],B[j][0],B[i][0]],name,A[i][1]+A[j][1]+B[i][1]+B[j][1])
    def lathe(s,prof,at,names,axis='z',n=16,sg=1):
        """profile [(radius, height)] turned round the axis; heights along z (at=x,y) or y (at=x,z); sg=-1 mirrors the heights"""
        rm=max(p[0] for p in prof); n=(n if getattr(s,'fine',False) else min(n,20 if rm>.3 else 10 if rm>.06 else 6)) if HI else max(6,n//2)      # lighter: the difference shows only in close-up (fine: bogies, seen from close)
        f=(lambda r,t,h:(at[0]+r*np.cos(t),at[1]+r*np.sin(t),h)) if axis=='z' else (lambda r,t,h:(at[0]+r*np.cos(t),sg*h,at[1]+r*np.sin(t)))
        for m,((r0,h0),(r1,h1)) in enumerate(zip(prof,prof[1:])):
            nm=names if isinstance(names,str) else names[m]
            for i in range(n):
                a,b=2*np.pi*i/n,2*np.pi*(i+1)/n; c,e=np.cos((a+b)/2)*(h1-h0),np.sin((a+b)/2)*(h1-h0); q=r0-r1
                s.sw([f(r0,a,h0),f(r0,b,h0),f(r1,b,h1),f(r1,a,h1)],nm,(c,e,q) if axis=='z' else (c,sg*q,e))
    def tri(s,a,b,c,ua,ub,uc):
        n=np.cross(np.subtract(b,a),np.subtract(c,a))
        if np.linalg.norm(n)<1e-7: return
        s.t.append((a,b,c)); s.u.append((ua,ub,uc))
    def quad(s,p,u,out=None):
        """4 points; 'out' is the direction the face must look at"""
        n=np.cross(np.subtract(p[2],p[0]),np.subtract(p[3],p[1]))
        if out is not None and np.dot(n,out)<0: p=p[::-1]; u=u[::-1]
        s.tri(p[0],p[1],p[2],u[0],u[1],u[2]); s.tri(p[0],p[2],p[3],u[0],u[2],u[3])
    def sw(s,p,name,out=None):
        a,b,c,d=sw_uv(name); s.quad(p,[(a,d),(c,d),(c,b),(a,b)],out)
    def box(s,x0,x1,y0,y1,z0,z1,name,top=None):
        C=np.array([(x0+x1)/2,(y0+y1)/2,(z0+z1)/2])
        f=[[(x0,y0,z0),(x1,y0,z0),(x1,y0,z1),(x0,y0,z1)],[(x0,y1,z0),(x1,y1,z0),(x1,y1,z1),(x0,y1,z1)],
           [(x0,y0,z0),(x0,y1,z0),(x0,y1,z1),(x0,y0,z1)],[(x1,y0,z0),(x1,y1,z0),(x1,y1,z1),(x1,y0,z1)],
           [(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)],[(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0)]]
        for i,q in enumerate(f): s.sw(q,top if top and i==4 else name,np.mean(q,0)-C)
    def poly(s,p,u,out):
        n=np.cross(np.subtract(p[1],p[0]),np.subtract(p[2],p[0]))
        if np.dot(n,out)<0: p=p[::-1]; u=u[::-1]
        for i in range(1,len(p)-1): s.tri(p[0],p[i],p[i+1],u[0],u[i],u[i+1])
    def bar(s,a,b,r,name):
        a,b=np.array(a,float),np.array(b,float); d=(b-a)/np.linalg.norm(b-a)
        h=np.cross(d,(0,1,0))
        if np.linalg.norm(h)<.1: h=np.cross(d,(1,0,0))
        if HI: return s.tube([a,b],r,name,12)
        h/=np.linalg.norm(h); k=np.cross(d,h); c=[h+k,h-k,-h-k,-h+k]
        for i in range(4):
            p,q=c[i]*r,c[(i+1)%4]*r; s.sw([a+p,a+q,b+q,b+p],name,p+q)
    def cyl(s,cx,cz,y0,y1,r,name,cap=None,n=24):
        u=sw_uv(cap or name); U=((u[0]+u[2])/2,(u[1]+u[3])/2)
        for i in range(n):
            a,b=2*np.pi*i/n,2*np.pi*(i+1)/n
            p=lambda t,y:(cx+r*np.cos(t),y,cz+r*np.sin(t))
            m=(a+b)/2; s.sw([p(a,y0),p(b,y0),p(b,y1),p(a,y1)],name,(np.cos(m),0,np.sin(m)))
            for y,sg in ((y0,-1),(y1,1)):
                q=[p(a,y),p(b,y),(cx,y,cz)]
                if np.cross(np.subtract(q[1],q[0]),np.subtract(q[2],q[0]))[1]*sg<0: q=q[::-1]
                s.tri(*q,(U[0]-.005,U[1]),(U[0]+.005,U[1]),(U[0],U[1]+.005))
    def add(s,o,off=(0,0,0)):
        s.t+=[tuple(tuple(np.add(v,off)) for v in t) for t in o.t]; s.u+=o.u
    def arrays(s):
        P=np.array(s.t,float).reshape(-1,3); U=np.array(s.u,float).reshape(-1,2)
        if getattr(s,'coarse',False): U=np.round(U/.004)*.004      # far models: corners of the plain-coloured faces merge
        T=P.reshape(-1,3,3); fn=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); un=fn/np.linalg.norm(fn,axis=1)[:,None]
        key={}
        for i,p in enumerate(np.round(P,3)): key.setdefault(tuple(p),[]).append(i)
        N=np.zeros_like(P)
        for ids in key.values():
            f=np.array(ids)//3
            for i in ids: N[i]=fn[f[un[f]@un[i//3]>getattr(s,'cs',.82)]].sum(0)
        N/=np.linalg.norm(N,axis=1)[:,None]
        for k,v in getattr(s,'fix',{}).items():        # exact normals of the front end
            for i in key.get(k,()):
                if N[i]@v>.85: N[i]=v
        Uv=U.reshape(-1,3,2); e1,e2=T[:,1]-T[:,0],T[:,2]-T[:,0]; d1,d2=Uv[:,1]-Uv[:,0],Uv[:,2]-Uv[:,0]
        det=d1[:,0]*d2[:,1]-d2[:,0]*d1[:,1]; sg=np.where(det<0,-1,1.)
        tn=np.repeat((e1*d2[:,1:2]-e2*d1[:,1:2])*sg[:,None],3,0)
        tn-=N*(tn*N).sum(1)[:,None]; bad=np.linalg.norm(tn,axis=1)<1e-9
        tn[bad]=np.cross(N[bad],(.3,.5,.8)); tn/=np.linalg.norm(tn,axis=1)[:,None]
        if getattr(s,'coarse',False):      # far models: tangents shared by neighbouring faces, so the vertices merge (the game wants the far model under 256 KB)
            tn=np.round(tn*2)/2; tn-=N*(tn*N).sum(1)[:,None]; bad=np.linalg.norm(tn,axis=1)<1e-6; tn[bad]=np.cross(N[bad],(.3,.5,.8)); tn/=np.linalg.norm(tn,axis=1)[:,None]; tn=np.round(tn,2); N=np.round(N,2)
        X=np.hstack([P,N,U,tn,np.repeat(sg,3)[:,None]])
        V,I=np.unique(np.round(X,5),axis=0,return_inverse=True)
        return V.astype('<f4'),I.reshape(-1).astype('<u4')
    def save(s,path):
        """one mesh file; with s.back = another Mesh, two parts (the node then has two materials): s.back, then s"""
        ps=[m.arrays() for m in ([s.back] if getattr(s,'back',None) else [])+[s]]; V=np.vstack([v for v,_ in ps]); parts=[('position',V[:,0:3]),('normal',V[:,3:6]),('uv0',V[:,6:8]),('tangent',V[:,8:12])]
        b=b''; va=''
        for k,a in parts:
            a=np.ascontiguousarray(a)
            va+='\t\t\t%s = {\n\t\t\t\tcount = %d,\n\t\t\t\tnumComp = %d,\n\t\t\t\toffset = %d,\n\t\t\t},\n'%(k,a.nbytes,a.shape[1],len(b)); b+=a.tobytes()
        sm=''; base=0; n=0
        for v,I in ps:
            assert len(I),('empty mesh',path)      # the game crashes on an empty mesh
            I=(I+base).astype('<u4'); base+=len(v); n+=len(I)//3
            sm+='\t\t\t{\n\t\t\t\tindices = {\n'+''.join('\t\t\t\t\t%s = {\n\t\t\t\t\t\tcount = %d,\n\t\t\t\t\t\toffset = %d,\n\t\t\t\t\t},\n'%(k,I.nbytes,len(b)) for k,_ in parts)+'\t\t\t\t},\n\t\t\t},\n'; b+=I.tobytes()
        with open(path,'w',newline='\n') as f: f.write('function data()\nreturn {\n\t\tsubMeshes = {\n'+sm+'\t\t},\n\t\tvertexAttr = {\n'+va+'\t\t},\n\t}\nend\n')
        with open(path+'.blob','wb') as f: f.write(b)
        return n

# d = distance from the front end of the car, side +1 = left
def suv_end(kind,L,dm,zm):
    """double-deck cars, round a small end window: shift (in m, from the end of the car) to the same place on the strip of the short car, or None.
    The double-deck strip carries the long window of cars 2 and 6 at both ends (each side reads it from its own end): the ends that have a small window read the short car's strip, painted alike"""
    if kind!='dbl' or not 2.33<zm<3.22: return None
    for e,back in ((L-dm,True),(dm,False)):
        if (back or OPT['mid']) and .42<e<1.62: return (back,-.15 if e<1.35 else -1.25)      # window and its frame; then plain paint up to the door
    return None
def suv_at(kind,L,d,z,side,sh):
    if sh is None: return suv(kind,L,d,z,side)
    back,k=sh; return suv('sht',SHT,SHT-(L-d+k) if back else d+k,z,side)
AVANT=((.33,.33),(LONGX-.58,.44),(LONGX+.58,1.60),(DOORS['dbl'][0]-.985,DOORS['dblm'][0]-.985),(DBL+EXT,DBL))      # cars 2 and 6: place on the car -> place on the strip; the longer front platform stretches plain paint on both sides of its window
def suv(kind,L,d,z,side):
    z=max(z,.505)
    if kind=='lead': return strip_uv('leadL',d,z) if side>0 else strip_uv('leadR',L-d,z)
    if kind=='dbl': L=DBL; d=d if OPT['mid'] else float(np.interp(d,[p[0] for p in AVANT],[p[1] for p in AVANT]))      # one strip for the three double-deck cars
    return strip_uv(kind,d if side>0 else L-d,z)
GAP=.33
def prof_at(kind,d):
    if kind!='dbl': return PROF_S
    t=float(np.clip((3.2-abs(d-OPT['m']))/.25,0,1))
    return [((1-t)*a[0]+t*b[0],(1-t)*a[1]+t*b[1]) for a,b in zip(PROF_S,PROF_D)]
def rows(P,zs):
    """profile cut at heights zs -> list of (y,z,segment index)"""
    o=[]
    for r in range(len(P)-1):
        (y0,z0),(y1,z1)=P[r],P[r+1]; o.append((y0,z0,r))
        for z in sorted(zs):
            if z0+1e-4<z<z1-1e-4: t=(z-z0)/(z1-z0); o.append((y0+t*(y1-y0),z,r))
    return o+[(P[-1][0],P[-1][1],len(P)-1)]
ZRU,ZRD=3.321,3.247      # heights of the door rails, on the recess between the lintel (3.21) and the top of the leaves (3.36)
Z0C=3.17      # underside of the ceiling band of the single-level parts, the same all along the train: it hides the door rails' channel from inside
DZC=3.544-Z0C; YBC=min(1.38,.82+DZC)      # height and foot of its black panel at 45 degrees
def puv(P,u,v,k=.004):
    """small flat face inside one colour square: UV follow x and z, so the tangents agree over the whole face (scrambled UV gave facetted shading)"""
    x0=sum(p[0] for p in P)/len(P); z0=sum(p[2] for p in P)/len(P); return [(u+(p[0]-x0)*k,v-(p[2]-z0)*k) for p in P]
def inside(ws,d,z): return any(a<d<b and c<z<e for a,b,c,e in ws)
GREEN_UV=(.03,.03)      # green corner of mi20_blanc.dds: the small lights by the doors
FL,CE=1.15,3.55                 # floor / ceiling of the single-level parts
MID=2.95; LOW,DECK,TOP=.30,2.31,4.26; CLG=DECK-.06   # double-deck part: half length, lower floor, upper floor, ceiling, lower ceiling
import json
PLAN=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'amenagement.json'),encoding='utf-8'))['voitures']      # written by outils/editeur/reporter.py
OFF=.27      # a seat's origin, from the plane behind its back
def zone(kind,d): return (LOW,TOP) if kind=='dbl' and abs(d-OPT['m'])<MID else (FL,CE)
PW,PZ,PY_=.53,(3.53,3.74),1.30      # screen of the displays above the doors (photo): half width, bottom and top, face
pw=lambda kind:PW
PK=0.; PYz=lambda z:PY_      # screen face: vertical; against the sloping side it is set in at the bottom (7 cm) and stands out at the top (4 cm)
PLATE=(.675,3.505,3.81); BEZ=(.614,3.505,3.762); LEDGE=(.994,3.445,3.505)      # aluminium plate (rounded top), black bezel, rail below (side and door photos)
SA=.052                               # depth of the folds
_IN=[(0,3.32),(.86,3.32),(1.20,2.98),(1.20,1.72),(1.08,1.46),(1.06,FL+.004)]      # opening of the gangway: almost the width of the car, thin frame (photos 14, 18)
_OUT=[(0,3.52),(1.08,3.52),(1.30,3.36),(1.37,3.10),(1.37,2.0),(1.36,1.0)]
def _half(c,rad,k=2): return [tuple(p[1:]) for p in fillet([(0,*p) for p in c],rad,k)] if rad else list(c)
def _loop(c,rad=0):                             # half outline -> whole one, bottom right, over the top, to bottom left
    c=_half(c,rad); return np.array([(-y,z) for y,z in c[:0:-1]]+c)
def _norm(P,C=np.array((0,2.3))):               # unit normals of a loop, away from the opening
    n=len(P); N=[]
    for i in range(n):
        d=P[min(i+1,n-1)]-P[max(i-1,0)]; v=np.array((-d[1],d[0]))/np.hypot(*d); N.append(v)
    return [-v for v in N] if N[0]@(P[0]-C)<0 else N
def soufflet(lod,lo=-.085,hi=.085,plain=False,xc=0,lift=0):
    """one fold of the gangway bellows from x = lo to hi, its ridge at xc: round ridge over a dark valley wider than the pitch, so that the folds always overlap
    (the end folds start at the end wall of the car, lo or hi = 0, and only go outwards);
    lift: every other fold stands 3 mm proud on both skins and the floor, so that where neighbours overlap the same one always shows"""
    M=Mesh(); C=np.array((0,2.3)); bare=lod or plain
    def skin(P,sg,tx,ribs,base,two=False):
        n=len(P); u0,v0,u1,v1=sw_uv(tx); N=[sg*v for v in _norm(P)]
        for i in range(n):
            j=(i+1)%n; fl=j==0; p,q=P[i],P[j]
            if fl:
                if sg<0: b=np.array((.08*np.sign(q[0]),0)); z_=np.array((0,lift)); M.sw([(lo,*(p-b+z_)),(lo,*(q+b+z_)),(hi,*(q+b+z_)),(hi,*(p-b+z_))],'bellow',(0,0,1))      # floor plate over the whole width of the fold: no light between neighbours
                continue
            o=(N[i]+N[j])/2
            def f(x0,e0,t0,x1,e1,t1,s=1):
                k=[(x0,*(p+N[i]*e0)),(x0,*(q+N[j]*e0)),(x1,*(q+N[j]*e1)),(x1,*(p+N[i]*e1))]
                uu=lambda t:u0+(u1-u0)*t; M.quad(k,[(uu(t0),v0),(uu(t0),v1),(uu(t1),v1),(uu(t1),v0)],tuple(s*np.add((0,*o),(np.sign(x0+x1-2*xc)*abs(e1-e0)/max(abs(x1-x0),1e-3)*.5 if len(ribs) else 0,0,0))))
            f(lo,base,.02,hi,base,.04)
            if two: f(lo,base,.02,hi,base,.04,-1)
            for (x0,e0,t0),(x1,e1,t1) in zip(ribs,ribs[1:]): f(x0,base+e0,t0,x1,base+e1,t1)
    a=np.radians(np.linspace(0,180,5)); rib=lambda w,d:[] if bare else [(float(xc-w*np.cos(t)),float(d*np.sin(t)),float(np.clip(.04+.92*k/4,0,1))) for k,t in enumerate(a)]
    skin(_loop(_IN,0 if lod else .16),-1,'souf',rib(.0256,SA),-SA+.004+lift)
    skin(_loop(_OUT),1,'soufn',[] if bare else [(xc+x_,e_,t_) for x_,e_,t_ in ((-.025,0,.04),(-.010,.045,.42),(.010,.045,.58),(.025,0,.96))],lift,True)
    O=_loop(_OUT); z=O[0][1]+lift; y=abs(O[0][0])+.05      # flush with the bottom edge of the outer skin and past its ribs: no slit      # underside of the fold, from skin to skin, seen from outside below the train (else the saloon shows through)
    M.sw([(lo,-y,z),(hi,-y,z),(hi,y,z),(lo,y,z)],'black',(0,0,-1))
    return M
def sweep(M,P,N,sec,n,sx):
    """section [(x,e)] (e = away from the opening) swept along the outline P"""
    C=np.array((0,2.3)); R=[[(x,*(p+v*e)) for x,e in sec] for p,v in zip(P,N)]
    for A,B,p,q in zip(R,R[1:],P,P[1:]):
        m=C-(p+q)/2; m=m/np.linalg.norm(m)
        for k in range(len(sec)-1):
            dx,de=sec[k+1][0]-sec[k][0],sec[k+1][1]-sec[k][1]; t=sx if k<len(sec)/2-.5 else -sx
            M.sw([A[k],B[k],B[k+1],A[k+1]],n,(t*abs(de),*(m*abs(dx))))
def collar(M,I,x0,s):
    """rigid arch at the end of the car (x0; s = outwards): rounded frame inside, black sleeve outside, round the first fold"""
    o=-s; P=_loop(_IN,.16); B=_loop(_OUT); C=np.array((0,2.3)); xa,xb=x0+o*.065,x0+s*.085; Z=lambda x,p:(x,*p)
    sec=[(.065,.075),(.060,.035),(.045,.010),(.020,0),(-.058,0),(-.073,.006),(-.08,.025),(-.08,.18)] if HI else [(.065,.075),(.030,0),(-.08,0),(-.08,.18)]      # the lip stops at 8 cm and 18 cm out from the passage, under the black sleeve (8.5 cm, 20 cm): never seen from outside
    sweep(I,P,_norm(P),[(x0+o*x,e) for x,e in sec],'shell',o)
    B=B+(B-C)*(.022,.014); D=lambda p:C+(p-C)*(.90,.93)
    for i in range(len(B)-1):
        w=(B[i]+B[i+1])/2-C; M.sw([Z(x0,B[i]),Z(x0,B[i+1]),Z(xb,B[i+1]),Z(xb,B[i])],'black',(0,*w))
        M.sw([Z(xb,B[i]),Z(xb,B[i+1]),Z(xb,D(B[i+1])),Z(xb,D(B[i]))],'black',(s,0,0))
    K=np.array((1.44,3.47)); Q=[p+v*.075 for p,v in zip(P,_norm(P))]; H=[p for p in Q if p[0]>-1e-6]      # side of the frame seen from the saloon
    def rim(p):
        if p[1]<=2.3: return np.array((K[0],p[1]))
        q=p-C; return C+q*min(K[0]/q[0] if q[0]>1e-6 else 9,(K[1]-C[1])/q[1])
    for sd in (1,-1):
        w=lambda p:(xa,sd*p[0],p[1])
        for a,b in zip(H,H[1:]):
            p,q=rim(a),rim(b); I.sw([w(a),w(b),w(q),w(p)],'shell',(o,0,0))
            if p[1]>K[1]-.001 and q[0]>K[0]-.001 and q[1]<K[1]-.001: I.sw([w(p),w(q),w((q+K)/2),w(K)],'shell',(o,0,0))
def sill(I,x0,s):
    """floor of the gangway: metal strip on the saloon side, then two grey plates up to the middle of the joint"""
    o=-s; z=FL+.006; R=lambda xa,xb,y,n,dz=0: I.sw([(x0+o*xa,-y,z+dz),(x0+o*xb,-y,z+dz),(x0+o*xb,y,z+dz),(x0+o*xa,y,z+dz)],n,(0,0,1))
    R(-.30,.06,1.03,'bellow'); R(.06,.19,1.08,'steel',.002)
    if HI:
        I.sw([(x0-o*.30,-.003,z+.001),(x0+o*.06,-.003,z+.001),(x0+o*.06,.003,z+.001),(x0-o*.30,.003,z+.001)],'black',(0,0,1))
        for y in (-.72,-.36,0,.36,.72): x=x0+o*.125; I.poly([(x+.009*np.cos(t),y+.009*np.sin(t),z+.003) for t in 2*np.pi*np.arange(6)/6],[sw_uv('dark')[:2]]*3+[(sw_uv('dark')[0]+.001,sw_uv('dark')[1]+.001)]*3,(0,0,1))
def joint():
    """middle of the bellows, seen from outside: light-grey frame, and the cables drooping between the roofs"""
    M=Mesh(); P=_loop(_OUT); C=np.array((0,2.3)); h=.05; Z=lambda x,p:(x,*p); F=lambda p,e:p+np.sign(p-C)*e*np.array((1,.8))
    for i in range(len(P)-1):
        a,b=F(P[i],.06),F(P[i+1],.06); c,d=F(P[i],-.01),F(P[i+1],-.01); w=(P[i]+P[i+1])/2-C
        M.sw([Z(-h,a),Z(-h,b),Z(h,b),Z(h,a)],'bellow',(0,*w))
        for x in (-h,h): M.sw([Z(x,a),Z(x,b),Z(x,d),Z(x,c)],'bellow',(x,0,0))
    Q=_loop(_IN,.16)      # the same frame seen from inside the gangway: a light-grey ring standing out of the inner skin of the folds
    for i in range(len(Q)-1):
        a,b=F(Q[i],.01),F(Q[i+1],.01); c,d=F(Q[i],-.05),F(Q[i+1],-.05); w=(Q[i]+Q[i+1])/2-C
        M.sw([Z(-h,c),Z(-h,d),Z(h,d),Z(h,c)],'bellow',(0,*(-w)))
        for x in (-h,h): M.sw([Z(x,a),Z(x,b),Z(x,d),Z(x,c)],'bellow',(x,0,0))
    y=abs(Q[0][0])+.08; z=Q[0][1]; M.sw([(-h,-y,z),(h,-y,z),(h,y,z),(-h,y,z)],'bellow',(0,0,1))      # floor of the arch, as wide as the fold floors on either side
    a,b=F(P[0],.06),F(P[-1],.06); M.sw([(-h,*a),(h,*a),(h,*b),(-h,*b)],'black',(0,0,-1))      # its underside, from frame side to frame side
    for n,y in enumerate((-.78,-.68,-.58,.58,.68,.78)):
        z=3.66+.03*(n%3); M.tube(fillet([(-.50,y,3.90),(-.20,y,3.86),(0,y,z),(.20,y,3.86),(.50,y,3.90)],.14,3),.022,'black',6)
    return M
def body(kind,holes):
    """holes=False: one opaque mesh (far LOD); True: body, glass, interior"""
    L=L_[kind]; M=Mesh(); G=Mesh(); I=Mesh(); X=lambda d:L/2-d
    d0=JOINT if kind=='lead' else GAP; d1=L-GAP
    cuts={d0,d1}|{c+k*dwk(kind) for c in DOORS[kind] for k in (-1,1)}; zs=set()
    if kind=='dbl':
        cuts|={OPT['m']+k*v for k in (-1,1) for v in (2.95,3.2)}|(set() if OPT['mid'] else {v for v,_ in AVANT[1:4]})|{v for e in (.42,1.35,1.62) for v in ((L-e,e) if OPT['mid'] else (L-e,))}; zs|={2.33,3.22}      # boxes of suv_end
    if holes:
        if kind=='lead': cuts.add(CAB)
        for side in (1,-1):
            for a,b,c,e in wins(kind,side): cuts|={a,b}; zs|={c,e}
        cuts|={c+k*pw(kind) for c in DOORS[kind] for k in (-1,1)}; zs|=set(PZ); zs|={FL,CE,DZ1,DZL}|({LOW,TOP,DECK,CLG} if kind=='dbl' else set())
    ds=sorted(cuts); ds=[d for n,d in enumerate(ds) if n==0 or d-ds[n-1]>1e-6]
    for a,b in zip(ds,ds[1:]):
        mid=(a+b)/2; isdoor=any(abs(mid-c)<dwk(kind)-.01 for c in DOORS[kind])
        PA,PB=prof_at(kind,a),prof_at(kind,b); z0,z1=zone(kind,mid)
        cut=zs if np.allclose(PA,PB) else []; RA,RB=rows(PA,cut),rows(PB,cut)
        for side in (1,-1):
            ws=wins(kind,side)
            for (ya,za,r),(yb,zb,_),(yA,zA,_),(yB,zB,_) in zip(RA,RB,RA[1:],RB[1:]):
                zm=(za+zA)/2
                if holes and isdoor and 2<=r<=4 and zm<DZL:      # door opening up to the lintel; above it, up to the top of the leaves, a dark recess the leaves cover
                    if zm>DZ1:
                        q_=[(X(a),side*(ya-.03),za),(X(b),side*(yb-.03),zb),(X(b),side*(yB-.03),zB),(X(a),side*(yA-.03),zA)]
                        M.sw(q_,'lightgrey',(0,side,0))      # same grey as the back plate of the door rails below: one plain face in the top of the opening
                        if z0-.02<zm<z1+.02: I.sw(q_,'interior',(0,-side,0))
                        if abs(zA-DZL)<1e-4: M.sw([(X(a),side*yA,zA),(X(b),side*yB,zB),(X(b),side*(yB-.03),zB),(X(a),side*(yA-.03),zA)],'dark',(0,0,-1))
                    continue
                if holes and PZ[0]<zm<PZ[1] and any(abs(mid-c)<pw(kind) for c in DOORS[kind]): continue      # display above the door
                gl=holes and inside(ws,mid,zm)
                q=[(X(a),side*ya,za),(X(b),side*yb,zb),(X(b),side*yB,zB),(X(a),side*yA,zA)]
                out=(0,side*(zA-za),ya-yA)
                if r>=(8 if kind=='dbl' else 7): M.sw(q,'roof',out)
                elif r==6 or (kind=='dbl' and r==7): M.sw(q,'blue',out)      # light-blue band along both edges of the roof (photos from above)
                else:
                    pan=gl and kind=='dbl' and zm>3 and abs(mid-OPT['m'])<2.9      # the four coloured panels: own mesh, painted (trial) or glass (commercial)
                    if pan and HI: PANF.setdefault(kind,Mesh())
                    (PANF[kind] if pan and HI else M if pan else G if gl else M).quad(q,[suv_at(kind,L,d,z,side,suv_end(kind,L,mid,zm)) for d,z in ((a,za),(b,zb),(b,zB),(a,zA))],out)
                if holes and not gl and z0-.02<zm<z1+.02 and (kind!='lead' or mid>JOINT):
                    I.sw([(x,y-side*.03,z) for x,y,z in q],'interior',(0,-side,0))
        M.sw([(X(a),-PA[0][0],PA[0][1]),(X(b),-PB[0][0],PB[0][1]),(X(b),PB[0][0],PB[0][1]),(X(a),PA[0][0],PA[0][1])],'dark',(0,0,-1))
        if kind=='lead' and mid>JOINT:      # dark rain-strip line along the roof edge (side photo: 3.83-3.84 m)
            for side in (1,-1): M.sw([(X(a),side*(wz(3.833,PROF_S)+.003),3.833),(X(b),side*(wz(3.833,PROF_S)+.003),3.833),(X(b),side*(wz(3.841,PROF_S)+.003),3.841),(X(a),side*(wz(3.841,PROF_S)+.003),3.841)],'dark',(0,side,.4))
        if holes and isdoor:      # sills and jambs
            for side in (1,-1):
                I.sw([(X(a),side*1.36,DZ1),(X(b),side*1.36,DZ1),(X(b),side*1.43,DZ1),(X(a),side*1.43,DZ1)],'dark',(0,0,-1))
    if holes:                             # displays above the doors: raised aluminium plate with rounded top corners, black bezel, screen set 2.5 cm in, rail below
        def dloop(a_,b_,c_,e_,rs,n=6):      # (d,z) outline from the top right, anticlockwise; rs = radii of the corners TR, TL, BL, BR
            o=[]
            for (cd,cz,t0),r in zip(((b_,e_,0),(a_,e_,90),(a_,c_,180),(b_,c_,270)),rs):
                cd+=-r if t0 in (0,270) else r; cz+=-r if t0 in (0,90) else r
                o+=[(cd+r*np.cos(v),cz+r*np.sin(v)) for v in np.radians(t0+np.linspace(0,90,n))]
            return o
        def dring(Pa,Pb,ha,hb,nm,s,X):
            for i in range(len(Pa)):
                k=(i+1)%len(Pa); q=[(X(d),s*(wz(z)+h),z) for (d,z),h in ((Pa[i],ha),(Pa[k],ha),(Pb[k],hb),(Pb[i],hb))]
                if np.ptp([p[0] for p in q])+np.ptp([p[2] for p in q])>1e-7: M.sw(q,nm,(0,s,.5))
        for c in DOORS[kind]:
            scr=dloop(c-PW,c+PW,PZ[0],PZ[1],(0,0,0,0)); bez=dloop(c-BEZ[0],c+BEZ[0],BEZ[1],BEZ[2],(.06,.06,.0,.0)); pla=dloop(c-PLATE[0],c+PLATE[0],PLATE[1],PLATE[2],(.05,.05,0,0))
            for s in (1,-1):
                dring(pla,scr,.008,.008,'lightgrey',s,X); dring(bez,scr,.011,.011,'black',s,X); dring(pla,pla,0,.008,'lightgrey',s,X)
                for (qa,ra),(qb,rb) in zip(scr,scr[1:]+scr[:1]):      # black walls between the side and the vertical screen: in at the bottom, out at the top; both faces, so nothing shows through
                    if abs(qa-qb)+abs(ra-rb)<1e-7: continue
                    q_=[(X(qa),s*(wz(ra)+.011),ra),(X(qb),s*(wz(rb)+.011),rb),(X(qb),s*PYz(rb),rb),(X(qa),s*PYz(ra),ra)]; n_=np.array((X(c)-X((qa+qb)/2),0,(PZ[0]+PZ[1])/2-(ra+rb)/2))
                    M.sw(q_,'black',tuple(n_)); M.sw(q_,'black',tuple(-n_))
                M.sw([(X(c-PW),s*PYz(PZ[0]),PZ[0]),(X(c+PW),s*PYz(PZ[0]),PZ[0]),(X(c+PW),s*PYz(PZ[1]),PZ[1]),(X(c-PW),s*PYz(PZ[1]),PZ[1])],'black',(0,s,0))      # screen: the game's texts are drawn on it
                M.sw([(X(c-PW),s*(PYz(PZ[0])-.004),PZ[0]),(X(c+PW),s*(PYz(PZ[0])-.004),PZ[0]),(X(c+PW),s*(PYz(PZ[1])-.004),PZ[1]),(X(c-PW),s*(PYz(PZ[1])-.004),PZ[1])],'black',(0,-s,0))      # its back
                # closing lamp, right of the plate seen from outside: grey housing and dark lens, in relief (its lit lens is a separate node)
                for rr_,hh_,nm_ in ((.034,.006,'lightgrey'),(.024,.010,'dark')):
                    dl=c+.926 if s>0 else c-.926; xl_=X(dl); P_=[(xl_+rr_*np.cos(v),s*(wz(3.61+rr_*np.sin(v))+hh_),3.61+rr_*np.sin(v)) for v in 2*np.pi*np.arange(12)/12]
                    M.poly(P_,puv(P_,*(lambda u:((u[0]+u[2])/2,(u[1]+u[3])/2))(sw_uv(nm_))),(0,s,0))
                    for i_ in range(12):
                        a_,b_=P_[i_],P_[(i_+1)%12]; M.sw([a_,b_,(b_[0],b_[1]-s*hh_,b_[2]),(a_[0],a_[1]-s*hh_,a_[2])],nm_,(a_[0]+b_[0]-2*xl_,0,a_[2]+b_[2]-7.22))
                ld=[(c-LEDGE[0],LEDGE[1]),(c+LEDGE[0],LEDGE[1]),(c+LEDGE[0],LEDGE[2]),(c-LEDGE[0],LEDGE[2])]      # rail: front, top, bottom, ends
                M.sw([(X(dd_),s*(wz(zz_)+.02),zz_) for dd_,zz_ in ld],'lightgrey',(0,s,0))
                for zz_,o in ((LEDGE[1],-1),(LEDGE[2],1)): M.sw([(X(c-LEDGE[0]),s*wz(zz_),zz_),(X(c+LEDGE[0]),s*wz(zz_),zz_),(X(c+LEDGE[0]),s*(wz(zz_)+.02),zz_),(X(c-LEDGE[0]),s*(wz(zz_)+.02),zz_)],'lightgrey',(0,0,o))
                for dd_,o in ((c-LEDGE[0],-1),(c+LEDGE[0],1)): M.sw([(X(dd_),s*wz(LEDGE[1]),LEDGE[1]),(X(dd_),s*(wz(LEDGE[1])+.02),LEDGE[1]),(X(dd_),s*(wz(LEDGE[2])+.02),LEDGE[2]),(X(dd_),s*wz(LEDGE[2]),LEDGE[2])],'lightgrey',(X(dd_)-X(c),0,0))
    if holes:
        for side in (1,-1):
            for w in wins(kind,side):
                if HI and (kind!='lead' or w[0]>CAB): frame(M,lambda z:wz(z,prof_at(kind,(w[0]+w[1])/2)),X,side,w)
                P=prof_at(kind,(w[0]+w[1])/2); lining(I,G,lambda z:wz(z,P)-.036,X,side,w,.12 if w[1]-w[0]>.4 else .05)
    for d,s in ([(d1,-1)] if kind=='lead' else [(d0,1),(d1,-1)]):
        x0,x1=sorted((X(d),s*L/2)); nf=10 if HI and holes else 4; w=(x1-x0)/nf
        if not holes:
            wall(M,X(d),s,PROF_S,.82,4.05,'dark')
            for i in range(4):
                g=0 if i%2 else .05; M.box(x0+i*w,x0+(i+1)*w,-.98+g,.98-g,1.02+g,3.45-g,'dark')
            continue
        wall(M,X(d),s,PROF_S,.82,4.05,'dark',[(-GW,GW,FL,GH)])
        collar(M,I,X(d),s); sill(I,X(d),s)     # the bellows are separate vehicles: soufflet()
    if holes and kind=='lead':      # upright handrails on both sides of the driver's doors, outside (side photo)
        for s in (1,-1):
            for d in (1.858,2.711):
                P=[(X(d),s*1.495,1.34),(X(d),s*1.555,1.34),(X(d),s*1.555,2.78),(X(d),s*1.495,2.78)]
                M.tube(fillet(P,.04,3),.016,'metal',8) if HI else M.bar(P[1],P[2],.016,'metal')
    if not holes: return M
    if holes and kind=='dbl':             # the four coloured panels of the upper deck are stickers: opaque seen from inside too (own mesh: trial livery only)
        PANELS[kind]=Pm=Mesh()
        for x in (-2.2,-.73,.73,2.2):
            x+=L/2-OPT['m']
            for s in (1,-1):
                zz=(2.95,3.41,3.90); yy=[s*(wz(z,PROF_D)-.036) for z in zz]
                for k in range(2): Pm.sw([(x-.66,yy[k],zz[k]),(x+.66,yy[k],zz[k]),(x+.66,yy[k+1],zz[k+1]),(x-.66,yy[k+1],zz[k+1])],'interior',(0,-s,0))
    if holes:      # door rails (video): two horizontal rails in the top of each opening, in front of a cover; hidden by the leaves when closed
        yw=wz(DZ1)
        for c in DOORS[kind]:      # fixed members of the drawer slides, on the grey recess over the lintel, over the length of both leaves' travel; the left one (seen from outside) over the right one
            for s in (1,-1):
                for e_ in (-1,1):
                    zr_=ZRU if e_==-s else ZRD; yr_=wz(zr_)-.03
                    M.box(*sorted((X(c-2*DW),X(c+2*DW))),*sorted((s*(yr_-.004),s*(yr_+.008))),zr_-.018,zr_+.018,'metal')
                ya_,yb2=s*(wz(Z0C)-.03),s*(wz(DZ1)-.03)      # the back plate of the rails (grey recess) goes on down to the ceiling band: no gap left under the lintel
                M.sw([(X(c-DW),ya_,Z0C),(X(c+DW),ya_,Z0C),(X(c+DW),yb2,DZ1),(X(c-DW),yb2,DZ1)],'lightgrey',(0,s,0))
    E=Mesh(); SC=Mesh(); I.G=G; fit=interior(kind,I,E,SC,X,d0,d1); return M,G,I,E,SC,fit
CAB=3.35; CFL=FL      # cab floor level with the saloon: no step
def lining(M,G,yy,X,side,w,r,ring='white',gw=.05,mg=.085):
    """window seen from inside: black gasket with rounded corners, raised moulding, pane; yy(z) = inner wall"""
    a,b,c,e=w
    def loop(m,r,k):
        o=[]
        for cd,cz,t0 in ((b+m-r,e+m-r,0),(a-m+r,e+m-r,90),(a-m+r,c-m+r,180),(b+m-r,c-m+r,270)):
            for t in np.radians(t0+np.linspace(0,90,5 if HI else 4)): d,z=cd+r*np.cos(t),cz+r*np.sin(t); o.append((X(d),side*(yy(z)-k),z))
        return o
    A,B,C,Q=loop(mg,r+mg-.025,0),loop(gw,r+gw,.02),loop(0,r,.02),loop(0,r,.002)      # gw = width of the black gasket, mg = width of the moulding
    for P,R,nm in ((A,B,ring),(B,C,'black'),(C,Q,'black')):
        for i in range(len(P)):
            k=(i+1)%len(P)
            if nm=='flat': ul=sw_uv('lightgrey'); M.quad([P[i],P[k],R[k],R[i]],[(ul[0]+.002,ul[1]+.002)]*4,(0,-side,0))
            else: M.sw([P[i],P[k],R[k],R[i]],nm,(0,-side,0) if P is not C else None)
    u=sw_uv('pane'); U=lambda p:(u[0]+(u[2]-u[0])*.25,u[1]+(u[3]-u[1])*.5+(p[2]-c)*1e-3+(p[0]%1)*1e-3)
    G.poly(Q,[(U(p)[0]+(p[0]%7)*1e-3,U(p)[1]) for p in Q],(0,-side,0))
GW,GH=1.30,3.42         # hole of the end walls for the gangway: half width, top (the collar covers the edge)
def wall(M,x,o,P,z0,z1,n,holes=()):
    """cross-section wall at x facing o, with openings (y0,y1,z0,z1)"""
    R=[p for p in rows(P,{z0,z1}|{v for h in holes for v in h[2:]}) if z0-1e-6<=p[1]<=z1+1e-6]
    for (y0,za,_),(y1,zb,_) in zip(R,R[1:]):
        zm=(za+zb)/2; c=sorted(h[:2] for h in holes if h[2]<zm<h[3]); e=[None]+[v for h in c for v in h]+[None]
        for l,k in zip(e[::2],e[1::2]):
            L=lambda y,v,sg: sg*y if v is None else v
            M.sw([(x,L(y0,l,-1),za),(x,L(y0,k,1),za),(x,L(y1,k,1),zb),(x,L(y1,l,-1),zb)],n,(o,0,0))
def frame(M,yy,X,side,w):
    """raised light-grey frame round a window, outside"""
    a,b,c,e=w; C0=np.array((X((a+b)/2),side*yy((c+e)/2),(c+e)/2))
    def loop(m,r,k):
        o=[]
        for cd,cz,t0 in ((b+m-r,e+m-r,0),(a-m+r,e+m-r,90),(a-m+r,c-m+r,180),(b+m-r,c-m+r,270)):
            for t in np.radians(t0+np.linspace(0,90,5)): d,z=cd+r*np.cos(t),cz+r*np.sin(t); o.append((X(d),side*(yy(z)+k),z))
        return o
    A,B,C,Q=loop(.085,.18,.0),loop(.07,.17,.014),loop(.012,.13,.014),loop(0,.12,.002)
    for P,R,nm,k in ((A,B,'shell',None),(B,C,'shell',(0,side,0)),(C,Q,'black',(0,side,0))):
        for i in range(len(P)):
            j=(i+1)%len(P); p=[P[i],P[j],R[j],R[i]]
            M.sw(p,nm,k or tuple((np.mean(p,0)-C0)*(1,0,1)+(0,side*.3,0)))
_SP={}
def seat_proto(col):
    """padded seat with side bolsters and a plastic shell, in seat coordinates (forward, left, up)"""
    if col in _SP: return _SP[col]
    C=np.array([(.205,.425),(.19,.447),(.10,.452),(-.03,.438),(-.105,.447),(-.145,.51),(-.160,.63),(-.180,.83),(-.202,1.0),(-.216,1.09),(-.222,1.125)])
    q=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]; q/=q[-1]; cs=CubicSpline(q,C)
    ts=np.array([0,.02,.06,.13,.27,.36,.44,.60,.74,.83,.90,.95,.982,1]); base=PchipInterpolator([0,.15,.33,.42,.6,.8,1],[.214,.216,.212,.205,.222,.224,.224])
    def hw(t):                             # rounded front corners, arched top
        h=float(base(t))
        if t<.10: h-=.085*(1-np.sqrt(1-((.10-t)/.10)**2))
        if t>.72: h*=max(.02,1-((t-.72)/.28)**2.5)**(1/2.5)
        return h
    sg=np.array([-1,-.55,.55,1]); nf=len(sg); R=[]
    for t in ts:
        c=cs(t); d=cs(t,1); d/=np.linalg.norm(d); n=np.array([d[1],-d[0]]); n=n if n@(1,1)>0 else -n; h=hw(t); P=lambda s,o:(c[0]+n[0]*o,s,c[1]+n[1]*o)
        pad=.012 if .03<t<.97 else 0
        bo=float(np.clip(min(t/.10,(1-t)/.30),0,1)); bo=bo*bo*(3-2*bo)      # bolsters fade at both ends
        fr=[P(v*max(h-.016,.02),pad*(1-abs(v)**6)+.024*bo*abs(v)**3) for v in sg]; bk=[P(v*h*.74,-.044) for v in (1,-1)]
        R.append(fr+[P(h,.022*bo),P(h,-.024)]+bk+[P(-h,-.024),P(-h,.022*bo)])
    M=Mesh(); n=len(R[0])
    for i in range(len(ts)-1):
        for j in range(n):
            k=(j+1)%n; p=[R[i][j],R[i][k],R[i+1][k],R[i+1][j]]
            if j<nf-1 and 0<i<len(ts)-2: u=[fab_uv(col,sg[j],ts[i]),fab_uv(col,sg[k],ts[i]),fab_uv(col,sg[k],ts[i+1]),fab_uv(col,sg[j],ts[i+1])]
            elif j==nf+2 and .4<ts[i] and ts[i+1]<.96: sb={nf+2:.74,nf+3:-.74}; u=[fab_uv(col,-sb[q_],ts[w_]) for q_,w_ in ((j,i),(k,i),(k,i+1),(j,i+1))]   # fabric on the upper part of the back
            else: u=[shell_uv(.1+.05*j,.1+ts[i]*.5),shell_uv(.15+.05*j,.1+ts[i]*.5),shell_uv(.15+.05*j,.1+ts[i+1]*.5),shell_uv(.1+.05*j,.1+ts[i+1]*.5)]
            M.quad(p,u)
    for i,o in ((0,(1,0,-.3)),(-1,(-.3,0,1))): M.poly(R[i],[shell_uv(.1+p[1],.1+p[2]*.3) for p in R[i]],o)
    # every side face must look outwards: compare with the first fabric face, which looks up
    a,b,c=M.t[2*(2*n+2)]; 
    if np.cross(np.subtract(b,a),np.subtract(c,a))[2]<0:
        k=2*n*(len(ts)-1)
        M.t[:k]=[(x,z,y) for x,y,z in M.t[:k]]; M.u[:k]=[(x,z,y) for x,y,z in M.u[:k]]
    _SP[col]=(M.t,M.u); return _SP[col]
def interior(kind,I,E,SC,X,d0,d1):
    """fittings after the photos; returns seats, standing places, dynamic labels and counts"""
    I.PAGES=[]; E.L=Mesh(); I.Q=Mesh(); I.FA=Mesh(); I.FB=Mesh()      # seats, light floor, dark floor
    S=[]; ST=[]; LB=[]; N={k:0 for k in ('assis','prioritaires','ufr','long','court','savoir')}
    OUT=(S,ST,LB,N)
    def rect(a,b,y0,y1,z,o,n):
        if HI and n in ('ifloor','ifloor_m','ifloor_d'):   # tiled floor covering, 1 m per tile
            q=[(X(a),y0,z),(X(b),y0,z),(X(b),y1,z),(X(a),y1,z)]; (I.FA if n=='ifloor' else I.FB).quad(q,[(x,-y) for x,y,_ in q],(0,0,o)); return
        I.sw([(X(a),y0,z),(X(b),y0,z),(X(b),y1,z),(X(a),y1,z)],n,(0,0,o))
    def slab(a,b,w,z,o,n): rect(a,b,-w,w,z,o,n)
    def wl(d,o,P,z0,z1,n='interior',h=()): wall(I,X(d),o,P,z0,z1,n,h)
    def led(a,b,z,y=.62,w=.095,loop=''):
        """ceiling light band, tilted towards the aisle, in a light frame; loop: ends ('a', 'b') where it turns across the car"""
        r=.16; arc=np.radians(np.linspace(0,90,6 if HI else 3))
        P=[(a,y,0,1),(b,y,0,1)]                # d, y of the inner edge, outward direction
        if 'b' in loop: P=P[:1]+[(b-w-r+r*np.sin(t),y-r+r*np.cos(t),np.sin(t),np.cos(t)) for t in arc]+[(b-w,0,1,0)]
        if 'a' in loop: P=[(a+w,0,-1,0)]+[(a+w+r-r*np.sin(t),y-r+r*np.cos(t),-np.sin(t),np.cos(t)) for t in arc[::-1]]+P[1:]
        uv=[(.75,.25),(.751,.25),(.751,.251),(.75,.251)]
        for s in (1,-1):
            q=lambda p,e,h:(X(p[0]+p[2]*e),s*(p[1]+p[3]*e),z-h)
            for p0,p1 in zip(P,P[1:]):
                nx,ny=-(p0[2]+p1[2])/2,s*(p0[3]+p1[3])/2
                E.L.quad([q(p0,w,.052),q(p1,w,.052),q(p1,0,.006),q(p0,0,.006)],uv,(-nx,-ny,-1))
                ug_=sw_uv('lightgrey'); I.quad([q(p0,w,.049),q(p1,w,.049),q(p1,0,.003),q(p0,0,.003)],[(ug_[0]+.002,ug_[1]+.002)]*4,(-nx,-ny,-1))      # the band switched off
                I.sw([q(p0,w+.022,0),q(p1,w+.022,0),q(p1,w,.056),q(p0,w,.056)],'ceil',(nx,ny,-.5))
            for p,o,k in ((P[0],1,'a'),(P[-1],-1,'b')):
                if k not in loop: u=sw_uv('ceil'); I.poly([q(p,w+.022,0),q(p,w,.056),q(p,0,0)],[u[:2],(u[2],u[1]),u[2:]],(o,0,0))
    # no font on the labels: the game supports only its own Lato and Noto there, any other font can crash it (wiki, resource type mdl, labelList)
    def label(o,ex,ey,w,h,sc=.005,e=.012,**kw):    # NEXT_STOP text, o = bottom-left corner, ex / ey = reading and upward directions
        n=np.cross(ex,ey); o=np.add(o,n*e)
        LB.append({'type':'NEXT_STOP','fitting':'SCALE','alignment':'CENTER',**kw,'size':[w/sc,h/sc],'transf':[float(v) for a in (ex,ey,n) for v in (*np.multiply(a,sc),0)]+[float(v) for v in o]+[1]})
    def bezel(o,ex,ey,W,H,w=.012,h=.015):      # raised black edge of a screen
        n=np.cross(ex,ey); P=lambda x,y,z:tuple(o+ex*x+ey*y+n*z)
        for x0,x1,y0,y1,q in ((-w,W+w,-w,0,ey),(-w,W+w,H,H+w,-ey),(-w,0,0,H,ex),(W,W+w,0,H,-ex)):
            I.sw([P(x0,y0,h),P(x1,y0,h),P(x1,y1,h),P(x0,y1,h)],'black',n)
            a,b=((P(0,0,0),P(W,0,0)) if y1==0 else (P(0,H,0),P(W,H,0)) if y0==H else (P(0,0,0),P(0,H,0)) if x1==0 else (P(W,0,0),P(W,H,0))); up=lambda p:tuple(np.add(p,n*h)); I.sw([a,b,up(b),up(a)],'black',q)
            a,b=((P(-w,-w,0),P(W+w,-w,0)) if y1==0 else (P(-w,H+w,0),P(W+w,H+w,0)) if y0==H else (P(-w,-w,0),P(-w,H+w,0)) if x1==0 else (P(W+w,-w,0),P(W+w,H+w,0))); dn=lambda p:tuple(np.subtract(p,n*.01)); I.sw([dn(a),dn(b),up(b),up(a)],'black',-q)
    def cove(a,b,y0,z0,y1,z1,ds=(),kd='court',rib=0,ang=None,mods=None):
        """side of the ceiling: light panel with the fine lights, then a black band with the screens (rib: ribbed edge)
        mods: limits of the modules of the side (slits in the middle of the piers): one light panel each, its three lines in its middle"""
        hw={'court':.42 if kind=='dbl' else .35,'long':dwk(kind)}[kd]; TS=.36; TE=1-rib
        if ang is None: pt=lambda s,t,e=.0:(s*(y0+(y1-y0)*t-e),z0+(z1-z0)*t-e)
        else:
            yB=min(y0-.05,y1+(z1-z0)/np.tan(np.radians(ang))); Ls=np.hypot(yB-y1,z1-z0); nB=((-(z1-z0))/Ls,-(yB-y1)/Ls)     # normal of the black panel, towards the room
            def pt(s,t,e=.0):
                if t<=TS: u=t/TS; return (s*(y0+(yB-y0)*u),z0-e)                     # white panel, horizontal, facing the floor
                u=(t-TS)/(1-TS); return (s*(yB+(y1-yB)*u+nB[0]*e),z0+(z1-z0)*u+nB[1]*e)
        for s in (1,-1):
            def band(da,db,t0,t1,nm,e=0):
                for t0_,t1_ in (((t0,TS),(TS,t1)) if ang is not None and t0<TS<t1 else ((t0,t1),)):
                    (ya,za),(yb,zb)=pt(s,t0_,e),pt(s,t1_,e); I.sw([(X(da),ya,za),(X(db),ya,za),(X(db),yb,zb),(X(da),yb,zb)],nm,(0,-s,-1))
            if a!=b:
                band(a,b,0,TS,'ceil'); band(a,b,TS,TE,'cove'); cs=[c for c in DOORS[kind] if a<c<b] if rib else []
                if rib: 
                    band(a,b,TE,1,'white')         # ventilation: five slots in a white strip, between the black panel and the ceiling
                    if HI:
                        n=max(1,round((b-a)/1.3)); w=(b-a)/n
                        for j in range(n):
                            for i in range(5): band(a+j*w+.035,a+(j+1)*w-.035,TE+rib*(i+.45)/5.4,TE+rib*(i+.80)/5.4,'grey',.003)
            if b-a>1:
                e_=[a]+[v for c in cs for v in (c-dwk(kind)-.12,c+dwk(kind)+.12)]+[b]
                for v in e_[1:-1]: band(v-.004,v+.004,0,TE,'grey',.003)                  # joints of the panels on either side of the doors
                for a_,b_ in zip(e_[::2],e_[1::2]):
                    if b_-a_<.5: continue
                    k=max(1,round((b_-a_)/1.45)); w=(b_-a_)/k; PN_=[(a_+i*w,a_+(i+1)*w,a_+(i+.5)*w,w) for i in range(k)]
                    if mods: PN_=[(max(p,a_),min(q,b_),(p+q)/2,q-p) for p,q in zip(mods,mods[1:])]      # module limits: the slits in the middle of the piers
                    for i,(p0_,p1_,c_,w) in enumerate(PN_):
                        if HI and i: band(p0_-.004,p0_+.004,0,TS,'grey',.003)           # joint between panels
                        for t,e0,e1 in ((.17,-.52,.20),(.10,-.16,.36),(.24,.06,.48)):       # three staggered lines, mirrored on the other side
                            if s<0: e0,e1=-e1,-e0
                            (ya,za),(yb,zb)=pt(s,t-.011,.004),pt(s,t+.011,.004); xa,xb=X(c_+e0*min(w,1.45)/1.45),X(c_+e1*min(w,1.45)/1.45)
                            E.quad([(xa,ya,za),(xb,ya,za),(xb,yb,zb),(xa,yb,zb)],[(.75,.25),(.751,.25),(.751,.251),(.75,.251)],(0,-s,-1))
                            (ya,za),(yb,zb)=pt(s,t-.011,.002),pt(s,t+.011,.002); ug_=sw_uv('lightgrey'); I.quad([(xa,ya,za),(xb,ya,za),(xb,yb,zb),(xa,yb,zb)],[(ug_[0]+.002,ug_[1]+.002)]*4,(0,-s,-1))
            if HI and kd=='long':                # above the doors: loudspeakers, lens, dome of the warning light (its red light is a separate node)
                for d in ds:
                    def spot(dx,t,rx,rt,nm,e,n=10):
                        u=sw_uv(nm); y_,z_=pt(s,t,e); P_=[(X(d+dx)+rx*np.cos(v),y_-s*rt*np.sin(v),z_) for v in 2*np.pi*np.arange(n)/n]; I.poly(P_,puv(P_,(u[0]+u[2])/2,(u[1]+u[3])/2),(0,0,-1))      # flat in the white panel, facing the floor
                    spot(.06,.19,.030,.030,'lightgrey',.004); spot(.06,.19,.024,.024,'metal',.008)
                    band(d-dwk(kind)+.10,d+dwk(kind)-.10,.035,.055,'lightgrey',.003)
            for d in ds:
                if isinstance(d,tuple):
                    if d[1]!=s: continue
                    d=d[0]
                t0_,t1_=(TS+.05,TE-.04) if kd=='long' else (TS+.05,TE-.05); (ya,za),(yb,zb)=pt(s,t0_,.008),pt(s,t1_,.008); xl,xr=X(d)-s*hw,X(d)+s*hw; H=float(np.hypot(yb-ya,zb-za))
                N[kd]+=1
                if kd=='long': SC.sw([(xl,ya,za),(xr,ya,za),(xr,yb,zb),(xl,yb,zb)],'p_long',(0,-s,-1))
                ex=np.array((s,0.,0)); ey=np.array((0,yb-ya,zb-za))/H; o=np.array((xl,ya,za))
                if kd=='long':
                    at=lambda px,py:o+ex*px/1040*2*hw+ey*H*(300-py)/300; mm=2*hw/1040
                    bezel(o,ex,ey,2*hw,H,.016,.012)
                else: SC.sw([(xl,ya,za),(xr,ya,za),(xr,yb,zb),(xl,yb,zb)],'p_bienv',(0,-s,-1)); bezel(o,ex,ey,2*hw,H)
    def gangway(d,o):                  # on the frame of the gangway: light strip, dark hand rail standing on the slope, base next to the first seat
        x=X(d)-o*.03; u=sw_uv('black'); flat_=lambda n:[(u[0]+.0005*(i%3),u[1]+.0005*(i%2)) for i in range(n)]
        for s in (1,-1):
            def pill(hw,e,z0,z1,c): a=np.radians(np.linspace(0,180,7 if HI else 3)); return [(c+hw*np.cos(t),s*(1.20-e),z1+hw*np.sin(t)) for t in a]+[(c-hw*np.cos(t),s*(1.20-e),z0-hw*np.sin(t)) for t in a]
            c=x-o*.004; b=sw_uv('grey'); q=pill(.021,.003,2.03,2.86,c); I.poly(q,puv(q,(b[0]+b[2])/2,(b[1]+b[3])/2),(0,-s,0))
            q=pill(.012,.006,2.03,2.86,c); E.poly(q,puv(q,.7505,.2505),(0,-s,0))
            xb=x-o*.056; yb=s*1.125; bar=(lambda z0,z1,r:I.tube([(xb,yb,z0),(xb,yb,z1)],r,'black',10)) if HI else (lambda z0,z1,r:I.bar((xb,yb,z0),(xb,yb,z1),r,'black'))
            S_=[(.07,1.44),(.07,.805),(.24,.805),(.27,.815),(.28,.845),(.28,1.44)] if HI else [(.07,1.44),(.07,.805),(.28,.805),(.28,1.44)]
            S_=[(x+o*p,s*y) for p,y in S_]; m=np.mean(S_,0); zt=FL+.37
            for (xa,ya),(xc,yc) in zip(S_,S_[1:]):
                for z0,z1,n in ((FL,FL+.06,'dark'),(FL+.06,FL+.064,'black'),(FL+.064,zt,'shell')): I.sw([(xa,ya,z0),(xc,yc,z0),(xc,yc,z1),(xa,ya,z1)],n,((xa+xc)/2-m[0],(ya+yc)/2-m[1],0))
            I.poly([(a,c_,zt) for a,c_ in S_],[(sw_uv('shell')[0]+.01+.002*i,sw_uv('shell')[1]+.01+.002*(i%2)) for i in range(len(S_))],(0,0,1))
    def ecran(xx,y,o,i):               # black pillar carrying on the black band of the ceiling down the wall: alarm, RER B screen
        s=1 if y>0 else -1; y=abs(y); R=lambda x,yy,z:(x,s*yy,z); u=sw_uv('cove'); hw,r,z0,z1=.16,.06,1.62,Z0C-.01
        P=[(y+hw-r+r*np.cos(t),z0+r+r*np.sin(t)) for t in np.radians((0,-30,-60,-90))]+[(y-hw+r-r*np.sin(t),z0+r-r*np.cos(t)) for t in np.radians((0,30,60,90))]+[(y-hw,z1),(y+hw,z1)]
        I.poly([R(xx,a,b) for a,b in P],[(u[0]+(u[2]-u[0])*(a-y+hw)/.33,u[1]+(u[3]-u[1])*(b-z0)/1.6) for a,b in P],(o,0,0))
        A,B=(YBC-.02,Z0C+.02),(YBC+(.82-YBC)*.7,Z0C+DZC*.7)       # edges of the black band
        for e0,e1,q0,q1 in ((y+hw,y-hw,A,B),): I.sw([R(xx,e0,z1),R(xx,e1,z1),R(xx+o*.20,q1[0]-.004,q1[1]-.004),R(xx+o*.20,q0[0]-.004,q0[1]-.004)],'cove',(o,-s*.5,-1))
        for e,q,n in ((y-hw,B,-1),(y+hw,A,1)): I.poly([R(xx,e,z1),R(xx+o*.20,q[0]-.004,q[1]-.004),R(xx,q[0],q[1]+.02)],[u[:2],(u[2],u[1]),u[2:]],(0,s*n,0))
        x2=xx+o*.006; yl,yr=s*y-o*.13,s*y+o*.13
        SC.sw([(x2,yl,2.1),(x2,yr,2.1),(x2,yr,2.68),(x2,yl,2.68)],'p_sv1',(o,0,0)); N['savoir']+=1
    def pillar(d,o,h=.035,scr=True):                   # the same on a white partition, between the doors and the saloon
        for s in (1,-1):
            x0,x1=X(d)-h,X(d)+h; I.box(x0,x1,*sorted((s*1.0,s*1.46)),FL,3.2,'white')       # up to 3.2, then its top follows the side of the car: it stays inside
            Q=[(1.0,3.2),(wz(3.2)-.035,3.2),(wz(3.42)-.035,3.42),(1.0,3.42)]
            for (ya,za),(yb,zb) in zip(Q,Q[1:]+Q[:1]):
                if za==3.2 and zb==3.2: continue
                nv=(0,s*(zb-za),-(yb-ya)); nv=nv if np.dot(nv,(0,s*((ya+yb)/2-1.2),(za+zb)/2-3.31))>0 else tuple(-v for v in nv)
                I.sw([(x0,s*ya,za),(x1,s*ya,za),(x1,s*yb,zb),(x0,s*yb,zb)],'white',nv)
            for x_,o_ in ((x0,-1),(x1,1)): I.poly([(x_,s*y_,z_) for y_,z_ in Q],[sw_uv('white')[:2]]*4,(o_,0,0))
            if scr: ecran(X(d)+o*(h+.005),s*1.18,o,1 if s<0 else 2)
    def voyager(d,o):                  # portrait screens, two per end wall
        xx=X(d)+o*.014
        for i,y in enumerate((-(1.21 if d>2.8 or o<0 and d<2 else 1.08),(1.21 if d>2.8 or o<0 and d<2 else 1.08))):
            yl,yr=y-o*.13,y+o*.13; x3=xx-o*.008; I.sw([(x3,yl-o*.03,2.0),(x3,yr+o*.03,2.0),(x3,yr+o*.03,2.9),(x3,yl-o*.03,2.9)],'cove',(o,0,0)); SC.sw([(xx,yl,2.25),(xx,yr,2.25),(xx,yr,2.83),(xx,yl,2.83)],'p_sv1',(o,0,0)); N['savoir']+=1
    BK=[(-.2,.42),(.2,.42),(.22,.6),(.225,.82),(.21,.98),(.175,1.07),(.11,1.11),(-.11,1.11),(-.175,1.07),(-.21,.98),(-.225,.82),(-.22,.6)]
    PN=[(-.2,-.21),(.2,-.21),(.22,.06),(.2,.16),(.13,.23),(-.13,.23),(-.2,.16),(-.22,.06)]
    if not HI: BK=[(-.2,.42),(.2,.42),(.225,.82),(.175,1.07),(-.175,1.07),(-.225,.82)]; PN=[(-.2,-.21),(.2,-.21),(.21,.18),(-.21,.18)]
    def seat(d,y,z,fx,fy,col,handle=0):
        if HI: return seat_hi(d,y,z,fx,fy,col,handle)
        N['assis']+=1; x=X(d); w=lambda f,s,u:(x+f*fx-s*fy,y+f*fy+s*fx,z+u); v=lambda f,s,u:(f*fx-s*fy,f*fy+s*fx,u)
        a,b,c,e=sw_uv(col); uv=lambda s,t:(a+(s/.46+.5)*(c-a),e-t*(e-b)); g=sw_uv('shell')
        fr=[w(-.14-(u-.42)*.11,s,u) for s,u in BK]; bk=[w(-.19-(u-.42)*.11,s,u) for s,u in BK]
        sh=lambda Q:[((g[0]+g[2])/2+p[0]*.01,(g[1]+g[3])/2+p[1]*.01) for p in Q]
        I.poly(fr,sh(BK),v(1,0,0)); FB=[(s*.9,.42+(u-.42)*.965) for s,u in BK]
        I.poly([w(-.133-(u-.42)*.11,s,u) for s,u in FB],[uv(s,(u-.42)/.68) for s,u in FB],v(1,0,0)); I.poly(bk,[uv(-s,(u-.42)/.68) for s,u in BK],v(-1,0,0))
        tp=[w(f,s,.45) for s,f in PN]; bt=[w(f*.9,s*.9,.36) for s,f in PN]
        I.poly(tp,sh(PN),(0,0,1)); I.poly([w(f*.93-.008,s*.9,.457) for s,f in PN],[uv(s,(.23-f)/.46) for s,f in PN],(0,0,1))
        if col=='seat_r' and fx:         # black armrest loop on the window side
            q=(np.sign(y)*fx or 1)*.245; h=[w(-.19,q,.66),w(.10,q,.66),w(.15,q,.60),w(.10,q,.53),w(-.12,q,.47)]
            for A,B in zip(h,h[1:]): I.bar(A,B,.014,'black')
        for A,B,Q in ((fr,bk,[(0,s,u-.75) for s,u in BK]),(tp,bt,[(f,s,0) for s,f in PN])):
            for i in range(len(A)):
                k=(i+1)%len(A); I.sw([A[i],A[k],B[k],B[i]],'shell',v(*np.add(Q[i],Q[k])))
        if col=='seat_r':              # priority seat
            N['prioritaires']+=1
        if handle:
            h=[w(-.24,-.09,1.05),w(-.24,-.09,1.26),w(-.24,.09,1.26),w(-.24,.09,1.05)]
            for i in range(3): I.bar(h[i],h[i+1],.016,'white')
        S.append((x,y,z,fx,fy))
    def seat_hi(d,y,z,fx,fy,col,handle):
        N['assis']+=1; x=X(d); w=lambda f,s,u:(x+f*fx-s*fy,y+f*fy+s*fx,z+u)
        for t,u in zip(*seat_proto(col)): I.Q.t.append(tuple(w(*p) for p in t)); I.Q.u.append(u)
        if col=='seat_r':
            N['prioritaires']+=1
            q=(np.sign(y)*fx or 1)*.245; fx and I.tube(fillet([w(-.20,q,.66),w(.14,q,.67),w(.16,q,.53),w(-.12,q,.46)],.07,4),.014,'black',8)
        if handle: I.tube(fillet([w(-.235,-.11,1.03),w(-.235,-.11,1.27),w(-.235,.11,1.27),w(-.235,.11,1.03)],.085,5),.015,'white',8)
        S.append((x,y,z,fx,fy))
    FK=[(0,1.085,.345),(.035,1.075,.345),(.062,1.02,.345),(.082,.90,.347),(.10,.74,.348),(.118,.58,.350),(.145,.485,.352),(.18,.452,.354),(.27,.452,.362),(.35,.455,.375),(.395,.448,.392),(.415,.428,.41)]
    def flank(x,y0,y1,z,s):
        """moulded plastic side joining two seats back to back (aisle face y0, seat face y1): half outline = distance from the middle, top, bottom"""
        F=FK if HI else FK[::3]+FK[-1:]; F=[(-d,u,v) for d,u,v in F[:0:-1]]+F; u=sw_uv('shell'); g=((u[0]+u[2])/2,(u[1]+u[3])/2); uv=[g,(g[0]+.002,g[1]),(g[0]+.002,g[1]+.002),(g[0],g[1]+.002)]
        for (d0_,t0,b0),(d1_,t1,b1) in zip(F,F[1:]):
            for y,o in ((y0,-s),(y1,s)): I.quad([(x+d0_,y,z+b0),(x+d1_,y,z+b1),(x+d1_,y,z+t1),(x+d0_,y,z+t0)],uv,(0,o,0))
            I.quad([(x+d0_,y0,z+t0),(x+d1_,y0,z+t1),(x+d1_,y1,z+t1),(x+d0_,y1,z+t0)],uv,(t0-t1,0,d1_-d0_)); I.quad([(x+d0_,y0,z+b0),(x+d1_,y0,z+b1),(x+d1_,y1,z+b1),(x+d0_,y1,z+b0)],uv,(0,0,-1))
        for d,t_,b,o in ((*F[0],-1),(*F[-1],1)): I.quad([(x+d,y0,z+b),(x+d,y1,z+b),(x+d,y1,z+t_),(x+d,y0,z+t_)],uv,(o,0,0))
    def handrail(p,q,r=.017,name='white',ret=(0,0,0),n=8):      # straight bar with both ends turned back to what holds it (ret: vector to the wall)
        P=[tuple(np.add(p,ret)),p,q,tuple(np.add(q,ret))]
        if HI: I.tube(fillet(P,.05,4),r,name,n)
        else: I.bar(p,q,r,name)
    def place():
        """seats, bars, partitions and wheelchair spaces of the car, from amenagement.json (the user's plan, made with outils/editeur)"""
        P=PLAN['dblm' if OPT['mid'] else kind]; A=[e for e in P if e['type'].startswith('siege_')]; FX={'avant':(1,0),'arriere':(-1,0),'gauche':(0,1),'droite':(0,-1)}
        ZL={'p':FL,'b':LOW,'h':DECK}; WL={'p':1.45,'b':1.34,'h':1.44}; TP={'p':CE,'b':CLG,'h':TOP}; m=OPT['m'] if kind=='dbl' else L_[kind]/2
        for e in A:      # never a seat in front of a door, nor past the end of the car
            if e['niveau']=='p':
                hw=.23 if FX[e['face']][1] else .27
                for c in DOORS[kind]: assert abs(e['d']-c)>hw+dwk(kind)-1e-6,('siège devant une porte',kind,e['id'],e['d'],c)
                assert GAP+.05<e['d']-hw and e['d']+hw<L_[kind]-GAP-.05,('siège hors de la caisse',kind,e['id'],e['d'])
        trio=lambda e:e['niveau']!='p' and abs(abs(e['d']-m)-(MID-.29))<.02 and e['pose']=='coffre'      # rows of three: their chest is built with the stairs
        for e in A:
            d,y,n=e['d'],e['y'],e['niveau']; z=ZL[n]; fx,fy=FX[e['face']]; s=np.sign(y)
            seat(d,y,z,fx,fy,'seat_'+e['type'][-1])
            if fx and abs(y)>1.0:      # shelf from the window seat to the wall
                nb=any(o['niveau']==n and o['face']==e['face'] and abs(o['d']-d)<.05 and .3<abs(y-o['y'])<.6 for o in A)
                I.box(X(d)-.10,X(d)+.10,*sorted((s*(abs(y)-(.5 if nb else .2)),s*WL[n])),z+.375,z+.43,'shell')
            if e.get('pose')=='coffre' and not trio(e):      # chest under the seat, up to the wall by the windows
                if fx: x0,x1=sorted((X(d)-fx*.25,X(d)+fx*.15)); y0,y1=(y-.245,y+.245) if abs(y)<1.0 else sorted((s*(abs(y)-.245),s*WL[n]))
                else: x0,x1=X(d)-.24,X(d)+.24; y0,y1=sorted((s*(abs(y)-.13),s*1.455))
                I.box(x0,x1,y0,y1,z,z+.365,'shell','grey')
        # seats back to back on the aisle: moulded side
        for e in A:
            if e['face']!='avant' or abs(e['y'])>.9 or abs(e['y'])<.5: continue
            for o in A:
                if o['face']=='arriere' and o['niveau']==e['niveau'] and o['y']==e['y'] and abs(o['d']-e['d']-2*OFF)<.05:
                    s=np.sign(e['y']); ya=abs(e['y']); flank(X((e['d']+o['d'])/2),s*(ya-.246),s*(ya-.196),ZL[e['niveau']],s)
        # side seats by the gangways: one dark rounded patch of floor under each row, one armrest for two seats
        for s in (1,-1):
            row=sorted((e for e in A if e['face'] in ('gauche','droite') and e['y']*s>0),key=lambda e:e['d'])
            for end in (0,1):
                R=[e['d'] for e in row if (e['d']>m)==bool(end)]
                if not R: continue
                if not end: g0,g1=R[0]-.24,R[-1]+.27
                else: R=R[::-1]; g0,g1=R[0]+.24,R[-1]-.27
                f=[(g0,1.46),(g0,.80)]+[(g0+(g1-g0)*t,y) for t,y in ((.16,.70),(.34,.645),(.52,.64),(.68,.69),(.81,.79),(.91,.95),(.97,1.15),(1,1.46))]
                uu=sw_uv('ifloor_d'); I.poly([(X(a_),s*y_,FL+.003) for a_,y_ in f],[(uu[0]+(uu[2]-uu[0])*(a_-min(g0,g1))/abs(g1-g0),uu[1]+(uu[3]-uu[1])*(y_-.6)/.9) for a_,y_ in f],(0,0,1))
                for d,e in zip(R[::2],R[1::2]):
                    w=lambda f,u:(X((d+e)/2),s*(1.17-f),FL+u); Q=[w(-.20,.76),w(-.03,.71),w(-.01,.53),w(-.17,.47)]
                    if HI: I.tube(fillet(Q,.06,3),.014,'black',8); I.tube([w(-.195,.78),w(-.175,.45)],.018,'black',8)
                    else: [I.bar(a_,b_,.014,'black') for a_,b_ in zip(Q,Q[1:])]
        for e in P:
            t,d,y,n=e['type'],e['d'],e['y'],e['niveau']; z,top,s=ZL[n],TP[n],(1 if y>0 else -1)
            on=[o for o in A if o['niveau']==n and FX[o['face']][0] and abs(o['y']-y)<.26 and abs(d-(o['d']+.27*FX[o['face']][0]))<.05]      # on the back of a seat
            if t=='barre': pole(d,y,z,top,across=e['face'] in ('gauche','droite'))
            elif t=='barre3': pole3(d,y,z,top,0 if e['face']=='arriere' else np.pi)
            elif t=='barre1':
                if kind=='lead' and d<CAB: continue      # outside handrails of the driver's doors: body()
                if on:      # from the back of the seats up to the ceiling
                    I.bar((X(d),y,z+(.80 if len(on)>1 else 1.02)),(X(d),y,top),.018,'white')
                    if HI: I.lathe([(0,top-.014),(.07,top-.014),(.075,top)],(X(d),y),'white')
                elif abs(y)>1.1: grab(d,y)
                else: mono(d,y,z,top)
            elif t=='barreU':      # hoop on top of the back(s); between two backs it stands on the seats, not over the aisle
                yc=s*(abs(y)+.11) if len(on)>1 and abs(y)<.5 else y; Q=[(X(d),yc-.11,z+1.03),(X(d),yc-.11,z+1.27),(X(d),yc+.11,z+1.27),(X(d),yc+.11,z+1.03)]
                if HI: I.tube(fillet(Q,.085,5),.015,'white',8)
                else: [I.bar(a_,b_,.016,'white') for a_,b_ in zip(Q,Q[1:])]
            elif t=='barreH':      # along the window, a little above its lower edge, held by the wall on both sides of it
                zh=z+e['haut'] if e.get('haut') else 2.0; h=e.get('long',1)/2; yh=s*(wz(zh)-.105); handrail((X(d-h),yh,zh),(X(d+h),yh,zh),ret=(0,s*.075,0))
        D_=sorted({e['d'] for e in P if e['type']=='ufr'}); [ufr(d-.10) for d in D_]
    def mono(d,y,z=FL,top=CE):         # single post: steel foot and lower part, white above (photos of the gangways)
        x=X(d)
        if HI: I.lathe([(.07,z),(.066,z+.02),(.03,z+.12),(.021,z+.2)],(x,y),'metal'); I.tube([(x,y,z+.15),(x,y,z+.55)],.018,'metal'); I.tube([(x,y,z+.55),(x,y,top)],.021,'white')
        else: I.bar((x,y,z),(x,y,z+.07),.06,'metal'); I.bar((x,y,z+.07),(x,y,z+.55),.018,'metal'); I.bar((x,y,z+.55),(x,y,top),.021,'white')
    def pole3(d,y,z=FL,top=CE,a0=0.):  # post opening into three branches
        x=X(d); zt=min(z+2.12,top-.30); A3=[(np.cos(a0+k*2*np.pi/3),np.sin(a0+k*2*np.pi/3)) for k in range(3)]; q=lambda e,zz,c:(x+e*c[0],y+e*c[1],zz)
        if HI: I.lathe([(.07,z),(.066,z+.02),(.03,z+.12),(.021,z+.2)],(x,y),'metal'); I.tube([(x,y,z+.15),(x,y,z+.50)],.02,'metal'); I.tube([(x,y,z+.50),(x,y,z+.68)],.023,'white')
        else: I.bar((x,y,z),(x,y,z+.07),.06,'metal'); I.bar((x,y,z+.07),(x,y,z+.5),.02,'metal'); I.bar((x,y,z+.5),(x,y,z+.66),.022,'white')
        for c in A3:
            if HI: I.tube(fillet([q(0,z+.62,c),q(0,z+.70,c),q(.10,z+.98,c),q(.10,zt-.30,c),q(0,zt-.04,c),q(0,zt+.04,c)],.24,7),.017,'white',8)
            else: I.bar(q(0,z+.66,c),q(.10,z+.90,c),.018,'white'); I.bar(q(.10,z+.90,c),q(.10,zt-.24,c),.018,'white'); I.bar(q(.10,zt-.24,c),q(0,zt,c),.018,'white')
        I.bar((x,y,zt),(x,y,top),.022,'white')
    def grab(d,y):                     # upright handle beside a door, in front of its black recess (photos of the platforms)
        s=1 if y>0 else -1; c=min(DOORS[kind],key=lambda v:abs(v-d)); o=np.sign(c-d); ed=c-o*dwk(kind)      # o: towards the door; ed: jamb
        inner=(kind=='sht' and abs(ed-L_[kind]/2)<3) or (kind=='dbl' and abs(ed-OPT['m'])<4) or (kind=='lead' and CAB+2<d<14)      # partition or cabinet: the recess looks at the door
        z0,z1=FL+.52,FL+1.88; n=9 if HI else 4
        def pill(w,f): a=np.radians(np.linspace(0,180,n)); return [f(w*np.cos(t),z1+.05+w*np.sin(t)) for t in a]+[f(-w*np.cos(t),z0-.05-w*np.sin(t)) for t in a]
        if inner:
            xf={'lead':X(5.625 if d<9 else 13.75),'dbl':X(ed-o*.010),'sht':X(ed-o*.0)}[kind]      # face of the partition or cabinet towards the door
            q=pill(.05,lambda a_,z_:(xf+(-o)*.004,s*(min(abs(y),1.375)+a_),z_)); I.poly(q,puv(q,*sw_uv('black')[:2]),(-o,0,0)); xb=xf-o*.045; handrail((xb,s*min(abs(y),1.375),z0),(xb,s*min(abs(y),1.375),z1),ret=(o*.04,0,0))
        else:
            dd=ed-o*.07; w_=lambda z_:s*(min(wz(z_),1.5)-.036); q=pill(.05,lambda a_,z_:(X(dd)+a_,w_(z_),z_)); I.poly(q,puv(q,*sw_uv('black')[:2]),(0,-s,0)); yb=w_(FL+1.88)-s*.055; handrail((X(dd),yb,z0),(X(dd),yb,z1),ret=(0,s*.05,0))
    def pole(d,y,z=FL,top=CE,across=False):
        x=X(d); B=lambda a,b,r,n:I.bar(a,b,r,n); L_P=(lambda x_,y_,e,zz:(x_,y_+e,zz)) if across else (lambda x_,y_,e,zz:(x_+e,y_,zz))
        if HI:
            I.lathe([(.07,z),(.066,z+.02),(.03,z+.12),(.021,z+.2)],(x,y),'metal'); I.tube([(x,y,z+.15),(x,y,z+.50)],.02,'metal'); I.tube([(x,y,z+.50),(x,y,z+.68)],.023,'white')
            zt=min(z+2.12,top-.30)       # loop: long, round ends
            for e in (-.085,.085): I.tube(fillet([L_P(x,y,0,z+.62),L_P(x,y,0,z+.70),L_P(x,y,e,z+.98),L_P(x,y,e,zt-.30),L_P(x,y,0,zt-.04),L_P(x,y,0,zt+.04)],.24,7),.017,'white',8)
            I.tube([(x,y,zt),(x,y,top)],.023,'white'); return
        zt=min(z+2.12,top-.30); B((x,y,z),(x,y,z+.07),.06,'metal'); B((x,y,z+.07),(x,y,z+.5),.02,'metal'); B((x,y,z+.5),(x,y,z+.66),.022,'white')
        for e in (-.085,.085):
            B(L_P(x,y,0,z+.66),L_P(x,y,e,z+.90),.018,'white'); B(L_P(x,y,e,z+.90),L_P(x,y,e,zt-.24),.018,'white'); B(L_P(x,y,e,zt-.24),L_P(x,y,0,zt),.018,'white')
        B((x,y,zt),(x,y,top),.022,'white')
    Y4=(-1.17,-.68,.68,1.17); wt=1.2; GH_=[(-GW,GW,FL,GH)]; MIX=('seat_b','seat_g','seat_n')
    def single(a,b,loop='',hole=None):
        if hole:                       # well of the lower stairs in the platform floor
            h0,h1,y0,y1=hole; rect(a,h0,-1.47,1.47,FL,1,'ifloor'); rect(h1,b,-1.47,1.47,FL,1,'ifloor'); rect(h0,h1,-1.47,y0,FL,1,'ifloor'); rect(h0,h1,y1,1.47,FL,1,'ifloor')
        else: slab(a,b,1.47,FL,1,'ifloor')
        slab(a,b,wt,CE,-1,'ceil'); led(a+.08+(.12 if 'a' in loop else 0),b-.08-(.12 if 'b' in loop else 0),CE-.004,.70,loop=loop)
        cs=[c for c in DOORS[kind] if a<c<b]; joints(a,b,cs)
        cove(a,b,1.43,Z0C,.82,CE-.006,rib=.2,ang=45); cove(a,a,1.43,Z0C,.82,CE-.006,cs,'long',.2,ang=45)
        for c in cs:
            for s in (1,-1):
                for y0,y1,nm,dz in ((1.20,1.47,'cove',.004),(1.37,1.445,'yellow',.008)): rect(c-dwk(kind),c+dwk(kind),s*y0,s*y1,FL+dz,1,nm)
                for e in (((-.99,) if c<L_[kind]/2 else (.99,)) if kind=='dbl' else (-.99,.99)):       # recessed grab handles (on the side of the stairs: in the cabinet)
                    if not a+.1<c+e<b-.1: continue
                    xl,xr=X(c+e)-s*.08,X(c+e)+s*.08; y=s*1.455; yt=s*(wz(3.05)-.045)
                    xs=X(c+e)
                    if HI: I.box(xs-.09,xs+.09,*sorted((s*1.405,s*1.465)),FL,FL+.28,'white')     # pillar foot with its small round light
                    E.poly([(xs+.021*np.cos(t),s*1.402,FL+.20+.021*np.sin(t)) for t in 2*np.pi*np.arange(8)/8],[(.75,.25)]*8,(0,-s,0))
            for dx,y,fy in ((-.25,.35,1),(.3,-.3,-1)): ST.append((X(c+dx),y,FL,0,fy))
    def joints(a,b,cs):
        if not HI: return
        k=max(1,round((b-a)/1.3))
        for i in range(1,k): x=X(a+i*(b-a)/k); I.sw([(x-.004,-wt,CE-.004),(x+.004,-wt,CE-.004),(x+.004,wt,CE-.004),(x-.004,wt,CE-.004)],'grey',(0,0,-1))
        e=[a]+[v for c in cs for v in (c-dwk(kind)-.02,c+dwk(kind)+.02)]+[b]
        for s in (1,-1):
            for p,q in zip(e[::2],e[1::2]):      # skirting between the doors
                if q-p>.1: I.sw([(X(p),s*1.464,FL+.13),(X(q),s*1.464,FL+.13),(X(q),s*1.464,FL+.05),(X(p),s*1.464,FL+.05)],'ifloor_d',(0,-s,0)); I.sw([(X(p),s*1.464,FL+.05),(X(q),s*1.464,FL+.05),(X(q),s*1.41,FL+.004),(X(p),s*1.41,FL+.004)],'ifloor_d',(0,-s,1))
            W=sorted(w for w in wins(kind,s) if a-.1<w[0] and w[1]<b+.1)
            for p,q in zip(W,W[1:]):             # panel joint between two windows
                d=(p[1]+q[0])/2
                if .25<q[0]-p[1]<2.2 and all(abs(d-c)>dwk(kind)+.2 for c in cs):
                    zz=[FL+.13,2.9,3.15]
                    for z0,z1 in zip(zz,zz[1:]): I.sw([(X(d)-.004,s*(wz(z0)-.034),z0),(X(d)+.004,s*(wz(z0)-.034),z0),(X(d)+.004,s*(wz(z1)-.034),z1),(X(d)-.004,s*(wz(z1)-.034),z1)],'grey',(0,-s,0))
    def ufr(d):                        # wheelchair space: floor and wall marking, backrest
        for s in (1,-1):
            xl,xr=X(d)-s*.42,X(d)+s*.42
            I.sw([(xl,s*.55,FL+.004),(xr,s*.55,FL+.004),(xr,s*1.39,FL+.004),(xl,s*1.39,FL+.004)],'ufr',(0,0,1))
            e=d+.545; xl,xr=X(e)-s*.1,X(e)+s*.1; y=s*1.455      # on the pier after the window
            I.sw([(xl,y,2.2),(xr,y,2.2),(xr,y,2.4),(xl,y,2.4)],'ufr',(0,-s,0))
            I.box(X(d+.62),X(d+.56),*sorted((s*.78,s*1.36)),FL+.05,FL+1.25,'shell'); I.box(X(d+.56),X(d+.50),*sorted((s*.86,s*1.28)),FL+.55,FL+1.2,'seat_n'); N['ufr']+=1
    for c in DOORS[kind]:                 # displays above the doors: the game's own texts, the same on every car: line name (large), next stop (below)
        for s in (1,-1):
            label((X(c)+s*.50,s*(PY_+.002),3.602),(-s,0,0),(0,0,1),1.00,.115,.0025,.004,type='LINE_NAME',color=[1,1,.95],childId=f'{kind}_body',renderMode='EMISSIVE',alphaMode='CUTOUT')
            label((X(c)+s*.50,s*(PY_+.002),3.545),(-s,0,0),(0,0,1),1.00,.048,.0025,.004,color=[1,1,.95],childId=f'{kind}_body',renderMode='EMISSIVE',alphaMode='CUTOUT')
    if kind=='lead':                      # front destination display, in its pocket behind the glass above the windscreen (face.py: y +-.965, z 3.075 to 3.38, back at 1.20 from the front):
        # line badge (LINE_NAME, up to 4 characters, held to the left) on the left, destination (NEXT_STOP) on the right; content/mod.script.lua makes them show badge and terminus
        label((X(1.20),-.93,3.105),(0,1,0),(0,0,1),.40,.245,.0025,.006,type='LINE_NAME',alignment='LEFT',color=[1,1,.95],childId=f'{kind}_body',renderMode='EMISSIVE',alphaMode='CUTOUT')
        label((X(1.20),-.50,3.105),(0,1,0),(0,0,1),1.43,.245,.0025,.006,color=[1,1,.95],childId=f'{kind}_body',renderMode='EMISSIVE',alphaMode='CUTOUT')
    wl(d1-.03,1,PROF_S,FL,CE,'interior',GH_)
    gangway(d1-.03,1)
    if kind!='lead': gangway(d0+.03,-1)
    if kind=='lead':
        single(CAB,d1,'a'); place(); [rect(8.6,13.6,*sorted((s*.92,s*1.45)),FL+.003,1,'ifloor_d') for s in (1,-1)]      # seats, bars and wheelchair spaces: the user's plan
        cove(10,10,1.43,Z0C,.82,CE-.006,(10.3,),rib=.2,ang=45); voyager(CAB+.02,-1); pillar(13.70,-1,.05); pillar(5.71,1,.085,False)
        
        wl(CAB-.02,1,PROF_S,FL,CE,'grey'); wl(CAB+.02,-1,PROF_S,FL,CE)
        slab(.75,JOINT,1.3,CFL,1,'ifloor_d'); slab(JOINT,CAB,1.47,CFL,1,'ifloor_d'); slab(1.45,JOINT,1.2,3.45,-1,'ceil'); slab(JOINT,CAB,1.385,3.45,-1,'ceil'); led(1.7,CAB-.2,3.44,.5)      # floor and ceiling up to the walls: no gap to the outside
        drv_doors(I,X); cx=2.25; cab(I,SC,X,cx)
        SX=cx-.22; seat(SX,0,CFL,1,0,'seat_n'); S.pop(); N['assis']-=1; x=X(SX)      # seat moved forward: the hands reach the desk
        I.box(x-.15,x+.15,-.15,.15,CFL,CFL+.36,'dark'); I.box(x-.27,x-.17,-.14,.14,CFL+1.00,CFL+1.34,'black')      # headrest on the top of the back
        for s in (1,-1): I.box(x-.22,x+.12,*sorted((s*.27,s*.33)),CFL+.66,CFL+.71,'black')
        return OUT
    wl(d0+.03,-1,PROF_S,FL,CE,'interior',GH_)
    if kind=='sht':
        single(d0,d1); m=SHT/2; place(); [rect(m-2.58,m+2.58,*sorted((s*.92,s*1.45)),FL+.003,1,'ifloor_d') for s in (1,-1)]      # three bays: the backs on the two piers between the three windows
        for s in (1,-1):                 # end panels by the window seats
            for d in (m-2.60,m+2.57): I.box(X(d+.03),X(d),*sorted((s*.93,s*1.45)),FL,FL+1.35,'white')
        cove(m,m,1.43,Z0C,.82,CE-.006,(m,),rib=.2,ang=45); pillar(m-2.635,1); pillar(m+2.635,-1); return OUT
    m=OPT['m']; a,b=m-MID,m+MID; RU0=.16; n=6; T0=-.66; RU=T0+n*.25; ND,TD=4,.25    # stairs: from T0 (platform side) to RU, 25 cm treads; RU0: start of the lower saloon
    single(d0,a,'b',(a+T0,a,-.98,-.002)); single(b,d1,'a',(b,b-T0,.002,.98)); place()
    slab(a,b,1.35,LOW,1,'ifloor_m'); wt2=wz(TOP,PROF_D)-.03; slab(a,b,wt2,TOP,-1,'ceil')
    led(a+.1,b-.1,TOP-.004,.48); led(a+.40,b-.40,CLG-.004,.85)
    cove(a,b,1.17,3.9,.6,TOP-.006); MD_=[m-3.1,m-1.55,m,m+1.55,m+3.1]; cove(a,b,1.46,1.93,.95,CLG-.006,((m+.775 if OPT['mid'] else m-.775,-1),(m+.775,1)),ang=58,mods=MD_)     # four modules (one per lower window): the screens in modules 2 and 3 of their side; middle car: one module on, off the cabinet
    slab(a+RU,b-RU,1.47,DECK,1,'ifloor_m'); slab(a+RU,b-RU,1.47,CLG,-1,'ceil')
    for s,edge in ((-1,a),(1,b)):
        ys=-s; D=lambda t:edge-s*t           # t = distance from the platform, towards the middle of the car
        u0,u1=sorted((ys*.05,ys*.8)); w0,w1=sorted((-ys*.002,-ys*.98)); yo,yi,wc,wi=ys*.8,ys*.05,-ys*.98,-ys*.002    # outer (cabinet) and inner (partition) edges of both stairs
        tB=T0+ND*TD; zsl=lambda t:CE+(t-T0)/(tB-T0)*(CLG-CE); ZS0=zsl(0)      # sloping ceiling over the lower stairs (platform ceiling -> lower ceiling)
        H=[(u0,u1,FL,CE),(w0,w1,LOW,ZS0+.06)]
        wl(edge,-s,prof_at(kind,edge),FL,CE,'interior',[H[0],(*sorted((yi,wc)),FL,ZS0+.06)]); zs0=FL+(.02-T0)/(RU-T0)*(DECK-FL)-.12; wl(edge-s*.02,s,PROF_D,LOW,TOP,'interior',[(u0,u1,zs0,CE),H[1]])      # lower saloon end wall: closed under the up stairs, the row of three sits against it
        for y0,y1 in ((-1.47,u0),(u1,1.47)):
            rect(D(tB),D(RU),y0,y1,DECK,1,'ifloor'); rect(D(tB),D(RU),y0,y1,CLG,-1,'ceil')
            for p0,p1 in ((y0,max(y0,min(y1,w0))),(min(y1,max(y0,w1)),y1)):      # not over the lower stairs: the sloping ceiling is there
                if p1-p0>1e-3: rect(D(0),D(tB),p0,p1,DECK,1,'ifloor'); rect(D(0),D(tB),p0,p1,CLG,-1,'ceil')
        ox=-s                                 # x direction of the platform
        zs=lambda t:FL+(t-T0)/(RU-T0)*(DECK-FL)-.12      # underside of the up stairs, above the lower saloon
        st=lambda t,y0,y1,z0,z1,o,nm: I.sw([(X(D(t)),y0,z0),(X(D(t)),y1,z0),(X(D(t)),y1,z1),(X(D(t)),y0,z1)],nm,(o,0,0))
        zL=lambda t:max(LOW,FL-(FL-LOW)/ND*(1+(t-T0)/TD))      # line under the lower stairs (bottoms of their risers): nothing of them below it
        zU=lambda t:PROF_S[0][1]+(PROF_D[0][1]-PROF_S[0][1])*float(np.clip((t+.25)/.25,0,1))      # underside of the body (prof_at)
        for i in range(n):
            h=(DECK-FL)/n; z0=FL+i*h; z1=z0+h; t0=T0+i*(RU-T0)/n; t1=t0+(RU-T0)/n; zb=FL if t1<=.01 else LOW if t1<=.10 else zs(t0)
            st(t0,u0,u1,z0,z1-.04,ox,'stair'); st(t0,u0,u1,z1-.04,z1,ox,'white'); rect(D(t0),D(t1),u0,u1,z1,1,'stair'); rect(D(t0),D(t0+.05),u0,u1,z1+.003,1,'white')
            zb1=zb if t1<=.10 else zs(t1)
            if zb==LOW: zb,zb1=max(LOW,zU(t0)),max(LOW,zU(t1))      # under the vestibule: down to the underside of the body only
            for y in (yo,):
                for o in (1,-1): I.sw([(X(D(t0)),y,zb),(X(D(t1)),y,zb1),(X(D(t1)),y,z1),(X(D(t0)),y,z1)],'interior',(0,o,0))
        st(RU,u0,u1,zs(RU),DECK,-ox,'interior')
        I.sw([(X(D(.02)),u0,zs(.02)),(X(D(.02)),u1,zs(.02)),(X(D(RU)),u1,zs(RU)),(X(D(RU)),u0,zs(RU))],'ceil',(0,0,-1))      # sloping underside over the lower saloon
        I.box(*sorted((X(D(0)),X(D(RU)))),*sorted((ys*.806,ys*.87)),DECK,TOP-.12,'interior')       # the cabinet goes on up to the upper ceiling, along the whole stairs
        yq=ys*.806                            # under it, the side of the up stairs on the cabinet side, down to their underside
        for o in (1,-1): I.sw([(X(D(0)),yq,zs(0)),(X(D(RU)),yq,zs(RU)),(X(D(RU)),yq,DECK),(X(D(0)),yq,DECK)],'interior',(0,o,0))
        # solid partition between both stairs: lower floor to the upper saloon floor, its top 1.09 above the stair line
        zl=lambda t:FL+(t-T0)/(RU-T0)*(DECK-FL); tp=lambda t:zl(t)+1.09; P2=lambda t,y,z:(X(D(t)),y,z)
        tP=RU0+.46                            # down to the floor along the lower stairs and the side of the row of three under the up stairs
        I.sw([P2(T0,wi,zL(T0)),P2(0,wi,zL(0)),P2(0,wi,tp(0)),P2(T0,wi,tp(T0))],'interior',(0,-ys,0))               # face over the lower stairs, down to the floor up to the end wall
        I.sw([P2(0,wi,zs(0)),P2(RU,wi,zs(RU)),P2(RU,wi,tp(RU)),P2(0,wi,tp(0))],'interior',(0,-ys,0))           # in the lower saloon only above the underside of the up stairs: no pillar beside the row of three
        I.sw([P2(0,wi,zs(0)),P2(0,yi,zs(0)),P2(RU,yi,zs(RU)),P2(RU,wi,zs(RU))],'interior',(0,0,-1))              # its underside
        I.sw([P2(0,wi,LOW),P2(0,yi,LOW),P2(0,yi,zs(0)),P2(0,wi,zs(0))],'interior',(-ox,0,0))                    # its end, at the end wall
        I.sw([P2(T0,yi,FL),P2(RU,yi,zs(RU)),P2(RU,yi,tp(RU)),P2(T0,yi,tp(T0))],'interior',(0,ys,0))               # face over the up stairs
        I.sw([P2(T0,wi,tp(T0)),P2(RU,wi,tp(RU)),P2(RU,yi,tp(RU)),P2(T0,yi,tp(T0))],'interior',(-ox*.6,0,1))     # top
        I.sw([P2(T0,wi,FL),P2(T0,yi,FL),P2(T0,yi,tp(T0)),P2(T0,wi,tp(T0))],'interior',(ox,0,0))                  # front, towards the platform
        I.sw([P2(RU,wi,zs(RU)),P2(RU,yi,zs(RU)),P2(RU,yi,tp(RU)),P2(RU,wi,tp(RU))],'interior',(-ox,0,0))
        # hand rail fixed on top of the partition: from the 4th step to half the height of the upper seats, past the partition
        zr=lambda t:zl(t)+1.03; t4=T0+3*.25; yr1,yr2=ys*.12,ys*.73       # two hand rails above the steps, only hooked to the partition and to the cabinet
        def rail(R_): I.tube(fillet(R_,.08,3),.02,'dark',8) if HI else [I.bar(p_,q_,.02,'dark') for p_,q_ in zip(R_,R_[1:])]
        rail([P2(t4,yr1,zr(t4)),P2(RU,yr1,zr(RU)),P2(RU+.22,yr1,zr(RU)),P2(RU+.36,yr1,DECK+.55)])
        rail([P2(-.30,yq,zr(-.30)),P2(-.22,yr2,zr(-.22)),P2(RU,yr2,zr(RU)),P2(RU+.10,yq,zr(RU))])
        for tq in (t4+.08,RU-.08): I.bar(P2(tq,yr1,zr(tq)),P2(tq,yi,zr(tq)),.012,'dark')
        for tq in (.05,.55): I.bar(P2(tq,yr2,zr(tq)),P2(tq,yq,zr(tq)),.012,'dark')
        # first step: as wide as the cabinet's slanted face
        h1=(DECK-FL)/n; wch=lambda t:ys*(1.47-(.24+t-T_up)); T_up=-(abs(edge-min(DOORS[kind],key=lambda v:abs(v-edge)))-dwk(kind)); ta_,tb_=T0,T0+.25
        I.sw([P2(ta_,yo,FL+h1),P2(tb_,yo,FL+h1),P2(tb_,wch(tb_),FL+h1),P2(ta_,wch(ta_),FL+h1)],'stair',(0,0,1))
        I.sw([P2(ta_,yo,FL+h1+.003),P2(ta_+.05,yo,FL+h1+.003),P2(ta_+.05,wch(ta_+.05),FL+h1+.003),P2(ta_,wch(ta_),FL+h1+.003)],'white',(0,0,1))
        I.sw([P2(ta_,yo,FL),P2(ta_,wch(ta_),FL),P2(ta_,wch(ta_),FL+h1-.04),P2(ta_,yo,FL+h1-.04)],'stair',(ox,0,0)); I.sw([P2(ta_,yo,FL+h1-.04),P2(ta_,wch(ta_),FL+h1-.04),P2(ta_,wch(ta_),FL+h1),P2(ta_,yo,FL+h1)],'white',(ox,0,0))
        I.sw([P2(tb_,yo,FL),P2(tb_,wch(tb_),FL),P2(tb_,wch(tb_),FL+h1),P2(tb_,yo,FL+h1)],'stair',(-ox,0,0))
        h=(FL-LOW)/ND; LT=lambda i:T0+i*TD      # lower stairs: they start with the up stairs, a few cm behind the cabinet
        for i in range(ND):
            z1=FL-i*h; t0,t1=LT(i),LT(i+1); st(t0,w0,w1,z1-h,z1-.04,-ox,'stair'); st(t0,w0,w1,z1-.04,z1,-ox,'white')
            if i<ND-1: rect(D(t0),D(t1),w0,w1,z1-h,1,'stair')
            for y in (wc,):
                for ta,tb,zt_ in (((t0,min(t1,0),FL),) if t0<0 else ())+(((max(t0,0),t1,max(LOW,z1-h)),) if t1>0 else ()):
                    zb_=(lambda t:LOW) if ta>=0 else zL
                    for o in (1,-1): I.sw([(X(D(ta)),y,zb_(ta)),(X(D(tb)),y,zb_(tb)),(X(D(tb)),y,zt_),(X(D(ta)),y,zt_)],'interior',(0,o,0))
        # under the vestibule floor the lower stairs come out of the body: a dark box closes them, from its underside down to the line under the steps
        ts_=[t_ for t_ in np.linspace(T0,0,67) if zL(t_)<zU(t_)-1e-4]
        if ts_:
            ta_,tb_=ts_[0]-.01,ts_[-1]+.01; tq=[ta_,*[v for v in (-.25,) if ta_<v<tb_],tb_]
            for y_ in (w0,w1):
                for p_,q_ in zip(tq,tq[1:]):
                    for o in (1,-1): I.sw([P2(p_,y_,zL(p_)),P2(q_,y_,zL(q_)),P2(q_,y_,zU(q_)),P2(p_,y_,zU(p_))],'dark',(0,o,0))
            I.sw([P2(ta_,w0,zL(ta_)),P2(tb_,w0,zL(tb_)),P2(tb_,w1,zL(tb_)),P2(ta_,w1,zL(ta_))],'dark',(ox*.5,0,-1))
        # sloping ceiling over the lower stairs: from the platform ceiling at the first step to the lower ceiling at the foot, at least 1.95 m above the steps
        tL=-.17                               # it starts once past the turn of the ceiling light band (the band does not move)
        s0_,s1_=sorted((wi,-ys*.997)); I.sw([(X(D(tL)),s0_,CE),(X(D(tL)),s1_,CE),(X(D(0)),s1_,ZS0),(X(D(0)),s0_,ZS0)],'ceil',(ox*.8,0,-1))
        I.sw([(X(D(0)),s0_,ZS0),(X(D(0)),s1_,ZS0),(X(D(tB)),s1_,CLG),(X(D(tB)),s0_,CLG)],'ceil',(ox*.8,0,-1))
        I.sw([(X(D(0)),w0,ZS0+.06),(X(D(0)),w1,ZS0+.06),(X(D(tB)),w1,DECK),(X(D(tB)),w0,DECK)],'ifloor',(-ox*.8,0,1))     # its top: a slope in the upper floor against the end wall
        zh=lambda t:ZS0+.06+t/tB*(DECK-ZS0-.06); zt3_=DECK+.32; t1_=tB*(ZS0+.06-zt3_)/(ZS0+.06-DECK)
        I.sw([(X(D(0)),wc,CLG),(X(D(tB)),wc,CLG),(X(D(tB)),wc,CLG+.001),(X(D(0)),wc,ZS0)],'interior',(0,ys,0))              # seen from the lower stairs, under the sloping ceiling
        I.sw([(X(D(0)),wc,DECK),(X(D(.04)),wc,DECK),(X(D(.04)),wc,zh(.04)),(X(D(0)),wc,zh(0))],'interior',(0,-ys,0))        # above the floor, before the chest of the seats
        I.sw([(X(D(.04)),wc,zt3_),(X(D(t1_)),wc,zt3_),(X(D(t1_)),wc,zt3_+.001),(X(D(.04)),wc,zh(.04))],'interior',(0,-ys,0))
        # no cabinet along the lower stairs on the window side (the last lower window must be seen whole from inside), except the technical cabinet of the middle car
        if OPT['mid'] and edge==a: I.box(*sorted((X(D(0)),X(D(tB)))),*sorted((-ys*.99,-ys*1.37)),LOW,CLG,'interior')
        for y_,z_ in ((wc,ZS0+.06),(wi,FL+(0-T0)/(RU-T0)*(DECK-FL)-.12)):      # jambs of the lower stairs opening, between the vestibule and saloon end walls
            for o in (1,-1): I.sw([(X(D(0)),y_,LOW),(X(D(.02)),y_,LOW),(X(D(.02)),y_,z_),(X(D(0)),y_,z_)],'interior',(0,o,0))
        for sy in (1,-1):                    # cabinet in the corner between the door and the stairs: plan (t towards the stairs, w from the wall)
            c_=min(DOORS[kind],key=lambda v:abs(v-edge)); T_=-(abs(edge-c_)-dwk(kind)); wq=.66 if sy==ys else .48; Q=[(T_,0),(T_,.24),(T_+wq-.24,wq),(0,wq)]
            P_=lambda t_,w_,z_:(X(D(t_)),sy*(1.47-w_),z_)
            Pc=lambda t_,w_,z_:(X(D(t_)),sy*min(1.47-w_,wz(z_,PROF_D)-.03),z_)
            for (t0,w0_),(t1,w1_) in zip(Q,Q[1:]):
                nv=np.array((X(D(t1))-X(D(t0)),sy*(w0_-w1_),0.)); nv=np.cross(nv,(0,0,1.)); mid=np.array(P_((t0+t1)/2,(w0_+w1_)/2,0)); cc=np.array(P_(T_/2,.2,0)); nv=nv if nv@(mid-cc)>0 else -nv
                for za_,zb_ in ((FL,3.2),(3.2,CE)): I.sw([Pc(t0,w0_,za_),Pc(t1,w1_,za_),Pc(t1,w1_,zb_),Pc(t0,w0_,zb_)],'interior',nv)      # above 3.2 it follows the side of the car
                if HI: e8=nv/np.linalg.norm(nv)*.006; I.sw([tuple(np.add(P_(t0,w0_,FL),e8)),tuple(np.add(P_(t1,w1_,FL),e8)),tuple(np.add(P_(t1,w1_,FL+.08),e8)),tuple(np.add(P_(t0,w0_,FL+.08),e8))],'lightgrey',nv)
            # face towards the door: recessed grab handle turned towards it, small light at its foot
            xf=X(D(T_)); o_=np.sign(X(D(T_-1))-xf); yh=lambda w_:sy*(1.47-w_)
            E.poly([(xf+o_*.009,yh(.13)+.021*np.cos(q),FL+.20+.021*np.sin(q)) for q in 2*np.pi*np.arange(8)/8],[(.75,.25)]*8,(o_,0,0))
            # 45 degree face: the black band of the ceiling coming down, RER B screen
            A_,B_=np.array(P_(T_,.24,0)[:2]),np.array(P_(T_+wq-.24,wq,0)[:2]); h_=(B_-A_)/np.linalg.norm(B_-A_); n_=np.array((-h_[1],h_[0]))
            if n_@(np.array(P_(T_+.15,1.2,0)[:2])-(A_+B_)/2)<0: n_=-n_
            if np.cross(np.r_[h_,0],(0,0,1))@np.r_[n_,0]<0: A_,B_,h_=B_,A_,-h_
            Fp=lambda t_,z_,e_=0:(*(A_+h_*t_+n_*e_),z_); Lc=float(np.linalg.norm(B_-A_)); nn=(*n_,0); m_=Lc/2
            h0=3.0; I.sw([Fp(m_-.16,1.70,.010),Fp(m_+.16,1.70,.010),Fp(m_+.16,h0,.010),Fp(m_-.16,h0,.010)],'cove',nn)
            def bend(k,u):
                A=np.array(Fp(m_-.16+.32*k,h0,.010)); tb=float(np.clip((1.43-abs(A[1]))/.61,.36,.8)); zb=Z0C+DZC*tb-.008
                u_=(tb-.36)/.64; B=np.array((X(D(T_-.10)),sy*(YBC-DZC*u_+.006),Z0C+DZC*u_-.006)); zb=B[2]; C=np.array((A[0],A[1],zb)); return (1-u)**2*A+2*u*(1-u)*C+u*u*B
            K_,U_=np.linspace(0,1,4),np.linspace(0,1,7 if HI else 4)
            for i_ in range(len(K_)-1):
                for j_ in range(len(U_)-1):
                    u_=(U_[j_]+U_[j_+1])/2; I.sw([tuple(bend(K_[i_],U_[j_])),tuple(bend(K_[i_+1],U_[j_])),tuple(bend(K_[i_+1],U_[j_+1])),tuple(bend(K_[i_],U_[j_+1]))],'cove',tuple(np.array(nn)*(1-u_)+np.array((0,0,-1.))*u_))
            SC.sw([Fp(m_-.105,2.30,.020),Fp(m_+.105,2.30,.020),Fp(m_+.105,2.77,.020),Fp(m_-.105,2.77,.020)],'p_sv1',nn); N['savoir']+=1
        te=T0+ND*TD-.06; ze=LOW+.92+.06*(FL-LOW)/(ND*TD); yy=-ys*.91; yc=-ys*.99      # lower stairs: one hand rail above the steps, held by the cabinet
        zrl=lambda t:FL+.92+(t+.42)/(te+.42)*(ze-FL-.92)
        for yy,yc in ((-ys*.91,-ys*.99),(-ys*.07,wi)):
            out_=True      # no pillar at the foot on either side: the rail bends down into a post on the lower floor
            R_=[(X(D(-.50)),yc,FL+.92),(X(D(-.42)),yy,FL+.92),(X(D(te)),yy,ze),(X(D(te)),yy,LOW) if out_ else (X(D(te+.06)),yc,ze)]
            I.tube(fillet(R_,.08,3),.02,'dark',8) if HI else (I.bar(R_[1],R_[2],.02,'dark'),out_ and I.bar(R_[2],R_[3],.02,'dark'))
            for tq in ((-.10,) if out_ else (-.10,.15)): I.bar((X(D(tq)),yy,zrl(tq)),(X(D(tq)),yc,zrl(tq)),.012,'dark')
        xx=X(edge-s*.02)+s*.014               # upper saloon: one screen on each end wall, in a black housing
        W,H=.92,.18; o=np.array((xx+s*.016,-s*W/2,3.80)); ex=np.array((0,s*1.,0)); ey=np.array((0,0,1.)); N['court']+=1
        Pp=[(-W/2-.15,3.60),(W/2+.15,3.60),(W/2+.15,3.98),(W/2+.03,4.12),(-W/2-.03,4.12),(-W/2-.15,3.98)]      # grey plate, top corners cut
        xf=xx+s*.012; I.poly([(xf,s*y_,z_) for y_,z_ in Pp][::(1 if s>0 else -1)],[(lambda u:(u[0]+.01+.001*i,u[1]+.01+.001*(i%2)))(sw_uv('shell')) for i in range(6)],(s,0,0))
        for (y0_,z0_),(y1_,z1_) in zip(Pp,Pp[1:]+Pp[:1]):
            nv=np.array((0.,z1_-z0_,-(y1_-y0_))); nv/=np.linalg.norm(nv); I.sw([(xx,s*y0_,z0_),(xx,s*y1_,z1_),(xf,s*y1_,z1_),(xf,s*y0_,z0_)],'shell',(0,-s*nv[1],-nv[2]))
        SC.sw([tuple(o),tuple(o+ex*W),tuple(o+ex*W+ey*H),tuple(o+ey*H)],'p_bienv',tuple(np.cross(ex,ey))); bezel(o,ex,ey,W,H,.010)
    # seats after the user's plan
    for s,edge in ((-1,a),(1,b)):        # rows of three on a chest: lower saloon behind the upper stairs, upper saloon across from them
        q=edge-s*(.02+OFF); I.box(*sorted((X(edge-s*.04),X(edge-s*.46))),*sorted((-s*.055,-s*1.36)),LOW,LOW+.32,'shell','grey')
        q=edge-s*(.02+OFF); Xe=lambda t:X(edge-s*t); zt3=DECK+.32
        tB3=T0+ND*TD; ZS3=CE+(0-T0)/(tB3-T0)*(CLG-CE)+.06; t1=tB3*(ZS3-zt3)/(ZS3-DECK)      # over the lower stairs the chest stands on the raised floor
        I.box(*sorted((Xe(.04),Xe(.46))),*sorted((s*1.0,s*1.40)),DECK,zt3,'grey')      # behind the white face of the lower stairs well (y .98); I.box(*sorted((Xe(tB3),Xe(.46))),*sorted((s*.002,s*.98)),DECK,zt3,'grey')
        I.sw([(Xe(t1),s*.002,zt3),(Xe(tB3),s*.002,zt3),(Xe(tB3),s*.98,zt3),(Xe(t1),s*.98,zt3)],'grey',(0,0,1))
    [rect(a+RU0,b-RU0,*sorted((s*.92,s*1.34)),LOW+.003,1,'ifloor_d') for s in (1,-1)]
    zc=CLG
    if OPT['mid']: I.box(X(a+1.34),X(a+T0+ND*TD),-1.37,-.86,LOW,zc,'white')         # technical cabinet beside the front lower passage: middle car only
    for k in range(5 if OPT['mid'] else 0): I.sw([(X(a+.42),-.852,zc-.30+k*.045),(X(m-1.85),-.852,zc-.30+k*.045),(X(m-1.85),-.852,zc-.28+k*.045),(X(a+.42),-.852,zc-.28+k*.045)],'black',(0,1,0))
    p=(b-a-.04)/4
    cs=[a+.02+(i+.5)*p for i in range(4)]
    return OUT
def drv_doors(I,X):
    """driver's doors: partition door, saloon side and cab side; side doors seen from the cab"""
    ya,yb,y=-.36,.46,.05
    for x,o,z0 in ((X(CAB+.02),-1,FL),(X(CAB-.03),1,CFL+.02)):
        z1=3.24; bx=lambda t0,t1,y0,y1,a,b,nm: I.box(*sorted((x+o*t0,x+o*t1)),y0,y1,a,b,nm)
        bx(0,.030,ya-.07,ya,z0,z1+.07,'grey'); bx(0,.030,yb,yb+.07,z0,z1+.07,'grey'); bx(0,.030,ya,yb,z1,z1+.07,'grey')      # frame
        bx(0,.006,ya,yb,z0,z1,'black'); bx(.006,.020,ya+.008,yb-.008,z0+.015,z1-.008,'shell')      # joint, leaf
        bx(.020,.023,ya+.03,yb-.03,z0+.03,z0+.25,'steel')                                          # kick plate
        bx(.020,.024,-.02,.12,2.62,2.82,'black'); bx(.024,.026,-.005,.105,2.635,2.805,'cove')           # spy window
        if HI:
            h=yb-.10; bx(.020,.026,h-.028,h+.028,2.05,2.32,'metal'); bx(.026,.032,h-.016,h+.016,2.10,2.135,'black')
            I.tube([(x+o*.02,h,2.25),(x+o*.07,h,2.25)],.011,'metal',10); I.tube([(x+o*.07,h+.008,2.25),(x+o*.07,h-.13,2.25)],.011,'metal',10)
            for z in (z0+.25,2.1,z1-.25): I.tube([(x+o*.026,ya-.004,z-.06),(x+o*.026,ya-.004,z+.06)],.012,'grey',8)
    for s in (1,-1):
        a,b,z0,z1=1.90,2.70,CFL+.02,3.16; W=lambda d,z,k=.036:(X(d),s*(wz(z)-k),z)
        def strip(d0,d1,u,v,nm,k=.036): I.sw([W(d0,u,k),W(d1,u,k),W(d1,v,k),W(d0,v,k)],nm,(0,-s,0))
        for k,w,nm in ((.034,.055,'grey'),(.037,.014,'black')):                  # frame and joint
            for p,q in ((a-w,a),(b,b+w)): strip(p,q,z0,2.9,nm,k); strip(p,q,2.9,z1+w,nm,k)
            strip(a,b,z1,z1+w,nm,k)
        strip(a+.02,b-.02,z0+.03,z0+.28,'steel')
        if HI:
            hd=2.58; strip(hd-.03,hd+.03,2.0,2.28,'metal',.042)
            x,y,_=W(hd,2.2,.04); I.tube([(x,y,2.2),(x,y-s*.05,2.2)],.011,'metal',10); I.tube([(x-.005,y-s*.05,2.2),(x+.12,y-s*.05,2.2)],.011,'metal',10)
            for d in (1.955,2.645): I.tube(fillet([W(d,1.62),W(d,1.62,.085),W(d,2.02,.085),W(d,2.02)] if d>2 else [W(d,1.75),W(d,1.75,.085),W(d,2.75,.085),W(d,2.75)],.03),.012,'yellow',8)
            strip(hd-.04,hd+.04,2.45,2.53,'red',.042); strip(hd-.03,hd+.03,2.47,2.51,'white',.044)
def cab(I,SC,X,cx):
    """driver's cab: crescent desk, screens, controls, side panels"""
    def obox(c,r,w,h,t,nm,face=None,tilt=0.,m=None):
        """box facing the driver: centre c, r = angle of the normal (from the driver to the panel), tilt = top leaning away"""
        f=np.array([np.cos(r),np.sin(r),0]); R=np.array([np.sin(r),-np.cos(r),0]); U=f*np.sin(tilt)+np.array([0,0,np.cos(tilt)]); Nn=np.cross(R,U); c=np.array(c,float)
        F=[c+R*a+U*b for a,b in ((-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2))]; B=[p-Nn*t for p in F]
        (m or I).sw(F,face or nm,Nn)
        if t:
            for k in range(4): l=(k+1)%4; I.sw([F[k],F[l],B[l],B[k]],nm,np.mean([F[k],F[l]],0)-c)
    KN=[(.756,0.),(.756,.39),(.736,.43),(.70,.445),(.45,.445),(.25,.70)]      # inner edge of the desk (half, seen from above, from the driver), measured on the photo laid flat (outils/redresse.py): straight front 76 cm ahead, knee space 89 cm wide with straight sides
    def dl(a):                            # from the round edge (R .73) to that outline, along the ray at angle a
        u=np.array((np.cos(a),abs(np.sin(a))))
        for p,q in zip(KN,KN[1:]):
            p,q=np.array(p),np.array(q); M_=np.array((u,p-q)).T
            if abs(np.linalg.det(M_))<1e-9: continue
            r,s=np.linalg.solve(M_,p)
            if -1e-6<=s<=1+1e-6 and r>0: return r-.73
        return 0.
    ac=np.degrees(np.arctan2(.445,.70)); A=np.radians(sorted(set(np.round(np.r_[np.linspace(-68,68,25 if HI else 7),[-ac,ac]],4)))); P=lambda R,a,z: (X(cx)+R*np.cos(a),R*np.sin(a),z)      # the desk stops in front of the cab doors
    DZ=-.08; ZT=1.972+DZ; ZC=2.318+DZ      # desk top and top of the cover, lowered from the measured values: thinner above the windscreen sill (2.20)
    def of(a):                            # the screen band comes towards the driver at both ends: the side consoles are part of it (photos from the sides)
        d=np.degrees(a); return float(np.interp(-d,[0,39.6,45,51.7,62.6,68],[0,0,.03,.075,.10,.10]) if d<0 else np.interp(d,[0,39.6,50,57.8,62.6,68],[0,0,.03,.087,.10,.10]))
    def cons(a):                          # console texture: right (gauges next to the screens) / left (small screen at the outer end), u from 0 to 1
        d=np.degrees(a); s=(abs(d)-39.6)/(68-39.6); return None if s<-1e-6 else ('c_right',s) if d<0 else ('c_left',1-s)
    def out(a,z=2.21,mg=.03):                    # desk front: just behind the windscreen and walls
        R=1.2
        while R<1.75:
            d=cx-(R+.02)*np.cos(a); y=abs((R+.02)*np.sin(a))
            if y>1.37 or d<nd(y/1.5,z)+mg: break
            R+=.02
        return R
    S1=[(1.05,CFL),(.80,1.42),(.73,1.80+DZ),(.70,1.90+DZ)]; S2=[(.70,1.90+DZ),(.695,1.945+DZ),(.71,1.965+DZ),(.73,ZT)]      # down to the floor: closes the nose
    L1=[(r,z+DZ) for r,z in ((1.18,2.260),(1.10,2.255),(1.092,2.265),(1.090,2.285),(1.098,2.303),(1.12,2.312),(1.25,2.318))]      # cover over the screen band; band from R 1.08 at the desk top, leaning back 19.4 deg, up to 2.26 (photo laid on its planes: outils/bandeau.py)
    for a,b in zip(A,A[1:]):
        m=(a+b)/2; f=np.array([np.cos(m),np.sin(m)])
        def strip(R0,z0,R1,z1,nm,o,s0=0,s1=0,k0=0,k1=0,uv=None):
            q=[P(R0+s0*dl(b)-k0*of(b),b,z0),P(R0+s0*dl(a)-k0*of(a),a,z0),P(R1+s1*dl(a)-k1*of(a),a,z1),P(R1+s1*dl(b)-k1*of(b),b,z1)]; n_=(f[0]*o[0],f[1]*o[0],o[1])
            I.quad(q,uv,n_) if uv else I.sw(q,nm,n_)
        knee=abs(a)<=np.radians(ac)+1e-9 and abs(b)<=np.radians(ac)+1e-9      # knee space: open under the front of the desk, between the two arms
        if knee:
            xb=1.10; zu=1.90+DZ; I.sw([P(.70+dl(b),b,zu),P(.70+dl(a),a,zu),P(xb/np.cos(a),a,zu),P(xb/np.cos(b),b,zu)],'cove',(0,0,-1))      # underside
            I.sw([P(xb/np.cos(b),b,CFL),P(xb/np.cos(a),a,CFL),P(xb/np.cos(a),a,zu),P(xb/np.cos(b),b,zu)],'black',(-1,0,0))      # back wall, dark as on the photo
            I.sw([P((xb-.30)/np.cos(b),b,CFL+.02),P((xb-.30)/np.cos(a),a,CFL+.02),P((xb-.02)/np.cos(a),a,CFL+.14),P((xb-.02)/np.cos(b),b,CFL+.14)],'dark',(-.4,0,1))      # footrest
        else:
            for (r0,z0),(r1,z1) in zip(S1,S1[1:]): strip(r0,z0,r1,z1,'cove',(-1,0),1,1)
        for (r0,z0),(r1,z1) in zip(S2,S2[1:]): strip(r0,z0,r1,z1,'desk',(-1,.6),1,1)
        strip(.73,ZT,1.08,ZT,'desk',(0,1),1,0,0,1)
        ca,cb=cons(a),cons(b)
        if ca and cb:                     # side console: textured band
            u0,v0,u1,v1=sw_uv(ca[0]); U=lambda s_:u0+(u1-u0)*s_; strip(1.08,ZT,1.18,2.26+DZ,None,(-1,.35),0,0,1,1,[(U(cb[1]),v1),(U(ca[1]),v1),(U(ca[1]),v0),(U(cb[1]),v0)])
        else: strip(1.08,ZT,1.18,2.26+DZ,'cove',(-1,.35),0,0,1,1)
        for n,((r0,z0),(r1,z1)) in enumerate(zip(L1,L1[1:])): strip(r0,z0,r1,z1,'desk',(0,-1) if n==0 else (-1,.1) if n<3 else (-.4,1),0,0,1,1)
        ra,rb_=out(a),out(b); I.sw([P(1.25-of(b),b,ZC),P(1.25-of(a),a,ZC),P(ra,a,2.20),P(rb_,b,2.20)],'desk',(0,0,1))      # the top slopes down to the windscreen, met at 2.20 (photo)
        I.sw([P(rb_,b,2.20),P(ra,a,2.20),P(ra,a,1.9),P(rb_,b,1.9)],'cove',(f[0],f[1],0))
        if abs(m)<.62:                    # demister grille along the windscreen
            zg=lambda r,rr:2.20+(rr-r)/(rr-1.25)*(ZC-2.20)+.004      # on the slope
            I.sw([P(rb_-.12,b,zg(rb_-.12,rb_)),P(ra-.12,a,zg(ra-.12,ra)),P(ra-.01,a,zg(ra-.01,ra)),P(rb_-.01,b,zg(rb_-.01,rb_))],'lightgrey',(0,0,1)); I.sw([P(rb_-.105,b,zg(rb_-.105,rb_)+.002),P(ra-.105,a,zg(ra-.105,ra)+.002),P(ra-.03,a,zg(ra-.03,ra)+.002),P(rb_-.03,b,zg(rb_-.03,rb_)+.002)],'c_grid',(0,0,1))
    for s_k in (1,-1):                    # knee space: side walls, from the arms of the desk to the back wall
        y_=s_k*.445; I.sw([(X(cx)+.70,y_,CFL),(X(cx)+1.10,y_,CFL),(X(cx)+1.10,y_,1.90+DZ),(X(cx)+.70,y_,1.90+DZ)],'cove',(0,-s_k,0))
        a_=np.radians(ac)*s_k; I.poly([(X(cx)+.70,y_,1.90+DZ),(X(cx)+.70,y_,CFL),P(1.05+dl(a_),a_,CFL),P(.80+dl(a_),a_,1.42),P(.73+dl(a_),a_,1.80+DZ)],[sw_uv('cove')[:2]]*5,(-1,-s_k,0))
    for e in (A[0],A[-1]):                # desk ends
        de=dl(e); I.sw([P(.70+de,e,1.42),P(1.36,e,1.42),P(1.36,e,ZT),P(.70+de,e,ZT)],'cove',(-1,0,0)); I.sw([P(1.05+de,e,CFL),P(1.36,e,CFL),P(1.36,e,1.42),P(.80+de,e,1.42)],'cove',(-1,0,0))
        s_=np.sign(e); x_,y_=P(1.36,e,0)[:2]; I.sw([(x_,y_,CFL),(x_,s_*1.48,CFL),(x_,s_*1.48,3.46),(x_,y_,3.46)],'interior',(-1,0,0))      # pillar from the desk end to the wall, floor to ceiling: hides the inside of the nose
        re_=out(e); ze_=2.20+max(re_-1.36,0)/max(re_-1.25,1e-3)*(ZC-2.20); I.sw([P(1.06-of(e),e,ZT),P(1.36,e,ZT),P(1.36,e,ze_),P(1.06-of(e),e,ZC)],'desk',(-1,0,0))
    # instrument panel, left to right
    TB=np.tan(np.radians(19.4)); RZ=lambda z:1.08+(z-ZT)*TB      # the band, from the photo laid on its planes (outils/bandeau.py)
    dg=np.radians; scr=lambda ang,w,h,nm,m=None,z=2.165,R=None: obox(P((R or RZ(z)-.004),dg(ang),z),dg(ang),w,h,0 if m else .03,'black',nm,np.radians(19.4),m)
    for ang,nm,m,w,h,z in ((29.1,'c_d1',SC,.29,.22,2.157),(7.9,'c_d2',None,.245,.20,2.165),(-6.9,'c_d3',None,.245,.20,2.167),(-29.6,'c_d4',SC,.29,.22,2.187)):      # centres, sizes measured on the photo
        if m: scr(ang,w+.014,h+.014,'black',None,z+DZ)
        scr(ang,w,h,nm,m,z+DZ,RZ(z+DZ)-(.014 if m else .004))
    scr(17.0,.12,.17,'c_mid',z=2.182+DZ); scr(-16.9,.12,.17,'c_mid',z=2.183+DZ)
    # left wall: white panel, two large screens, buttons; air vents on both sides
    for z in (2.665,3.05): obox((X(1.50),1.20,z),dg(52),.50,.37,.04,'black'); obox((X(1.50)-.007,1.193,z),dg(52),.43,.30,0,'cabscreen','c_wall')
    obox((X(1.49),1.24,2.74),dg(52),.60,1.02,.03,'white')
    rw=dg(52); Rw=np.array((np.sin(rw),-np.cos(rw),0)); Nw=np.array((np.cos(rw),np.sin(rw),0)); pc=np.array((X(1.50),1.20,2.37))-Rw*.02-Nw*.006      # left wall as on the photo of the pillar: black plate under the lower screen, the air vent forward of it
    obox(tuple(pc),rw,.27,.20,.012,'black','c_btn')
    k_=pc-Rw*.085-np.array((0,0,.055))-Nw*.012; I.tube([tuple(k_),tuple(k_-Nw*.025)],.017,'black',10); I.tube([tuple(k_-Nw*.025-np.array((0,0,.012))),tuple(k_-Nw*.025+np.array((0,0,.012)))],.006,'dark',6)      # 'Normal / Ecran 2' selector
    a_=dg(64.8); ur=np.array((np.cos(a_),np.sin(a_),0)); B0=np.array(P(1.08-of(a_),a_,ZT)); up=ur*np.sin(np.radians(19.4))+np.array((0,0,np.cos(np.radians(19.4)))); nb=-ur*np.cos(np.radians(19.4))+np.array((0,0,np.sin(np.radians(19.4))))      # telephone hung on the band at the outer end of the left console, next to its small screen (photo): up the slope, out of it
    ph=lambda s_,o:tuple(B0+up*s_+nb*o)
    I.tube([ph(.04,.024),ph(.27,.024)],.022,'black',8); I.tube([ph(.02,.036),ph(.09,.036)],.032,'black',8); I.tube([ph(.22,.036),ph(.29,.036)],.032,'black',8); I.tube([ph(.235,.07),ph(.275,.07)],.018,'grey',8)      # grip, mouthpiece, earpiece
    I.tube([ph(.05,.006),ph(.26,.006)],.026,'dark',6)      # cradle
    I.tube([ph(.03,.02)]+[tuple(np.array(ph(.0,.05))+np.array((.018*np.cos(k*1.4),.018*np.sin(k*1.4),-.010*k))) for k in range(10)],.005,'black',5)      # coiled cord
    def vent(c,ax,rv):                    # round air vent on a wall panel: c centre, ax out of the panel, rv along it (photo of the left pillar)
        uv_=np.cross(ax,rv); pr=[(0,.006),(.034,.006),(.038,.014),(.056,.017),(.062,.011),(.062,0)]; nm=['black','black','white','white','white']; n=16 if HI else 8
        for m,((r0,h0),(r1,h1)) in enumerate(zip(pr,pr[1:])):
            for k in range(n):
                t0,t1=2*np.pi*k/n,2*np.pi*(k+1)/n; Q=lambda r,t,h:tuple(c+ax*h+r*(np.cos(t)*rv+np.sin(t)*uv_)); tm=(t0+t1)/2; rd=np.cos(tm)*rv+np.sin(tm)*uv_
                I.sw([Q(r0,t0,h0),Q(r0,t1,h0),Q(r1,t1,h1),Q(r1,t0,h1)],nm[m],-rd*(h1-h0)+ax*(r1-r0))
        for k in range(3): t=np.pi/2+k*2*np.pi/3; I.tube([tuple(c+ax*.012+.048*(np.cos(t)*rv+np.sin(t)*uv_)),tuple(c+ax*.019+.048*(np.cos(t)*rv+np.sin(t)*uv_))],.0045,'lightgrey',5)
        for k in range(3): I.tube([tuple(c+ax*.009+(k-1)*.016*uv_-rv*.024),tuple(c+ax*.009+(k-1)*.016*uv_+rv*.024)],.004,'grey',4)      # slats
    for s_ in (1,-1):
        Mr=np.array((1,s_,1)); vc=(np.array((X(1.50),1.20,2.43))+Rw*.20-Nw*.012)*Mr
        vent(vc,-Nw*Mr,Rw*Mr)
        if s_<0: obox((X(1.49),-1.24,2.74),dg(-52),.60,1.02,.03,'white')
    # ceiling of the front of the cab, flat, just above the windscreen: under the destination display and the headlight, nothing of the nose seen from the seat
    ZL=3.03; fr=lambda y,z:min(nose_pt(y,z,-.025)[0],X(.90)); YL=np.linspace(-1.06,1.06,9 if HI else 5)
    for y0,y1 in zip(YL,YL[1:]): I.sw([(fr(y0,ZL),y0,ZL),(fr(y1,ZL),y1,ZL),(X(1.62),y1,ZL),(X(1.62),y0,ZL)],'ceil',(0,0,-1))      # under the destination display, up to the blind housing
    for s_ in (1,-1):                     # on both sides, over the wall panels: higher ceiling, closed down to the windscreen
        YC=s_*np.linspace(1.06,1.47,4)
        for y0,y1 in zip(YC,YC[1:]):
            for z0,z1 in ((3.02,3.21),(3.21,3.40)): I.sw([(fr(y0,z0),y0,z0),(fr(y1,z0),y1,z0),(fr(y1,z1),y1,z1),(fr(y0,z1),y0,z1)],'ifloor_d',(-1,0,0))
            I.sw([(fr(y0,3.40),y0,3.40),(fr(y1,3.40),y1,3.40),(X(1.45),y1,3.40),(X(1.45),y0,3.40)],'ceil',(0,0,-1))
        y_=s_*1.06; zs=[ZL,3.21,3.40]; I.poly([(fr(y_,ZL),y_,ZL),(X(1.62),y_,ZL),(X(1.62),y_,3.40),(fr(y_,3.40),y_,3.40),(fr(y_,3.21),y_,3.21)],[sw_uv('ifloor_d')[:2]]*5,(0,s_,0))      # step between both ceilings
        I.sw([(X(1.45),y_,3.40),(X(1.45),s_*1.47,3.40),(X(1.45),s_*1.47,3.455),(X(1.45),y_,3.455)],'ceil',(-1,0,0))
    # blind and destination-display housing
    hx,hb=X(1.29),X(1.62); I.sw([(hb,-1.06,3.03),(hb,1.06,3.03),(hb,1.06,3.46),(hb,-1.06,3.46)],'ifloor_d',(-1,0,0))
    I.sw([(hx,-1.06,3.06),(hx,1.06,3.06),(hx,1.06,3.54),(hx,-1.06,3.54)],'cove',(1,0,0))
    for s in (1,-1): I.sw([(hx,s*1.06,3.06),(hb,s*1.06,3.06),(hb,s*1.06,3.5),(hx,s*1.06,3.5)],'cove',(0,s,0))
    # rear wall: door to the saloon, electrical cabinet
    xb=X(CAB-.03)
    I.box(X(3.31),X(2.96),-1.40,-.50,CFL,3.30,'shell')
    if not HI: return
    for k in range(3): I.sw([(X(2.958),-.58,1.55+k*.6),(X(2.958),-1.3,1.55+k*.6),(X(2.958),-1.3,1.95+k*.6),(X(2.958),-.58,1.95+k*.6)],'c_grid' if k==0 else 'interior',(1,0,0)); I.box(X(2.96),X(2.935),-.72,-.68,1.72+k*.6,1.84+k*.6,'black')
    I.lathe([(.09,CFL+.05),(.09,CFL+.45),(.05,CFL+.52),(.03,CFL+.6),(0,CFL+.6)],(X(3.22),1.1),['red','red','black','black'],n=14)
    Zt=ZT; T=lambda R,ang: P(R,dg(ang),0)[:2]
    def knob(R,ang,prof,names,k=1.): I.lathe([(r*k,Zt+h*min(1,k+.25)) for r,h in prof],T(R,ang),names,n=20)      # k: size measured on the photo
    pol=lambda x,y:(float(np.hypot(x,y)),float(np.degrees(np.arctan2(y,x))))      # controls placed from the photo laid flat: (x forward, y to the left) from the driver
    knob(*pol(.655,.70),[(.098,0),(.098,.006),(.088,.012),(.05,.012),(.05,.004),(.044,.004),(.044,.038),(.052,.04),(.055,.062),(.05,.085),(.03,.094),(0,.095)],['black']*5+['dark','white','red','red','red','red'],.62)
    knob(*pol(.672,-.69),[(.07,0),(.07,.014),(.052,.016),(.052,.026),(.062,.03),(.064,.046),(.05,.062),(0,.066)],['white','white','dark','blue','blue','blue','blue'],.78)
    for R,ang,nm in ((*pol(.647,.561),'white'),(*pol(.73,.539),'yellow'),(*pol(.656,-.561),'yellow'),(*pol(.939,.306),'white')): knob(R,ang,[(.026,0),(.026,.008),(.019,.01),(.019,.022),(0,.024)],['black','black',nm,nm])
    for R,ang in ((*pol(1.0,.456),),(*pol(1.03,.367),),(*pol(.95,-.428),),(*pol(.93,.40),)): knob(R,ang,[(.02,0),(.02,.02),(.014,.022),(.014,.04),(0,.042)],'black')
    knob(*pol(.739,-.522),[(.045,0),(.045,.01),(.04,.014),(0,.014)],['lightgrey','black','black'])
    u,v=T(*pol(.95,-.30)); I.box(u-.07,u+.07,v-.035,v+.035,Zt,Zt+.012,'black'); I.tube([(u+.02,v,Zt),(u+.035,v,Zt+.11)],.011,'dark',8)      # traction / braking handle
    I.lathe([(0,Zt+.09),(.022,Zt+.095),(.034,Zt+.13),(.028,Zt+.165),(0,Zt+.178)],(u+.035,v),'black',n=16)
    # cover plates of the desk top, seen from above from the driver (x forward, y to the left), as on the photo:
    # left plate (emergency button, white and yellow buttons), centre plate (traction handle), right plate (blue button)
    PL=[[(1.05,.26),(.822,.26),(.812,.45),(.53,.60),(.53,.84),(.86,.80),(1.04,.62)],      # left: one plate with a step (square white button above, emergency, yellow and white buttons below)
        [(.844,-.067),(1.06,-.067),(1.06,-.383),(.844,-.383)],                              # centre: plate of the traction handle
        [(.844,-.383),(.739,-.461),(.583,-.522),(.578,-.717),(.622,-.789),(.961,-.628)]]    # right: plate of the blue button
    W_=lambda x,y,z:(X(cx)+x,y,z); z=Zt+.002
    for poly in PL:
        cc=np.mean(poly,0)
        for p,q in zip(poly,poly[1:]+poly[:1]):
            p,q=np.array(p),np.array(q); d=(q-p)/np.linalg.norm(q-p); n=np.array((-d[1],d[0]))*.002
            I.sw([W_(*(p-n),z),W_(*(q-n),z),W_(*(q+n),z),W_(*(p+n),z)],'cove',(0,0,1))
        for p in poly:                    # a screw in each corner
            s=np.array(p)+(cc-np.array(p))/np.linalg.norm(cc-np.array(p))*.025; I.lathe([(.006,z),(.006,z+.003),(0,z+.003)],(X(cx)+s[0],s[1]),'lightgrey',n=8)
    a=dg(22); I.tube(fillet([P(1.13,a,2.24+DZ),P(1.07,a,2.29+DZ),P(.98,a,2.37+DZ),P(.84,a,2.40+DZ)],.08,6),.009,'black',8); I.tube([P(.85,a,2.395+DZ),P(.76,a,2.44+DZ)],.022,'dark',12); u,v,z=P(.755,a,2.442+DZ); I.lathe([(0,z-.026),(.018,z-.02),(.026,z),(.018,z+.02),(0,z+.026)],(u,v),'black',n=12)      # microphone
    for s in (1,-1):                      # air vents, struts, A pillars, blind brackets
        I.tube([(X(.98),s*1.20,2.28),(X(1.28),s*1.16,3.05)],.007,'black',6); I.tube([(X(.98),s*1.20,2.28),(X(1.06),s*1.195,2.48)],.013,'dark',8)
        I.box(X(1.72),X(1.60),*sorted((s*.98,s*1.02)),2.98,3.12,'black')
    I.tube([(X(1.66),-.98,3.03),(X(1.66),.98,3.03)],.04,'dark',12); I.box(X(1.68),X(1.64),-.97,.97,2.94,2.965,'lightgrey'); I.sw([(X(1.66),-.96,2.965),(X(1.66),.96,2.965),(X(1.66),.96,3.0),(X(1.66),-.96,3.0)],'cove',(-1,0,0))
    for x0 in (2.3,2.9):                  # ceiling lamps and speaker
        I.box(X(x0+.2),X(x0),-.35,.35,3.42,3.45,'white')
    for ang,nm in ((-20,'white'),(-30,'seat_g'),(22,'white')): obox(P(.712+dl(dg(ang)),dg(ang),1.857+DZ),dg(ang),.10,.035,0,'black','black',-.2); obox(P(.708+dl(dg(ang)),dg(ang),1.857+DZ),dg(ang),.02,.02,0,nm,nm,-.2)
def _tri(M,a,b,c,nm,o):
    u=sw_uv(nm); n=np.cross(np.subtract(b,a),np.subtract(c,a)); q=(a,b,c) if n[2]*o>0 else (a,c,b)
    M.tri(*q,(u[0],u[1]),(u[2],u[1]),(u[2],u[3]))
def nose_pt(y,z,off=.02):
    d=nd(abs(y)/wn(z),z); return (LEAD/2-d+off,y,z)
NOSTICK=False; PANELS={}; PANF={}
def leaf(kind,c,side,k):
    """k=-1: leaf towards the front end, +1 towards the rear; returns (panel, glass)"""
    L=L_[kind]; M=Mesh(); G=Mesh(); Pe=Mesh(); Pi=Mesh(); Ro=Mesh(); Ri=Mesh(); X=lambda d:L/2-d; a,b=sorted((c,c+k*dwk(kind))); PS_=PROF_S
    DWN=dwin(kind); w0,w1=sorted((c+k*DWN[0],c+k*DWN[1])); R=[p for p in rows(PS_,tuple(DWN[2:])+(DZ0,DZ1,DZL)) if DZ0-1e-6<=p[1]<=DZL+1e-6]      # leaf up to the lintel
    yw=wz(DZ1); g_=np.sign(b-a)      # moving member of the drawer slide: a taller flat rail fixed to the leaf, in front of the fixed one; still 80 % on it when the leaf is fully open
    yr_=wz((DZ1+DZL)/2)-.022      # front of the fixed rails
    zm_=(DZ1+DZL)/2; z0_,z1_=((zm_,DZL-.004) if k==-side else (DZ1+.004,zm_))      # moving member: the half of the recess of its fixed rail, as long as both leaves
    M.box(*sorted((X(c+k*DW),X(c-k*DW))),*sorted((side*(yr_-.09),side*(yr_+.01))),z0_,z1_,'metal')      # from the outer edge of the leaf across the other leaf: the part past the leaf is on the fixed rail's side      # moving member: 10 cm deep, so that it stays against the front of the fixed one through the 9 cm the leaf comes out
    for e,f in ((a,w0),(w0,w1),(w1,b)):
        for (y0,z0,_),(y1,z1,_) in zip(R,R[1:]):
            gl=e==w0 and inside([(w0,w1)+DWN[2:]],(e+f)/2,(z0+z1)/2); cs=((e,y0,z0),(f,y0,z0),(f,y1,z1),(e,y1,z1))
            q=[(X(d),side*(y+(-.025 if gl else .015)),z) for d,y,z in cs]      # the pane sits 4 cm inside the outer face of the leaf
            (G if gl else M).quad(q,[suv(kind,L,d,z,side) for d,y,z in cs],(0,side,0))
            if not gl and z1<=DZ1+1e-6: ul=sw_uv('lightgrey'); M.quad([(x,y-side*.06,z) for x,y,z in q],[(ul[0]+.002,ul[1]+.002)]*4,(0,-side,0))
    rr=.12; zb,zt=DWN[2],DWN[3]; arc=[]      # outside: the corners of the pane opening are closed by the leaf, then a black rubber reveal down to the recessed pane
    for cd,cz,t0,cc in ((w1-rr,zt-rr,0,(w1,zt)),(w0+rr,zt-rr,90,(w0,zt)),(w0+rr,zb+rr,180,(w0,zb)),(w1-rr,zb+rr,270,(w1,zb))):
        pts=[(cd+rr*np.cos(v),cz+rr*np.sin(v)) for v in np.radians(t0+np.linspace(0,90,7))]; arc+=pts
        for (d0,z0),(d1,z1) in zip(pts,pts[1:]):
            tri=[cc,(d0,z0),(d1,z1)]; M.poly([(X(d),side*(wz(z)+.015),z) for d,z in tri],[suv(kind,L,d,z,side) for d,z in tri],(0,side,0))
    xc_,zc_=X((w0+w1)/2),(zb+zt)/2
    for (d0,z0),(d1,z1) in zip(arc,arc[1:]+arc[:1]):
        if abs(d0-d1)<1e-9 and abs(z0-z1)<1e-9: continue
        dm,zm=(d0+d1)/2,(z0+z1)/2
        M.sw([(X(d0),side*(wz(z0)+.015),z0),(X(d1),side*(wz(z1)+.015),z1),(X(d1),side*(wz(z1)-.025),z1),(X(d0),side*(wz(z0)-.025),z0)],'black',(xc_-X(dm),0,zc_-zm))
    x=X((w0+w1)/2); y=side*(wz(2.6)-.02); e=side*.2      # outer sticker on the recessed pane
    lining(M,G,lambda z:wz(z)-.048,X,side,(w0,w1)+DWN[2:],.12,'flat',gw=.035,mg=.045); yi=side*(wz(2.6)-.058); sa,sb=stick(kind)      # door panes: rounded rectangles with 12 cm corners (photos)
    if not NOSTICK:      # 'TRAIN EN ESSAI' stickers: trial livery only
        M.sw([(x-e,yi,sa),(x+e,yi,sa),(x+e,yi,sb),(x-e,yi,sb)],'sticker',(0,-side,0))
        M.sw([(x+e,y,sa),(x-e,y,sa),(x-e,y,sb),(x+e,y,sb)],'sticker',(0,side,0))
    if HI:
        dq=lambda d,z,n=.05:(X(d),side*(wz(z)-n),z); e1=c+k*.028
        for z0,z1 in ((DZ0+.02,2.89),(2.89,DZL)):      # joint of the leaves: no higher than the lintel
            M.sw([dq(c,z0),dq(e1,z0),dq(e1,z1),dq(c,z1)],'black',(0,-side,0))
        # on the line of the handles, the same outside and inside: hollow grey handle in the middle of the height;
        # left leaf (seen from outside): opening button below it; right leaf: black button, wheelchair button above (power cars)
        h=c+k*.10; xh=X(h); left=k==-side; mot=kind=='lead'      # wheelchair help: end cars only
        for o,yf in ((1,lambda z,e:side*(wz(z)+.015+e)),(-1,lambda z,e:side*(wz(z)-.045-e))):
            nn=(0,o*side,0); B=lambda x0,x1,z0,z1,e,nm:M.sw([(x0,yf(z0,e),z0),(x1,yf(z0,e),z0),(x1,yf(z1,e),z1),(x0,yf(z1,e),z1)],nm,nn)
            B(xh-.030,xh+.030,2.195,2.355,.003,'steel'); B(xh-.019,xh+.019,2.215,2.335,.004,'dark')
            for x0,x1,z0,z1 in ((xh-.030,xh+.030,2.195,2.355),): 
                for zz,on in ((z0,-1),(z1,1)): M.sw([(x0,yf(zz,0),zz),(x1,yf(zz,0),zz),(x1,yf(zz,.003),zz),(x0,yf(zz,.003),zz)],'steel',(0,0,on))
            def disc(z,r,e,nm,mesh=M,n=14):
                u=sw_uv(nm) if nm else (.75,.25,.751,.251); P_=[(xh+r*np.cos(q),yf(z,e),z+r*np.sin(q)) for q in 2*np.pi*np.arange(n)/n]; mesh.poly(P_,puv(P_,(u[0]+u[2])/2,(u[1]+u[3])/2),nn)
            if left:
                z=2.01; disc(z,.045,.004,'black')
                for mesh,e in ((Ro if o>0 else Ri,.006),):   # green ring: waits in the middle of the leaf, comes out during the door sequence
                    u=(.75,.25); mesh.poly([(xh+.032*np.cos(q),yf(z,e)-o*side*.036,z+.032*np.sin(q)) for q in 2*np.pi*np.arange(14)/14],[u]*14,nn)
                for sg in (1,-1):                # < >: black strokes on the ring
                    for z0_,z1_ in ((.012,0),(0,-.012)):
                        p0,p1=np.array((sg*.006+sg*.012*abs(z0_)/.012*0,z0_)),None
                        a_=(xh+sg*(.007+.010*(abs(z0_)>0)),z+z0_); b_=(xh+sg*(.007+.010*(abs(z1_)>0)),z+z1_)
                        a_,b_=(xh+sg*(.006 if z0_ else .017),z+z0_),(xh+sg*(.006 if z1_ else .017),z+z1_)
                        dz_=.0025; M.poly([(a_[0],yf(z,.008),a_[1]+dz_),(b_[0],yf(z,.008),b_[1]+dz_),(b_[0],yf(z,.008),b_[1]-dz_),(a_[0],yf(z,.008),a_[1]-dz_)],[(sw_uv('black')[0]+.003,sw_uv('black')[1]+.003)]*4,nn)
            else:
                for z in ((2.66,2.91) if mot else (2.91,)): disc(z,.040,.004,'black'); disc(z,.030,.006,'dark')
                if mot:                    # wheelchair pictogram (texture of the screens), lit green on the black button
                    z=2.91; r=.027; cu,cv,hu,hv=(PIC[0]+PIC[2])/2,(PIC[1]+PIC[3])/2,(PIC[2]-PIC[0])/2,(PIC[3]-PIC[1])/2; fl=1 if o*side>0 else -1
                    qs=2*np.pi*np.arange(16)/16; (Pe if o>0 else Pi).poly([(xh+r*np.cos(q),yf(z,.007)-o*side*.036,z+r*np.sin(q)) for q in qs],[(cu+fl*hu*np.cos(q),cv-hv*np.sin(q)) for q in qs],nn)      # a disc: no corners of the square; waits in the leaf like the ring
    for (y0,z0,_),(y1,z1,_) in zip(R,R[1:]):
        for d,o in ((a,1),(b,-1)):
            M.sw([(X(d),side*(y+v),z) for y,z,v in ((y0,z0,.015),(y0,z0,-.045),(y1,z1,-.045),(y1,z1,.015))],'black',(o,0,0))
    return M,G,Pe,Pi,Ro,Ri
PIC=(572/1024,190/1024,636/1024,254/1024)     # wheelchair pictogram in the texture of the screens
def door_led(side):
    """white lens of the closing lamp right of the display above the doors: a low dome square to the sloping side, 5 cm inside it until its animation brings it out"""
    M=Mesh(); z=3.61; n=12; nz=-(wz(z+.01)-wz(z-.01))/.02; N=np.array((0,side,nz))/np.hypot(1,nz); E2=np.cross(N,(1,0,0)); E2/=np.linalg.norm(E2); O=np.array((0,side*wz(z),z))-N*.05
    for (r0,h0),(r1,h1) in zip(((.022,.010),(.019,.013),(.012,.015)),((.019,.013),(.012,.015),(0,.016))):
        for i in range(n):
            a,b=2*np.pi*i/n,2*np.pi*(i+1)/n
            f=lambda r,h,v:tuple(O+N*h+np.array((r*np.cos(v),0,0))+E2*r*np.sin(v))
            P=[f(r0,h0,a),f(r0,h0,b),f(r1,h1,b),f(r1,h1,a)]
            M.poly(P if r1 else P[:3],puv(P if r1 else P[:3],.7505,.2505),tuple(N+np.array((np.cos((a+b)/2),0,0))*.5))
    return M
LED_N=lambda side:(lambda nz:np.array((0,side,nz))/np.hypot(1,nz))(-(wz(3.62)-wz(3.60))/.02)      # out of the side, square to it
def door_light(side):
    """red warning light above the doors inside: a dome centred on the lens of the white ceiling panel (facing the floor), hidden above it until its animation brings it down"""
    M=Mesh(); u=.19/.36; y=side*(1.43+(YBC-1.43)*u); z=Z0C+.03; n=12
    for (r0,h0),(r1,h1) in zip(((.022,0),(.019,.004),(.012,.007)),((.019,.004),(.012,.007),(0,.008))):
        for i in range(n):
            a,b=2*np.pi*i/n,2*np.pi*(i+1)/n
            P=[(r0*np.cos(a),y+r0*np.sin(a),z-h0),(r0*np.cos(b),y+r0*np.sin(b),z-h0),(r1*np.cos(b),y+r1*np.sin(b),z-h1),(r1*np.cos(a),y+r1*np.sin(a),z-h1)]
            M.poly(P if r1 else P[:3],puv(P if r1 else P[:3],.7505,.2505),(np.cos((a+b)/2)*.5,np.sin((a+b)/2)*.5,-1))
    return M
def button(side):
    """lit green ring and bar of the door button, origin below the button"""
    M=Mesh(); y=side*(wz(2.35)-.089); t=2*np.pi*np.arange(15)/14; P=lambda r,a:(r*np.cos(a),y,2.35+r*np.sin(a)); uv=[(.75,.25),(.751,.25),(.751,.251),(.75,.251)]
    for a,b in zip(t,t[1:]): M.quad([P(.023,a),P(.031,a),P(.031,b),P(.023,b)],uv,(0,-side,0))
    M.quad([(-.004,y,2.339),(.004,y,2.339),(.004,y,2.361),(-.004,y,2.361)],uv,(0,-side,0)); return M
def marche(kind,s):
    """below the doors of one side, drawn in: a step under the gap filler on the end cars only; every gap filler is grey metal (out by s*.14)"""
    L=L_[kind]; X=lambda d:L/2-d; M=Mesh()
    for c in DOORS[kind]:
        x0,x1=X(c+dwk(kind)),X(c-dwk(kind))
        if kind=='lead': M.box(x0,x1,*sorted((s*1.34,s*1.49)),FL-.26,FL-.21,'dark','steel')
        M.box(x0+.02,x1-.02,*sorted((s*1.38,s*1.435)),FL-.05,FL-.03,'steel')
    return M
def equip(kind,M):
    L=L_[kind]; X=lambda d:L/2-d
    def unit(d0,d1,top='grey',disc=False,louvre=True,rings=False,z=4.31,fans=False):
        """faceted roof unit: flat light top, sloping sides, dark sloping ends"""
        xa,xb=X(d1),X(d0); sec=lambda x,q,zt:[(x+q*0,-1.06,3.96),(x+q*.05,-1.02,4.06),(x+q*.2,-.56,zt),(x+q*.2,.56,zt),(x+q*.05,1.02,4.06),(x+q*0,1.06,3.96)]
        A,B=sec(xa,1,z),sec(xb,-1,z)
        for k,nm in enumerate(('dark','grey',top,'grey','dark')):
            M.sw([A[k],B[k],B[k+1],A[k+1]],nm,(0,np.mean([A[k][1],A[k+1][1]])*(0 if k==2 else 1),.6 if 0<k<4 else 0))
        for S,o in ((A,-1),(B,1)):
            for p,q,r_,s_ in ((0,1,4,5),(1,2,3,4)): M.sw([S[p],S[s_],S[r_],S[q]],'dark' if p==0 else 'grey',(o,0,.4))
        if not HI: return
        if louvre:                        # grilles on the sloping sides
            n=max(1,int((d1-d0-.5)/.75)); w=(d1-d0-.5)/n
            for i in range(n):
                a,b=xa+.25+i*w+.05,xa+.25+(i+1)*w-.05
                for s in (1,-1):
                    y=lambda f:s*(1.02-.46*f); zz=lambda f:4.06+(z-4.06)*f+.006
                    M.sw([(a,y(.15),zz(.15)),(b,y(.15),zz(.15)),(b,y(.85),zz(.85)),(a,y(.85),zz(.85))],'grille',(0,s,1))
        for x in (xa+.22,(xa+xb)/2,xb-.22): M.box(x-.006,x+.006,-.56,.56,z,z+.006,'dark')       # joints
        for x in np.arange(xa+.3,xb-.25,.35):
            for s in (1,-1): M.box(x-.012,x+.012,*sorted((s*.52,s*.545)),z,z+.008,'dark')          # screws
        if fans:                          # square fan grilles on the top, two by two (photo from above)
            for i in range(2):
                a,b=xa+.25+i*(xb-xa-.5)/2+.06,xa+.25+(i+1)*(xb-xa-.5)/2-.06
                for y0,y1 in ((-.50,-.06),(.06,.50)):
                    M.box(a,b,y0,y1,z,z+.012,'dark','grille')
                    for k in range(1,6): yk=y0+(y1-y0)*k/6; M.box(a+.02,b-.02,yk-.004,yk+.004,z+.012,z+.016,'black')
        if disc:
            x=(xa+xb)/2; M.lathe([(.33,z),(.32,z+.02),(.29,z+.02),(.28,z+.004),(.10,z+.004),(.10,z+.018),(0,z+.018)],(x,0),['lightgrey','lightgrey','dark','black','grey','grey'],n=24)
            for o in (0,1): M.box(x-(.29 if o else .012),x+(.29 if o else .012),-(.012 if o else .29),(.012 if o else .29),z+.008,z+.016,'grey')
        if rings:
            for x in (xa+.35,xb-.35):
                for s in (1,-1): M.tube(fillet([(x-.05,s*.45,z),(x-.05,s*.45,z+.05),(x+.05,s*.45,z+.05),(x+.05,s*.45,z)],.04),.010,'dark',6)
    def bay(d0,d1,seed):
        """open equipment area: cabinets, tanks and pipes"""
        g=np.random.default_rng(seed); xa,xb=X(d1),X(d0)
        if not HI: M.box(xa,xb,-.8,.8,3.98,4.12,'dark'); return
        x=xa+.05
        while x<xb-.25:
            w=min(float(g.uniform(.28,.5)),xb-.05-x)
            for y0,y1 in ((-.95,-.38),(-.30,.28),(.36,.95)):
                h=float(g.uniform(4.04,4.22)); nm=('grey','dark','lightgrey','dark')[g.integers(4)]
                if g.random()<.22: M.tube([(x,(y0+y1)/2,4.09),(x+w-.05,(y0+y1)/2,4.09)],.09,nm,12); continue
                M.box(x,x+w-.06,y0+float(g.uniform(0,.1)),y1-float(g.uniform(0,.1)),3.97,h,nm,('lightgrey','grey','shell')[g.integers(3)])
            x+=w
        for s in (1,-1):
            for k in range(3): y=s*(.31+.02*k); M.tube(fillet([(xa,y,4.03+.03*k),((xa+xb)/2-.1,y,4.03+.03*k),((xa+xb)/2+.1,y+s*.04,4.10),(xb,y+s*.04,4.10)],.08),.014,'black',6)
    def loops(x,o):                       # cable loops above the gangway
        if not HI: return
        for y in (-.62,-.54,-.46,-.38,.38,.46,.54,.62): M.tube(fillet([(x,y,4.0),(x,y,4.30),(x+o*.34,y,4.30),(x+o*.34,y,4.02)],.15,5),.024,'black',8)
        for a,b in ((-.68,-.32),(.32,.68)): M.box(x-.02,x+.02,a,b,4.10,4.14,'lightgrey')
    def column(x,y,h=.42):                # ribbed insulator
        if not HI: M.box(x-.06,x+.06,y-.06,y+.06,4.0,4.02+h,'wheel'); return
        n=int(h/.022); M.lathe([(.06,4.0)]+[(.085 if i%2 else .05,4.02+i*.022) for i in range(n)]+[(.04,4.03+n*.022),(0,4.03+n*.022)],(x,y),'wheel',n=12)
    if HI:                                # roof conduits, under-floor pipes, lifting points
        zo=0
        for y in ((-1.0,-.92,1.0) if kind!='dbl' else ()): M.tube([(X(3.2 if kind=='lead' else .5),y,4.0+zo),(X(L-.5),y,4.0+zo)],.022,'dark',6)      # roof conduits: none on the double-deck car
        for d in (np.arange(3.6 if kind=='lead' else .8,L-.6,1.6) if kind!='dbl' else ()): M.box(X(d)-.02,X(d)+.02,-1.04,-.88,3.97+zo,4.03+zo,'grey'); M.box(X(d)-.02,X(d)+.02,.96,1.04,3.97+zo,4.03+zo,'grey')
        zb=.42 if kind=='dbl' else .8
        for s in (1,-1):
            a,b=PIV[kind][0]+1.9,PIV[kind][-1]-1.9
            for y,z,r in () if kind=='dbl' else ((1.22,zb-.02,.03),(1.10,zb-.06,.02)): M.tube([(X(a),s*y,z),(X(b),s*y,z)],r,'grey',6)
    if kind=='lead':
        unit(2.95,4.12); unit(4.22,5.5,'shell'); bay(5.55,6.5,1); unit(7.9,8.9,rings=True); unit(9.0,11.1,fans=True); bay(11.2,12.7,2); unit(12.8,14.3,'shell',louvre=False); loops(X(18.55-EXT),1)
        xa,xb=X(7.85),X(6.55); M.box(xa,xb,-.98,.98,3.98,4.27,'lightgrey','white')          # air-conditioning unit: the white box of the roof
        M.box(xb-.30,xb-.04,-.90,.90,4.27,4.282,'dark','grille')
        if HI:
            for x in (xa+.42,xa+.84): M.box(x-.006,x+.006,-.98,.98,4.27,4.276,'lightgrey')
        for dx,y in ((-1.15,.5),(-1.15,-.5),(-1.4,0),(.95,.62),(1.1,-.55)): column(X(16.5-EXT)+dx,y)
        M.tube(fillet([(X(16.5-EXT)-1.15,.5,4.45),(X(16.5-EXT)-1.15,-.5,4.45)],.1),.015,'metal',6); M.box(X(18.1-EXT),X(17.95-EXT),-.5,.5,3.98,4.2,'grey','lightgrey')
        panto(M,X(16.5-EXT))
        for d0,d1 in ((6.0,6.9),(7.1,9.0),(9.2,11.1),(11.3,12.9),(13.1,14.4)):            # under-floor boxes: smooth grey covers (photo of the bogie)
            M.box(X(d1),X(d0),-1.36,1.36,.32,.83,'grey')
            if HI:
                for s in (1,-1): M.box(X(d1)+.04,X(d0)-.04,*sorted((s*1.36,s*1.366)),.36,.79,'dark','dark'); M.box(X(d1)+.07,X(d0)-.07,*sorted((s*1.366,s*1.37)),.39,.76,'grey')
    elif kind=='dbl':
        x0=L/2-OPT['m']; e=OPT['m']-DBL/2; unit(1.75+e,3.75+e,disc=True); unit(L-3.75,L-1.75,disc=True); bay(.75,1.65,3); bay(L-1.65,L-.75,3)
        loops(X(.62),-1); loops(X(L-.62),1)
        for s in (1,-1):                  # thin light-grey strip at the foot of the low floor (photos of the profile)
            y=lambda z:s*(1.36+(z-.24)/.61*.14+.004); M.sw([(x0-2.95,y(.25),.25),(x0+2.95,y(.25),.25),(x0+2.95,y(.36),.36),(x0-2.95,y(.36),.36)],'lightgrey',(0,s,-.2))
        M.sw([(x0-2.85,-.60,4.306),(x0+2.85,-.60,4.306),(x0+2.85,.60,4.306),(x0-2.85,.60,4.306)],'lightgrey',(0,0,1))     # upper-deck roof: light plate, dark gutters
        for s in (1,-1): M.sw([(x0-2.85,s*.62,4.275),(x0+2.85,s*.62,4.275),(x0+2.85,s*.74,4.268),(x0-2.85,s*.74,4.268)],'black',(0,0,1))
        for x in (-1.9,-.95,0,.95,1.9): M.box(x0+x-.006,x0+x+.006,-.6,.6,4.306,4.311,'grey')
    else:
        unit(.9,2.7,disc=True); bay(2.8,4.3,4); unit(4.4,6.9,'lightgrey',rings=True); bay(7.0,8.4,6); unit(8.5,10.4,louvre=False)
        loops(X(.6),-1); loops(X(L-.6),1)
        # under the floor (photo from below): two silver air tanks, a stainless brake panel with its gauges, dark boxes
        for s in (1,-1):
            M.tube([(X(4.45),s*.78,.60),(X(6.05),s*.78,.60)],.19,'metal',14)
            for x,o in ((X(4.45),1),(X(6.05),-1)): M.box(*sorted((x,x+o*.05)),s*.78-.15,s*.78+.15,.47,.73,'metal')        # end caps
            for d in (4.6,5.9): M.box(X(d)-.04,X(d)+.04,*sorted((s*.55,s*1.0)),.78,.84,'dark')
        for s in (1,-1):
            M.box(X(7.0),X(6.15),*sorted((s*.62,s*1.30)),.42,.84,'metal','lightgrey')
            if HI:
                for k in range(3): M.box(X(6.45)-k*.13-.03,X(6.45)-k*.13+.03,*sorted((s*1.30,s*1.31)),.70,.76,'white')          # gauges
        M.box(X(7.0),X(6.15),-.55,.55,.50,.84,'dark','dark')
PARTS=None                               # set by build.py: the moving parts of the pantograph go to their own meshes (lower arm, upper arm, head)
PANTO_HMIN,PANTO_HMAX=4.95,6.90          # height of the head axle, folded and fully raised
def panto(M,x):
    LA,UA,HD=(PARTS['la'],PARTS['ua'],PARTS['hd']) if PARTS else (M,M,M)
    if HI:
        for dx in (-.6,.6):
            for y in (-.42,.42): M.lathe([(.05,4.16)]+[(.075 if i%2 else .045,4.17+i*.022) for i in range(8)]+[(.05,4.35),(0,4.35)],(x+dx,y),'grille',n=12)
        for y in (-.42,.42): M.tube([(x-.75,y,4.37),(x+.75,y,4.37)],.03,'grey')
        for dx in (-.6,.6): M.tube([(x+dx,-.5,4.37),(x+dx,.5,4.37)],.03,'grey')
        M.tube([(x+.2,0,4.42),(x-.4,0,4.42)],.09,'dark',12)
    M.box(x-.75,x+.75,-.55,.55,4.0,4.10,'dark')
    DZ=.024                               # top of the strips at 5.900 m
    kn=(x-.95,0,5.02); hd=(x+.35,0,5.70+DZ); B=lambda a,b,r,n,k=12,m=M: m.tube([a,b],r,n,k)
    B((x+.55,0,4.40),kn,.065,'dark',m=LA); B((x+.50,0,4.44),(x-.2,0,4.73),.085,'dark',m=LA); B(kn,hd,.05,'dark',m=UA); B((x+.2,.14,4.40),(x-.90,.10,4.94),.018,'lightgrey',8,m=LA); B((x-.9,.06,5.10),(x+.2,.10,5.58+DZ),.012,'grey',6,m=UA)
    B((kn[0],-.14,kn[2]),(kn[0],.14,kn[2]),.085,'dark',m=LA); B((x+.55,-.42,4.40),(x+.55,.42,4.40),.06,'dark'); B((x+.35,-.40,5.70+DZ),(x+.35,.40,5.70+DZ),.035,'dark',m=HD)
    for dx in (.18,.52):                  # collector strips with curved horns
        HD.tube(fillet([(x+dx,-.98,5.50+DZ),(x+dx,-.90,5.70+DZ),(x+dx,-.60,5.85+DZ),(x+dx,.60,5.85+DZ),(x+dx,.90,5.70+DZ),(x+dx,.98,5.50+DZ)],.25,6),.026,'black',8)
        for y in (-.38,.38): HD.box(x+dx-.04,x+dx+.04,y-.04,y+.04,5.66+DZ,5.84+DZ,'grey')
    for y in (-.38,.38): HD.box(x+.18,x+.52,y-.025,y+.025,5.70+DZ,5.75+DZ,'dark')
def paint(M,wheel=False):
    """painted finish of a bogie or a wheelset: each face of a swatch that has a painted tile (common.BOGT) takes, in place of the whole swatch
    (its panel frame and lines, repeated face after face), its own place in the tile, projected on the plane it faces: u along the bogie
    (across it for the faces that look along it), v by height above the rail (wheels: their axle at .46), so the paint and the grime run on
    from face to face; round parts shade smooth"""
    pre='w_' if wheel else ''; R={n[len(pre):]:sw_uv(n[len(pre):]) for n in BOGT if n.startswith('w_')==wheel}
    for k,(t,u) in enumerate(zip(M.t,M.u)):
        c=np.mean(u,0); n=next((n for n,r in R.items() if r[0]-1e-3<=c[0]<=r[2]+1e-3 and r[1]-1e-3<=c[1]<=r[3]+1e-3),None)
        if n is None: continue
        P=np.array(t,float)+(0,0,.46 if wheel else 0); a=int(np.argmax(np.abs(np.cross(P[1]-P[0],P[2]-P[0]))))
        h=P[:,1] if a==0 else P[:,0]; z=P[:,2]+(.12*P[:,1] if a==2 else 0); x0,y0,x1,y1=bog_uv(pre+n)
        M.u[k]=tuple((x0+np.clip((hh-BX[0])/(BX[1]-BX[0]),0,1)*(x1-x0),y0+np.clip((BZ[1]-zz)/(BZ[1]-BZ[0]),0,1)*(y1-y0)) for hh,zz in zip(h,z))
    M.cs=.78; return M      # 10-sided parts shade round too (36 degrees between faces); edges of boxes and chamfers stay sharp
def wheelset(n=20,disc='brass',web=None):        # disc: colour of the brake discs on the wheel webs in the detailed version (n>20, unused); web: the same on the plain wheels (motor bogies)
    M=Mesh()
    if HI and n>20:
        for s in (-1,1):
            M.lathe([(.09,.62),(.44,.63),(.49,.645),(.49,.662),(.46,.69),(.455,.80),(.415,.80),(.39,.782),(.22,.79),(.20,.775),(.16,.81),(.13,.83),(0,.83)],(0,0),['dark','metal','metal','metal','metal','wheel','black',disc,'dark','dark','dark','dark'],'y',28,s)
            for i in range(8):
                a=2*np.pi*i/8; c,e=.30*np.cos(a),.30*np.sin(a); M.box(c-.02,c+.02,*sorted((s*.785,s*.80)),e-.02,e+.02,'dark')
        M.lathe([(.08,-.63),(.08,.63)],(0,0),'dark','y',12); return M
    for s in (-1,1):
        M.cyl(0,0,*sorted((s*.68,s*.80)),.46,'metal','wheel',n); M.cyl(0,0,*sorted((s*.64,s*.69)),.49,'metal','wheel',n)
        M.cyl(0,0,*sorted((s*.78,s*.83)),.2,'dark','dark',10)
        if web:      # side photo of the lead car (Bogies/moteur_ref): beige-yellow ring between the hub and the dark tread, outside face only
            for i in range(n):
                a,b=2*np.pi*i/n,2*np.pi*(i+1)/n; p=lambda r,t:(r*np.cos(t),s*.805,r*np.sin(t))
                M.sw([p(.22,a),p(.22,b),p(.40,b),p(.40,a)],web,(0,s,0))
    M.cyl(0,0,-.68,.68,.08,'dark','dark',8); return paint(M,True)
def shell(kind):
    """interior beyond 150 m: floor, ceiling, walls and ends of each saloon (the lights still have something to light)"""
    L=L_[kind]; X=lambda d:L/2-d; M=Mesh(); d0=JOINT if kind=='lead' else GAP; d1=L-GAP
    m=OPT['m']; parts=[(d0,m-MID,[(FL,CE)]),(m-MID,m+MID,[(LOW,CLG),(DECK,TOP)]),(m+MID,d1,[(FL,CE)])] if kind=='dbl' else [(d0,d1,[(FL,CE)])]
    for a,b,bx in parts:
        P=prof_at(kind,(a+b)/2)
        for z0,z1 in bx:
            y0,y1=wz(z0,P)-.05,wz(min(z1,P[-1][1]-.15),P)-.05; xa,xb=X(a),X(b)
            M.sw([(xa,-y0,z0),(xb,-y0,z0),(xb,y0,z0),(xa,y0,z0)],'ifloor',(0,0,1)); M.sw([(xa,-y1,z1),(xb,-y1,z1),(xb,y1,z1),(xa,y1,z1)],'ceil',(0,0,-1))
            for s in (1,-1): M.sw([(xa,s*y0,z0),(xb,s*y0,z0),(xb,s*y1,z1),(xa,s*y1,z1)],'interior',(0,-s,0))
            for x,o in ((xa,np.sign(xb-xa)),(xb,np.sign(xa-xb))): M.sw([(x,-y0,z0),(x,y0,z0),(x,y1,z1),(x,-y1,z1)],'interior',(o,0,0))
    return M
def bogie(jk=False):
    """jk: Jakobs trailer bogie (BJ), shared by two cars: no traction motors, articulation ring in the middle; else the motor bogie (BM, bogie_m)"""
    if not jk: return bogie_m()
    M=Mesh(); M.fine=True
    if HI:
        for s in (-1,1):
            Y=lambda a,b:sorted((s*a,s*b))
            M.box(-.62,.62,*Y(.88,1.06),.46,.70,'dark')
            for e in (-1,1):
                xa,xb=e*.6,e*.85; y0,y1=Y(.88,1.06)      # swan neck then end beam
                for y,o in ((y0,-1),(y1,1)): M.sw([(xa,y,.46),(xb,y,.64),(xb,y,.84),(xa,y,.70)],'dark',(0,o,0))
                M.sw([(xa,y0,.70),(xa,y1,.70),(xb,y1,.84),(xb,y0,.84)],'dark',(0,0,1)); M.sw([(xa,y0,.46),(xa,y1,.46),(xb,y1,.64),(xb,y0,.64)],'dark',(0,0,-1))
                M.box(*sorted((e*.85,e*1.62)),y0,y1,.66,.84,'dark')
                M.lathe([(.17,.84),(.17,1.08),(.13,1.13),(.06,1.13),(.05,1.16),(0,1.16)],(e*1.2,.46),['grey','grey','lightgrey','dark','dark'],'y',18,s)
                M.box(*sorted((e*.72,e*1.2)),*Y(.90,1.04),.38,.52,'grey')
                M.lathe([(.11 if i%2 else .085,.50+i*.027) for i in range(7)],(e*.80,s*.97),'shell',n=14)
                M.lathe([(.09 if i%2 else .07,.60+i*.024) for i in range(4)],(e*1.45,s*.97),'black',n=12)
                M.tube([(e*1.38,s*1.12,.40),(e*1.38,s*1.12,.62)],.05,'lightgrey'); M.tube([(e*1.38,s*1.12,.60),(e*1.38,s*1.12,.92)],.032,'white')
                M.box(*sorted((e*.60,e*.78)),*Y(.70,.80),.34,.58,'grey')
            if jk:      # BJ (photos of the CAF bogies): two air springs a side, one per car, on a wide seat of the frame; disc brakes on the wheel webs
                M.box(-.66,.66,*Y(.80,1.12),.62,.70,'dark')      # seat of the four springs
                for x in (-.40,.40):
                    M.lathe([(.15,.70),(.15,.74)],(x,s*.97),'grey',n=16)      # lower plate
                    M.lathe([(.15,.74),(.20,.77),(.215,.81),(.21,.86),(.19,.895),(.17,.91)],(x,s*.97),'black',n=20)      # rubber bellows
                    M.lathe([(.17,.91),(.24,.915),(.245,.94),(0,.945)],(x,s*.97),'grey',n=20)      # top plate under the car
                    M.lathe([(.025,.945),(.025,.99)],(x+.12,s*1.05),'lightgrey',n=6)      # centring pin
                for e in (-1,1):
                    M.box(*sorted((e*.86,e*.98)),*Y(.58,.89),.40,.54,'grey')      # brake caliper astride the wheel, at the height of the axle
                    M.lathe([(.05,.50),(.05,.58)],(e*.92,.47),'dark','y',10,s)      # its actuator, inside
                M.tube([(-.08,s*1.02,.56),(-.08,s*1.02,.86)],.025,'lightgrey',8)      # anti-roll bar link to the car
            M.tube([(-.85,s*1.16,.74),(-.25,s*1.16,.74)],.055,'lightgrey'); M.tube([(-.30,s*1.16,.74),(.35,s*1.16,.74)],.035,'white'); M.box(.33,.42,*Y(1.05,1.2),.66,.9,'dark')
            M.tube(fillet([(-1.4,s*.86,.8),(-.6,s*.86,.76),(.6,s*.86,.76),(1.4,s*.86,.8)],.1),.02,'black',6)
        for x in (-.30,.14): M.box(x,x+.16,-.9,.9,.48,.68,'dark')
        for e in (-1,1):
            M.box(*sorted((e*1.55,e*1.62)),-.9,.9,.68,.80,'dark')
        if jk:      # articulation: bolster across the frame, anti-roll bar under it and the ring that carries the ends of both cars
            M.tube([(-.08,-1.02,.56),(-.08,1.02,.56)],.03,'dark',8)
            M.box(-.30,.30,-.88,.88,.62,.80,'grey'); M.lathe([(0,.80),(.46,.80),(.46,.90),(.40,.96),(.30,.96),(.30,1.02),(0,1.02)],(0,0),['grey','grey','dark','dark','grey','grey'],n=24)
        return paint(M)
    for s in (-1,1):
        y0,y1=sorted((s*.88,s*1.08)); M.box(-.75,.75,y0,y1,.42,.66,'dark')
        for e in (-1,1):
            M.box(*sorted((e*.7,e*1.6)),y0,y1,.60,.80,'dark')
            M.box(*sorted((e*1.02,e*1.38)),*sorted((s*.88,s*1.12)),.30,.62,'grey')
        M.box(-.28,.28,y0,y1,.66,.95,'black'); M.bar((.5,s*1.14,.4),(.5,s*1.14,.9),.04,'grey')
    M.box(-.4,.4,-.9,.9,.45,.7,'dark')
    for x in (-.75,.55): M.box(x,x+.2,-.9,.9,.5,.65,'dark')
    return paint(M)
def bogie_m():
    """motor bogie (BM), after the side photo of the lead car (Bogies/moteur_ref, schema_conception.png): outside side frames high over the
    axleboxes and dropped deep between the wheels, one air spring a side, coil springs outside the axleboxes; traction motors and gearboxes inside,
    hidden on the photos (kept as they were). Seen side: +y; parts that the photo shows on one side only are turned half round for the other."""
    M=Mesh(); M.fine=True; f=lambda t:(1-np.cos(np.pi*np.clip(t,0,1)))/2
    T=lambda a:.53+.24*f((a-.55)/.40)      # top of the side frame, a = |x|; its bottom, as measured on the photo: flat, then steep up to the axlebox arm
    B=lambda a:np.interp(a,[0,.50,.56,.62,.69,.78,.90,1.0,1.62],[.23,.23,.245,.28,.37,.44,.56,.64,.64])
    a=np.unique(np.r_[0,.50,.56,.62,.69,.78,.90,1.0,np.linspace(.55,.95,6),1.62]) if HI else np.r_[0,.50,.62,.78,1.0,1.62]; X=np.r_[-a[:0:-1],a]
    for s in (-1,1):
        Y=lambda p,q:sorted((s*p,s*q)); y0,y1=Y(.88,1.06)
        for xa,xb in zip(X,X[1:]):      # side frame: one slice per step, faces both sides, top and bottom
            ba,ta,bb,tb=B(abs(xa)),T(abs(xa)),B(abs(xb)),T(abs(xb))
            for y,o in ((y0,-1),(y1,1)): M.sw([(xa,y,ba),(xb,y,bb),(xb,y,tb),(xa,y,ta)],'grey',(0,o,0))
            M.sw([(xa,y0,ta),(xb,y0,tb),(xb,y1,tb),(xa,y1,ta)],'grey',(ta-tb,0,xb-xa)); M.sw([(xa,y0,ba),(xb,y0,bb),(xb,y1,bb),(xa,y1,ba)],'grey',(bb-ba,0,xa-xb))
        for e in (-1,1): M.sw([(e*1.62,y0,B(1.62)),(e*1.62,y1,B(1.62)),(e*1.62,y1,T(1.62)),(e*1.62,y0,T(1.62))],'grey',(e,0,0))
        if not HI:      # 60-150 m: the frame, the air spring (closed, as below), axleboxes, coil springs and the vertical damper
            M.lathe([(0,.53),(.30,.53),(.31,.70),(.27,.87),(0,.95)],(0,s*.97),['lightgrey','black','black','grey'],n=16); M.tube([(s*.38,s*1.12,.46),(s*.38,s*1.12,.95)],.045,'grey')
            for e in (-1,1): M.box(*sorted((e*1.03,e*1.37)),*Y(.84,1.14),.29,.63,'grey'); M.lathe([(.08,.38),(.08,.64)],(e*1.5,s*.97),'dark',n=12)
            continue
        M.lathe([(0,.53),(.30,.53),(.30,.56),(.26,.56)],(0,s*.97),'lightgrey',n=20)      # air spring on the frame: light lower plate (seen on the photo), black bellows, top plate;
        M.lathe([(.26,.56),(.30,.61),(.31,.70),(.30,.80),(.27,.87)],(0,s*.97),'black',n=20); M.lathe([(.27,.87),(.29,.88),(.29,.93),(0,.95)],(0,s*.97),'grey',n=20)      # closed: the lights and buttons wait inside it (hide() in build.py: 0, .97, .58)
        xd=s*.38; M.box(xd-.08,xd+.08,*Y(1.06,1.15),.46,.51,'grey')      # vertical secondary damper on its lug, up to the car
        M.tube([(xd,s*1.12,.50),(xd,s*1.12,.61)],.025,'lightgrey'); M.tube([(xd,s*1.12,.60),(xd,s*1.12,.95)],.045,'grey'); M.box(xd-.05,xd+.05,*Y(1.07,1.17),.93,.97,'dark')
        xv=-s*.31; M.tube([(xv,s*1.09,.53),(xv,s*1.09,.96)],.012,'lightgrey'); M.box(xv-.02,xv+.02,*Y(1.075,1.105),.72,.78,'white')      # levelling valve rod
        M.cyl(-s*.07,.40,*Y(1.06,1.11),.065,'grey','lightgrey',12); M.box(*sorted((s*.02,s*.23)),*Y(1.06,1.068),.28,.37,'white')      # round boss, maker's plate
        for e in (-1,1):
            M.lathe([(.17,.84),(.17,1.08),(.13,1.13),(.06,1.13),(.05,1.16),(0,1.16)],(e*1.2,.46),['grey','grey','lightgrey','black','black'],'y',18,s)      # axlebox
            M.box(*sorted((e*.72,e*1.2)),*Y(.90,1.04),.38,.52,'grey'); M.box(*sorted((e*.80,e*1.0)),*Y(1.04,1.10),.44,.62,'grey')      # its arm and the pivot on the swan neck
            for xx in (.85,.95): M.box(e*xx-.02,e*xx+.02,*Y(1.10,1.12),.51,.55,'lightgrey')
            M.box(*sorted((e*1.36,e*1.62)),*Y(.88,1.06),.32,.38,'grey')      # wing of the axlebox under the coil spring
            M.lathe([(.085 if i%2 else .065,.38+i*.26/7) for i in range(8)],(e*1.5,s*.97),'dark',n=12)      # coil spring
            M.box(e*1.4-.04,e*1.4+.04,*Y(1.06,1.16),.30,.36,'grey'); M.box(e*1.4-.04,e*1.4+.04,*Y(1.06,1.16),.70,.76,'grey')      # vertical primary damper and its lugs
            M.tube([(e*1.4,s*1.12,.35),(e*1.4,s*1.12,.60)],.04,'grey'); M.tube([(e*1.4,s*1.12,.58),(e*1.4,s*1.12,.71)],.025,'lightgrey')
            M.box(*sorted((e*1.57,e*1.64)),*Y(.90,1.08),.36,.66,'lightgrey')      # end post
    for e in (-1,1):
        M.box(*sorted((e*1.55,e*1.62)),-.9,.9,.64,.76,'grey')      # end beam
        if HI: M.lathe([(0,-.52),(.10,-.52),(.25,-.48),(.25,.30),(.22,.34),(.22,.5),(0,.5)],(e*.70,.52),['grey','grey','grey','grey','dark','dark'],'y',18); M.box(*sorted((e*.8,e*1.3)),.36,.56,.28,.66,'grey')      # traction motor and gearbox (hidden)
    for x in (-.30,.14): M.box(x,x+.16,-.9,.9,.30,.50,'grey')      # cross beams of the H frame (hidden)
    return paint(M)
