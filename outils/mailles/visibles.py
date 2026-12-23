"""Quels triangles un joueur peut-il voir ? Lancer de rayons Embree, faces arrière ignorées comme dans le jeu.
visibles(X, occ, dedans) : X = triangles à juger (n,3,3), occ = triangles opaques fixes ; rend un masque.
Points de vue : dehors (1 m à 40 m, ou au-delà de `loin`), et dedans (yeux debout ou assis, atteints depuis l'allée)."""
import numpy as np
from embreex import rtcore_scene as rs
from embreex.mesh_construction import TriangleMesh
class Scene:
    def __init__(s,X):
        s.X=X.astype('f4'); s.sc=rs.EmbreeScene(); s.m=TriangleMesh(s.sc,s.X); n=np.cross(X[:,1]-X[:,0],X[:,2]-X[:,0]); s.n=n/np.maximum(np.linalg.norm(n,axis=1),1e-12)[:,None]
    def tir(s,o,d,L):
        """premier triangle touché avant la distance L (-1 sinon), et sa distance"""
        r=s.sc.run(o.astype('f4'),d.astype('f4'),dists=L.astype('f4'),query='INTERSECT',output=True); p=r['primID'].astype(int); return p,np.where(p>=0,r['tfar'],L)
    def libre(s,o,e):
        """la vue du point e vers la surface en o est-elle dégagée ? seule une face tournée vers e arrête le regard"""
        d=e-o; L=np.linalg.norm(d,axis=1); d/=L[:,None]; ok=np.ones(len(o),bool); A=np.arange(len(o)); o=o.copy(); L=L.copy()
        for _ in range(60):
            p,t=s.tir(o[A],d[A],L[A]); h=p>=0; A,p,t=A[h],p[h],t[h]
            if not len(A): break
            f=(s.n[p]*d[A]).sum(1)>1e-6; ok[A[f]]=False; A,t=A[~f],t[~f]; o[A]+=d[A]*(t+2e-4)[:,None]; L[A]-=t+2e-4; A=A[L[A]>1e-4]
        return ok
def yeux(S,rng):
    """points où une caméra peut se tenir dans la voiture : 0,6 à 2,1 m au-dessus d'un sol, à 10 cm de tout, reliés à l'allée"""
    a,b=S.X.reshape(-1,3).min(0),S.X.reshape(-1,3).max(0); P=rng.uniform((a[0],-1.3,.8),(b[0],1.3,4.1),(60000,3)); n=len(P)
    p,t=S.tir(P,np.tile((0,0,-1.),(n,1)),np.full(n,9.)); P=P[(p>=0)&(t>.6)&(t<2.1)&(S.n[np.maximum(p,0),2]>.7)]
    D=rng.normal(size=(40,3)); D/=np.linalg.norm(D,axis=1)[:,None]; o=np.repeat(P,40,0); d=np.tile(D,(len(P),1)); p,t=S.tir(o,d,np.full(len(o),30.)); av=(S.n[np.maximum(p,0)]*d).sum(1)<0
    h=(p>=0).reshape(-1,40); av=(av.reshape(-1,40)&h).sum(1); t=t.reshape(-1,40).min(1); P=P[(h.mean(1)>.5)&(av>=.95*h.sum(1))&(t>.10)]
    if len(P)<50: return P[:0]
    ok=np.abs(P[:,1])<.25                     # l'allée, puis tout ce qu'on voit de là, de proche en proche
    for _ in range(12):
        R=np.where(~ok)[0]
        if not len(R): break
        for _ in range(30): c=P[rng.choice(np.where(ok)[0],len(R))]; d=c-P[R]; L=np.linalg.norm(d,axis=1); q,_t=S.tir(P[R],d/L[:,None],L); ok[R[q<0]]=True; R=R[q>=0]
    return P[ok]
def visibles(X,occ,dedans=True,loin=0,rayons=4096,graine=1):
    rng=np.random.default_rng(graine); S=Scene(occ); E=yeux(S,rng) if dedans else np.zeros((0,3))
    # voie sous la rame : on ne la voit pas du dessous
    v=np.array([[(-60,-2.2,-.03),(60,-2.2,-.03),(60,2.2,-.03)],[(-60,-2.2,-.03),(60,2.2,-.03),(-60,2.2,-.03)]],float); S=Scene(np.concatenate([occ,v,v[:,::-1]]))
    n=np.cross(X[:,1]-X[:,0],X[:,2]-X[:,0]); ar=np.linalg.norm(n,axis=1); n=n/np.maximum(ar,1e-12)[:,None]; vu=np.zeros(len(X),bool); lx=np.abs(X[...,0]).max()+1; R=np.where(ar>1e-10)[0]
    def dehors(k):
        d=loin*(1+3*rng.random(k)) if loin else 1.0+39*rng.random(k)**2.2; a=2*np.pi*rng.random(k); y=np.sin(a)*d; s=np.where(y<0,-1,1); h=rng.random(k)
        z=np.where(h<.55,.3+3.7*rng.random(k),np.where(h<.9,.3+(1.3*d+3)*rng.random(k),-.45*d*rng.random(k)))          # à hauteur de train, au-dessus, ou en contrebas (viaduc)
        e=np.stack([rng.uniform(-lx,lx,k)+np.cos(a)*d*.8,y+s*1.6,z],1)
        if loin: q=rng.random(k)<.15; c=q.sum(); e[q]=np.stack([rng.choice((-1,1),c)*(lx+rng.uniform(2,60,c)),rng.uniform(-.9,.9,c),rng.uniform(1.6,3.9,c)],1)      # d'une autre voiture, par l'intercirculation
        return e
    m=64
    for _ in range(rayons//m):
        if not len(R): break
        k=len(R)*m; T=np.repeat(R,m); u,w=rng.random((2,k)); f=u+w>1; u[f],w[f]=1-u[f],1-w[f]; o=X[T,0]+u[:,None]*(X[T,1]-X[T,0])+w[:,None]*(X[T,2]-X[T,0]); e=dehors(k)
        if len(E): q=rng.random(k)<.55; e[q]=E[rng.integers(len(E),size=q.sum())]
        q=((e-o)*n[T]).sum(1)>1e-5; o,e,T=o[q]+n[T[q]]*1.5e-4,e[q],T[q]; vu[T[S.libre(o,e)]]=True; R=R[~vu[R]]
    return vu,len(E)
