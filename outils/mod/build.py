"""usage: build.py <mod folder> <texture folder>"""
from outils.mod.geo import *
import copy
CARNO={'lead':(('lead',1),('lead7',7)),'dbl':(('dbl',2),('dbl6',6)),'sht':(('sht',3),('sht5',5)),'dblm':(('dblm',4),)}
def numlabels(k,n,L):
    """the car number, painted on both sides (a transparent plate over its row of mi20_num.dds): centre (distance from the end, height), side profile"""
    d,zc,w,h,P=({'lead':(9.4425,1.039,.95,.11,'S'),'sht':(None,1.039,.95,.11,'S')}.get(k) or (None,.72,.90,.10,'D'))
    if d is None: d=L/2+(0 if k=='sht' else .6)
    P=PROF_S if P=="S" else PROF_D; e=.003
    M=geo.Mesh(); k_=.06/64; w,h=1024*k_,128*k_; v0,v1=(n-1)/8,n/8      # 1 px of the number atlas = k_ m: capitals .06 m high
    for s in (1,-1):
        dy=(wz(zc+.01,P)-wz(zc-.01,P))/.02; ey=np.array((0,s*dy,1.)); ey/=np.linalg.norm(ey); ex=np.array((-s,0,0.)); nn=np.cross(ex,ey)
        c=np.array((L/2-d,s*wz(zc,P),zc))+nn*e; o=c-ex*w/2-ey*h/2
        a,b,c_,d_=o,o+ex*w,o+ex*w+ey*h,o+ey*h      # ex x ey = nn: the face looks out
        M.tri(a,b,c_,(0,v1),(1,v1),(1,v0)); M.tri(a,c_,d_,(0,v1),(1,v0),(0,v0))
    return M
import copy
import outils.mod.geo as geo
from outils.mod.face import nose,lights,leds
import outils.mod.face as face
import shutil, re
MODID="kalemillion_alstom_mi20"      # mod.io id of the mod (staging folder name)
MOD,TEX=sys.argv[1:3]; B=MOD+'/content/vehicle/train/mi20'
for d in ('msh','mat/tex','icons','ani','_'): os.makedirs(f'{B}/{d}',exist_ok=True)
os.rmdir(f'{B}/_')
for f in ('albedo','metal_gloss_ao','normal','glass','cdr','seat_albedo','seat_mga','seat_normal','floor_a','floor_b','floor_mga','flat','num','blanc','verte','page'): shutil.copy(f'{TEX}/mi20_{f}.dds',f'{B}/mat/tex/')
def wr(p,s):
    with open(p,'w',encoding='utf8',newline='\n') as f: f.write(s)
# sound sets: base game sounds only (::/), composed for the MI20
_S='::/vehicle/train/shared/sound/'; _W='::/vehicle/waggon/shared/sound/'
_CL='{'+', '.join(f'"{_S}clack/modern/part_{i}.wav"' for i in range(1,11))+'}'
def snd(body): return 'local soundsetutil = require "::/scripts/soundsetutil.lua"\n\nfunction data()\nlocal data = soundsetutil.makeSoundSet()\n'+body+'return data\nend\n'
os.makedirs(f'{B}/sound',exist_ok=True)
wr(f'{B}/sound/mi20_lead.snd.lua',snd(      # end cars: train_electric_modern (traction, rolling, squeal, brakes, clacks, horn) + the doors of cabcar_modern, which it lacks
 f'soundsetutil.addTrackParam01(data, "{_S}train_electric_modern/train_electric_modern_idle.wav", 25.0, {{ {{ .0, 1.0 }}, {{ 0.8, 0.5 }} }}, {{ {{ .0, 0.9 }}, {{ 1.0, 1.1 }} }}, {{"vehicle", "speed01"}})\n'
 f'soundsetutil.addTrackParam01(data, "{_S}train_electric_modern/train_electric_modern_drive.wav", 25.0, {{ {{ .0, .0 }}, {{ 0.1, 0.5 }}, {{ 1.0, 1.1 }} }}, {{ {{ .0, 0.8 }}, {{ 1.0, 1.3 }} }}, {{"vehicle", "speed01"}})\n'
 f'soundsetutil.addTrackCustom(data, "{_S}train_electric_modern/train_electric_modern_accelerate.wav", 25.0, {{ {{ .0, .0 }}, {{ 0.05, 1.0 }}, {{ 0.5, 0.8 }}, {{ 0.9, 0.0 }} }}, {{ {{ .05, 0.5 }}, {{ 0.15, 0.9 }}, {{ 0.15, 0.7 }}, {{ 0.5, 1.0 }} }}, {{"vehicle", "speed01"}}, {{"vehicle", "speed01"}}, "::/vehicle/shared/sound/multiplyTrackUpdate.script@updateFn")\n'
 f'soundsetutil.addTrackSqueal(data, "{_S}train/wheels_ringing1.wav", 25.0)\n'
 f'soundsetutil.addTrackBrake(data, "{_S}train_electric_modern/_brakes.wav", 25.0, .5)\n'
 f'soundsetutil.addEventClacks(data, {_CL}, 25.0, 10.0 * 1000.0)\n'
 f'soundsetutil.addEvent(data, "openDoors", {{ "{_W}waggon_modern/_waggon_modern_opendoor.wav" }}, 5.0)\n'
 f'soundsetutil.addEvent(data, "closeDoors", {{ "{_W}waggon_modern/_waggon_modern_closedoor.wav" }}, 5.0)\n'
 f'soundsetutil.addEvent(data, "horn", {{ "{_S}train_electric_modern/horn_11.wav" }}, 50.0)\n'))
wr(f'{B}/sound/mi20_souf.snd.lua',snd(      # gangway bellows: waggon_modern without its door events (no doors here)
 f'soundsetutil.addTrackParam01(data, "{_W}waggon_modern/_waggon_modern.wav", 20.0, {{ {{ .0, .0 }}, {{ 1.0, 1.0 }} }}, {{ {{ .0, 1.0 }}, {{ 1.0, 1.15 }} }}, {{"vehicle", "speed01"}})\n'
 f'soundsetutil.addTrackSqueal(data, "{_S}train/wheels_ringing2.wav", 20.0)\n'
 f'soundsetutil.addTrackBrake(data, "{_S}train/brakes.wav", 20.0, 0.5)\n'
 f'soundsetutil.addEventClacks(data, {_CL}, 25.0, 10.0 * 1000.0)\n'))
tris={}
def sv(n,m): tris[n]=m.save(f'{B}/msh/{n}.msh')
HZ=0; CEN={}      # lights and buttons: at rest (no animation) they wait inside the nearest bogie (its air spring); their animations set them in place at size zero, then full size
def keep(n,m): import numpy as _n; CEN[n]=_n.array([p for t in m.t for p in t],float).mean(0); sv(n,m)
def trs(v): return '{ 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, %.4f, %.4f, %.4f, 1, },'%tuple(v)
def hide(k,c,gx=0.):      # from the piece (centre c, in its node's frame, at gx along the car) to the inside of the nearest bogie's air spring, on its side frame (geo.bogie_m)
    import numpy as _n
    if k!='lead': return _n.array([c[0],0,.98])-c      # cars without a bogie of their own (and the double-deck, shared with the middle one): under the floor of the vestibule, between it and the bottom of the body
    xb=min((L_[k]/2-d for d in BOG[k]),key=lambda x:abs(x-(c[0]+gx))); return _n.array([xb-gx,(1 if c[1]>0 else -1)*.97,.58])-c
def lamp_ani(nm,h,on):      # blinking, 0.45 s on, 0.45 s off
    ts_=[v for k_ in range(4) for v in (900*k_+1,900*k_+450,900*k_+451,900*k_+900)]; wani(nm,[0]+ts_,[ZE_]+[trs(on-h)]*2+[ZE_,ZE_]+([trs(on-h)]*2+[ZE_,ZE_])*3)
def ring_ani(nm,h,on): wani(nm+'_open',[0,1,2600],[ZE_,trs(on-h),trs(on-h)]); wani(nm+'_close',[0,3599,3600],[trs(on-h),trs(on-h),ZE_])
def hid(m):
    m.t=[tuple((p[0],p[1],p[2]-HZ) for p in t) for t in m.t]; return m
sv('wheelm',wheelset(web='brass')); sv('wheeln',wheelset(disc='black')); sv('bogie',bogie()); sv('bogie_j',bogie(True)); geo.HI=False; sv('wheelm_lod1',wheelset(12,web='brass')); sv('wheeln_lod1',wheelset(12,'black')); sv('bogie_lod1',bogie()); sv('bogie_j_lod1',bogie(True)); geo.HI=True; sv('headlights',lights(0)); sv('headlights_far',face.lights_far(0)); sv('tete_elec',face.elec_head()); sv('phare',face.lights_top()); sv('phare_far',face.lights_far(0,top=1)); sv('taillights_far',face.lights_far(1)); sv('led_tout_far',face.lights_far(0,1,face.WUV)); sv('led_tout',leds()); sv('taillights',lights(1))
VERT=set(); PAGES={}; doors={}; seats={}; stand={}; labels={}; tot={}
for k in list(L_)+['dblm']:
    kg='dbl' if k=='dblm' else k; voiture(k=='dblm')      # the middle double-deck car: same geometry, technical cabinet, one lower window less
    for lod in (0,1,2):                  # 0 = near, 1 = light, 2 = far (one mesh)
        geo.HI=lod==0; m=body(kg,lod<2); sfx='' if lod==0 else '_lod1'
        if lod<2:
            m,*gi,fit=m
            if lod==0: seats[k],stand[k],labels[k],cnt=fit; print(k,cnt); tot={n:tot.get(n,0)+v*{'lead':2,'dbl':2,'sht':2,'dblm':1}[k] for n,v in cnt.items()}
            if lod==0: PAGES[k]=gi[1].PAGES
            if k=='lead': nose(m,*gi[:2])
            sv(f'{k}_interior{sfx}',gi[1])
            if lod==0 and k=='dbl': sv('dbl_panneaux',geo.PANELS['dbl']); sv('dbl_panfaces',geo.PANF['dbl'])
            if lod==0: sv(f'{k}_shell',geo.shell(kg))
            if lod==0: sv(f'{k}_glass',gi[0]); sv(f'{k}_led',gi[2]); sv(f'{k}_ledl',gi[2].L); sv(f'{k}_screen',gi[3]); sv(f'{k}_seat',gi[1].Q); sv(f'{k}_floor_a',gi[1].FA); sv(f'{k}_floor_b',gi[1].FB)
        elif k=='lead': nose(m)
        if not (lod==2 and k=='lead'): equip(kg,m)      # far away the lead car keeps a plain roof (the game wants the far model under 256 KB)
        if lod==2:
            for d in BOG[k]:      # far away: plain bogies (frame and wheel discs), the game wants the far model under 256 KB
                x=L_[kg]/2-d
                for s in (-1,1): m.box(x-1.62,x+1.62,*sorted((s*.88,s*1.06)),.46,.84,'dark')
                for e in (-1.2,1.2):
                    for s in (-1,1): m.lathe([(.46,.70),(.46,.78),(0,.78)],(x+e,.46),'dark','y',8,s)
        if lod==2: m.coarse=True
        sv(f'{k}_far' if lod==2 else f'{k}_body_lod{lod}',m)
        if lod==1 and k=='lead': m2,*_g=body(kg,True); nose(m2); equip(kg,m2); sv('lead_body_lod2',m2)      # 150-400 m: the light body with the far nose (coarse outlines, painted windscreen): 3.8k triangles instead of 9.4k (wiki TF3, Guidelines: about 1/4 per lod)
    geo.HI=True
    doors[k]=[]
    for i,c in enumerate(DOORS[k]):
        for side in (1,-1):
            for kk in (-1,1):
                n=f'{k}_door{i+1}_{"lft" if side>0 else "rgt"}_{"a" if kk<0 else "b"}'
                lf=leaf(kg,c,side,kk); sv(n,lf[0]); geo.NOSTICK=True; sv(n+'_c',leaf(kg,c,side,kk)[0]); geo.NOSTICK=False; sv(n+'_glass',lf[1]); lf[2].t and (keep(n+'_picto_ext',lf[2]),keep(n+'_picto_int',lf[3])); geo.HI and lf[2].t and VERT.add(n+'_picto'); lf[4].t and keep(n+'_anneau_ext',lf[4]); lf[5].t and keep(n+'_anneau_int',lf[5]); geo.HI and lf[4].t and VERT.add(n+'_anneau'); doors[k].append((n,side,kk))
voiture(False); L_['dblm']=DBL      # from here on the middle double-deck car is a car of its own
print('RAME',tot); EXPECT={'assis':342,'prioritaires':90,'ufr':4,'long':28,'court':20,'savoir':28}
assert tot==EXPECT,(tot,EXPECT)
# animations
def ani(name,side,kk,opening,sl=.81):
    ts=list(range(0,2001,100)); tr=[]; e=lambda v:v*v*(3-2*v); w=600 if opening else 1600      # opening: the step comes out first; closing: 1.6 s of warning light first
    if w: ts=[0]+[w+v for v in ts]
    for t in ts:
        t=max(0,t-w); u=t/2000 if opening else 1-t/2000
        a=min(u/.2,1); b=max(0,(u-.2)/.8)
        tr.append('{ 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, %.5f, %.5f, 0, 1, },'%(-kk*sl*e(b),side*.09*e(a)))
    wr(f'{B}/ani/{name}.ani','function data()\nreturn {\n\t\ttimes = { '+', '.join(map(str,ts))+', },\n\t\ttransfs = {\n\t\t\t'+'\n\t\t\t'.join(tr)+'\n\t\t},\n\t}\nend\n')
for side,s in ((1,'lft'),(-1,'rgt')):
    for kk,q in ((-1,'a'),(1,'b')):
        for op in ('open','close'): ani(f'{op}_{s}_{q}',side,kk,op=='open'); ani(f'{op}_{s}_{q}_lead',side,kk,op=='open',.81*geo.dwk('lead')/geo.DW)
# Lua writer
class Raw:
    def __init__(s,x): s.s=x
def lua(o,i=0):
    p='\t'*i
    if isinstance(o,Raw): return o.s
    if isinstance(o,bool): return 'true' if o else 'false'
    if isinstance(o,str): return '"'+o.replace('"','\\"')+'"'
    if isinstance(o,(int,float)): return repr(round(float(o),5)) if isinstance(o,float) else repr(o)
    if isinstance(o,dict): return '{\n'+''.join(f'{p}\t{k} = {lua(v,i+1)},\n' for k,v in o.items())+p+'}'
    if all(isinstance(v,(int,float,str)) for v in o): return '{ '+''.join(lua(v)+', ' for v in o)+'}'
    return '{\n'+''.join(f'{p}\t{lua(v,i+1)},\n' for v in o)+p+'}'
def data(o): return 'function data()\nreturn '+lua(o)+'\nend\n'
# material
def tx(s,f,**x): return {'fragmentSamplers':{s:{'fileName':f'tex/mi20_{f}.dds',**x,'type':'TWOD','wrapS':'REPEAT','wrapT':'REPEAT'}}}
wr(f'{B}/mat/mi20.mtl',data({'__version':'','order':0,'params':{
  'light_receiver':{'fragmentProperties':[{'isLegacyMaterial':False,'lightMask':2}]},
  'map_albedo':tx('albedoTex','albedo'),'map_metal_gloss_ao':tx('metalGlossAoTex','metal_gloss_ao'),'map_normal':tx('normalTex','normal',redGreen=True),
  'texcoord_scale':{'fragmentProperties':[{'texCoordScale':1}]}},'type':'PHYSICAL_NRML_MAP'}))
# same paint, lit by the cabin lights (mask 32), and the glazing (model: fs_etr_450)
wr(f'{B}/mat/mi20_int.mtl',open(f'{B}/mat/mi20.mtl').read().replace('lightMask = 2','lightMask = 32'))
wr(f'{B}/mat/mi20_glass.mtl',data({'__version':'','order':0,'params':{
  'alpha_test':{'fragmentProperties':[{'cutout':False,'disableDepthAndNormalWrite':True,'sorted':True}]},
  'light_receiver':{'fragmentProperties':[{'isLegacyMaterial':False,'lightMask':2}]},
  'map_albedo_opacity':tx('albedoOpacityTex','glass'),'map_metal_gloss_ao':tx('metalGlossAoTex','metal_gloss_ao'),'map_normal':tx('normalTex','normal',redGreen=True)},
  'type':'PHYS_TRANSPARENT_NRML_MAP'}))
# paint with dirt and rust (as the game's own trains), seats, floors
def samp(s,f,rg=False): return {'fragmentSamplers':{s:{'fileName':f,**({'redGreen':True} if rg else {}),'type':'TWOD','wrapS':'REPEAT','wrapT':'REPEAT'}}}
sh_='::/vehicle/shared/mat/tex/'
wr(f'{B}/mat/mi20.mtl',data({'__version':'','order':0,'params':{
  'color_blend':{'fragmentProperties':[{'albedoScales':[1.2,0],'colors':[[0,0,0],[-1,-1,-1]]}]},
  'dirt_rust':{'fragmentProperties':[{'dirtColor':[.22,.195,.165],'dirtOpacity':.03,'dirtScale':10,'rustColor':[.4,.26,.2],'rustOpacity':.45,'rustScale':3.95}]},
  'light_receiver':{'fragmentProperties':[{'isLegacyMaterial':False,'lightMask':2}]},
  'map_albedo':tx('albedoTex','albedo'),'map_cblend_dirt_rust':samp('cblendDirtRustTex','tex/mi20_cdr.dds'),'map_dirt':samp('dirtTex',sh_+'dirt_albedo.dds'),'map_dirt_normal':samp('dirtNormalTex',sh_+'dirt_normal.dds',True),
  'map_metal_gloss_ao':tx('metalGlossAoTex','metal_gloss_ao'),'map_normal':tx('normalTex','normal',redGreen=True),'map_rust':samp('rustTex',sh_+'rust_albedo.dds'),'map_rust_normal':samp('rustNormalTex',sh_+'rust_normal.dds',True),
  'texcoord_scale':{'fragmentProperties':[{'texCoordScale':1}]}},'type':'PHYSICAL_NRML_MAP_CBLEND_DIRT'}))
for n,a,m,nr in (('seat','seat_albedo','seat_mga','seat_normal'),('floor_a','floor_a','floor_mga','flat'),('floor_b','floor_b','floor_mga','flat')):
    wr(f'{B}/mat/mi20_{n}.mtl',data({'__version':'','order':0,'params':{'light_receiver':{'fragmentProperties':[{'isLegacyMaterial':False,'lightMask':32}]},
      'map_albedo':tx('albedoTex',a),'map_metal_gloss_ao':tx('metalGlossAoTex',m),'map_normal':tx('normalTex',nr,redGreen=True),'texcoord_scale':{'fragmentProperties':[{'texCoordScale':1}]}},'type':'PHYSICAL_NRML_MAP'}))
# headlights: lit only from 18h to 7h
wr(f'{B}/mat/mi20_headlights.mtl',data({'__version':'','order':0,'params':{
  'emissive_scale':{'fragmentProperties':[{'emissiveScale':[10,10,10],'fromTime':18,'toTime':7}]},
  'light_receiver':{'fragmentProperties':[{'isLegacyMaterial':True,'lightMask':2}]},
  'map_emissive':{'fragmentSamplers':{'emissiveTex':{'fileName':'::/vehicle/train/emissive/tex/train_all_lights.dds','type':'TWOD'}}},
  'polygon_offset':{'fragmentProperties':[{'factor':-2,'units':-2}]}},'type':'EMISSIVE'}))
_t=open(f'{B}/mat/mi20_headlights.mtl').read()
for _a,_b in (('fromTime = 18','fromTime = LEDFROM'),('toTime = 7','toTime = LEDTO')): assert _a in _t; _t=_t.replace(_a,_b)
wr(f'{B}/mat/mi20_led.mtl',_t.replace('LEDFROM','0').replace('LEDTO','24').replace('{ 10, 10, 10, }','{ 4.2, 3.9, 3.2, }'))
wr(f'{B}/mat/mi20_vert.mtl',open(f'{B}/mat/mi20_led.mtl').read().replace('{ 4.2, 3.9, 3.2, }','{ .05, 1.1, .4, }'))
wr(f'{B}/mat/mi20_feux.mtl',open(f'{B}/mat/mi20_led.mtl').read().replace('{ 4.2, 3.9, 3.2, }','{ 7, 7, 6.8, }'))
wr(f'{B}/mat/mi20_arriere.mtl',open(f'{B}/mat/mi20_headlights.mtl').read().replace('::/vehicle/train/emissive/tex/train_all_lights.dds','tex/mi20_blanc.dds').replace('{ 10, 10, 10, }','{ 5, .10, .06, }'))      # rear: the round LEDs in red, at night only, like the white ones
wr(f'{B}/mat/mi20_phare.mtl',open(f'{B}/mat/mi20_headlights.mtl').read().replace('{ 10, 10, 10, }','{ 10, 5.0, 1.0, }'))      # upper headlight: yellowish
wr(f'{B}/mat/mi20_screen.mtl',open(f'{B}/mat/mi20_led.mtl').read().replace('{ 4.2, 3.9, 3.2, }','{ .45, .45, .45, }').replace('::/vehicle/train/emissive/tex/train_all_lights.dds','tex/mi20_albedo.dds'))
# white LEDs: the game's own texture is bluish
for n_,c_ in (('led','.95, .90, .80'),('ledl','.58, .55, .49'),('feux','2.9, 2.85, 2.75'),('rouge','5, .10, .06'),('blanche','3.2, 3.2, 3.1')):
    s_=open(f'{B}/mat/mi20_led.mtl').read() if n_!='led' else open(f'{B}/mat/mi20_vert.mtl').read().replace('{ .05, 1.1, .4, }','{ 4.2, 3.9, 3.2, }')
    s_=s_.replace('::/vehicle/train/emissive/tex/train_all_lights.dds','tex/mi20_blanc.dds'); import re as _re
    wr(f'{B}/mat/mi20_{n_}.mtl',_re.sub(r'emissiveScale = \{[^}]*\}','emissiveScale = { '+c_+', }',s_))
# green of the door buttons (opening ring, wheelchair pictogram): a plain green texture, neutral scale
wr(f'{B}/mat/mi20_vert.mtl',_re.sub(r'emissiveScale = \{[^}]*\}','emissiveScale = { 1.6, 1.6, 1.6, }',open(f'{B}/mat/mi20_led.mtl').read().replace('tex/mi20_blanc.dds','tex/mi20_verte.dds').replace('fromTime = 19','fromTime = 0').replace('toTime = 7','toTime = 24')))      # lit day and night
wr(f'{B}/mat/mi20_feux.mtl',open(f'{B}/mat/mi20_feux.mtl').read().replace('fromTime = 0','fromTime = 7').replace('toTime = 24','toTime = 18'))      # square LEDs of the front: off at night
wr(f'{B}/mat/mi20_pyr_arr.mtl',_re.sub(r'emissiveScale = \{[^}]*\}','emissiveScale = { 5, .10, .06, }',open(f'{B}/mat/mi20_feux.mtl').read()))      # the pyramid at the rear: red, by day
for n_ in ('led','ledl'):      # interior strips: off by day (after the loop, the others copy mi20_led)
    wr(f'{B}/mat/mi20_{n_}.mtl',open(f'{B}/mat/mi20_{n_}.mtl').read().replace('fromTime = 0','fromTime = 19').replace('toTime = 24','toTime = 7'))
# models
def T(x=0,y=0,z=0): return [1,0,0,0,0,1,0,0,0,0,1,0,x,y,z,1]
GLASS='mat/mi20_glass.mtl'
def node(n,mesh,t=None,mat='mat/mi20.mtl',an=None,kids=None):
    o={'materials':[mat],'mesh':f'msh/{mesh}.msh','name':n,'transf':t or T()}
    if kids: o={'children':kids,**o}
    if an: o={'animations':{e:{'params':{'id':f},'type':'FILE_REF'} for e,f in an.items()},**o}
    return o
# Stable localization keys for vehicle names and shop descriptions.
NAME_KEY='VEHICLE_TRAIN_MI20_TEST_NAME'
DESC='VEHICLE_TRAIN_MI20_TEST_DESCRIPTION'
CNAME='VEHICLE_TRAIN_MI20_NAME'
CDESC='VEHICLE_TRAIN_MI20_DESCRIPTION'      # keys of the published version (mod.io)
#      name, empty kg, power kW, tractive effort kN, capacity   (estimates except the 270 t total)
INFO={'lead':(NAME_KEY,45000,1150,105,100),'dbl':(NAME_KEY,36000,800,55,204),'sht':(NAME_KEY,36000,0,0,124),'dblm':(NAME_KEY,36000,0,0,204)}      # power where the motor bogies are: lead cars and end double-deck cars
SHOP={NAME_KEY:"MI20 Train d'essai",DESC:"Avant leur mise en service, les premières MI20 ont circulé sur le RER B en livrée d'essai, reconnaissables à leur bandeau rose et à leurs portes interdites à la montée.",CDESC:'Construites par Alstom et CAF pour remplacer les MI79 et MI84 du RER B, ces rames de sept voitures, dont trois à deux niveaux, peuvent transporter plus de mille voyageurs.'}
# destination display: the game's own labels now (geo.py, front of the lead car), see mod.script.lua
gsrc=os.path.join(os.path.dirname(os.path.abspath(__file__)),'girouette')
DOTO=json.load(open(gsrc+'/doto.json')); COP=json.load(open(gsrc+'/copies.json'))
# lit pyramid: the LEDs come on one after the other, every 110 ms
ID_='{ 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, },'; ZE_=ID_.replace('1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1','0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0')
def wani(n,ts,tr): wr(f'{B}/ani/{n}.ani','function data()\nreturn {\n\t\ttimes = { '+', '.join(map(str,ts))+', },\n\t\ttransfs = {\n\t\t\t'+'\n\t\t\t'.join(tr)+'\n\t\t},\n\t}\nend\n')
wani('conducteur_on',[0,10],[trs((0,0,0))]*2); wani('conducteur_off',[0,10],['{ 0.001, 0, 0, 0, 0, 0.001, 0, 0, 0, 0, 0.001, 0, 0, 0, 0, 1, },']*2)      # constant poses: driver full size / shrunk to 1/1000 on his seat (invisible, matrix still invertible)
for s_,n_ in ((1,'lft'),(-1,'rgt')):      # red light of the doors: out of the panel and back, every 300 ms
    keep('voyant_'+n_,geo.door_light(s_)); on_='{ 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, %.4f, 1, },'%(HZ-.04)      # straight down through the white panel, under its lens
    ts_=[v for k_ in range(4) for v in (900*k_+1,900*k_+450,900*k_+451,900*k_+900)]; wani('voyant_'+n_,[0]+ts_,[ZE_]+[on_,on_,ZE_,ZE_]*4)      # off: size zero      # slower: 0.45 s on, 0.45 s off
for s_,n_ in ((1,'lft'),(-1,'rgt')):      # white LED right of the display above the lead doors: blinks from the warning to the end of the closing
    keep('ledporte_'+n_,geo.door_led(s_)); on_='{ 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, %.4f, %.4f, 1, },'%tuple(geo.LED_N(s_)[1:]*.05+(0,HZ))
    ts_=[v for k_ in range(4) for v in (900*k_+1,900*k_+450,900*k_+451,900*k_+900)]; wani('ledporte_'+n_,[0]+ts_,[ZE_]+[on_,on_,ZE_,ZE_]*4)
wr(f'{B}/mat/mi20_picto.mtl',open(f'{B}/mat/mi20_vert.mtl').read().replace('tex/mi20_verte.dds','tex/mi20_page.dds'))
sh_=lambda y:'{ 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, %.4f, 0, 1, },'%y
for s_,n_ in ((1,'lft'),(-1,'rgt')):
    for k in L_: sv(f'marche_{k}_{n_}',geo.marche(k,s_))
    out_=sh_(s_*.14); wani(f'marche_open_{n_}',[0,500,2600],[ID_,out_,out_]); wani(f'marche_close_{n_}',[0,1600,3600],[out_,out_,ID_])
    for f_,sg in (('ext',1),('int',-1)):      # the ring waits in the middle of the leaf
        on_='{ 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, %.4f, %.4f, 1, },'%(s_*sg*.036,HZ); wani(f'anneau_open_{f_}_{n_}',[0,1,2600],[ZE_,on_,on_]); wani(f'anneau_close_{f_}_{n_}',[0,3599,3600],[on_,on_,ZE_])      # appears in place: size zero, then normal
for k in L_:      # one animation per light/button: each waits in its own bogie
    for n,side,kk in doors[k]:
        for f_,sg in (('ext',1),('int',-1)):
            for p_ in ('picto','anneau'):
                nm=f'{n}_{p_}_{f_}'
                if nm in CEN: ring_ani(nm,hide(k,CEN[nm]),np.array([0,side*sg*.036,0]))
    for i_,d_ in enumerate(DOORS[k]):
        for s_,n_ in ((1,'lft'),(-1,'rgt')):
            lamp_ani(f'{k}_ledporte{i_+1}_{n_}',hide(k,CEN['ledporte_'+n_],L_[k]/2-d_-s_*.926),np.array([0,*(geo.LED_N(s_)[1:]*.05)]))
            lamp_ani(f'{k}_voyant{i_+1}_{n_}',hide(k,CEN['voyant_'+n_],L_[k]/2-d_-.06),np.array([0,0,-.04]))
KM=1/40                               # bellows: the animations go from a track curvature of -KM to KM (1/m, left > 0)
# saloon screens: strip in the colour of the line; in the double-deck cars, second page with the destination. Lit surfaces do not hide one
# another in the game (they leave no depth): each sheet has an opaque back (first part of its mesh), which hides the sheets behind it.
# Strips wait UP_ above their place (all the strips of a car in one mesh); pages and letters wait behind the panel, in the frame of their screen.
for n_ in (): wr(f'{B}/mat/mi20_{n_}.mtl',open(f'{B}/mat/mi20_screen.mtl').read().replace('tex/mi20_albedo.dds',f'tex/mi20_{n_}.dds').replace('factor = -2','factor = 0').replace('units = -2','units = 0'))
UP_=.08; COLS=json.load(open(TEX+'/lignes.json')); LET=json.load(open(TEX+'/page.json')); PW_,PH_=1024,1024; SW_,SH_=.84,.345      # nominal size of a screen
def shift(x=0,y=0,z=0): return '{ 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, %.5f, %.5f, %.5f, 1, },'%(x,y,z)
BACK_=sw_uv('white'); BACK_=((BACK_[0]+BACK_[2])/2,(BACK_[1]+BACK_[3])/2)
def sheet(m,P,uv,n):                   # P: 4 points from the bottom left, read from outside; n = outward normal; uv = left, top, right, bottom
    u0,v0,u1,v1=uv; m.quad(P,[(u0,v1),(u1,v1),(u1,v0),(u0,v0)],n)
    m.back.quad([tuple(np.subtract(p,np.multiply(n,.002))) for p in P],[(BACK_[0]+a,BACK_[1]+b) for a,b in ((0,0),(.002,0),(.002,.002),(0,.002))],n)
def two():
    m=Mesh(); m.back=Mesh(); return m
wani('bascule',[0,10],[ID_,shift(0,0,-UP_)]); HID=.045
wani('page',[0,10],[ID_,shift(0,0,HID+.0075)]); wani('lettre_page',[0,10,1010],[ID_,shift(-.5,0,HID+.011),shift(.5,0,HID+.011)])      # time 10 + mm from 50 cm left of the middle
for k in [k_ for k_ in L_ if any(not q[5] for q in PAGES[k_])]:      # (no saloon page any more: nothing to make)
    for i in range(len(COLS)):
        m=two(); u,v=(i%8*32+16)/256,(i//8*32+16)/256
        for o,ex,ey,W_,H_,long_ in PAGES[k]:
            if long_: continue
            n=np.cross(ex,ey); at=lambda x,y:tuple(o+ex*x+ey*y+n*.004+(0,0,UP_)); y=H_*(1-44/230); sheet(m,[at(0,y),at(W_,y),at(W_,H_),at(0,H_)],(u-.02,v-.02,u+.02,v+.02),n)
        sv(f'lis_{k}_{i}',m)
for k in [k_ for k_ in L_ if PAGES[k_]]:   # first page, fixed
    m=Mesh()
    for o,ex,ey,W_,H_,long_ in PAGES[k]: u0,v0,u1,v1=(570/PW_,92/PH_,1010/PW_,178/PH_) if long_ else (0,240/PH_,560/PW_,470/PH_); m.quad([tuple(o),tuple(o+ex*W_),tuple(o+ex*W_+ey*H_),tuple(o+ey*H_)],[(u0,v1),(u1,v1),(u1,v0),(u0,v0)],np.cross(ex,ey))
    sv(f'{k}_court',m)
rect_=lambda x0,x1,y0,y1:[(x0,y0,-HID),(x1,y0,-HID),(x1,y1,-HID),(x0,y1,-HID)]
KS=1-44/230; m=two(); sheet(m,rect_(-SW_/2,SW_/2,0,SH_*KS),(0,44/PH_,560/PW_,230/PH_),(0,0,1)); sv('page_fond',m)
# long screens, in the frame of their text: .8 times smaller, its middle at 62 % of the width
LS,LW,LH_=.8,.92,.18; LX=lambda x:(x-.62*LW)/LS; LY=lambda y:(y-.40*LH_)/LS+.29*SH_; KL=1-20/86
m=two(); sheet(m,rect_(LX(0),LX(LW),LY(0),LY(LH_*KL)),(570/PW_,20/PH_,1010/PW_,86/PH_),(0,0,1)); sv('page_fond_l',m)
wani('lis_long',[0,10],[ID_,shift(0,0,HID+.004)])
for i in range(len(COLS)): m=two(); u,v=(i%8*32+16)/256,(i//8*32+16)/256; sheet(m,rect_(LX(.06*LW),LX(LW),LY(LH_*KL),LY(LH_)),(u-.02,v-.02,u+.02,v+.02),(0,0,1)); sv(f'lisl_{i}',m)
LH=.078; LK=LH/64                      # height of a letter tile, metres per pixel
for c,(x,y,w) in LET.items():
    if c!=' ': m=two(); sheet(m,[(0,.29*SH_-LH/2,-HID),(w*LK,.29*SH_-LH/2,-HID),(w*LK,.29*SH_+LH/2,-HID),(0,.29*SH_+LH/2,-HID)],(x/PW_,y/PH_,(x+w)/PW_,(y+64)/PH_),(0,0,1)); sv(f'page_{ord(c)}',m)
HCOP={c:3 if c in 'aeinorst' else min(2,COP.get(str(ord(c)),1)) for c in LET if c!=' '}
def pages(k):
    return []                            # the screens are fixed now: no strip of the line colour, no second page
    two_=lambda o,n:{**o,'materials':['mat/mi20_int.mtl',f'mat/mi20_{n}.mtl']}
    out=[two_(node(f'lis_{i}',f'lis_{k}_{i}',an={f'lis_{i}':'ani/bascule.ani'}),'lignes') for i in range(len(COLS))]
    if k=='dbl':
        for j,(o,ex,ey,W_,H_,long_) in enumerate(PAGES[k]):
            f,g=(LS,LS) if long_ else (W_/SW_,H_/SH_); n=np.cross(ex,ey); o=o+ex*.62*W_+ey*(.40*H_-.29*SH_*LS) if long_ else o+ex*W_/2
            ch=[two_(node(f'page{j}','page_fond'+('_l' if long_ else ''),an={'page':'ani/page.ani'}),'page')]+[two_(node(f'page{j}_{ord(c)}_{i+1}',f'page_{ord(c)}',an={f'h{ord(c)}_{i+1}':'ani/lettre_page.ani'}),'page') for c,n_ in HCOP.items() for i in range(n_)]
            if long_: ch+=[two_(node(f'lisl{j}_{i}',f'lisl_{i}',an={f'lis_{i}':'ani/lis_long.ani'}),'lignes') for i in range(len(COLS))]
            lx,ly,lw,lh=((LX(LW*.02),LY(LH_*KL*.36),LW*.27,LH_*KL*.26) if long_ else (-SW_/2+SW_*24/560,SH_*112/230,SW_*.8,SH_*34/230)); sc_=.003
            if not any(l.get('childId')==f'page{j}' for l in labels[k]): labels[k].append({'type':'NEXT_STOP','fitting':'SCALE','alignment':'LEFT','params':{'expr':'^.*$','replace':'@TR:Destination'},'childId':f'page{j}','size':[lw/sc_,lh/sc_],
                              'transf':[sc_,0,0,0, 0,sc_,0,0, 0,0,sc_,0, float(lx),float(ly),-HID+.001,1]})
            out.append({'children':ch,'name':f'ecran{j}','transf':[*map(float,ex*f),0,*map(float,ey*g),0,*map(float,n),0,*map(float,o),1]})
    return out
def gen(f,tag,body):
    p=gsrc+'/'+f; s=open(p,encoding='utf8').read(); a,b=s.index(f'-- [{tag}]'),s.index(f'-- [/{tag}]'); a=s.index('\n',a)+1; open(p,'w',encoding='utf8',newline='\n').write(s[:a]+body+s[b:])
def strip_light(mesh,tr,ln,st,day,r=4,vt=400):      # vt: off from that distance (wiki TF3, best practice: lights off on the lower lods); 400 m = the far lod, with no interior left to light
    o={'angleMax':179,'angleMin':9,'backFaceLit':True,'color':[1,.95,.88],'fadeOutStart':min(600,vt*3//4),'invertMask':False,'length':ln,'lightId':'','mask':32,'meshId':mesh,'mode':'LIGHT','radius':r,'strength':st,'transf':tr,'type':'CYLINDRICAL','visibleFrom':-1,'visibleTo':vt}
    return [{**o,'fromTime':19,'toTime':7}]      # like the headlights: from 19 h to 7 h
DIESEL=os.environ.get('DIESEL')=='1'        # test build: diesel engines, so it runs on lines without catenary (pantograph test)
def par_niveau(lods):
    """lods = [(nodes, from, to), ...]: a mesh already used closer gets its own copy per level (X_r1, X_r2...), which outils/mailles/alleger.py
    then lightens to what that distance shows; the glazed panels of the commercial livery keep their name (rules below)"""
    import copy
    vus=set(); o=[]
    for i,(kids,a,b) in enumerate(lods):
        g=set()
        def f(n):
            n=dict(n)
            if 'mesh' in n:
                m=n['mesh'][4:-4]; g.add(m)
                if m in vus and tris.get(m,0)>40 and m!='dbl_panfaces':
                    for x in ([m,m+'_c'] if m+'_c' in tris and '_door' in m else [m]):
                        for e in ('','.blob'): shutil.copy(f'{B}/msh/{x}.msh{e}',f'{B}/msh/{x}_r{i}.msh{e}')
                    n['mesh']=f'msh/{m}_r{i}.msh'
            if 'children' in n: n['children']=[f(c) for c in n['children']]
            return n
        o.append(([f(n) for n in kids],a,b)); vus|=g
    return o
TREE={}; MDS={}; SHS={}; SOUF={}                        # kept for the TF2 version
XF=LEAD/2-.035                                 # front of the lead car's coupler: the face of its plate (the cone goes into the other's cup)
for k,L in L_.items():
    nm,wt,pw,te,cap=INFO[k]
    SH=SHS[k]=-(XF-(L/2-GAP))/2 if k=='lead' else 0      # the lead car is moved back by SH: extent the same on both sides, front at the coupler, rear at the bellows
    def children(lod,inl,sh=False,led=None):      # lod = outside, inl = inside: 1 = light version; sh: interior reduced to a shell
        x='_lod1' if lod else ''; xi='_lod1' if inl else ''; IM='mat/mi20_int.mtl'
        ch=[node(f'{k}_body','lead_body_lod2' if sh and k=='lead' else f'{k}_body_lod{lod}'),node(f'{k}_interior',f'{k}_shell' if sh else f'{k}_interior{xi}',mat=IM)]+([] if not (not lod if led is None else led) else [node(f'{k}_led',f'{k}_led',mat='mat/mi20_led.mtl'),node(f'{k}_ledl',f'{k}_ledl',mat='mat/mi20_ledl.mtl')])+[node(f'{k}_screen',f'{k}_screen',mat='mat/mi20_screen.mtl')]      # light fittings up to 150 m only: the light they cast carries on (it hangs on the body)
        if not inl: ch+=[node(f'{k}_{n}',f'{k}_{n}',mat=f'mat/mi20_{n}.mtl') for n in ('seat','floor_a','floor_b')]
        if k in ('dbl','dblm'): ch+=[node('dbl_panneaux','dbl_panneaux',T(EXT/2 if k=='dblm' else 0),mat=IM),node('dbl_panfaces','dbl_panfaces',T(EXT/2 if k=='dblm' else 0))]      # backs of the four coloured panels (trial livery)
        for n,side,kk in doors[k]:
            s='lft' if side>0 else 'rgt'; q='a' if kk<0 else 'b'; Sd='left' if side>0 else 'right'
            ch.append(node(n,n,an={f'{op}_{w}':f'ani/{op}_{s}_{q}{"_lead" if k=="lead" else ""}.ani' for op in ('close','open') for w in ('all_doors',f'doors_{Sd}')},kids=([] if inl else [node(n+'_glass',n+'_glass',mat=GLASS)])+([] if inl else [node(f'{n}_picto_{f_}',f'{n}_picto_{f_}',t=T(*hide(k,CEN.get(f'{n}_picto_{f_}',np.zeros(3)))),mat='mat/mi20_picto.mtl',an={f'{op}_{w}':f'ani/{n}_picto_{f_}_{op}.ani' for op in ('close','open') for w in ('all_doors',f'doors_{Sd}')}) for f_ in ('ext','int')]*(n+'_picto' in VERT)+[node(f'{n}_anneau_{f_}',f'{n}_anneau_{f_}',t=T(*hide(k,CEN.get(f'{n}_anneau_{f_}',np.zeros(3)))),mat='mat/mi20_vert.mtl',an={f'{op}_{w}':f'ani/{n}_anneau_{f_}_{op}.ani' for op in ('close','open') for w in ('all_doors',f'doors_{Sd}')}) for f_ in ('ext','int')]*(n+'_anneau' in VERT))))
        for s_,n_,w_ in ((1,'lft','left'),(-1,'rgt','right')):      # step and gap fillers
            ch.append(node(f'{k}_marche_{n_}',f'marche_{k}_{n_}',an={f'{op}_{v}':f'ani/marche_{op}_{n_}.ani' for op in ('open','close') for v in ('all_doors','doors_'+w_)}))
        ax=[]
        for i,d in enumerate(BOG[k]):
            w=[f'{k}_w{2*i+1}',f'{k}_w{2*i+2}']; ax+=w
            ch.append({'children':[node(f'{k}_b{i+1}','bogie'+xi),node(w[0],'wheelm'+xi,T(1.2,0,.46)),node(w[1],'wheelm'+xi,T(-1.2,0,.46))],'name':f'{k}_b{i+1}_grp','transf':T(L/2-d)})
        if k=='lead':
            sh='::/vehicle/shared/ani/'; em='::/vehicle/train/emissive/'
            ch.append(node('headlights','headlights',mat='mat/mi20_headlights.mtl',an={f'front_forward_parts_{o}':f'{sh}front_forward_parts_{o}.ani' for o in ('off','on')},
                kids=[node('pyramide','led_tout',mat='mat/mi20_feux.mtl')]))
            ch.append({'animations':{f'front_forward_parts_{o}':{'params':{'id':f'ani/conducteur_{o}.ani'},'type':'FILE_REF'} for o in ('off','on')},'children':[],'name':'conducteur','transf':T(L/2-2.03,0,2.50)})      # driver seat group, pivot at the driver's eyes, 2.50 m above the rail (seat raised 0.20 m above the cab floor;  where Cockpit & Advanced Camera Views puts its cab view): shrunk to 1/1000 in place when this cab does not lead (not scaled to 0 like headlights: a camera on the seat would get a NaN position; not moved away: the camera would follow)
            if not lod and not inl:      # coupler's electric head: back when the nose is free (front of the train facing forward, or its back facing back), forward when coupled to another unit
                for ev in ('front_forward','back_backward','inner_forward','inner_backward','front_backward','back_forward'):
                    ch.append(node('tete_'+ev,'tete_elec',T(0 if ev[:5]=='inner' or ev in ('front_backward','back_forward') else -face.ELEC),an={f'{ev}_parts_{o}':f'{sh}{ev}_parts_{o}.ani' for o in ('off','on')}))
            ch.append(node('phare','phare',mat='mat/mi20_phare.mtl',an={f'front_forward_parts_{o}':f'{sh}front_forward_parts_{o}.ani' for o in ('off','on')}))
            ch.append(node('taillights','taillights',mat='mat/mi20_arriere.mtl',an={f'back_backward_parts_{o}':f'{sh}back_backward_parts_{o}.ani' for o in ('off','on')},kids=[node('pyramide','led_tout',mat='mat/mi20_pyr_arr.mtl')]))
        if not inl:
            for i_,d_ in enumerate(DOORS[k]):
                if True:      # closing lamp outside: every car
                    for s_,n_,w_ in ((1,'lft','left'),(-1,'rgt','right')): ch.append({'children':[node(f'{k}_ledporte{i_+1}_{n_}','ledporte_'+n_,t=T(*hide(k,CEN['ledporte_'+n_],L/2-d_-s_*.926)),mat='mat/mi20_blanche.mtl',an={f'close_{v}':f'ani/{k}_ledporte{i_+1}_{n_}.ani' for v in ('all_doors','doors_'+w_)})],'name':f'{k}_ledporte{i_+1}_{n_}_grp','transf':T(L/2-d_-s_*.926)})
                for s_,n_,w_ in ((1,'lft','left'),(-1,'rgt','right')): ch.append({'children':[node(f'{k}_voyant{i_+1}_{n_}','voyant_'+n_,t=T(*hide(k,CEN['voyant_'+n_],L/2-d_-.06)),mat='mat/mi20_rouge.mtl',an={f'close_{v}':f'ani/{k}_voyant{i_+1}_{n_}.ani' for v in ('all_doors','doors_'+w_)})],'name':f'{k}_voyant{i_+1}_{n_}_grp','transf':T(L/2-d_-.06)})
        ch+=([] if inl else pages(k))      # displays above the doors: the game's own texts (labels), no letter tiles      # letters of the side displays up to 60 m: 1-2 px further away
        if not inl: ch.append(node(f'{k}_glass',f'{k}_glass',mat=GLASS))      # glazing (transparent) in the near lod only (wiki TF3, best practice: no transparent material from LOD1 on)
        return ch,ax
    ch,ax=children(0,0); chm,_=children(1 if k=='lead' else 0,1,led=True); ch1,_=children(1,1,sh=True)      # lead: simplified outside from 60 m
    far=[node(f'{k}_body',f'{k}_far')]
    if k=='lead':     # the lights stay lit far away, like the other trains
        sh='::/vehicle/shared/ani/'; em='::/vehicle/train/emissive/'
        far+=[node('phare','phare_far',mat='mat/mi20_phare.mtl',an={f'front_forward_parts_{o}':f'{sh}front_forward_parts_{o}.ani' for o in ('off','on')})]
        far+=[node('headlights','headlights_far',mat='mat/mi20_headlights.mtl',an={f'front_forward_parts_{o}':f'{sh}front_forward_parts_{o}.ani' for o in ('off','on')},kids=[node('pyramide','led_tout_far',mat='mat/mi20_feux.mtl')]),
              node('taillights','taillights_far',mat='mat/mi20_arriere.mtl',an={f'back_backward_parts_{o}':f'{sh}back_backward_parts_{o}.ani' for o in ('off','on')},kids=[node('pyramide','led_tout_far',mat='mat/mi20_pyr_arr.mtl')])]
    TREE[k]=par_niveau([(ch,0,25),(ch,25,60),(chm,60,150),(ch1,150,400),(far,400,1600)])
    z1=5.9 if k=='lead' else 4.33
    md={'availability':{'yearFrom':2029,'yearTo':0},'cost':{'price':-1},
     'description':{'description':Raw('_("%s")'%DESC),'name':Raw('_("%s")'%nm)},
     'emissions':{'noise':{'score':35},'pollution':{'score':10}},
     'extent':{'bbMax':[L/2-GAP-SH,1.5,z1],'bbMin':[-(L/2-GAP-SH),-1.5,0]}}      # the gangway bellows are vehicles of their own; the game wants the same length on both sides of the origin
    
    def tr_(l):                          # titles of the screens: a text of the game, translated (strings.json)
        p=l.get('params')
        if p and str(p.get('replace','')).startswith('@TR:'): l={**l,'params':{**p,'replace':Raw('_("%s")'%p['replace'][4:])}}
        return l
    md.setdefault('labelList',{'labels':[]})['labels']+=[tr_({'verticalAlignment':'CENTER','childId':f'{k}_interior','color':[.2,.1,.5],**l}) for l in labels[k]]
    md['landVehicle']={'brakeDeceleration':2.5,'engines':[{'power':pw,'tractiveEffort':te,'type':'DIESEL' if DIESEL else 'ELECTRIC'}] if pw else [],'friction':.02,'topSpeed':33.333,'weightEmpty':wt,'weightMaxPayload':cap*70}
    # the LED strips are the only light of the cabin: each light source lies on a strip, looking down; weak at night, reinforced by day
    xm_=-EXT/2 if k=='dbl' else 0      # middle of the saloons
    strips=[(0,.70,3.50,L-2),(0,-.70,3.50,L-2)] if k not in ('dbl','dblm') else [(x_,y_,z_,l_) for y_ in (1,-1) for x_,y_,z_,l_ in ((4.9,.70*y_,3.50,L-10.93),(xm_-4.9,.70*y_,3.50,3.4),(xm_,.50*y_,4.20,5.6),(xm_,.88*y_,2.20,5.6))]
    md['lightSourceList']={'lights':[L_o for day,st in ((False,.38),) for x,y,z,ln in strips for L_o in strip_light(f'{k}_body',[1,0,0,0,0,0,-1,0,0,1,0,0,x,y,z,1],ln,st,day)]}
    if k=='lead':
        md['lightSourceList']['lights']+=[{'angleMax':25,'angleMin':5,'color':[1,.926,.8],'fromTime':18,'invertMask':True,'lightId':'','mask':0,'meshId':'headlights','mode':'LIGHT','radius':25,'strength':2,'toTime':7,'transf':[.984807,0,-.173648,0,0,1,0,0,.173648,0,.984807,0,L/2-.3,y,1.87,1],'type':'SPOT','visibleFrom':-1,'visibleTo':1600} for y in (-1.18,1.18)]
    md['maintenance']={'lifespan':29220,'runningCosts':-1}
    md['railVehicle']={'config':{'axles':ax,'fakeBogies':[[{'group':'RootNode','offset':0,'position':L/2-d+SH} for d in PIV[k]]]*5}}      # one set per lod (the cars have five: 0-25, 25-60, 60-150, 150-400, 400-1600 m), as the game's own Jakobs train (tgv_duplex, three lods)
    st=[{'animation':'sitting','group':f'{k}_interior','transf':[fx,fy,0,0,-fy,fx,0,0,0,0,1,0,x,y,z,1]} for x,y,z,fx,fy in seats[k]]      # relative to a node of RootNode, which already carries SH
    st+=[{'animation':'idle','group':f'{k}_interior','transf':[.95*fx,.95*fy,0,0,-.95*fy,.95*fx,0,0,0,0,.95,0,x,y,z,1]} for x,y,z,fx,fy in stand[k]]
    if k=='lead': st.append({'animation':'driving_upright','crew':True,'group':'conducteur','transf':T(0,0,-1.15)})      # seat 1.15 m under the pivot: the camera mod puts its cab view 1.15 m above the seat, i.e. at 2.50 m      # RootNode, not headlights: that node is scaled to 0 at the rear end (front_forward_parts_off), and a camera placed on the driver seat (Cockpit & Advanced Camera Views, mod.io 6594891) then gets a NaN position and the game crashes
    md['seatProvider']={'crewModels':[],'drivingLicense':'RAIL','seats':st}; print(k,len(st),'seats')
    md['soundConfig']={'soundSet':{'name':MODID+'::/vehicle/train/mi20/sound/mi20_lead.snd' if k=='lead' else '::/vehicle/waggon/shared/sound/waggon_modern.snd'}}
    md['transformatorConfig']={'skipFromLod':4,'transformator':{'name':'::/vehicle/train/shared/default_train.trf'}}
    md['transformatorConfig'].update(transformator={'name':MODID+'::/vehicle/train/mi20/girouette/mi20_girouette.trf'})
    md['transportVehicle']={'carrier':'RAIL','comfortFactor':.7,
      'compartments':[{'loadConfigs':[{'cargoEntry':{'capacity':cap,'cargoTypeSet':{'cargoClassesExcluded':[],'cargoClassesIncluded':['PASSENGERS'],'cargoTypesExcluded':[],'cargoTypesIncluded':[]},'loadIndicator':'','seats':[]},'toHide':[]}]}],
      'engineTransportModes':(['TRAIN'] if DIESEL else ['ELECTRIC_TRAIN']) if pw else [],
      'entrances':[{'path':[[L/2-d+SH,y,.56],[L/2-d+SH,0,geo.FL]]} for d in DOORS[k] for y in (-3,3)],
      'filterTags':[],'loadSpeed':4,'transportModes':['TRAIN','ELECTRIC_TRAIN'],'multipleUnitOnly':True}
    md['transportVehicle'].update(reversible=True,departureDelay=4500)      # every vehicle reversible, or the game turns the whole unit round; doors shut (3.6 s) before it leaves
    md['versioning']={'__version':'_v12'}; MDS[k]=md
    MD=lambda md,flt=lambda n:n,x=[]:data({'boundingInfo':{'bbMax':[L/2,1.75,z1],'bbMin':[-L/2,-1.75,0]},
     'collider':{'params':{'halfExtents':[L/2,1.5,2.16]},'transf':T(SH,0,2.16),'type':'BOX'},
     'lods':[{'node':{'children':flt(c),'name':'RootNode','transf':T(SH)},'visibleFrom':a,'visibleTo':b} for c,a,b in
             [(c_+(x if i_<3 else []),a_,b_) for i_,(c_,a_,b_) in enumerate(TREE[k])]],
     'metadata':md,'version':2})
    # car number low on both sides (photo of the driver's screen: 59001-1 to 59001-6, 59002-7): the cars that share a model
    # (1 and 7, 2 and 6, 3 and 5) get a model each, the same but for this label
    for k2,n_ in CARNO[k]:
        sv(f'num{n_}',numlabels(k,n_,L)); x_=[node(f'num{n_}',f'num{n_}',mat='mat/mi20_num.mtl')]      # seen up to 150 m
        wr(f'{B}/mi20_{k2}.mdl',MD(md,x=x_))
        if k2 in ('lead','dbl'): wr(f'{B}/mi20_{k}_essai.mdl',MD(md,x=x_))      # names used by the trial train of the saved games
# the gangway bellows: vehicles of their own between the cars
NPd={'souf':11,'souf2':5,'souf3':5}; PX_=GAP      # five folds per bellows, the end ones included; the long ones (cars 1-2 and 6-7) are two bellows of five, one each side of the grey arch (fold 6)
TE,HF,HA,WE=.14,.095,.05,1.37      # end folds: from the end wall of the car (never inside it) out to TE; folds +-HF, arch +-HA; outer edge of the folds
SG={'souf':.49,'souf2':.25,'souf3':.25}      # half lengths of the bellows vehicles: long ones between cars 1-2 and 6-7, short ones over the Jakobs bogies; same train length (4*.5+2*.98 = 6*.66)
def jend(k,e,c,G=GAP,bog=True):
    """where the bellows meets car k (e: +1 = the car in front of the bellows), in the bellows' frame, on a track of curvature c:
    every vehicle stands with its (fake) bogies on the arc, at arc lengths = its place in the train + their offsets"""
    def arc(s): return np.array((s,0.)) if abs(c)<1e-9 else np.array((np.sin(c*s)/c,(1-np.cos(c*s))/c))
    def frame(o,p):      # vehicle whose centre is at arc length o, bogies at local offsets p: origin, unit axis
        A,B=arc(o+p[0]),arc(o+p[-1]); u=(B-A)/np.linalg.norm(B-A); return A+u*(0-p[0])*np.linalg.norm(B-A)/(p[-1]-p[0]),u
    # seen in the game (screenshot of 16/12/2026, paused at R 52 m, rendered again): the body stands on its fakeBogies, so the end of the lead car
    # (2.4 m past its rear bogie) swings 35 cm out of the track; the vehicles keep their places along the track by their extents, and the
    # direction the game gives (vehicle.direction) is that of the track at the middle of the extent: bog=False gives those angles (K of the script)
    sh=SHS.get(k,0); L=L_[k]; ext=L/2-GAP-sh if k=='lead' else L/2-GAP
    Os,us=frame(0,[-.25,.25] if bog else [-G,G])
    Oc,uc=frame(e*(G+ext),sorted(L/2-d+sh for d in PIV[k]) if bog else [-ext,ext])
    P=Oc+uc*(-e*ext-e*(GAP-PX_))      # the end sleeve of the bellows, just off the end of the body
    nv=np.array((-us[1],us[0])); q=P-Os; a=np.arctan2(uc[1],uc[0])-np.arctan2(us[1],us[0])
    return np.array((q@us,q@nv,a))
def fold_at(r,f,i,N,arch):
    """pose (x, y, a) of element i of N between the end walls r (car behind) and f (car in front), both (x, y, a) at the wall plane:
    on each edge (y = +-WE) the elements (end fold, folds, arch, folds, end fold) are spread with the same play between neighbouring edges,
    and no middle fold goes past a wall (held between them, order kept: an accordion, never a fan)"""
    if i in (0,N-1): return r if i==0 else f
    hw=lambda k:TE if k in (0,N-1) else HA if (arch and k==N//2) else HF
    w=[hw(k)*(1 if k in (0,N-1) else 2) for k in range(N)]; pts=[]
    for s in (1,-1):
        ed=lambda e:np.array((e[0]-s*WE*np.sin(e[2]),e[1]+s*WE*np.cos(e[2])))
        pa,pb=ed(r),ed(f); g=np.linalg.norm(pb-pa); play=(g-sum(w))/(N-1)
        x=w[0]+(i)*play+sum(w[1:i])+w[i]/2
        x=min(max(x,min(hw(i),g/2)),max(g-hw(i),g/2)); pts.append(pa+(pb-pa)*x/g)
    m=(pts[0]+pts[1])/2; d=pts[0]-pts[1]; return np.array((m[0],m[1],np.arctan2(-d[0],d[1])))
def M3(p): x,y,a=p; return np.array(((np.cos(a),-np.sin(a),x),(np.sin(a),np.cos(a),y),(0,0,1.)))
def tr16(M): return '{ %.6f, %.6f, 0, 0, %.6f, %.6f, 0, 0, 0, 0, 1, 0, %.5f, %.5f, 0, 1, },'%(M[0,0],M[1,0],M[0,1],M[1,1],M[0,2],M[1,2])
def pli(n,front,rear,i):
    """element i of the bellows, driven by the curvatures the script sends for its two ends, c_av (the car at +x) and c_ar (at -x), each as an
    animation state of time 1000*(c/KM+1) ms: pli_av = c_av, pli_ar = c_ar, pli_m = (c_av+c_ar)/2, pli_d = (c_av-c_ar)/2.
    End folds: one node, driven by their own end only (pli_ar / pli_av): exact. Middle folds and arch: a group driven by pli_m holding the
    mesh driven by pli_d, pose = F(m,m)·F(0,0)^-1·F(d,-d) with F(c_av,c_ar) the pose fold_at gives between the two ends: exact on a steady
    curve (d=0) and at the inflection of an S (m=0), off by the cross term only when one end is bent and not the other (at most 1.5-3 cm at
    the edge, |c| = KM, measured by outils/sim/decomp.py). Replaces the 21 slots of ONE blended curvature, which could not show two different ends:
    in an S the middle folds and the arch stood straight across the bellows (screenshot of 16/12/2026 21:22, top view of the long bellows)."""
    C=[KM*(q/20-1) for q in range(41)]; P=lambda cf,cr:M3(fold_at(jend(rear,-1,cr,SG[n]),jend(front,1,cf,SG[n]),i,NPd[n],n=='souf'))
    ts=[50*q for q in range(41)]
    if i==0: wani(f'{n}_{i}_ar',ts,[tr16(P(0,c)) for c in C]); return
    if i==NPd[n]-1: wani(f'{n}_{i}_av',ts,[tr16(P(c,0)) for c in C]); return
    I0=np.linalg.inv(P(0,0))
    wani(f'{n}_{i}_m',ts,[tr16(P(c,c)) for c in C])
    wani(f'{n}_{i}_d',ts,[tr16(I0@P(c,-c)) for c in C])
sv('soufflet_cadre',geo.joint())
for l_ in (0,1): sv('soufflet'+('_lod1' if l_ else ''),geo.soufflet(l_,-HF,HF)); sv('soufflet_b'+('_lod1' if l_ else ''),geo.soufflet(l_,-HF,HF,lift=.003))      # middle folds, every other one 3 mm proud
for l_ in (0,1): sv('soufflet_bout_1'+('_lod1' if l_ else ''),geo.soufflet(l_,0,TE,xc=TE/2)); sv('soufflet_bout_e'+('_lod1' if l_ else ''),geo.soufflet(l_,-TE,0,xc=-TE/2))     # end folds, on the end walls of the cars
def sch(n,x):
    N_=NPd[n]; c_=N_//2 if n=='souf' else None
    def el(i):      # end folds: one node on the curvature of their own end; the others: a group on the mean holding the mesh on the difference (see pli)
        nm,ms,mt=(('souf_cadre','soufflet_cadre','mat/mi20.mtl') if i==c_ else ('souf_bout_1','soufflet_bout_1'+x,'mat/mi20_int.mtl') if i==0 else
            ('souf_bout_e','soufflet_bout_e'+x,'mat/mi20_int.mtl') if i==N_-1 else (f'souf_pli_{i+1}','soufflet'+('_b' if i%2 else '')+x,'mat/mi20_int.mtl'))
        if i==0: return node(nm,ms,mat=mt,an={'pli_ar':f'ani/{n}_{i}_ar.ani'})
        if i==N_-1: return node(nm,ms,mat=mt,an={'pli_av':f'ani/{n}_{i}_av.ani'})
        return {'animations':{'pli_m':{'params':{'id':f'ani/{n}_{i}_m.ani'},'type':'FILE_REF'}},'children':[node(nm,ms,mat=mt,an={'pli_d':f'ani/{n}_{i}_d.ani'})],'name':nm+'_m','transf':T()}
    o=[el(i) for i in range(N_)]
    if n=='souf': return o      # long bellows with the grey arch between cars 1-2 and 6-7
    return o+[{'children':[node('souf2_bj','bogie_j'+x),node('souf2_w1','wheeln'+x,T(1.2,0,.46)),node('souf2_w2','wheeln'+x,T(-1.2,0,.46))],'name':'souf2_bj_grp','transf':T()}]      # elsewhere one short bellows over a Jakobs bogie
smd={'availability':{'yearFrom':2029,'yearTo':0},'cost':{'price':-1},'description':{'description':Raw('_("%s")'%CDESC),'name':Raw('_("%s")'%CNAME)},
 'emissions':{'noise':{'score':0},'pollution':{'score':0}},'extent':{'bbMax':[GAP,1.5,4.05],'bbMin':[-GAP,-1.5,0]},
 'landVehicle':{'brakeDeceleration':2.5,'engines':[],'friction':.02,'topSpeed':33.333,'weightEmpty':500,'weightMaxPayload':0},
 'lightSourceList':{'lights':[L_o for day,st in ((False,.3),) for e_ in (1,-1) for L_o in strip_light('souf_cadre',[1,0,0,0,0,-e_,0,0,0,0,-e_,0,0,e_*1.1,2.45,1],.6,st,day,3,800)]},      # 800 m: the far block of the bellows keeps its lit frame (interior lights of the game's trains: 800 m)      # strips of the gangway frames
 'maintenance':{'lifespan':29220,'runningCosts':-1},
 'railVehicle':{'config':{'axles':[],'fakeBogies':[[{'group':'RootNode','offset':0,'position':p} for p in (.25,-.25)]]*4}},
 'seatProvider':{'crewModels':[],'drivingLicense':'RAIL','seats':[]},
 'soundConfig':{'soundSet':{'name':MODID+'::/vehicle/train/mi20/sound/mi20_souf.snd'}},
 'transformatorConfig':{'skipFromLod':2,'transformator':{'name':MODID+'::/vehicle/train/mi20/girouette/mi20_girouette.trf'}},
 'transportVehicle':{'carrier':'RAIL','comfortFactor':0,'compartments':[{'loadConfigs':[{'cargoEntry':{'capacity':0,'cargoTypeSet':{'cargoClassesExcluded':[],'cargoClassesIncluded':[],'cargoTypesExcluded':[],'cargoTypesIncluded':[]},'loadIndicator':'','seats':[]},'toHide':[]}]}],
  'engineTransportModes':[],'filterTags':[],'loadSpeed':4,'transportModes':['TRAIN','ELECTRIC_TRAIN'],'multipleUnitOnly':True,'reversible':True,'departureDelay':4500},
 'versioning':{'__version':'_v12'}}
KJ={}
for n,front,rear in (('souf','lead','dbl'),('souf2','dbl','sht'),('souf3','dblm','sht')):
    for i in range(NPd[n]): pli(n,front,rear,i)
    KJ[n]=(jend(front,1,1e-5,SG[n],False)[2]/1e-5,jend(rear,-1,1e-5,SG[n],False)[2]/1e-5)      # angle of each neighbour to the bellows, per unit of curvature
    fm=geo.Mesh(); xa_,xb_=sorted((jend(rear,-1,0,SG[n])[0],jend(front,1,0,SG[n])[0])); xm_=(xa_+xb_)/2      # far away: a plain dark block (carries the lights of the frame)
    fm.box(xa_-xm_,xb_-xm_,-1.30,1.30,.95,3.95,'bellow')
    sv(f'soufflet_far_{n}',fm)
    SOUF[n]=lods_=([{'node':{'children':sch(n,x),'name':'RootNode','transf':T()},'visibleFrom':a,'visibleTo':b} for x,a,b in (('',0,25),('',25,60),('_lod1',60,400))]+[{'node':{'children':[node('souf_cadre',f'soufflet_far_{n}',T(float(((jend(rear,-1,0,SG[n])+jend(front,1,0,SG[n]))/2)[0])),mat='mat/mi20_int.mtl')],'name':'RootNode','transf':T()},'visibleFrom':400,'visibleTo':1600}])
    for l_,(c_,_a,_b) in zip(lods_,par_niveau([(l_['node']['children'],l_['visibleFrom'],l_['visibleTo']) for l_ in lods_])): l_['node']['children']=c_
    md_=smd if n=='souf' else {**smd,'lightSourceList':{'lights':[]},'railVehicle':{'config':{'axles':['souf2_w1','souf2_w2'],'fakeBogies':smd['railVehicle']['config']['fakeBogies']}}}
    wr(f'{B}/mi20_{n}.mdl',data({'boundingInfo':{'bbMax':[.8,2.2,4.2],'bbMin':[-.8,-2.2,0]},'collider':{'params':{'halfExtents':[SG[n],1.5,2]},'transf':T(0,0,2.1),'type':'BOX'},'lods':lods_,'metadata':{**md_,'extent':{'bbMax':[SG[n],1.5,4.05],'bbMin':[-SG[n],-1.5,0]}},'version':2}))
# destination display
gd=B+'/girouette'; os.makedirs(gd+'/msh',exist_ok=True); SRC=os.path.join(os.path.dirname(os.path.abspath(__file__)),'girouette')
for f in os.listdir(SRC):
    if not f.endswith('.ttf') and f not in('doto.json','build_codes.py','copies.json','mod.script.lua','ofl.txt') and not f.startswith('__'): shutil.copy(f'{SRC}/{f}',gd)
wr(f'{B}/mat/mi20_num.mtl',open(f'{B}/mat/mi20_glass.mtl').read().replace('tex/mi20_glass.dds','tex/mi20_num.dds').replace('tex/mi20_metal_gloss_ao.dds','tex/mi20_floor_mga.dds').replace('tex/mi20_normal.dds','tex/mi20_flat.dds'))      # painted car numbers
_t=open(f'{B}/mat/mi20_num.mtl').read(); _n=re.sub(r'\n\s*disableDepthAndNormalWrite = true,','',_t).replace('cutout = false','cutout = true').replace('sorted = true','sorted = false'); assert _n.count('cutout = true')==1 and 'sorted = false' in _n and 'disableDepth' not in _n
wr(f'{B}/mat/mi20_num.mtl',_n)      # numbers: alpha cutout, not blended (no sorting), as the game's own cutout materials (wiki TF3, best practice: no transparency from LOD1 on)
wr(f'{B}/mat/mi20_afficheur.mtl',open(f'{B}/mat/mi20_screen.mtl').read().replace('{ .45, .45, .45, }','{ 2.2, 2.2, 2.1, }'))
order=[('lead',1),('souf',1),('dbl',1),('souf2',1),('sht',1),('souf3',0),('dblm',1),('souf3',1),('sht5',1),('souf2',0),('dbl6',0),('souf',0),('lead7',0)]      # 0 = turned round
UNI=[k for k,f in order]      # place of each bellows in the unit (the unit reads the same both ways)
gen('mi20_afficheur.script.lua','K',f'local KM, UNIT = 1 / {round(1/KM)}, {len(UNI)}\nlocal K = {{ '+', '.join(f'[{j}] = {{ {KJ[n][0]:.4f}, {KJ[n][1]:.4f} }}' for j,n in enumerate(UNI) if n in KJ)+' }\n')
shutil.copy(f'{SRC}/mi20_afficheur.script.lua',gd)      # copied again with its K table
wr(f'{B}/mi20.mu.lua',data({'vehicles':[{'name':f'mi20_{k}.mdl','forward':bool(f)} for k,f in order],
  'name':Raw(f'_("{NAME_KEY}")'),'desc':Raw('_("%s")'%DESC),'filterTags':['default'],'groupFileName':MODID+'::/vehicle/train/mi20/mi20c.mu'}))      # a variant of the commercial train in the shop
# commercial livery: the same train without the trial markings (lead banner, door stickers); bellows shared
for f_ in ('albedo','glass'): shutil.copy(f'{TEX}/mi20c_{f_}.dds',f'{B}/mat/tex/mi20c_{f_}.dds')
CM=[]
for f in sorted(os.listdir(f'{B}/mat')):
    if f.endswith('.mtl') and not f.endswith('_c.mtl') and ('tex/mi20_albedo.dds' in open(f'{B}/mat/{f}').read() or 'tex/mi20_glass.dds' in open(f'{B}/mat/{f}').read()):
        CM.append(f[:-4]); wr(f'{B}/mat/{f[:-4]}_c.mtl',open(f'{B}/mat/{f}').read().replace('tex/mi20_albedo.dds','tex/mi20c_albedo.dds').replace('tex/mi20_glass.dds','tex/mi20c_glass.dds'))
for k in ('lead','dbl','sht','dblm','lead7','dbl6','sht5'):
    t=open(f'{B}/mi20_{k}.mdl',encoding='utf8').read(); kd='dbl' if k=='dblm' else k.rstrip('0123456789')
    for m_ in CM: t=t.replace(f'"mat/{m_}.mtl"',f'"mat/{m_}_c.mtl"')
    t=re.sub(r'"msh/('+kd+r'_door\d_(?:lft|rgt)_[ab])(_r\d)?\.msh"',r'"msh/\1_c\2.msh"',t)
    t=re.sub(r'\{\s*materials = \{[^}]*\},\s*mesh = "msh/dbl_panneaux\.msh",\s*name = "dbl_panneaux",\s*transf = \{[^}]*\},\s*\},\s*','',t)      # no coloured panels
    t=re.sub(r'materials = \{ "mat/mi20_c\.mtl", \},(\s*)mesh = "msh/dbl_panfaces\.msh"',r'materials = { "mat/mi20_glass_c.mtl", },\1mesh = "msh/dbl_panfaces.msh"',t)      # their place: windows
    i_=t.index('visibleFrom =',t.index('visibleFrom =')+9); t=t[:i_]+re.sub(r'\{\s*materials = \{[^}]*\},\s*mesh = "msh/dbl_panfaces\.msh",\s*name = "dbl_panfaces",\s*transf = \{[^}]*\},\s*\},\s*','',t[i_:])      # windows without glass from LOD1 on, like the others (lods are written in order: the second visibleFrom closes the last glazed lod, 25-60 m)
    t=t.replace(DESC,CDESC); t=t.replace(f'name = _("{NAME_KEY}")',f'name = _("{CNAME}")')
    wr(f'{B}/mi20c_{k}.mdl',t)
for f_ in ('m_albedo','cm_albedo','m_metal_gloss_ao','m_normal'): shutil.copy(f'{TEX}/mi20{f_}.dds',f'{B}/mat/tex/mi20{f_}.dds')      # middle car: its own textures, without the lower window it never had
MM=[]
for f in sorted(os.listdir(f'{B}/mat')):
    if not f.endswith('.mtl'): continue
    s_=open(f'{B}/mat/{f}').read()
    if not f.endswith('_m.mtl') and ('tex/mi20_albedo.dds' in s_ or 'tex/mi20c_albedo.dds' in s_):
        MM.append(f[:-4]); wr(f'{B}/mat/{f[:-4]}_m.mtl',s_.replace('tex/mi20_albedo.dds','tex/mi20m_albedo.dds').replace('tex/mi20c_albedo.dds','tex/mi20cm_albedo.dds').replace('tex/mi20_metal_gloss_ao.dds','tex/mi20m_metal_gloss_ao.dds').replace('tex/mi20_normal.dds','tex/mi20m_normal.dds'))
for p_ in (f'{B}/mi20_dblm.mdl',f'{B}/mi20c_dblm.mdl'):
    t_=open(p_,encoding='utf8').read()
    for m_ in MM: t_=t_.replace(f'"mat/{m_}.mtl"',f'"mat/{m_}_m.mtl"')
    wr(p_,t_)
wr(f'{B}/mi20c.mu.lua',data({'vehicles':[{'name':f'mi20{"c" if k in ("lead","dbl","sht","dblm","lead7","dbl6","sht5") else ""}_{k}.mdl','forward':bool(f)} for k,f in order],
  'name':Raw('_("%s")'%CNAME),'desc':Raw('_("%s")'%CDESC),'filterTags':['default']}))
os.makedirs(MOD+'/_metadata',exist_ok=True)
from outils.mod.shop_texts import T as SHT
BASE={NAME_KEY:'MI20 Test train',DESC:'Before entering service, the first MI20 units ran on RER B in a test livery, recognisable by their pink banner and their doors closed to passengers.',CDESC:'Built by Alstom and CAF to replace the MI79 and MI84 of RER B, these seven-car units, three of them double-deck, can carry more than a thousand passengers.'}
STRINGS={l:{NAME_KEY:d[NAME_KEY],DESC:d[DESC],CNAME:'MI20',CDESC:d[CDESC]} for l,d in [('en',BASE)]+[(l,dict(zip((NAME_KEY,DESC,CDESC),v))) for l,v in SHT.items()]}
PUB3=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','publication','tpf3')      # mod.io texts: those of the user, copied as they are, never regenerated
with open(MOD+'/strings.json','w',encoding='utf8',newline='\n') as f_: json.dump(STRINGS,f_,ensure_ascii=False,indent='\t')
for f_ in ('mod.json','strings.json'): shutil.copy(os.path.join(PUB3,f_),MOD+'/'+f_)
shutil.copy(os.path.join(os.path.dirname(os.path.abspath(__file__)),'girouette','mod.script.lua'),MOD+'/content/mod.script.lua')      # labels at load time
# no font in the mod: the labels use the game's own (another one can crash it, see geo.py); doto.ttf and mi20_plaque_*.ttf stay in the sources only
#wr(MOD+'/mod.json',json.dumps({"modId":MODID,"revision":3,"runScript":{"fileName":MODID+"::/mod.script@runFn"},"severityAdd":"None","severityRemove":"Warning"},indent=4))      # replaced by publication/tpf3/mod.json
# mod.io page texts of TF3 (name, author, summary, multilingual description, tags): the user's published texts, copied as is
os.makedirs(MOD+'/_metadata',exist_ok=True); shutil.copy(os.path.join(PUB3,'modinfo.json'),MOD+'/_metadata/modinfo.json')
# icons and their cache: those of the published version (made in the game's model editor), kept in icons_jeu/
_ij=os.path.join(os.path.dirname(os.path.abspath(__file__)),'icons_jeu')
for f_ in os.listdir(_ij): shutil.copy(os.path.join(_ij,f_),MOD+'/'+f_ if f_.endswith('.lua') else f'{B}/icons/{f_}')
def cblend_icon(p):
    """recolour mask of a shop icon, as the base game's: white where the vehicle colour goes (the IDFM blue of the band, nose and door
    stripes, found by its hue), black elsewhere; small blue spots (IDFM logo letters, pictograms) stay black: the texture keeps them blue"""
    from scipy import ndimage
    a=np.asarray(Image.open(p).convert('RGBA'),np.float32)/255; r,g,b,al=np.moveaxis(a,-1,0); mx=a[...,:3].max(-1); d=np.maximum(mx-a[...,:3].min(-1),1e-6)
    h=np.where(mx==b,4+(r-g)/d,np.where(mx==g,2+(b-r)/d,(g-b)/d))*60%360
    m=(h>195)&(h<232)&(d/np.maximum(mx,1e-6)>.28)&(mx>.35)&(al>.5); H,W_=m.shape; lb,n=ndimage.label(m)
    for i,sl in enumerate(ndimage.find_objects(lb),1):
        if sl[0].stop-sl[0].start<.12*H and sl[1].stop-sl[1].start<.25*W_: m[lb==i]=False
    return Image.fromarray((m*255).astype('uint8'),'L')
from PIL import Image
for f_ in os.listdir(f'{B}/icons'):
    if f_.endswith('_cblend@2x.tga'): cblend_icon(f'{B}/icons/'+f_.replace('_cblend@2x','@2x')).save(f'{B}/icons/{f_}','TGA',orientation=-1)
def index():
    c=MOD+'/content'
    fs=sorted(os.path.relpath(os.path.join(r,f),c).replace('\\','/') for r,_,x in os.walk(c) for f in x)
    x_=[f for f in fs if re.search(r'passerelle|devnotes|notes\.',f,re.I) or f.endswith(('.lua','.tl','.json')) and re.search('kalemillion_passerelle|kalemillionNotes',open(f'{c}/{f}',encoding='utf8',errors='replace').read())]
    if x_: raise SystemExit(f'development tool in the package (Passerelle, F1 notes), never published: {x_}')
    wr(MOD+'/_content.json',json.dumps({"archives":None,"files":fs},indent=4)); print(len(fs),'files')
for k in L_:
    for e in ('','.blob'):
        p=f'{B}/msh/{k}_lod1.msh'+e
        if os.path.exists(p): os.remove(p)
VENV=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','..','.venv-mailles','Scripts','python.exe')      # Embree + meshoptimizer, see outils/mailles/LISEZMOI.md
if os.environ.get('SANS_ALLEGER')!='1':
    import subprocess; subprocess.run([VENV,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','mailles','alleger.py'),B,TEX],check=True,env={**os.environ,'PYTHONUTF8':'1'})
index()
for k in L_: print(k,'triangles',[sum(tris[n] for n in (f'{k}_body_lod{l}',f'{k}_interior'+x,f'{k}_glass',f'{k}_led',f'{k}_screen')+(() if l else (f'{k}_seat',f'{k}_floor_a',f'{k}_floor_b')))+2*tris['bogie'+x]+4*tris['wheelm'+x]+sum(tris[n]+tris[n+'_glass'] for n,_,_ in doors[k]) for l,x in ((0,''),(1,'_lod1'))],tris[f'{k}_far'])

# icons of the cars 5 to 7: those of the car they copy (build_icons.py makes the others)
for p_ in ('mi20_','mi20c_'):
    for a_,b_ in (('lead','lead7'),('dbl','dbl6'),('sht','sht5')):
        for f_ in ('store','icon_small@2x','icon_small_cblend@2x','icon20@2x','icon20_cblend@2x'):
            if os.path.exists(f'{B}/icons/{p_}{a_}_{f_}.tga'): shutil.copy(f'{B}/icons/{p_}{a_}_{f_}.tga',f'{B}/icons/{p_}{b_}_{f_}.tga')
if len(sys.argv)>3 and os.path.exists(B+'/icons/mi20_lead_icon20@2x.tga'):
    import outils.mod.export_tf2 as export_tf2; export_tf2.export(globals(),sys.argv[3])

