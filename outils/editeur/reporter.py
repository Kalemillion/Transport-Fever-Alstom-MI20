"""Reporte un plan de l'éditeur dans le mod : écrit outils/mod/amenagement.json, lu par geo.py.
Depuis MI20/ :  python -m outils.editeur.reporter "Disposition 1"     puis reconstruire le mod."""
import sys, json, pathlib
ICI=pathlib.Path(__file__).parent; SORTIE=ICI.parent/'mod'/'amenagement.json'
def recale(D):
    """plans d'avant le 23/12/2026 (version < 4) : raccords 1-2 et 6-7 déplacés de 1,08 m vers la tête"""
    if D.get('version',1)>=4: return
    for i in D['voitures']['lead']:
        if i['d']>15.6: i['d']=round(i['d']-1.08,3)
    for i in D['voitures']['dbl']:
        if i['d']>2.3: i['d']=round(i['d']+1.08,3)
def lisse(L):
    """aligne les paires gauche/droite décalées de quelques centimètres (sièges, UFR, cloisons)"""
    n=0; g=lambda i:i['type'].split('_')[0]
    for a in [i for i in L if i['y']<-.3]:
        for b in L:
            if b['y']>.3 and g(b)==g(a) and g(a) in ('siege','ufr','cloison') and b['niveau']==a['niveau'] and abs(a['d']-b['d'])<=.08 and abs(-a['y']-b['y'])<=.06:
                d,y=round((a['d']+b['d'])/2,3),round((b['y']-a['y'])/2,3)
                if (a['d'],-a['y'])!=(b['d'],b['y']): n+=1
                a['d']=b['d']=d; a['y'],b['y']=-y,y; break
    return n
if __name__=='__main__':
    D=json.loads((ICI/'dispositions'/f'{sys.argv[1]}.json').read_text(encoding='utf-8'))
    recale(D)
    for k,L in D['voitures'].items(): print(k,len(L),'éléments,',lisse(L),'paires alignées')
    SORTIE.write_text(json.dumps(dict(plan=D['nom'],date=D['date'],voitures=D['voitures']),ensure_ascii=False,indent=1),encoding='utf-8')
    # l'éditeur repart de ce qui est dans le mod : éléments du plan, fenêtres de specs.py
    from outils.mod.specs import wins, voiture, OPT, DOORS, L_, LEAD, DBL
    I=json.loads((ICI/'initial.json').read_text(encoding='utf-8'))
    for v in I['voitures']:
        v['elements']=D['voitures'][v['cle']]; voiture(v['cle']=='dblm'); k='dbl' if OPT['mid'] else v['cle']
        v['longueur']=round(L_[k],3); v['d1']=round(L_[k]-.33,3); v['portes']=[round(x,3) for x in DOORS[k]]
        if v['deuxNiveaux']: v['salle']=[round(OPT['m']-2.95,3),round(OPT['m']+2.95,3)]
        v['fenetres']=[dict(cote=c,a=round(w[0],3),b=round(w[1],3),niveau='p' if k!='dbl' or w[2]==2.43 else 'h' if w[2]>2.4 else 'b') for c in (-1,1) for w in wins(k,c) if k!='lead' or w[0]>3.35]
    voiture(False); (ICI/'initial.json').write_text(json.dumps(I,ensure_ascii=False),encoding='utf-8')
