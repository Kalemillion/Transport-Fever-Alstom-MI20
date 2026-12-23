"""Contrôle d'une maille simplifiée contre l'originale, dans les deux sens : tout point d'une surface doit trouver sur l'autre, à moins de `ecart`
mètres, un point de même image (UV) et de même éclairage (normale). Rend les sommets de l'original à verrouiller autour des fautes."""
import numpy as np
from scipy.spatial import cKDTree
def points(X,pas,maxi=300):
    """points de contrôle : (triangle, poids barycentriques) ; coins et milieux rentrés de 2 %, puis une grille"""
    L=np.stack([np.linalg.norm(X[:,i]-X[:,(i+1)%3],axis=1) for i in range(3)],1).max(1); N=np.clip(np.ceil(L/pas),2,24).astype(int); T=[];W=[]
    for n in np.unique(N):
        q=np.where(N==n)[0]; w=np.array([(i,j,n-i-j) for i in range(n+1) for j in range(n+1-i)],float)/n; w=.98*w+.02/3; T.append(np.repeat(q,len(w))); W.append(np.tile(w,(len(q),1)))
    return np.concatenate(T),np.concatenate(W)
def proche(p,A,B,C):
    """poids barycentriques du point du triangle le plus proche de p (lignes à lignes)"""
    ab,ac,ap=B-A,C-A,p-A; D=lambda a,b:(a*b).sum(1); d1,d2=D(ab,ap),D(ac,ap); a,b,c=D(ab,ab),D(ab,ac),D(ac,ac); den=np.maximum(a*c-b*b,1e-18)
    v=(c*d1-b*d2)/den; w=(a*d2-b*d1)/den; ins=(v>=0)&(w>=0)&(v+w<=1); W=np.stack([1-v-w,v,w],1); o=~ins
    if o.any():
        best=np.full(o.sum(),1e18); R=np.zeros((o.sum(),3)); P=p[o]; V=(A[o],B[o],C[o])
        for i,j in ((0,1),(1,2),(2,0)):
            e=V[j]-V[i]; t=np.clip(((P-V[i])*e).sum(1)/np.maximum((e*e).sum(1),1e-18),0,1); d=((V[i]+t[:,None]*e-P)**2).sum(1); q=d<best; best[q]=d[q]; r=np.zeros((q.sum(),3)); r[:,i]=1-t[q]; r[:,j]=t[q]; R[q]=r
        W[o]=R
    return W
class Surface:
    def __init__(s,V,I,pas): s.V=V[I]; s.t,s.w=points(s.V[:,:,:3],pas); s.p=np.einsum('ij,ijk->ik',s.w,s.V[s.t]); s.a=s.c=None
    def arbre(s):
        if s.a is None: s.a=cKDTree(s.p[:,:3])
        return s.a
class Image:
    """textures d'une matière, toutes livrées empilées, réduites à la finesse visible au niveau i ; couleur(uv) -> teintes"""
    def __init__(s,fic,i,cote=(4096,2048,1024,512,256)):
        from PIL import Image as P; P.MAX_IMAGE_PIXELS=None
        s.a=np.concatenate([np.asarray(P.open(f).convert('RGB').resize((cote[i],cote[i]),P.BOX)) for f in fic],2).astype('i2')
    def __call__(s,uv): n=len(s.a); q=np.floor((uv%1.)*n).astype(int)%n; return s.a[q[:,1],q[:,0]]
def fautes(A,B,ecart,uv,cosn,img=None,teinte=40,k=24,sauf=None):
    """points de A sans équivalent sur B -> masque sur A.p"""
    mal=np.ones(len(A.p),bool) if sauf is None else sauf.copy(); K=min(k,len(B.p)); na=A.p[:,3:6]/np.maximum(np.linalg.norm(A.p[:,3:6],axis=1),1e-9)[:,None]
    if img is not None and A.c is None: A.c=img(A.p[:,6:8])
    for deb,fin in ((0,min(4,K)),(4,K)):
        r=np.where(mal)[0]
        if not len(r) or deb>=fin: break
        _,J=B.arbre().query(A.p[r,:3],k=K if fin>4 else fin); J=J.reshape(len(r),-1)[:,deb:fin]
        for c in range(J.shape[1]):
            q=mal[r]; i=r[q]
            if not len(i): break
            t=B.t[J[q,c]]; X=B.V[t]; w=proche(A.p[i,:3],X[:,0,:3],X[:,1,:3],X[:,2,:3]); y=np.einsum('ij,ijk->ik',w,X); nb=y[:,3:6]/np.maximum(np.linalg.norm(y[:,3:6],axis=1),1e-9)[:,None]
            ok=(np.linalg.norm(y[:,:3]-A.p[i,:3],axis=1)<=ecart)&((np.linalg.norm(y[:,6:8]-A.p[i,6:8],axis=1)*uv<=ecart*1.5) if img is None else (np.abs(img(y[:,6:8])-A.c[i]).max(1)<=teinte))&((nb*na[i]).sum(1)>=cosn); mal[i[ok]]=False
    return mal
def verrous(V,I,J,ecart,uv,cosn,pas,part,graine,img=None,vues=1.):
    """V sommets (x y z, normale, uv), I triangles d'origine, J simplifiés -> sommets de l'original à verrouiller, nombre de fautes.
    part : fraction des fautes traitées à ce tour (une faute réparée en règle souvent d'autres autour d'elle)"""
    O=Surface(V,I,pas); S=Surface(V,J,pas); rng=np.random.default_rng(graine)
    x=lambda A:None if vues>=1 or len(A.p)<4000 else rng.random(len(A.p))<vues      # premiers tours : un échantillon des points suffit
    xo,xs=x(O),x(S); m=np.where(fautes(O,S,ecart,uv,cosn,img,sauf=xo))[0]; f=np.where(fautes(S,O,ecart,uv,cosn,img,sauf=xs))[0]; n=len(m)+len(f); L=[]
    def pire(A,B,q):      # fautes graves : rien de ressemblant même à 2,5 fois l'écart
        if not len(q): return q
        s=np.zeros(len(A.p),bool); s[q]=True; return np.where(fautes(A,B,ecart*2.5,uv,min(cosn,0)-.3,img,teinte=70,sauf=s))[0]
    gm,gf=pire(O,S,m),pire(S,O,f); g=len(gm)+len(gf)
    tire=lambda a:a if part>=1 or len(a)<8 else rng.choice(a,max(4,int(len(a)*part)),False)
    if len(m): m=tire(m); L.append(I[O.t[m],O.w[m].argmax(1)])            # le coin le plus proche de la faute
    if len(f): _,q=O.arbre().query(S.p[tire(f),:3],k=1); L.append(I[O.t[q],O.w[q].argmax(1)])
    if g:      # autour d'une faute grave, on verrouille les triangles entiers, de plus en plus loin au fil des tours
        P=np.concatenate([O.p[gm,:3],S.p[gf,:3]]); _,q=O.arbre().query(P,k=min(1+2*min(graine,8),len(O.p))); L.append(I[np.unique(O.t[q])].ravel())
    return (np.unique(np.concatenate(L)) if L else np.zeros(0,int)),n,g,sum(len(a.p) if q is None else int(q.sum()) for a,q in ((O,xo),(S,xs)))
