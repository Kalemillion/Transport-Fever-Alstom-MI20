"""Relève dans outils/mod/geo.py la disposition actuelle et l'écrit dans initial.json.
Ne modifie rien dans le mod. À lancer depuis MI20/ :  python -m outils.editeur.extraire
Repère : d = distance depuis l'avant de la voiture (m), y = travers (négatif = côté droit, en haut du plan)."""
import sys; sys.exit('Remplacé par reporter.py depuis le 23/12/2026 : geo.py lit maintenant amenagement.json, écrit à partir du plan.')
import json, pathlib, importlib
ICI=pathlib.Path(__file__).parent
sys.path.insert(0,str(ICI.parent/'mod')); sys.path.insert(0,str(ICI.parent.parent))
try: geo=importlib.import_module('outils.mod.geo'); specs=importlib.import_module('outils.mod.specs')
except ImportError: import geo, specs
VUS=('seat','ufr','pole','pillar','flank','interior')
def releve(kind,mid):
    specs.OPT['mid']=mid; geo.HI=False; appels=[]; bornes={}
    def prof(fr,ev,arg):
        if ev=='call' and fr.f_code.co_name in VUS and fr.f_code.co_filename.endswith('geo.py'):
            v=fr.f_locals
            if fr.f_code.co_name=='interior': bornes.update(d0=v['d0'],d1=v['d1'])
            else: appels.append((fr.f_code.co_name,{k:v[k] for k in ('d','y','z','fx','fy','col','o','x','y0','across','handle') if k in v}))
    sys.setprofile(prof)
    try: geo.body(kind,True)
    finally: sys.setprofile(None); specs.OPT['mid']=False
    return appels,bornes
def face(fx,fy): return 'avant' if fx>0 else 'arriere' if fx<0 else 'gauche' if fy>0 else 'droite'
def voiture(cle,nom,kind,mid,nums):
    ap,b=releve(kind,mid); L=specs.L_[kind] if hasattr(specs,'L_') else geo.L_[kind]; m=L/2; out=[]
    r=lambda v:round(float(v),3)
    def niv(z,d):
        if kind!='dbl' or abs(d-m)>geo.MID: return 'p'
        return 'b' if z<1.0 else 'h'
    add=lambda type,d,y,n,face_='avant',**k: out.append(dict(id=f'{cle}-{len(out)+1}',type=type,d=r(d),y=r(y),niveau=n,face=face_,**k))
    for f,v in ap:
        if f=='seat':
            if abs(v['z']-geo.CFL)<1e-6 and kind=='lead' and v['d']<geo.CAB: continue      # siège du conducteur
            add('siege_'+v['col'][-1],v['d'],v['y'],niv(v['z'],v['d']),face(v['fx'],v['fy']),pose='vide')
        elif f=='pole': add('barre',v['d'],v['y'],'p','gauche' if v.get('across') else 'avant')      # boucle à 2 poteaux ; gauche = poteaux en travers
        elif f=='pillar':
            for s in (-1,1): add('cloison',v['d'],s*1.23,'p')
        elif f=='ufr':
            for s in (-1,1): add('ufr',v['d']+.10,s*.97,'p')
    a=m-geo.MID
    if mid: add('armoire',a+.7925,-1.115,'b',long=1.585,larg=.51)
    for f,v in ap:      # barres simples entre deux sièges dos à dos ; ajoutées en dernier : les numéros des autres éléments ne changent pas
        if f=='flank': add('barre1',L/2-v['x'],v['y0'],niv(v['z'],L/2-v['x']))
    for f,v in ap:      # poignées en ∩ sur le haut des dossiers
        if f=='seat' and v.get('handle'): add('barreU',v['d']+.24*v['fx'],v['y'],niv(v['z'],v['d']),face(v['fx'],v['fy']))
    if kind=='dbl':      # rangées de trois sur coffre, au fond des salles (en bas sous l'escalier qui monte, en haut en face)
        for e in out:
            if e['type'].startswith('siege'):
                for s,bout in ((-1,a),(1,m+geo.MID)):
                    if abs(e['d']-bout)<.35 and e['niveau']!='p' and (e['y']*-s>0)==(e['niveau']=='b'): e['pose']='coffre'
    fen=[]
    for s in (-1,1):
        for w in specs.wins(kind,s) if not mid else [w for w in specs.wins(kind,s) if not(s<0 and w[3]<2 and w[0]<m-2.325<w[1])]:
            n='p'
            if kind=='dbl' and abs((w[0]+w[1])/2-m)<geo.MID: n='b' if w[3]<2 else 'h'
            if kind=='lead' and w[0]<geo.CAB: continue
            fen.append(dict(cote=s,a=r(w[0]),b=r(w[1]),niveau=n))
    return dict(cle=cle,nom=nom,numeros=nums,longueur=L,d0=r(geo.CAB if kind=='lead' else b['d0']),d1=r(b['d1']),deuxNiveaux=kind=='dbl',
        salle=[r(a),r(m+geo.MID)] if kind=='dbl' else None,portes=[r(d) for d in specs.DOORS[kind]],demiPorte=r(specs.dwk(kind)),fenetres=fen,elements=out)
V=[('lead','Tête','lead',False,[1,7]),('dbl','Deux niveaux','dbl',False,[2,6]),('sht','Un niveau','sht',False,[3,5]),('dblm','Deux niveaux centrale','dbl',True,[4])]
if __name__=='__main__':
    D=dict(voitures=[voiture(*v) for v in V])
    (ICI/'initial.json').write_text(json.dumps(D,ensure_ascii=False,indent=1),encoding='utf-8')
    tot=pri=ufr=0
    for v in D['voitures']:
        t=[e['type'] for e in v['elements']]; k=len(v['numeros']); s=sum(x.startswith('siege') for x in t); tot+=k*s; pri+=k*t.count('siege_r'); ufr+=k*t.count('ufr')
        print(v['nom'],v['d0'],v['d1'],'sièges',s,'rouges',t.count('siege_r'),{x:t.count(x) for x in set(t) if not x.startswith('siege')})
    print('rame',tot,pri,ufr)
