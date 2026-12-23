"""Allège les mailles d'un paquet construit (appelé par build.py) :  .venv-mailles python alleger.py <dossier mi20 TF3> <dossier des textures>
1. chaque niveau de détail a sa propre version des pièces (X_r1 : 25-60 m, X_r2 : 60-150 m, X_r3 : 150-400 m ; build.par_niveau) ;
2. triangles jamais visibles retirés (visibles.py, Embree) ; 3. simplification bornée (simplifier.mjs, meshoptimizer). Tolérances : NIV."""
import sys,os,re,json,shutil,subprocess,tempfile,glob,collections
from concurrent.futures import ProcessPoolExecutor
import numpy as np
ICI=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.dirname(os.path.dirname(ICI))); sys.path.insert(0,ICI)
BORNES=(0,25,60,150,400)
NIV=[dict(tol=.004,n=.010,uv=10,ecart=.005,cos=.80,petit=0),dict(tol=.012,n=.015,uv=8,ecart=.014,cos=.50,petit=.014),dict(tol=.025,n=.018,uv=7,ecart=.034,cos=.2,petit=.04),dict(tol=.055,n=.02,uv=5,ecart=.08,cos=-.2,petit=.10),dict(tol=.12,n=.02,uv=3,ecart=.2,cos=-1.1,petit=.25)]
# tol, n, uv : consignes de meshoptimizer (mètres ; mètres par unité de normale, d'UV). ecart, cos : ce que fidele.py exige ensuite. petit : pièce isolée retirée.
# Un pixel (écran 1440) couvre environ 1,6 cm à 25 m, 4 cm à 60 m, 10 cm à 150 m, 25 cm à 400 m.
PERMIS=(.0012,.003,.006,.012,.03)      # part des points de contrôle qui peut rester fautive, par niveau (points isolés, invisibles)
GRAVE=(.00003,.0002,.0006,.002,.008)      # part tolérée de fautes graves (éclats visibles)
SPE=[(r'\w+_door',0,dict(tol=.002,ecart=.003,cos=.9,permis=.0002)),(r'\w+_seat',1,dict(tol=.02,ecart=.024,cos=.1,permis=.01)),(r'\w+_interior',1,dict(tol=.018,ecart=.02,cos=.2,permis=.006)),(r'\w+_interior',2,dict(tol=.045,ecart=.055,cos=-.2,permis=.015)),(r'lead_interior',0,dict(tol=.0008,ecart=.0012,cos=.9,permis=.0002)),(r'\w+_seat',0,dict(tol=.004,n=.010)),(r'(wheel|bogie)',0,dict(uv=.3)),(r'(wheel|bogie)',1,dict(tol=.018,uv=.2,ecart=.02,cos=.3,permis=.006)),(r'(wheel|bogie)',2,dict(tol=.035,uv=.15,ecart=.045,cos=0)),(r'(wheel|bogie)',3,dict(tol=.08,uv=.1,ecart=.10))]      # lead_interior : pictogrammes du pupitre, posés à 1 mm
def reglage(n,i):
    d=dict(NIV[i])
    for m,j,x in SPE:
        if i==j and re.match(m,n): d.update(x)
    return d
FIXE=re.compile(r'(lead|dbl|dblm|sht)_(body_\w+|interior\w*|seat|floor_[ab]|shell)$')      # opaque et immobile dans la voiture : cache ce qui est derrière
SEUL=re.compile(r'(wheel\w*|bogie\w*|soufflet\w*|\w+_door\d_(lft|rgt)_[ab](_c)?)$')          # pièces mobiles : ne se cachent qu'elles-mêmes
def lire(p):
    t=open(p,encoding='utf8').read(); s,v=t.split('vertexAttr'); b=open(p+'.blob','rb').read()
    f=lambda x,k:[(int(a),int(o)) for a,o in re.findall(k+r' = \{\s*count = (\d+),\s*(?:numComp = \d,\s*)?offset = (\d+)',x)]
    A=[np.frombuffer(b,'<f4',c//4,o).reshape(-1,k) for n,k in (('position',3),('normal',3),('uv0',2),('tangent',4)) for c,o in f(v,n)]
    return np.hstack(A).astype(float),[np.frombuffer(b,'<u4',c//4,o).reshape(-1,3).astype(int) for c,o in f(s,'position')]
def ecrire(p,V,parts):
    U,inv=np.unique(np.round(V[np.concatenate(parts).ravel()],5),axis=0,return_inverse=True); inv=inv.reshape(-1,3); b=b''; va=sm=''
    # ordre des sommets : celui du premier emploi (cache de la carte graphique)
    _,pr=np.unique(inv.ravel(),return_index=True); o=np.argsort(pr); rg=np.empty(len(o),int); rg[o]=np.arange(len(o)); U=U[o]; inv=rg[inv]
    N=[('position',0,3),('normal',3,6),('uv0',6,8),('tangent',8,12)]
    for k,i,j in N: a=np.ascontiguousarray(U[:,i:j].astype('<f4')); va+='\t\t\t%s = {\n\t\t\t\tcount = %d,\n\t\t\t\tnumComp = %d,\n\t\t\t\toffset = %d,\n\t\t\t},\n'%(k,a.nbytes,j-i,len(b)); b+=a.tobytes()
    z=0
    for q in parts:
        assert len(q),('maille vide',p); I=inv[z:z+len(q)].astype('<u4').tobytes(); z+=len(q)
        sm+='\t\t\t{\n\t\t\t\tindices = {\n'+''.join('\t\t\t\t\t%s = {\n\t\t\t\t\t\tcount = %d,\n\t\t\t\t\t\toffset = %d,\n\t\t\t\t\t},\n'%(k,len(I),len(b)) for k,_,_ in N)+'\t\t\t\t},\n\t\t\t},\n'; b+=I
    open(p,'w',newline='\n').write('function data()\nreturn {\n\t\tsubMeshes = {\n'+sm+'\t\t},\n\t\tvertexAttr = {\n'+va+'\t\t},\n\t}\nend\n'); open(p+'.blob','wb').write(b)
def niveaux(p):
    """mailles de chaque niveau de détail d'un .mdl : [(niveau de NIV, noms)]"""
    t=open(p,encoding='utf8').read(); a=t.index('lods = {'); m=re.search(r'\n\s*metadata = ',t[a:]); t=t[a:a+m.start()]; o=[]; z=0
    for x in re.finditer(r'visibleFrom = (\d+),\s*visibleTo = \d+,',t): o.append((BORNES.index(int(x[1])),set(re.findall(r'mesh = "msh/(\w+)\.msh"',t[z:x.start()])))); z=x.end()
    return o
class Teintes:
    """triangles dont toute l'image (couleur, relief, brillance, masque de livrée) est constante sous leurs UV"""
    def __init__(s,TEX):
        from PIL import Image; Image.MAX_IMAGE_PIXELS=None; A=[]
        for f in ('preview_albedo.png','preview_albedo_c.png','preview_albedo_m.png','preview_normal.png','preview_mga.png','mi20_cdr.dds'):      # toutes les livrées
            a=np.asarray(Image.open(f'{TEX}/{f}').convert('RGB')); k=4096//a.shape[0]; A.append(np.repeat(np.repeat(a,k,0),k,1) if k>1 else a[::1])
        a=np.concatenate(A,2).astype('i2'); s.C=a; s.W=a.shape[0]
        d=np.zeros(a.shape[:2],'i4'); d[:,1:]|=(np.abs(a[:,1:]-a[:,:-1]).max(2)>1); d[1:]|=(np.abs(a[1:]-a[:-1]).max(2)>1); s.S=np.pad(d.cumsum(0).cumsum(1),((1,0),(1,0)))
    def cle(s,uv):
        """uv (n,3,2) -> pour chaque triangle, couleur unie (entier) ou -1"""
        W=s.W; u=uv%1.; a=np.floor(uv.min(1)*W+.02).astype(int); b=np.ceil(uv.max(1)*W-.02).astype(int); b=np.maximum(b,a+1); ok=(a>=0).all(1)&(b<=W).all(1)
        a=np.clip(a,0,W-1); b=np.clip(b,1,W); x0=np.minimum(a[:,0]+1,b[:,0]); y0=np.minimum(a[:,1]+1,b[:,1]); n=s.S[b[:,1],b[:,0]]-s.S[y0,b[:,0]]-s.S[b[:,1],x0]+s.S[y0,x0]; c=s.C[a[:,1],a[:,0]]; ok&=n==0
        k=np.zeros(len(uv),'i8')
        for j in range(c.shape[1]): k=k*131+(c[:,j]+1)//2
        from outils.mod.specs import SW,sw_uv      # pastilles de couleur seulement : sur les bandes de caisse, la salissure du jeu suit les UV
        p=np.zeros(len(uv),bool)
        for n in SW: x0,y0,x1,y1=sw_uv(n); p|=((uv>=np.array((x0,y0))-3e-4)&(uv<=np.array((x1,y1))+3e-4)).all((1,2))
        return np.where(ok&p,k,-1)
def fondre(V,I,T,G):
    """une teinte unie n'a pas besoin d'UV précises : toutes ses faces pointent le même texel et partagent leurs sommets. G : teinte -> UV"""
    V=V[I].reshape(-1,12).copy(); I=np.arange(len(V)).reshape(-1,3)
    if T is not None:
        uv=V[:,6:8].reshape(-1,3,2); c=T.cle(uv)
        for k in np.unique(c[c>=0]):
            q=c==k
            if k not in G: G[k]=uv[np.where(q)[0][0]].mean(0)
            V[np.repeat(q,3),6:8]=G[k]
        q=np.repeat(c>=0,3); n=V[q,3:6]; a=np.where(np.abs(n[:,:1])<.8,(1.,0,0),(0,1.,0)); a=a-n*(a*n).sum(1)[:,None]; V[q,8:11]=a/np.linalg.norm(a,axis=1)[:,None]; V[q,11]=1
    K=np.hstack([np.round(V[:,:3]*1e4),np.round(V[:,3:6]*120),np.round(V[:,6:8]*1.6e4),V[:,11:12]]); _,p,inv=np.unique(K,axis=0,return_index=True,return_inverse=True); return V[p],inv.reshape(-1)[I]
ATLAS=('mat/mi20.mtl','mat/mi20_int.mtl','mat/mi20_c.mtl','mat/mi20_int_c.mtl')      # seules ces matières lisent la texture principale
def isoles(V,I,petit):
    """retire les pièces isolées plus petites que `petit`"""
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components as cc
    _,g=np.unique(np.round(V[:,:3]*1e4),axis=0,return_inverse=True); g=g.reshape(-1)[I]; n=g.max()+1; _,c=cc(coo_matrix((np.ones(2*len(g)),(np.r_[g[:,0],g[:,1]],np.r_[g[:,1],g[:,2]])),(n,n)),False); c=c[g[:,0]]; X=V[I][:,:,:3]
    a=np.full((c.max()+1,3),1e9); b=-a; np.minimum.at(a,c,X.min(1)); np.maximum.at(b,c,X.max(1)); q=(np.sort(b-a,1)[:,2]>petit)[c]; return I[q] if q.any() else I
def image(mat):
    X=sys.argv[2]+'/'
    if mat and mat<=set(ATLAS): return [X+'preview_albedo.png',X+'preview_albedo_c.png',X+'preview_albedo_m.png']
    return [X+'preview_seat.png'] if mat=={'mat/mi20_seat.mtl'} else None
IMG={}
def controle(a):
    from fidele import verrous,Image
    f,d,i,tour=a; V=np.fromfile(f+'.v','<f4').reshape(-1,8).astype(float); I=np.fromfile(f+'.i','<u4').reshape(-1,3).astype(int); J=np.fromfile(d['s']+'.o','<u4').reshape(-1,3).astype(int)
    if not len(J): return d['s'],np.unique(I),1
    k=d['img'] and (d['img'][0],i)
    if k and k not in IMG: IMG[k]=Image(d['img'],i)
    der=tour>=11; part=lambda t:.12 if t<5 else .25 if t<9 else 1; L,n,g,vus=verrous(V,I,J,d['ecart'],d['uv'],d['cos'],(.03,.05,.10,.2,.4)[i],part(tour),tour,IMG.get(k),1. if der else .3); return d['s'],L,(n if n>d.get('permis',PERMIS[i])*vus or g>(GRAVE[i]*vus if tour!=13 else max(4,GRAVE[i]*vus*4)) else 0)      # dernier tour : quelques points tenaces ne font plus rejeter la pièce
def voir(a): 
    from visibles import visibles
    n,X,O,ded,loin=a; m,e=visibles(X,O,ded,loin); return n,m,e
if __name__=='__main__':
    B=sys.argv[1]; M=B+'/msh/'; RAC=os.path.dirname(os.path.dirname(os.path.dirname(ICI)))
    NVX=collections.defaultdict(set); ENS={}      # maille -> niveaux ; (modèle, niveau) -> mailles
    for p in sorted(glob.glob(B+'/*.mdl')):
        for i,g in niveaux(p):
            ENS[os.path.basename(p),i]=g
            for n in g: NVX[n].add(i)
    src=lambda n:re.sub(r'_r\d$','',n); brut={n:lire(M+n+'.msh') for n in NVX}; T=Teintes(sys.argv[2]); G={}; MAT=collections.defaultdict(set)
    for p in glob.glob(B+'/*.mdl'):
        for x,n in re.findall(r'materials = \{([^}]*)\},\s*mesh = "msh/(\w+)\.msh"',open(p,encoding='utf8').read()): MAT[n]|=set(re.findall(r'"([^"]+)"',x))
    J=[]; occ={}
    for n,(V,Is) in brut.items():
        i=min(NVX[n]); I=np.concatenate(Is); g=None
        if FIXE.match(src(n)):
            E=[g for (m,l),g in ENS.items() if n in g and l==i]; g=sorted(set.intersection(*[{x for x in e if FIXE.match(src(x))} for e in E]))
        elif SEUL.match(src(n)) or n.endswith('_far'): g=[n]
        if g: J.append((n,V[I][:,:,:3],np.concatenate([brut[x][0][np.concatenate(brut[x][1])][:,:,:3] for x in g]),i==0 and bool(FIXE.match(src(n)) or '_door' in n or n.startswith('soufflet')),BORNES[i]))
    J.sort(key=lambda a:-len(a[1])*(3 if a[3] else 1)); W=tempfile.mkdtemp(); masque={}; ye={}
    with ProcessPoolExecutor(12) as ex:
        for n,m,e in ex.map(voir,J): masque[n]=m; ye[n]=e
    ta=[]; pre={}; bil={}
    for n,(V,Is) in brut.items():
        i=min(NVX[n]); m=masque.get(n); z=0; pre[n]=[]; bil[n]=[i,sum(map(len,Is)),0,0]
        for k,I in enumerate(Is):
            q=I if m is None else I[m[z:z+len(I)]]; z+=len(I); q=q if len(q) else I[:1]; bil[n][2]+=len(q); v,j=fondre(V,q,T if MAT[n]<=set(ATLAS) else None,G); d=reglage(n,i); j=isoles(v,j,d['petit']) if d['petit'] else j; f=f'{W}/{n}.{k}'; v[:,:8].astype('<f4').tofile(f+'.v'); j.astype('<u4').tofile(f+'.i'); pre[n].append((v,f)); ta.append(dict(f=f.replace('\\','/'),niv=i,img=image(MAT[n]),**d))
    js=glob.glob(RAC+'/.venv-mailles/node/node_modules/meshoptimizer/meshopt_simplifier.js')[0]; act=[dict(t,s=t['f']+'.'+'lgc'[g],garde=g,**({'cos':-2} if g==2 else {}),**({} if t['img'] is None else {'uv':t['uv']*.25})) for t in ta for g in (0,)]; exige={t['f']:t['cos'] for t in ta}; bons=collections.defaultdict(list)
    with ProcessPoolExecutor(14) as ex:
        for tour in range(14):      # simplifier, contrôler, verrouiller une part des endroits fautifs, recommencer ; garde=1 ou 2 (couleurs et arêtes figées) : plus lourd, inutile avec ce contrôle
            ps=[]
            for k in range(12):
                if act[k::12]: json.dump(dict(taches=act[k::12],meshopt=js),open(f'{W}/t{k}.json','w')); ps.append(subprocess.Popen(['node',ICI+'/simplifier.mjs',f'{W}/t{k}.json']))
            assert not any(p.wait() for p in ps); mal={}; relire=[]
            for t,(x,L,n) in zip(act,ex.map(controle,[(t['f'],dict(t,cos=exige[t['f']]),t['niv'],tour) for t in act],chunksize=1)):
                if not n and tour<11: relire.append(t); continue      # propre sur l'échantillon : contrôle complet à la fin
                if not n: bons[t['f']].append((os.path.getsize(x+'.o'),x+'.o')); continue
                nv=os.path.getsize(t['f']+'.v')//32; l=np.fromfile(x+'.l','u1') if os.path.exists(x+'.l') else np.zeros(nv,'u1'); av=l.sum(); l[L]=1
                if l.sum()==av: I=np.fromfile(t['f']+'.i','<u4').reshape(-1,3); q=np.zeros(nv,bool); q[L]=1; l[I[q[I].any(1)].ravel()]=1      # déjà verrouillé : on élargit autour
                l.tofile(x+'.l'); mal[x]=n
            if relire:      # contrôle complet de celles qui passent l'échantillon
                for t,(x,L,n) in zip(relire,ex.map(controle,[(t['f'],dict(t,cos=exige[t['f']]),t['niv'],99) for t in relire],chunksize=1)):
                    if not n: bons[t['f']].append((os.path.getsize(x+'.o'),x+'.o'))
                    else: l=np.fromfile(x+'.l','u1') if os.path.exists(x+'.l') else np.zeros(os.path.getsize(t['f']+'.v')//32,'u1'); l[L]=1; l.tofile(x+'.l'); mal[x]=n
            act=[t for t in act if t['s'] in mal]; print('tour',tour+1,':',len(act),'essais à reprendre,',sum(mal.values()),'points fautifs',flush=True)
            act=[t for t in act if not bons[t['f']] or os.path.getsize(t['s']+'.o')<min(bons[t['f']])[0]]
            if not act: break
    for t in ta:
        if bons[t['f']]: shutil.copy(min(bons[t['f']])[1],t['f']+'.o')
        else: shutil.copy(t['f']+'.i',t['f']+'.o'); print('gardée telle quelle :',os.path.basename(t['f']))
    for n,P in pre.items():
        Vs=[]; Q=[]; b=0
        for v,f in P:
            j=np.fromfile(f+'.o','<u4').reshape(-1,3).astype(int); j=j if len(j) else np.fromfile(f+'.i','<u4').reshape(-1,3)[:1].astype(int); Vs.append(v); Q.append(j+b); b+=len(v)
        bil[n][3]=sum(map(len,Q)); ecrire(M+n+'.msh',np.vstack(Vs),Q)
    shutil.rmtree(W); emploi=set(NVX)
    json.dump({n:dict(niveau=a,avant=b,visibles=c,apres=d,yeux=ye.get(n)) for n,(a,b,c,d) in sorted(bil.items(),key=lambda x:-x[1][1])},open(ICI+'/bilan.json','w'),indent=0)
    print('ALLEGER',len(bil),'mailles',*[sum(b[k] for b in bil.values()) for k in (1,2,3)],'triangles (avant, visibles, après)')
