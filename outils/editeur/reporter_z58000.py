"""Reporte un plan de l'éditeur dans le Z58000 : écrit Z58000/outils/voiture/amenagement_motrice.json, lu par motrice.salle.
python reporter_z58000.py "Disposition 2"     puis bash tout.sh dans Z58000/outils/voiture, puis extraire_z58000.py.
Les voitures à deux niveaux viennent encore de salles.py : le report s'arrête si le plan les modifie."""
import json, pathlib, sys
ICI=pathlib.Path(__file__).resolve().parent; SORTIE=ICI.parents[2]/'Z58000'/'outils'/'voiture'/'amenagement_motrice.json'
D=json.loads((ICI/'dispositions_z58000'/f'{sys.argv[1]}.json').read_text(encoding='utf-8')); V={v['cle']:{e['id']:e for e in v['elements']} for v in json.loads((ICI/'initial_z58000.json').read_text(encoding='utf-8'))['voitures']}
nu=lambda L:sorted(json.dumps({k:v for k,v in e.items() if k!='id'},sort_keys=True) for e in L)
for z in ('z2','z3'):
    if nu(D['voitures'][z])!=nu(V[z].values()): sys.exit(f'{z} modifiée dans le plan : report vers salles.py à écrire')
L=D['voitures']['z1']; A=V['z1']; dire=lambda i,t:print(f"  d={i['d']} y={i['y']} : {t}")
PHOTOS={(9.772,-1.165):('violet','orange'),(10.612,-1.165):('cerise','cerise'),(10.612,1.165):('orange','orange'),(12.052,-1.165):('bordeaux','bordeaux')}      # lues sur les photos de la salle de tête (Folie 1, « vers la tête de train »)
siege=lambda i:i['type'].startswith('siege_')
for i in L:
    a=A.get(i['id'],{}); miroir=next((j for j in L if j['type']==i['type'] and abs(j['d']-i['d'])<.1 and abs(j['y']+i['y'])<.1),{})
    if i['type']=='siege_x':      # couleur manquante : les photos, sinon celle d'avant
        i['type'],i['tete']=('siege_'+PHOTOS[i['d'],i['y']][0],PHOTOS[i['d'],i['y']][1]) if (i['d'],i['y']) in PHOTOS else (a['type'],a['tete']) if a.get('type','siege_x')!='siege_x' else ('siege_gris','gris'); dire(i,f"couleur manquante -> {i['type'][6:]} / {i['tete']}")
    if siege(i): i['tete']=i.get('tete') or i['type'][6:]      # haut non précisé : la couleur du siège
    if i['type']=='strapontin' and not i.get('coul'): i['coul']=a.get('coul') or miroir.get('coul') or 'gris'; dire(i,f"strapontin sans couleur -> {i['coul']}")
    if i['type']=='repere' and i.get('note','').lower().startswith('écran'):      # une seule face, vue sur les photos de la salle de tête
        mur='mur' in i['note'] and 'cloison' not in i['note']; i['type']='ecran'; i['face']='avant' if mur else 'arriere'
        if mur: i['y']=-1.05 if i['y']<0 else 1.05      # le boîtier touche la paroi
        dire(i,'écran tourné vers '+("l'avant" if mur else "l'arrière"))
    if i['type']=='cloison' and abs(i['d']-7.1)<.1: i.setdefault('haut',1.05); i.setdefault('verre',True)      # murets blancs vitrés
    if i['type']=='armoire' and i['d']>17: i.setdefault('haut',1.05)
S=[i for i in L if i['type']=='strapontin']
for s in (-1,1):      # strapontins du fond : pas de 33 cm pour 43,8 cm de large
    G=sorted((i for i in S if i['y']*s>0 and i['d']>15.7),key=lambda i:i['d'])
    if len(G)==4 and min(b['d']-a['d'] for a,b in zip(G,G[1:]))<.43:
        for k,i in enumerate(G): i['d']=round(15.97+k*.4367,3)
        dire(G[0],'quatre strapontins du fond réespacés')
if not any(i['type']=='ecran' and i['d']>16 for i in L): L.append(dict(id='z1-ecran-fond',type='ecran',d=17.45,y=-1.05,niveau='p',face='avant')); print("  écran du fond ajouté (photo « vers la tête de train »)")
if any(i['type']=='repere' for i in L): print('  repères non reportés :',[i.get('note') for i in L if i['type']=='repere'])
SORTIE.write_text(json.dumps(dict(plan=D['nom'],date=D['date'],elements=[i for i in L if i['type']!='repere']),ensure_ascii=False,indent=1),encoding='utf-8'); print(len(L),'éléments ->',SORTIE.name)
