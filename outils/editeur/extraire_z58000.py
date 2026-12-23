"""Relève la disposition du Z58000 dans Z58000/outils/voiture (salles.py, motrice.py) et l'écrit dans initial_z58000.json.
Ne modifie rien dans Z58000/. À relancer quand ses sièges, portes ou fenêtres changent :  python extraire_z58000.py
Repère : d = distance depuis l'avant du module (m), y = travers (négatif = côté droit). Un siège est repéré par son centre :
pivot du mod = centre reculé de AV (siège) ou AVS (strapontin) dans le sens où il regarde."""
import json, os, sys, pathlib, subprocess
ICI=pathlib.Path(__file__).resolve().parent; SRC=ICI.parents[2]/'Z58000'/'outils'/'voiture'
AV,AVS=.21,.09
def releve(motrice):
    sys.path.insert(0,str(SRC)); import numpy as np, salles as A, maille
    M=A
    if motrice: import motrice as M
    out=[]; r=lambda v:round(float(v),3); L=2*M.PAS; X=lambda x:r(M.PAS-x)
    FACE=lambda a:('avant','gauche','arriere','droite')[int(round(a/(np.pi/2)))%4]
    niv=lambda x,z:'p' if motrice or abs(x)>M.CLOISON else 'b' if z<M.BAS_SOL+.1 else 'h' if z>M.HAUT_SOL-.1 else 'p'
    add=lambda type,x,y,z,**k: out.append(dict(id=f"{'z1' if motrice else 'z2'}-{len(out)+1}",type=type,d=X(x),y=r(y),niveau=niv(x,z),**{'face':'avant',**k}))
    s0,t0,a0,b0=A.siege,A.strapontin,A.ajoute,A.barre; p0,c0=maille.Maille.pave,maille.Maille.coude; tag={}; gardes=[]
    def siege(c1,c2,det=True,l=.455,plie=False): q=s0(c1,c2,det,l,plie); tag[id(q[0])]=('siege',c1,c2,bool(plie)); gardes.append(q); return q
    def strapontin(c,h=.90,ouvert=False): q=t0(c,h,ouvert); tag[id(q[0])]=('strapontin',c,None,not ouvert); gardes.append(q); return q
    def ajoute(m,o,x,y,z,a):
        t=tag.get(id(o))
        if t:
            k=AV if t[0]=='siege' else AVS; e=dict(face=FACE(a),plie=t[3])
            add(*((f'siege_{t[1]}',) if t[0]=='siege' else ('strapontin',)),x+k*np.cos(a),y+k*np.sin(a),z,**e,**({'tete':t[2]} if t[2] else {'coul':t[1]}))
        a0(m,o,x,y,z,a)
    def barre(I,x,y,z0,z1,yh): add('barre' if not motrice and z0==M.BAS_SOL else 'barre1',x,y,z0); b0(I,x,y,z0,z1,yh)
    def pave(s,x0,x1,y0,y1,z0,z1,*a,**k):
        if abs(z0-M.PF_SOL)<.01 and z1-z0>.9 and x1-x0>.15 and .3<y1-y0<1: add('armoire',(x0+x1)/2,(y0+y1)/2,z0,long=r(x1-x0),larg=r(y1-y0))
        return p0(s,x0,x1,y0,y1,z0,z1,*a,**k)
    def coude(s,P,q,n,*a,**k):
        if q==.013 and n=='blanc_int': add('barreU',(P[0][0]+P[1][0])/2,(P[1][1]+P[2][1])/2,P[0][2]-.8,face='avant' if P[1][0]<P[0][0] else 'arriere')
        return c0(s,P,q,n,*a,**k)
    maille.Maille.pave,maille.Maille.coude=pave,coude
    for m in {A,M}: m.siege,m.strapontin,m.ajoute,m.barre=siege,strapontin,ajoute,barre
    (M.salle if motrice else A.interieur)(True)
    fen=[dict(cote=s,a=X(b[0]+b[1]/2),b=X(b[0]-b[1]/2),niveau='p' if motrice or b in M.BOUTS else 'b' if b in M.BAS else 'h') for s in (-1,1) for b in M.BAIES]
    v=dict(longueur=r(L),d0=X(M.X_CAB if motrice else M.DEMI),d1=X(M.ARR+.06 if motrice else -M.DEMI),deuxNiveaux=not motrice,salle=None if motrice else [X(M.CLOISON),X(-M.CLOISON)],
        portes=[X(p[0]) for p in M.PORTES],demiPortes=[r(p[2]) for p in M.PORTES],demiPorte=r(M.PW),fenetres=fen,elements=out)
    if motrice: v['cabine']=True
    else:      # escaliers du mod : montant côté +y, descendant côté -y, aux deux bouts
        v['escaliers']=[]
        for e in (1,-1):
            for x0,x1,y0,y1,n,nom in ((M.ST_H[0],M.CLOISON,.05,1.35,'p','monte'),(M.ST_B[0],M.CLOISON,-1.30,-.05,'p','descend'),(M.CLOISON,M.ST_H[1],.05,1.35,'h','monte'),(M.CLOISON,M.ST_B[1],-1.30,-.05,'b','descend')):
                a,b=sorted((X(e*x0),X(e*x1))); v['escaliers'].append(dict(a=a,b=b,c=y0,e=y1,niv=n,nom=nom))
    return v
if __name__=='__main__':
    if len(sys.argv)>1: json.dump(releve(sys.argv[1]=='motrice'),sys.stdout); sys.exit()
    def lance(q):
        env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1','PYTHONUTF8':'1'}; env.pop('Z58',None)
        if q=='motrice': env['Z58']='motrice'
        p=subprocess.run([sys.executable,__file__,q],env=env,cwd=SRC,capture_output=True,text=True,encoding='utf-8')
        if p.returncode: sys.exit(p.stderr)
        return json.loads(p.stdout[p.stdout.index('{'):])
    m,i=lance('motrice'),lance('voiture'); m['elements']=json.loads((SRC/'amenagement_motrice.json').read_text(encoding='utf-8'))['elements']      # la motrice est déjà pilotée par l'éditeur
    j=json.loads(json.dumps(i))
    for e in j['elements']: e['id']='z3'+e['id'][2:]
    D=dict(voitures=[dict(cle='z1',nom='Z1, motrice',numeros=[1,6],**m),dict(cle='z2',nom='Z2',numeros=[2,5],jumelle='z3',**i),dict(cle='z3',nom='Z3',numeros=[3,4],jumelle='z2',**j)])
    (ICI/'initial_z58000.json').write_text(json.dumps(D,ensure_ascii=False),encoding='utf-8')
    for v in D['voitures']:
        t=[(e['type'].split('_')[0],e['niveau']) for e in v['elements']]; print(v['nom'],v['longueur'],v['d0'],v['d1'],v['portes'],{k:t.count(k) for k in sorted(set(t))})
