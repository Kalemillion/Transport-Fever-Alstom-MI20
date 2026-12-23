"""Transport Fever 2 version of the mod. Called by build.py: export(globals of build.py, output folder).
Same meshes, textures and door animations as the TF3 version; models, materials, trains and mod sheet rewritten.
TF2 has no transformator scripts: the destination display letters are left out; the displays are TF2 labels built when the model
loads (tf2_girouette.lua) from the train names that the game script tf2_girouette_gs.lua writes (line, terminus, next stop),
the bellows keep their straight shape, the LED pyramid is lit as a whole.
Usage: modules of the same folder (build.py, specs.py, shop_texts.py)."""
import os,shutil,glob,copy,re,json,math
from PIL import Image
P='vehicle/train/mi20'
STD={'open_all_doors','close_all_doors','open_doors_left','close_doors_left','open_doors_right','close_doors_right'}
def tex(f):          # TF3 texture reference of a material -> TF2 path (res/textures/...)
    if f.startswith('tex/'): return f'models/{P}/{f[4:]}'
    if f.startswith('::/vehicle/shared/mat/tex/'): return 'models/vehicle/'+f.split('/')[-1]
    if f.startswith('::/vehicle/train/emissive/tex/'): return 'models/vehicle/train/emissive/'+f.split('/')[-1]
    raise ValueError(f)
def smp(f,rg=False): return {'fileName':tex(f),**({'redGreen':True} if rg else {}),'type':'TWOD','wrapS':'REPEAT','wrapT':'REPEAT'}
COMMON={'albedo_scale':{'albedoScale':[1,1,1]},'fade_out_range':{'fadeOutEndDist':20000,'fadeOutStartDist':10000},'normal_scale':{'normalScale':1},
 'polygon_offset':{'factor':0,'forceDepthWrite':False,'units':0},'two_sided':{'flipNormal':True,'twoSided':False}}
EMI=6; EMI_N={'mi20_screen':2.2,'mi20_screen_c':2.2,'mi20_screen_m':2.2,'mi20_screen_c_m':2.2}      # TF3 -> TF2 emissive factor; the saloon screens get less: at 6 they glare in the cars
def mtl3to2(t,name=''):
    """a TF3 material file -> the TF2 material"""
    f=dict(re.findall(r'(\w+)Tex = \{\s*fileName = "([^"]+)"',t)); ty=re.search(r'\n\ttype = "([A-Z_]+)"',t).group(1)
    if ty=='EMISSIVE':
        s=[float(v)*EMI_N.get(name,EMI) for v in re.search(r'emissiveScale = \{([^}]*)\}',t).group(1).split(',') if v.strip()]
        return {'__version':'','order':0,'params':{'emissive_scale':{'emissiveScale':s},'fade_out_range':COMMON['fade_out_range'],
          'map_emissive':{'fileName':tex(f['emissive']),'type':'TWOD'},'polygon_offset':{'factor':-1,'forceDepthWrite':False,'units':-1},'two_sided':COMMON['two_sided']},'type':'EMISSIVE'}
    p={**COMMON,'map_metal_gloss_ao':smp(f['metalGlossAo']),'map_normal':smp(f['normal'],True)}
    if ty=='PHYS_TRANSPARENT_NRML_MAP':
        p.update(alpha_scale={'alphaScale':1},alpha_test={'a2CThreshold':0,'alphaThreshold':.5,'cutout':False,'disableDepthAndNormalWrite':True,'sorted':True},map_albedo_opacity=smp(f['albedoOpacity']))
        return {'__version':'','order':0,'params':p,'type':ty}
    p['map_albedo']=smp(f['albedo'])
    if 'cblendDirtRust' in f:
        p.update(color_blend={'albedoScales':[1.2],'colors':[[0,0,0]]},dirt_rust={'age':0,'dirtColor':[.22,.195,.165],'dirtOpacity':.03,'dirtScale':10,'rustColor':[.4,.26,.2],'rustOpacity':.45,'rustScale':3.95},
          map_cblend_dirt_rust=smp(f['cblendDirtRust']),map_dirt=smp(f['dirt']),map_dirt_normal=smp(f['dirtNormal'],True),map_rust=smp(f['rust']),map_rust_normal=smp(f['rustNormal'],True))
        return {'__version':'','order':0,'params':p,'type':'PHYSICAL_NRML_MAP_CBLEND_DIRT'}
    return {'__version':'','order':0,'params':p,'type':'PHYSICAL_NRML_MAP'}
def frame(path,i):
    """transformation number i of a TF3 animation file"""
    K=re.findall(r'\{ ((?:[-\d.e]+, ){15}[-\d.e]+),? \}',open(path).read())
    return [float(v) for v in K[min(i,len(K)-1)].split(',')]
def conv(n,B):
    """a node of the TF3 model -> TF2, or None to leave it out"""
    an=n.get('animations',{})
    if any(re.match(r'p\d+_\d+$',e) for e in an): return None                       # letters of the destination display: script driven
    if str(n.get('mesh','')).startswith(('msh/glyph','msh/marque','msh/cartouche')): return None
    if n.get('name')=='phare': return None                                           # upper headlight: TF3 lights it at night only (its on/off animations); TF2 would keep it lit
    if n.get('name') in ('headlights','taillights'):                                 # head and tail light glow (TF3: night only, mi20_headlights/mi20_arriere 18h-7h; TF2 has no night): left out; the node stays, empty, as the group of the LED pyramid (day lights, kept)
        n={k:v for k,v in n.items() if k not in ('mesh','materials')}
    n=copy.deepcopy(n); an=n.pop('animations',{})
    for e,a in an.items():
        if e.startswith('pli_'): n['transf']=frame(f"{B}/{a['params']['id']}",20)       # bellows: the straight position
    keep={e:a for e,a in an.items() if e in STD}
    for a in keep.values(): assert a['params']['id'].startswith('ani/'); a['params']['id']=P+a['params']['id'][3:]
    if keep: n['animations']=keep
    if 'children' in n: n['children']=[c for c in (conv(c,B) for c in n['children']) if c]
    if n.get('children')==[]: del n['children']
    if 'mesh' in n: n['mesh']=P+'/'+n['mesh'][4:]
    if 'materials' in n: n['materials']=[m.split('::/')[1] if '::/' in m else P+m[3:] for m in n['materials']]
    return n
def yaw(path,i):
    m=frame(path,i); return math.atan2(m[1],m[0])
def yaw_side(B,lods,name):
    """+1 if the slice `name` lies on the +x side of the bellows (straight position, frame 20), -1 if on -x"""
    for l in lods:
        for q in flat(l['node']):
            if q['name']==name:
                a=[v for e,v in q['animations'].items() if e.startswith('pli_')][0]; x=frame(f"{B}/{a['params']['id']}",20)[12]
                return 1 if x>0 else -1
def bellows_pivots(g,order):
    """for each bellows model: pivots (near, far) of the car on its +x side and of the car on its -x side, in its frame.
    The train is laid straight as TF2 couples it: vehicles end to end on their bounding boxes; forward=False turns a vehicle round."""
    bk=lambda k: k if k.startswith('souf') else re.sub(r'\d$','',k)
    half=lambda k: g['SG'][k] if k.startswith('souf') else g['MDS'][k]['extent']['bbMax'][0]
    X=[];x=0
    for i,(k,f) in enumerate(order):
        if i: x-=half(bk(order[i-1][0]))+half(bk(k))
        X.append(x)
    def pivw(i):
        k,f=order[i]; k=bk(k); s=1 if f else -1
        return [X[i]+s*(g['L_'][k]/2-d+g['SHS'][k]) for d in g['PIV'][k]]
    out={}
    for i,(k,f) in enumerate(order):
        if not k.startswith('souf'): continue
        s=1 if f else -1; loc=lambda w: round((w-X[i])*s,4)
        sides={}
        for j in (i-1,i+1):
            p=sorted((loc(w) for w in pivw(j)),key=abs); sides[1 if p[0]+p[1]>0 else -1]=tuple(p)
        r=(sides[1],tuple(sorted(sides[-1],key=abs)))
        if k in out: assert all(abs(a-b)<1e-3 for u,v in zip(out[k],r) for a,b in zip(u,v)), (k,out[k],r)
        out[k]=r
    return out
def flat(n): return [n]+[x for c in n.get('children',[]) for x in flat(c)]
GIR='kalemillion_mi20/girouette'      # res/scripts/<GIR>.lua, from tf2_girouette.lua: builds the labels when the model loads (CommonAPI2 present or not)
def screens(md):
    """the destination displays of a TF3 car (its LINE_NAME / NEXT_STOP labels) -> screens for tf2_girouette.lua:
    front (label axis along y): the whole screen (line on the left, destination centred in the rest); door screens (a LINE_NAME
    row over a NEXT_STOP row): the screen over both rows and the two rows (destination on top, next stop below)"""
    L=[l for l in md.get('labelList',{}).get('labels',[]) if l['type'] in ('NEXT_STOP','LINE_NAME')]
    dot=lambda a,b: sum(x*y for x,y in zip(a,b))
    def box(l,w,h): return {'childId':l['childId'],'transf':[round(v,5) for v in l['transf']],'size':[round(w,2),round(h,2)],'color':l.get('color',[.2,.1,.5])}
    def local(l,o,ax):      # position of l's origin along axis ax (column of o's transf), in label units
        return dot([a-b for a,b in zip(l['transf'][12:15],o['transf'][12:15])],o['transf'][ax:ax+3])/dot(o['transf'][ax:ax+3],o['transf'][ax:ax+3])
    out=[]; groups={}
    for l in L:
        t=l['transf']; front=abs(t[1])>abs(t[0])
        k=(l['childId'],tuple(round(v,6) for v in t[:12]))+(('front',) if front else (round(t[12],4),round(t[13],4)))
        groups.setdefault(k,[]).append(l)
    for k,G in groups.items():
        if k[-1]=='front':
            o=min(G,key=lambda l: dot(l['transf'][12:15],l['transf'][0:3]))
            assert all(abs(local(l,o,4))<1e-3 for l in G), 'front labels not on one row'
            W=max(local(l,o,0)+l['size'][0] for l in G); H=max(l['size'][1] for l in G)
            out.append({'kind':'front','screen':box(o,W,H)})
        else:
            top=[l for l in G if l['type']=='LINE_NAME']; bot=[l for l in G if l['type']=='NEXT_STOP']
            assert len(top)==len(bot)==1, ('door screen',k)
            top,bot=top[0],bot[0]; W=bot['size'][0]; assert top['size'][0]==W
            y=local(top,bot,4)      # the screen: from the bottom row up to the top of the top row
            out.append({'kind':'door','screen':box(bot,W,y+top['size'][1]),'top':{'y':round(y,2),'h':top['size'][1]},'bottom':{'y':0,'h':bot['size'][1]}})
    return out
def commercial(n,cm,far=False):
    """the same node in the commercial livery (no trial markings), or None; far: a lod after the first"""
    if n.get('name')=='dbl_panneaux' or (far and n.get('name')=='dbl_panfaces'): return None      # far: no glazing from LOD1 on, as in TF3 (wiki TF3, best practice: no transparent material from LOD1 on)
    n=copy.deepcopy(n)
    if 'materials' in n:
        n['materials']=[f'{P}/{os.path.basename(m)[:-4]}_c.mtl' if m.startswith(P) and os.path.basename(m)[:-4] in cm else m for m in n['materials']]
        if n.get('name')=='dbl_panfaces': n['materials']=[f'{P}/mi20_glass_c.mtl']
    if re.match(r'.*_door\d_(lft|rgt)_[ab](_r\d)?$',n.get('mesh','')[:-4]): n['mesh']=re.sub(r'(_r\d)?\.msh$',r'_c\1.msh',n['mesh'])
    if 'children' in n: n['children']=[c for c in (commercial(c,cm,far) for c in n['children']) if c]
    return n
def export(g,OUT):
    wr,data,Raw,T=g['wr'],g['data'],g['Raw'],g['T']; B=g['B']; L_=g['L_']; BOG=g['BOG']; PIV=g['PIV']; R=OUT+'/res/'
    if os.path.exists(R): shutil.rmtree(R)
    Pm,Pt,Pa,Px,Pu,Pg=[R+f'models/{x}/{P}' for x in ('mesh','material','animation','model')]+[R+'config/multiple_unit',R+'textures/ui']
    Pd=R+'textures/models/'+P
    for d in (Pm,Pt,Pa,Px,Pu,Pd,Pg+'/models_20/'+P,Pg+'/models_small/'+P): os.makedirs(d,exist_ok=True)
    CM=g['CM']; used=set(); an=set(); mats=set()
    none={x:[] for x in ('backBackwardParts','backForwardParts','blinkLightsLeft0','blinkLightsLeft1','blinkLightsRight0','blinkLightsRight1','blinkingLights0','blinkingLights1','brakeLights','frontBackwardParts','frontForwardParts','innerBackwardParts','innerForwardParts','innerParts','leftParts','rightParts')}
    def collect(N):
        for n in N:
            if 'mesh' in n: used.add(os.path.basename(n['mesh']))
            for m in n.get('materials',[]):
                if m.startswith(P): mats.add(os.path.basename(m)[:-4])
            for q in n.get('animations',{}).values(): an.add(os.path.basename(q['params']['id']))
    def model(name,lods_src,L,md,eng,cap,w,reversible,desc_,nm_,bb,cfgf,cm=False,labels=(),wrap=None):
        lods=[]; cfg=[]; ix=None
        for i_,(kids,a,b,sh) in enumerate(lods_src):
            root={'children':[c for c in (conv(c,B) for c in kids) if c],'name':'RootNode','transf':T(sh)}
            if cm: root=commercial(root,CM,i_>1)
            if wrap: root=wrap(root)
            N=flat(root); nm=[n['name'] for n in N]; collect(N); c=copy.deepcopy(none); cfgf(c,nm,N)
            lods.append({'node':root,'static':False,'visibleFrom':a,'visibleTo':b}); cfg.append(c); ix=ix or nm
        seats=[{'animation':s['animation'],'crew':bool(s.get('crew')),'forward':True,'group':ix.index(s['group']),'transf':s['transf']} for s in md.get('seatProvider',{}).get('seats',[])]
        wr(f'{Px}/{name}.mdl',data({'boundingInfo':{'bbMax':[bb,1.6,4.4 if not eng else 5.9],'bbMin':[-bb,-1.6,0]},
          'collider':{'params':{'halfExtents':[bb,1.5,2.16]},'transf':T(0,0,2.16),'type':'BOX'},'lods':lods,
          'metadata':{'availability':{'yearFrom':2029,'yearTo':0},'cost':{'price':-1,'priceScale':1},
            'description':{'name':Raw(f'_("{nm_}")'),'description':Raw(f'_("{desc_}")')},
            'emission':{'idleEmission':-1,'powerEmission':-1,'speedEmission':-1},'labelList':{'labels':Raw(f'require("{GIR}").labels({g["lua"](labels,3)})') if labels else []},
            'maintenance':{'lifespan':36525,'runningCostScale':1,'runningCosts':-1},
            'railVehicle':{'blinkInterval':500,'configs':cfg,'engines':[{'power':eng[0],'tractiveEffort':eng[1],'type':'ELECTRIC'}] if eng else [],
              'soundSet':{'horn':'vehicle/train_electric_modern/horn_2.wav' if eng and reversible else '','name':'train_electric_modern' if eng else 'waggon_modern'},'topSpeed':33.333,'weight':w},
            'seatProvider':{'crewModels':[],'drivingLicense':'RAIL','seats':seats},
            'transportVehicle':{'carrier':'RAIL','compartmentsList':[{'loadConfigs':[{'cargoEntries':[{'capacity':cap,'seats':[],'type':'PASSENGERS'}] if cap else [],'toHide':[]}]}],'groupFileName':'','loadSpeed':4,'multipleUnitOnly':True,'reversible':True},'versioning':{'__version':'_v09'}},
          'version':1}))
    INFO={'lead':(45,(1150,105),100),'dbl':(36,(800,55),204),'sht':(36,None,124),'dblm':(36,None,204)}       # weight t, (power kW, effort kN), places: 1 060 for the train; TF2 shows a quarter, 265
    for k,L in L_.items():
        md=g['MDS'][k]; sh=g['SHS'][k]; w,eng,cap=INFO[k]; bb=md['extent']['bbMax'][0]
        def cfgf(c,nm,N,k=k):
            if 'headlights' in nm: c['frontForwardParts']=[nm.index('headlights')]; c['backBackwardParts']=[nm.index('taillights')]
            ax=sorted({n['mesh'] for n in N if '/wheel' in n.get('mesh','')}); c['axles']=ax
            c['fakeBogies']=[{'group':0,'offset':0,'position':L/2-d+sh,'upright':False} for d in PIV[k]]      # always, as in TF3: with axles only, the double-deck car (one bogie of its own, the Jakobs one is in the bellows) rested on its motor bogie alone
        labs=screens(md)
        src=[(kids,a,b,sh) for kids,a,b in g['TREE'][k]]
        model(f'mi20_{k}',src,L,md,eng,cap,w,k=='lead',g['DESC'],'mi20_test_train_name',bb,cfgf,labels=labs)
        model(f'mi20c_{k}',src,L,md,eng,cap,w,k=='lead',g['CDESC'],'MI20',bb,cfgf,cm=True,labels=labs)
    # gangway bellows: vehicles of their own. TF2 runs no script on a model, so the TF3 one (a frame of each slice's animation chosen from the curve) is
    # replaced by what TF2 has: a node group laid on points of the track (fakeBogies with group = the node). The end slices lie on the pivots of their
    # car (they move with it), the others in between, in the share of the bend the TF3 animation gives them.
    piv=bellows_pivots(g,order:=g['order'])
    for n in ('souf','souf2','souf3'):
        (A1,A2),(B1,B2)=piv[n]      # pivots of the car on +x (near, far) and on -x (near, far), in the bellows' frame
        tsh={}
        for l in g['SOUF'][n]:
            for q in flat(l['node']):
                a=[v for e,v in q.get('animations',{}).items() if e.startswith('pli_') and re.search(r'_(ar|m|av)\.ani$',v['params']['id'])]      # slices; their _d children follow them
                if a: tsh[q['name']]=(yaw(f"{B}/{a[0]['params']['id']}",40),frame(f"{B}/{a[0]['params']['id']}",20)[12])
        ya,yb=max(v for v,_ in tsh.values()),min(v for v,_ in tsh.values())
        tsh={k_:(v-yb)/(ya-yb) for k_,(v,x) in tsh.items()}      # 0: end on -x, 1: end on +x
        assert all(yaw_side(B,g['SOUF'][n],k_)*(2*t-1)>=0 for k_,t in tsh.items() if abs(2*t-1)>.5), n      # the +x end turns with the +x car
        def wrap(r,tsh=tsh):
            if r.get('name') in tsh: return {'name':r['name']+'_g','transf':T(0),'children':[r]}
            if 'children' in r: r['children']=[wrap(c) for c in r['children']]
            return r
        def cfgf(c,nm,N,tsh=tsh,A1=A1,A2=A2,B1=B1,B2=B2):
            ax=sorted({m['mesh'] for m in N if '/wheel' in m.get('mesh','')}); c['axles']=ax
            fb=[{'group':0,'offset':0,'position':p,'upright':False} for p in (.25,-.25)]
            for i,q in enumerate(N):
                t=tsh.get(q['name'][:-2]) if q['name'].endswith('_g') else None
                if t is None: continue
                p1,p2=t*A1+(1-t)*B1,t*A2+(1-t)*B2
                pts=[(p1+p2)/2] if abs(p2-p1)<1 else [p1,p2]
                fb+=[{'group':i,'offset':0,'position':round(p,4),'upright':False} for p in pts]
            c['fakeBogies']=fb
        src=[(l['node']['children'],l['visibleFrom'],l['visibleTo'],0) for l in g['SOUF'][n]]
        model(f'mi20_{n}',src,0,{},None,0,.5,False,g['CDESC'],'MI20',g['SG'][n],cfgf,wrap=wrap)
    for f in used:
        for e in ('','.blob'): shutil.copy(f'{B}/msh/{f}{e}',Pm)
    for f in an: shutil.copy(f'{B}/ani/{f}',Pa)
    for m in mats: wr(f'{Pt}/{m}.mtl',data(mtl3to2(open(f'{B}/mat/{m}.mtl',encoding='utf8').read(),m)))
    for f in glob.glob(B+'/mat/tex/*.dds'): shutil.copy(f,Pd)
    for f in ('mi20_glass','mi20c_glass'): shutil.copy(f"{g['TEX']}/tf2_{f}.dds",f'{Pd}/{f}.dds')      # glass lit at night by the DayNight Cycle mod (see textures.py)
    here=os.path.dirname(os.path.abspath(__file__))      # displays: label builder (models) and game script (train names)
    os.makedirs(os.path.dirname(f'{R}scripts/{GIR}'),exist_ok=True); shutil.copy(f'{here}/tf2_girouette.lua',f'{R}scripts/{GIR}.lua')
    os.makedirs(R+'config/game_script',exist_ok=True); shutil.copy(f'{here}/tf2_girouette_gs.lua',R+'config/game_script/kalemillion_mi20_girouette.lua')
    for mu,pre,nm_,ds in (('mi20c','mi20c','MI20',g['CDESC']),('mi20_rer_b','mi20','mi20_test_train_name',g['DESC'])):      # the trial train keeps its old file: saved games
        bk=lambda k: k if k.startswith('souf') else re.sub(r'\d$','',k)      # cars 5 to 7 (lead7, dbl6, sht5) are models of their own in TF3 only: TF2 turns cars 1 to 3 round
        wr(f'{Pu}/{mu}.lua',data({'vehicles':[{'name':f'{P}/{pre if bk(k) in ("lead","dbl","sht","dblm") else "mi20"}_{bk(k)}.mdl','forward':bool(f)} for k,f in order],
          'name':Raw(f'_("{nm_}")'),'desc':Raw(f'_("{ds}")'),'groupFileName':f'{P}/mi20c_lead.mdl'}))
    from outils.mod.shop_texts import T as SHT
    keys=('mi20_test_train_name',g['DESC'],g['CDESC'])
    S={l:dict(zip(keys,v)) for l,v in SHT.items()}; S['en']={k_:k_ for k_ in keys}
    q=lambda s:'"'+s.replace('\\','\\\\').replace('"','\\"')+'"'
    with open(OUT+'/strings.lua','w',encoding='utf8',newline='\n') as f_:
        f_.write('function data()\nreturn {\n'+''.join(f'\t{l} = {{\n'+''.join(f'\t\t[{q(k_)}] = {q(v_)},\n' for k_,v_ in d.items())+'\t},\n' for l,d in S.items())+'}\nend\n')
    wr(OUT+'/mod.lua',data({'info':{'minorVersion':0,'severityAdd':'NONE','severityRemove':'WARNING','name':'MI20 - RER B',
      'description':'Le MI20, construit par Alstom et CAF, est le nouveau matériel du RER B en Île-de-France, appelé à remplacer les MI79 et MI84. Rame complète de 7 voitures, dont trois à deux niveaux, en livrées commerciale et « Train d\'essai », avec intérieur complet et portes animées. Version Transport Fever 2 : le nom de la ligne s\'affiche sur la face. Création de fan non officielle.',
      'authors':[{'name':'Kalem','role':'CREATOR'}],'tags':['Multiple Unit','Train','Europe']}}))
    I=B+'/icons'
    for k in list(L_)+['souf','souf2','souf3']:      # icons, from the TF3 ones
        for pre in (('mi20','mi20c') if k in L_ else ('mi20',)):
            for a,d in (('icon_small','models_small'),('icon20','models_20')):
                for s in ('','_cblend'): shutil.copy(f'{I}/{pre}_{k}_{a}{s}@2x.tga',f'{Pg}/{d}/{P}/{pre}_{k}{s}@2x.tga')
    PUB2=os.path.join(here,'..','..','publication','tpf2')      # mod.io texts and image: those of the user, copied as they are, never regenerated
    for f_ in ('mod.lua','strings.lua'): shutil.copy(os.path.join(PUB2,f_),OUT+'/'+f_)
    shutil.copy(os.path.join(PUB2,'images','image_00.tga'),OUT+'/image_00.tga')
    KEYS={'VEHICLE_TRAIN_MI20_TEST_DESCRIPTION':'VEHICLE_MULTIPLEUNIT_MI20_TEST_DESCRIPTION','VEHICLE_TRAIN_MI20_DESCRIPTION':'VEHICLE_MULTIPLEUNIT_MI20_DESCRIPTION',
          'mi20_test_train_name':'VEHICLE_MULTIPLEUNIT_MI20_TEST_NAME','MI20':'VEHICLE_MULTIPLEUNIT_MI20_NAME'}      # keys of publication/tpf2/strings.lua
    for f_ in glob.glob(R+'**/*.*',recursive=True):
        if f_.endswith(('.mdl','.lua')):
            t_=open(f_,encoding='utf8').read(); u_=re.sub(r'_\("([A-Za-z0-9_]+)"\)',lambda m:'_("%s")'%KEYS.get(m.group(1),m.group(1)),t_)
            if u_!=t_: open(f_,'w',encoding='utf8',newline='\n').write(u_)
    print('TF2',len(used),'meshes',len(an),'animations',len(mats),'materials')

