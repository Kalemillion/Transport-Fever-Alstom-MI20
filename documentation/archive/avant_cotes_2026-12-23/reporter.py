"""Reporte un plan de l'éditeur dans le mod : écrit outils/mod/amenagement.json, lu par geo.py.
Depuis MI20/ :  python -m outils.editeur.reporter "Disposition 1"     puis reconstruire le mod."""
import sys, json, pathlib
ICI=pathlib.Path(__file__).parent; SORTIE=ICI.parent/'mod'/'amenagement.json'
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
    for k,L in D['voitures'].items(): print(k,len(L),'éléments,',lisse(L),'paires alignées')
    SORTIE.write_text(json.dumps(dict(plan=D['nom'],date=D['date'],voitures=D['voitures']),ensure_ascii=False,indent=1),encoding='utf-8')
    # l'éditeur repart de ce qui est dans le mod : éléments du plan, fenêtres de specs.py
    from outils.mod.specs import wins, OPT
    I=json.loads((ICI/'initial.json').read_text(encoding='utf-8'))
    for v in I['voitures']:
        v['elements']=D['voitures'][v['cle']]; OPT['mid']=v['cle']=='dblm'; k='dbl' if OPT['mid'] else v['cle']
        for c in (-1,1):      # longueurs des fenêtres : celles de specs.py
            for f in [f for f in v['fenetres'] if f['cote']==c]:
                for w in wins(k,c):
                    haut='p' if k!='dbl' or not 3<(w[0]+w[1])/2-0<11.3 else 'h' if w[2]>2.4 else 'b'
                    if haut==f['niveau'] and abs((w[0]+w[1])/2-(f['a']+f['b'])/2)<.12: f['a'],f['b']=round(w[0],3),round(w[1],3)
    OPT['mid']=False; (ICI/'initial.json').write_text(json.dumps(I,ensure_ascii=False),encoding='utf-8')
