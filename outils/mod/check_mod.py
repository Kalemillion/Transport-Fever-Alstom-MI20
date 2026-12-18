"""usage: check_mod.py <mod folder> : every reference of the mod must exist in the mod or in the base game"""
import sys,os,re,json,zipfile,glob
N=sys.argv[1]; C=N+'/content'; D=C+'/vehicle/train/mi20'; base='C:/Games/Transport Fever 3/base/content/'
names=set()
for rel in ('vehicle/shared','vehicle/train/shared','vehicle/train/emissive','vehicle/waggon/shared'):
    z=base+rel+'.zip'
    if os.path.exists(z): names|={os.path.dirname(rel)+'/'+n for n in zipfile.ZipFile(z).namelist()}
    else: print('absent',z)
bad=seen=0
for f in glob.glob(D+'/*.mdl')+glob.glob(D+'/mat/*.mtl')+glob.glob(D+'/*.lua'):
    t=open(f,encoding='utf8').read()
    for r in set(re.findall(r'"([^"\n]*\.(?:msh|mtl|ani|dds|mdl|snd|trf))"',t)):
        seen+=1
        if r.startswith('::/'):            # ressource du jeu de base (zip)
            ok=any(r[3:]+e in names for e in ('','.lua'))
        else:
            p=(C+'/'+r.split('::/',1)[1]) if '::/' in r else (os.path.dirname(f)+'/'+r)     # mod-qualifie (<modId>::/...) ou relatif au fichier
            ok=os.path.exists(p) or os.path.exists(p+'.lua')        # TPF3 : les ressources du mod portent le suffixe .lua
        if not ok: bad+=1; print('MANQUANT',os.path.basename(f),r)
for f in glob.glob(D+'/msh/*.msh'):
    t=open(f).read(); assert 'count = 0,' not in t,('maillage vide',f); s=os.path.getsize(f+'.blob')
    assert all(int(c)+int(o)<=s for c,o in re.findall(r'count = (\d+),\s*(?:numComp = \d,\s*)?offset = (\d+)',t)),f
L=json.load(open(N+'/_content.json'))['files']; assert all(os.path.exists(C+'/'+x) for x in L)
json.load(open(N+'/mod.json')); json.load(open(N+'/_metadata/modinfo.json',encoding='utf8'))
print('references',seen,'manquantes',bad,'fichiers',len(L))
