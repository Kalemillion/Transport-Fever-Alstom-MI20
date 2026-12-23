"""blender -b --factory-startup -P render.py -- <mi20 content folder> <out> <albedo png> view|icons
Reads the exported .msh files back, so it also checks the export."""
import bpy, sys, os, re, math, numpy as np
from mathutils import Vector, Matrix
B,OUT,ALB,MODE=sys.argv[sys.argv.index('--')+1:][:4]
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from outils.mod.specs import *
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
def mat(n):
    x=bpy.data.materials.new(n); x.use_nodes=True; return x,x.node_tree.nodes['Principled BSDF']
m,bs=mat('m'); im=m.node_tree.nodes.new('ShaderNodeTexImage'); im.image=bpy.data.images.load(ALB)
m.node_tree.links.new(im.outputs[0],bs.inputs['Base Color']); bs.inputs['Roughness'].default_value=.35; m.use_backface_culling=True
mg,bg_=mat('g'); ig=mg.node_tree.nodes.new('ShaderNodeTexImage'); ig.image=bpy.data.images.load(os.path.join(os.path.dirname(ALB),'preview_glass.png'))
mg.node_tree.links.new(ig.outputs[0],bg_.inputs['Base Color']); mg.node_tree.links.new(ig.outputs[1],bg_.inputs['Alpha']); bg_.inputs['Roughness'].default_value=.15; mg.use_backface_culling=True; mg.surface_render_method='BLENDED'
nt=m.node_tree; inn=nt.nodes.new('ShaderNodeTexImage'); inn.image=bpy.data.images.load(os.path.join(os.path.dirname(ALB),'preview_normal.png')); inn.image.colorspace_settings.name='Non-Color'
nm=nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(inn.outputs[0],nm.inputs['Color']); nt.links.new(nm.outputs[0],bs.inputs['Normal'])
def tmat(n):
    x,p=mat(n); i=x.node_tree.nodes.new('ShaderNodeTexImage'); i.image=bpy.data.images.load(os.path.join(os.path.dirname(ALB),f'preview_{n}.png')); x.node_tree.links.new(i.outputs[0],p.inputs['Base Color']); p.inputs['Roughness'].default_value=.6; x.use_backface_culling=True; return x
EX={n:tmat(n) for n in ('seat','floor_a','floor_b')}
def E(n,c):
    x,p=mat(n); p.inputs['Emission Color'].default_value=(*c,1); p.inputs['Emission Strength'].default_value=4; return x
eh,et,ev=E('h',(1,.86,.65)),E('t',(1,0,0)),E('v',(0,.8,.25)); escr,bs_=mat('scr'); i_=escr.node_tree.nodes.new('ShaderNodeTexImage'); i_.image=im.image; escr.node_tree.links.new(i_.outputs[0],bs_.inputs['Emission Color']); bs_.inputs['Emission Strength'].default_value=.8; bs_.inputs['Base Color'].default_value=(0,0,0,1); cache={}
pm,pb=mat('pg'); pi=pm.node_tree.nodes.new('ShaderNodeTexImage'); pi.image=bpy.data.images.load(os.path.join(os.path.dirname(ALB),'page.png')); pm.node_tree.links.new(pi.outputs[0],pb.inputs['Emission Color']); pb.inputs['Emission Strength'].default_value=.8; pb.inputs['Base Color'].default_value=(0,0,0,1); pm.use_backface_culling=True
def load(n):
    if n in cache: return cache[n]
    p=f'{B}/msh/{n}.msh'; t=open(p).read(); b=open(p+'.blob','rb').read(); sub,va=t.split('vertexAttr')
    g=lambda s,k:tuple(map(int,re.search(k+r' = \{\s*count = (\d+),\s*(?:numComp = \d,\s*)?offset = (\d+)',s).groups()))
    f=lambda k,n:np.frombuffer(b,'<f4',g(va,k)[0]//4,g(va,k)[1]).reshape(-1,n)
    P,N,U=f('position',3),f('normal',3),f('uv0',2); c,o=g(sub,'position'); I=np.frombuffer(b,'<u4',c//4,o).reshape(-1,3)
    me=bpy.data.meshes.new(n); me.from_pydata(P.tolist(),[],I.tolist()); ul=me.uv_layers.new()
    for l in me.loops:
        u=U[l.vertex_index]; ul.data[l.index].uv=(u[0],1-u[1])
    me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); me.normals_split_custom_set_from_vertices(N.tolist())
    me.materials.append(ev if n.endswith(('_picto_ext','_picto_int','_anneau_ext','_anneau_int')) else escr if n.endswith('_screen') else eh if n in('headlights','led_tout') or n.endswith(('_led','_ledl')) else et if n=='taillights' else mg if n.endswith('_glass') else pm if n.endswith('_court') or n.startswith('page_') else next((x for q,x in EX.items() if n.endswith('_'+q)),m)); cache[n]=me; return me
Ls={'lead':LEAD,'dbl':(DBL+EXT),'sht':SHT,'dblm':DBL}
KAP=0; NOS=False
def car(k,x,fwd=True,lod=0,tail=False,open_=False,MW=None):
    M=MW or Matrix.Translation((x,0,0))@(Matrix.Identity(4) if fwd else Matrix.Rotation(math.pi,4,'Z'))
    def put(n,t=(0,0,0)):
        if not os.path.exists(f'{B}/msh/{n}.msh'): return
        o=bpy.data.objects.new(n,load(n)); sc.collection.objects.link(o); o.matrix_world=M@Matrix.Translation(t)
    if lod==1: put(f'{k}_far'); return
    if lod==2:
        for q in ('body_lod1','interior_lod1','led','screen','glass'): put(f'{k}_{q}')
        lod=0; mid=True
    else: mid=False
    if k=='dbl' and os.path.exists(B+'/msh/dbl_panfaces.msh'): put('dbl_panfaces')
    if not mid: put(f'{k}_body_lod0'); put(f'{k}_interior'); put(f'{k}_led'); put(f'{k}_ledl'); put(f'{k}_court'); put(f'{k}_screen'); [put(f'{k}_{n}') for n in EX]; put(f'{k}_glass')
    for f in os.listdir(B+'/msh'):
        if f.startswith(k+'_door') and f.endswith('.msh') and not re.search(r'_r\d\.msh$',f):      # _rN: lighter copies of the further lods
            s=1 if '_lft' in f else -1; kk=-1 if f[:-4].replace('_glass','')[-1]=='a' else 1
            put(f[:-4],((-kk*.81,s*.09,0) if open_ else (0,0,0)) if 'anneau' not in f else ((-kk*.81,s*.09,0) if open_ else (0,0,0)))
    for d in BOG[k]:
        bx=Ls[k]/2-d; put('bogie',(bx,0,0))
        for e in (-1.2,1.2): put('wheelm',(bx+e,0,.46))
    for n_,s_ in (('lft',1),('rgt',-1)): put(f'marche_{k}_{n_}',(0,s_*.14,0) if open_ else (0,0,0))
    if k=='lead': put('taillights' if tail else 'headlights')
    if k=='lead' and not tail: put('led_tout')
    for e in () if NOS else ((-1,) if k=='lead' else (1,-1)):
        for i in range(5): put('soufflet',(e*(Ls[k]/2-.33+.125+i*.05125),0,0))
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; bg=w.node_tree.nodes['Background']; bg.inputs[0].default_value=(.75,.82,.9,1); bg.inputs[1].default_value=.7
sun=bpy.data.objects.new('s',bpy.data.lights.new('s','SUN')); sun.data.energy=3; sun.rotation_euler=(math.radians(-45),math.radians(30),0); sc.collection.objects.link(sun)
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera=cam; cam.data.clip_end=2000
for e in ('BLENDER_EEVEE','BLENDER_EEVEE_NEXT','CYCLES'):
    try: sc.render.engine=e; break
    except Exception: pass
sc.view_settings.view_transform='Standard'; sc.render.film_transparent=(MODE=='icons')
def shot(name,pos,tgt,res,lens=50,ortho=None):
    cam.location=pos; cam.rotation_euler=(Vector(tgt)-Vector(pos)).to_track_quat('-Z','Y').to_euler(); cam.data.lens=lens
    cam.data.type='ORTHO' if ortho else 'PERSP'
    if ortho: cam.data.ortho_scale=ortho
    sc.render.resolution_x,sc.render.resolution_y=res; sc.render.filepath=f'{OUT}/{name}.png'; bpy.ops.render.render(write_still=True)
def clear():
    for o in list(sc.collection.objects):
        if o.type=='MESH': bpy.data.objects.remove(o)
if MODE=='face':
    cam.data.clip_start=.05; car('lead',-LEAD/2); sc.render.film_transparent=False
    K=[[float(x) for x in l.strip().strip('{},').split(',') if x.strip()] for l in open(B+'/ani/lettre.ani') if l.strip().startswith('{ 0,')]; s_='Aéroport CDG2 - TGV'
    n_=len(s_)+2; tb=lambda nm,i,mt:(lambda me:(me.materials.clear(),me.materials.append(mt),(lambda o:(sc.collection.objects.link(o),setattr(o,'matrix_world',Matrix.Translation((-LEAD/2,0,0))@Matrix(np.array(K[n_*(n_-1)//2+i]).reshape(4,4).T.tolist()))))(bpy.data.objects.new('g',me))))(load(nm))
    nk=bpy.data.materials.new('nk'); nk.diffuse_color=(0,0,0,1); nk.use_nodes=True; nk.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(0,0,0,1)
    old_=os.path.exists(B+'/msh/cartouche_1.msh')      # the dotted letters are gone: the front display is a game label now, not rendered here
    if old_: tb('cartouche_1',1,eh); tb('marque_0042',1,nk)
    for i,ch_ in enumerate(s_ if old_ else '',1):
        if ch_==' ': continue
        me=load('glyph_%04x'%ord(ch_)); me.materials[0]=eh; o=bpy.data.objects.new('g',me); sc.collection.objects.link(o); o.matrix_world=Matrix.Translation((-LEAD/2,0,0))@Matrix(np.array(K[n_*(n_-1)//2+i+2]).reshape(4,4).T.tolist())
    shot('f_profil',(-1.2,-60,2.3),(-1.2,0,2.3),(1200,1120),50,4.75); shot('f_face',(26,-.6,7.9),(0,-.1,2.35),(900,1000),185); shot('f_trois4',(5.2,-2.9,2.75),(-.4,-.6,2.05),(1375,1600),52); shot('f_atelier',(6.2,1.55,2.1),(-.6,.75,2.2),(1507,1600),52); shot('f_sept',(6.0,3.9,1.5),(-1.6,2.0,2.0),(1280,960),34); shot('f_bouche',(3.6,-1.2,1.35),(-.3,0,1.05),(1200,900),40); shot('f_phare',(3.0,2.6,2.2),(-.6,1.0,1.9),(1200,900),50)
    sys.exit()
if MODE=='courbe':
    cam.data.clip_start=.05
    for n_,(ka,kb) in {'e':('lead','dbl'),'f':('dbl','sht')}.items():
        NOS=True
        for R,gap in ((55,.15),(55,0),(5000,0)):
            clear(); KAP=1/R; s=0; P_=lambda s:(R*math.sin(s/R),R-R*math.cos(s/R))
            for k,sc_ in ((ka,Ls[ka]/2),(kb,-Ls[kb]/2-gap)):
                xs=[Ls[k]/2-d for d in BOG[k]]; p,q=(P_(sc_+x) for x in xs); an=math.atan2(p[1]-q[1],p[0]-q[0]); t=xs[0]
                car(k,0,MW=Matrix.Translation((p[0]-t*math.cos(an),p[1]-t*math.sin(an),0))@Matrix.Rotation(an,4,'Z'))
            if NOS:
                q=P_(-gap/2); J=Matrix.Translation((q[0],q[1],0))@Matrix.Rotation(-gap/2/R,4,'Z')
                for i in range(9):
                    K=[tuple(map(float,z.split(','))) for z in re.findall(r'\{ ((?:[-\d.e]+, ){15}1),',open(f'{B}/ani/{"souf" if n_=="e" else "souf2"}_{i+1}.ani').read())]
                    o=bpy.data.objects.new('pli',load('soufflet')); sc.collection.objects.link(o); o.matrix_world=J@Matrix(np.array(K[round(20*(KAP*40+1))]).reshape(4,4).T.tolist())
                    if i in (0,8): o3=bpy.data.objects.new('bout',load(f'soufflet_bout_{i+1}')); sc.collection.objects.link(o3); o3.matrix_world=o.matrix_world
                    if i==4: o2=bpy.data.objects.new('cad',load('soufflet_cadre')); sc.collection.objects.link(o2); o2.matrix_world=o.matrix_world
            shot(f'c_{n_}{R}{"g" if gap else ""}_ext',(-1.5,-8,3.2),(0,0,2.5),(900,700),40); shot(f'c_{n_}{R}{"g" if gap else ""}_int',(0,.3,2.4),(0,-1.2,2.3),(900,700),18); shot(f'c_{n_}{R}{"g" if gap else ""}_toit',(-4,-5,7),(0,0,3.4),(900,700),45); shot(f'c_{n_}{R}{"g" if gap else ""}_in2',(0,-.3,2.4),(0,1.2,2.3),(900,700),18)
    sys.exit()
if MODE=='int':
    cam.data.clip_start=.05; off=0
    for x in (-3,3):
        for z in (2.2,3.4): 
            l=bpy.data.objects.new('p',bpy.data.lights.new('p','POINT')); l.data.energy=60; l.location=(x,0,z); sc.collection.objects.link(l)
    car('dbl',0); car('sht',-((DBL+EXT)+SHT)/2); car('sht',((DBL+EXT)+SHT)/2,fwd=False)
    shot('i_gang0',(-3.6,0,2.4),(-8.5,0,2.1),(1300,800),20); shot('i_gext',(-3.5,9,3.0),(-7.4,0,2.4),(1300,800),45); ml=bpy.data.materials.new('l'); ml.use_nodes=True; ml.use_backface_culling=True; ml.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(0,0,0,1); l_=ml.node_tree; i_=l_.nodes.new('ShaderNodeTexImage'); i_.image=bpy.data.images.load(os.path.join(os.path.dirname(ALB),'lettres.png')); l_.links.new(i_.outputs[0],l_.nodes['Principled BSDF'].inputs['Emission Color']); l_.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=1
    for w,rot in (('g',Matrix.Identity(4)),('d',Matrix.Rotation(math.pi,4,'Z'))):
        K=[tuple(map(float,r.split(','))) for r in re.findall(r'\{ ((?:[-\d.e]+, ){15}1),',open(f'{B}/ani/panneau_lead_{w}.ani').read())]; s_='B Aéroport CDG2'
        for q_,ch_ in enumerate(s_):
            if ch_==' ': continue
            me=load('pan_lead_%s%d'%('q' if q_==0 else 'p',ord(ch_))); me.materials[0]=ml; o=bpy.data.objects.new('g',me); sc.collection.objects.link(o); o.matrix_world=rot@Matrix(np.array(K[21+2*(q_+1)-len(s_)]).reshape(4,4).T.tolist())
    shot('i_pan2',(4.6,5.2,3.5),(4.52,1.2,3.5),(1300,500),60); shot('i_pan',(5.6,4.6,3.2),(4.6,1.2,3.3),(1300,800),50); shot('i_gang',(-5.2,.45,2.6),(-7.4,-1.0,2.2),(1300,800),20); shot('i_bout',(4.9,0,2.5),(4.75,1.4,2.1),(1300,800),18); shot('i_plat',(6.6,0,2.6),(0,0,2.1),(1300,800),20); shot('i_haut',(-1.2,0,3.5),(3,0,3.2),(1300,800),18); shot('i_bas',(1.8,0,1.75),(-3,0,1.5),(1300,800),18)
    clear(); car('lead',0); car('dbl',-(LEAD+(DBL+EXT))/2); shot('i_1n',(3.2,0,2.6),(-6,0,2.1),(1300,800),20); clear(); car('dbl',0); shot('i_trio',(-.9,-.35,2.0),(2.2,.35,1.35),(1300,800),18); clear(); car('lead',0); car('dbl',-(LEAD+(DBL+EXT))/2); shot('i_cab',(7.25,0,2.72),(8.4,0,2.32),(1300,800),16); shot('i_porte_c',(2.6,.5,2.5),(6.3,0,2.15),(1300,800),18); shot('i_porte_l',(7.3,-.7,2.6),(7.1,1.4,2.2),(1300,800),16); shot('i_cab2',(7.1,-.6,2.85),(8.1,.7,2.45),(1300,800),16); shot('i_cab3',(7.1,.5,2.75),(8.1,-.6,2.15),(1300,800),16); shot('i_cab4',(8.5,0,2.9),(6.4,0,2.3),(1300,800),16); shot('i_cabext',(13.5,1.2,3.1),(8.6,0,2.5),(1300,800),60); shot('i_jeu',(-5.0,.35,2.45),(-9.4,-.9,2.2),(1300,800),18); shot('i_siege',(-.1,.1,2.2),(-.95,-1.1,1.75),(1300,800),24); shot('i_fen',(1.2,.9,2.3),(.9,-1.5,2.0),(1300,800),24); shot('i_portein',(4.5,.8,2.5),(4.5,-1.5,2.3),(1300,800),22); clear(); car('dbl',0); shot('i_b1',(2.0,-.1,2.1),(-2.5,.1,1.5),(1300,800),16); shot('i_b2',(-2.2,0,2.1),(2.5,0,1.5),(1300,800),16); shot('i_h1',(2.4,0,3.75),(-2.5,0,3.1),(1300,800),16); shot('i_st',(4.6,.1,2.6),(2.6,.2,2.3),(1300,800),16); clear(); car('sht',0); shot('i_s',(3.2,0,2.7),(-3,0,1.9),(1300,800),16); clear(); car('lead',0); car('dbl',-(LEAD+(DBL+EXT))/2); shot('i_ufr',(1.6,.5,2.5),(3.2,-1.3,1.6),(1300,800),18); shot('i_ext',(2,6,2.8),(0,0,2.3),(1300,800),40); shot('i_porte',(5.6,5.5,2.4),(4.5,0,2.3),(1300,800),40)
    sys.exit()
if MODE=='view':
    off=0
    for i,c in enumerate(['lead','dbl','sht','dbl','sht','dbl','lead']):
        car(c,off-Ls[c]/2,i<6,tail=i==6); off-=Ls[c]
    print('LONGUEUR',-off)
    s_='Aéroport CDG 2 TGV'; em=min(.27,1.76/(len(s_)*.6)); y_=-len(s_)*.6*em/2
    for ch_ in s_:
        p=f'{B}/girouette/msh/doto_{ord(ch_):04x}.msh'
        if os.path.exists(p):
            me=load('../girouette/msh/doto_%04x'%ord(ch_)); me.materials[0]=eh; o=bpy.data.objects.new('g',me); sc.collection.objects.link(o); o.matrix_world=Matrix(((0,0,em,-1.28),(em,0,0,y_),(0,em,0,3.35-.35*em),(0,0,0,1)))
        y_+=.6*em
    shot('d_phare',(5,4.5,2.3),(-.8,.6,2.5),(1300,900),50); shot('d_dest',(7,.6,2.6),(-1,0,2.7),(1300,900),60)
    if len(sys.argv)>sys.argv.index('--')+5: sys.exit()
    shot('d_nez',(5.5,4,2.2),(-1,0,1.9),(1300,900),45); shot('d_bogie',(-3.2,5.5,1.0),(-3.9,0,.85),(1300,900),45); shot('d_toit',(-8,8,8.5),(-17,0,3.9),(1300,900),40); shot('d_drone',(7,-6,10),(-12,0,3),(1300,900),40); shot('d_panto',(-13.5,5,5.2),(-16.4,0,4.8),(1300,900),40); shot('d_face',(14,0,9),(-4,0,3.2),(1300,900),50); shot('d_flanc',(-19,6,2.6),(-24,0,2.1),(1300,900),28); shot('rame_34',(16,15,6.5),(-9,0,1.8),(1500,750),40); shot('face',(13,2.2,2.6),(0,0,2.3),(800,800),60)
    shot('cote',(-52,200,2.5),(-52,0,2.5),(2400,130),50,105); shot('double',(-19,15,5.5),(-25.5,0,2.2),(1400,700),38)
    shot('droite',(10,-16,5),(-9,0,2),(1500,700),40)
    clear(); car('lead',0,open_=True); shot('portes',(8,14,4),(1,0,2.2),(1300,650),40); shot('baies',(3,7,2.6),(-1,0,2.4),(1300,650),40); clear(); car('lead',0); shot('logos',(8.5,9,2.6),(5.8,0,2.3),(1300,750),40); shot('logos_d',(8.5,-9,2.6),(5.8,0,2.3),(1300,750),40); shot('cabine',(14.5,2.5,2.9),(8,0,2.5),(900,700),45)
    clear(); car('dbl',0); shot('baies2',(2,8,2.9),(0,0,2.5),(1300,750),38)
    clear(); car('lead',0,lod=1); car('dbl',-(LEAD+(DBL+EXT))/2,lod=1); shot('lod1',(16,16,6),(-3,0,2),(1200,600),40); clear(); car('lead',0,lod=2); car('dbl',-(LEAD+(DBL+EXT))/2,lod=2); shot('lod_mid',(16,16,6),(-3,0,2),(1200,600),40)
elif MODE=='farchk':      # far level of detail, close up, to check its shape
    for i,k in enumerate(('lead','dbl','sht')):
        clear(); car(k,0,lod=1); L=Ls[k]; shot(f'far_{k}',(L*.45+9.0,-24.0,6.0),(L*.1,0,2.0),(1400,700),50)
    sys.exit()
elif MODE=='store':      # shop pictures in the style of the base game: three-quarter view, front to the right, one scale for every car
    sc.view_settings.view_transform='AgX'; sc.render.film_transparent=True
    try: sc.view_settings.look='AgX - Medium High Contrast'
    except Exception: pass
    bg.inputs[0].default_value=(.62,.64,.68,1); bg.inputs[1].default_value=.55
    sun.data.energy=4.2; sun.data.color=(1,.97,.92); sun.rotation_euler=(math.radians(50),0,math.radians(-35)); sun.data.angle=math.radians(8)
    fill=bpy.data.objects.new('f',bpy.data.lights.new('f','SUN')); fill.data.energy=.8; fill.rotation_euler=(math.radians(70),0,math.radians(150)); sc.collection.objects.link(fill)
    for k in Ls:
        clear(); car(k,0); L=Ls[k]
        a_=math.radians(36); R_=34.0; cx_=L*.08
        shot(f'{k}_store34',(cx_+R_*math.sin(a_),-R_*math.cos(a_),7.4),(cx_,0,2.0),(2800,1300),62)
    sys.exit()
elif MODE=='icons':
    for k in Ls:
        clear(); car(k,0); L=Ls[k]
        shot(f'{k}_store',(L*1.12,L*.72,6.0) if k=='lead' else (L*.32,L*1.55,4.2),(L*.1,0,2.2) if k=='lead' else (0,0,2.15),(856,574),46)
        for n,pxm,ry in (('small',15.7,224),('icon20',5.6,80)):
            rx=2*round(L*pxm); s=rx/(2*pxm); z=s*ry/rx/2-.1; shot(f'{k}_{n}',(0,100,z),(0,0,z),(rx,ry),50,s)
if MODE=='boucle':
    clear(); car('dbl',0); shot('b_1',(6.2,.0,2.5),(2.9,-.45,3.0),(1300,800),16); shot('b_2',(4.2,.5,2.0),(4.6,-1.3,3.1),(1300,800),18); shot('b_3',(1.5,0,3.7),(-3,0,3.6),(1300,800),18); shot('b_4',(5.0,-.2,2.5),(2.9,-1.0,2.7),(1300,800),20)
if MODE=='pilier':      # ends of the lower saloon by the stairs, as in the user's pictures
    cam.data.clip_start=.05
    nt=w.node_tree; lp=nt.nodes.new('ShaderNodeLightPath'); b2=nt.nodes.new('ShaderNodeBackground'); b2.inputs[0].default_value=(1,0,1,1); mx=nt.nodes.new('ShaderNodeMixShader')      # magenta sky seen by the camera only: any hole shows
    nt.links.new(lp.outputs['Is Camera Ray'],mx.inputs[0]); nt.links.new(bg.outputs[0],mx.inputs[1]); nt.links.new(b2.outputs[0],mx.inputs[2]); nt.links.new(mx.outputs[0],nt.nodes['World Output'].inputs[0])
    for x in (-2,2):
        l=bpy.data.objects.new('p',bpy.data.lights.new('p','POINT')); l.data.energy=60; l.location=(x,0,1.8); sc.collection.objects.link(l)
    car(ARGS_K if 'ARGS_K' in globals() else 'dblm',0); shot('p_4',(3.5,-.55,2.3),(2.75,-1.3,.8),(1200,700),26); shot('p_7',(3.5,.45,2.3),(2.6,.6,.8),(1200,700),26); shot('p_6',(2.2,-.9,1.3),(3.0,-1.45,.8),(1200,700),18); shot('p_5',(1.4,-.35,1.55),(2.85,.6,1.0),(1200,700),18); shot('p_1',(.9,-.15,1.55),(2.8,-1.15,1.35),(1200,700),16); shot('p_2',(.2,0,1.45),(3.2,0,1.5),(1200,700),16); shot('p_3',(-.9,.15,1.55),(-2.8,1.15,1.35),(1200,700),16)
    sys.exit()
if MODE=='verif':      # lower saloon along the car, row of three, short car inside and outside, middle car side
    cam.data.clip_start=.05
    for x in (-2,2):
        l=bpy.data.objects.new('p',bpy.data.lights.new('p','POINT')); l.data.energy=60; l.location=(x,0,1.8); sc.collection.objects.link(l)
    car('dblm',0); shot('v_1',(-2.4,.3,1.3),(1.0,-1.4,1.0),(1200,700),18); shot('v_2',(1.0,-.35,1.3),(2.9,.7,1.0),(1200,700),18); shot('v_3',(-.3,.0,1.3),(-.3,-1.5,1.2),(1200,700),16); shot('v_7',(1.0,.2,1.3),(2.9,1.1,2.0),(1200,700),18); shot('v_8',(-1.0,-.2,1.3),(-2.9,-1.1,2.0),(1200,700),18); shot('v_4',(0,-13,1.6),(0,0,1.6),(1400,500),35)
    clear(); car('lead',0); shot('v_9',(LEAD/2-5.0,.3,2.4),(LEAD/2-7.6,-1.2,1.3),(1200,700),16); shot('v_10',(LEAD/2-5.0,-.3,2.4),(LEAD/2-7.6,1.2,1.3),(1200,700),16)
    clear(); car('sht',0); shot('v_5',(2.5,.3,2.0),(-1.5,-1.4,1.9),(1200,700),18); shot('v_6',(0,-12,2.4),(0,0,2.3),(1400,500),35)
    sys.exit()
if MODE=='crans':      # lower saloon ceiling bands, both sides, end and middle double-deck cars
    cam.data.clip_start=.05
    for x in (-2,2):
        l=bpy.data.objects.new('p',bpy.data.lights.new('p','POINT')); l.data.energy=60; l.location=(x,0,1.8); sc.collection.objects.link(l)
    for k in ('dbl','dblm'):
        clear(); car(k,0)
        for s in (1,-1): shot(f'c_{k}_{s}',(0,s*.25,1.35),(0,-s*1.45,2.0),(1600,600),10)
    sys.exit()
if MODE=='plis':      # lead + long bellows + double-deck + Jakobs bellows + short car, set on the track the way the game sets them (both ends of each extent on the arc)
    cam.data.clip_start=.03; NOS=True; GAP_,KM_,FL=.33,1/40,1.15; SG_={'souf':.49,'souf2':.25}
    for x,y,z in ((-3,0,2.6),(3,0,2.6),(-12,0,2.6),(12,0,2.6)):
        l_=bpy.data.objects.new('p',bpy.data.lights.new('p','POINT')); l_.data.energy=60; l_.location=(x,y,z); sc.collection.objects.link(l_)
    def ani(n,k): return [np.array(tuple(map(float,z.split(',')))).reshape(4,4).T for z in re.findall(r'\{ ((?:[-\d.e]+, ){15}1),',open(f'{B}/ani/{n}_{k}.ani').read())]
    SHL=-(LEAD/2-.035-(LEAD/2-GAP_))/2
    BOG_={'lead':(-7.0725,5.6975),'dbl':(-7.115,5.3),'sht':(-5.6175,5.6175),'souf':(-.25,.25),'souf2':(-.25,.25)}      # fakeBogies of the .mdl (extent frame): the game sets the bodies on them (BOG=0: on the ends of the extents)
    TR=[('lead',LEAD/2-GAP_-SHL,SHL),('souf',.49,0),('dbl',(DBL+EXT)/2-GAP_,0),('souf2',.25,0),('sht',SHT/2-GAP_,0)]
    def photo(tg):      # the in-game screenshots: from the saloon of the lead car, looking along its axis at the long bellows, from the middle and both sides
        Ml=globals()['M_lead']; e_=LEAD/2-GAP_-SHL
        if os.environ.get('TOP'):      # straight down on the long bellows, like the top-view screenshot
            Ms=globals()['M_souf']; O_=Ms@Vector((0,0,0)); ul=globals()['M_lead'].to_3x3()@Vector((-1,0,0)); shot(f'top_{tg}',O_+Vector((0,0,9.3)),O_+ul*.001,(1920,1080),35)      # the lead at the bottom, as in the screenshot
        if os.environ.get('COTE'):      # side views of the long bellows at man height, both sides (like the side screenshots)
            Ms=globals()['M_souf']; O_=Ms@Vector((0,0,0)); sd=Ms.to_3x3()@Vector((0,1,0))
            for nm,sg in (('g',1),('d',-1)): shot(f'cote_{nm}_{tg}',O_+sd*sg*4.5+Vector((0,0,2.3)),O_+Vector((0,0,2.0)),(1280,720),24)
            return
        if os.environ.get('DESSOUS'):      # the bellows from below, near the rails (like the screenshot under the train)
            for k_ in ('souf','souf2'):
                Ms=globals()['M_'+k_]; O_=Ms@Vector((0,0,0)); sd=Ms.to_3x3()@Vector((0,1,0)); fw=Ms.to_3x3()@Vector((1,0,0))
                for nm,P,T_ in (('g',O_+sd*1.7+Vector((0,0,.3)),O_+Vector((0,0,1.2))),('d',O_-sd*1.7+Vector((0,0,.3)),O_+Vector((0,0,1.2))),('haut',O_+sd*.3+Vector((0,0,.25)),O_+sd*.25+Vector((0,0,2.5)))):
                    shot(f'dessous_{k_}_{nm}_{tg}',P,T_,(1600,900),14)
            return
        if os.environ.get('CAM'):      # CAM=x,y,h,lens[;...]: cameras matched to a screenshot (x from the end wall, h above the floor)
            for j,cs in enumerate(os.environ['CAM'].split(';')):
                xc,yc,hc,ln=map(float,cs.split(',')); P=Ml@Vector((-e_+xc,yc,FL+hc)); T_=Ml@Vector((-e_-3,yc*.3,FL+hc-.35)); shot(f'cam{j}_{tg}',P,T_,(1920,1080),ln)
            return
        for nm,xc,yc in (('photo',2.4,0),('photo_g',2.4,.5),('photo_d',2.4,-.5),('photo_pres_g',1.2,.6),('photo_pres_d',1.2,-.6)):
            P=Ml@Vector((-e_+xc,yc,FL+1.65)); T_=Ml@Vector((-e_-3,yc*.3,FL+1.25)); shot(f'{nm}_{tg}',P,T_,(1920,1080),13)
    for R in ((int(os.environ["RR"]),) if os.environ.get("RR") else (0,55)):
        clear(); c=1/R if R else 0
        arc=lambda s_:np.array((s_,0.)) if not c else np.array((math.sin(c*s_)/c,(1-math.cos(c*s_))/c))
        if os.environ.get('SC')=='S':      # S: curvature +c ahead of the inflection, -c behind it; the inflection SI m ahead of the middle of the long bellows
            o_s=sum(e for _,e,_ in TR)-2*TR[0][1]-TR[1][1]; si=o_s+float(os.environ.get('SI',1.35)); gs=np.arange(-80,80,.005); kk=np.where(gs>=si,c,-c)
            th_=np.concatenate([[0],np.cumsum((kk[1:]+kk[:-1])/2*.005)]); th_-=np.interp(o_s,gs,th_)
            xg=np.concatenate([[0],np.cumsum(np.cos(th_[1:])*.005)]); yg=np.concatenate([[0],np.cumsum(np.sin(th_[1:])*.005)])
            arc=lambda s_:np.array((np.interp(s_,gs,xg),np.interp(s_,gs,yg)))
        DIRA={}; o2=sum(e for _,e,_ in TR)
        for k_,e_,_ in TR:      # the heading the game gives (vehicle.direction: chord of the ends of the extent), for the script's bends below
            o2-=e_; A2,B2=arc(o2-e_),arc(o2+e_); DIRA[k_]=math.atan2(B2[1]-A2[1],B2[0]-A2[0]); o2-=e_
        KJ_={'souf':(9.9325,-7.325,'lead','dbl'),'souf2':(7.085,-5.5875,'dbl','sht')}      # the K table of the script and the neighbours (+x, -x)
        wr_=lambda a:(a+math.pi)%(2*math.pi)-math.pi
        def M_(O,u): return Matrix(((u[0],-u[1],0,O[0]),(u[1],u[0],0,O[1]),(0,0,1,0),(0,0,0,1)))
        o_=sum(e for _,e,_ in TR)
        for k,e,sh in TR:
            o_-=e+(float(os.environ.get('LG',0)) if k=='souf' else 0); pb=BOG_.get(k,(-e,e)) if os.environ.get('BOG','1')!='0' else (-e,e); A_,B_=arc(o_+pb[0]),arc(o_+pb[1]); u=(B_-A_)/np.linalg.norm(B_-A_); M=M_(A_+u*(-pb[0])*np.linalg.norm(B_-A_)/(pb[1]-pb[0]),u); o_-=e      # BOG=1: test, the cars on their fake bogies
            if k in SG_ and os.environ.get('NOSOUF'): globals()['M_'+k]=M; continue      # test: the cars alone
            if k in SG_:
                N=11 if k=='souf' else 5; k1,k2,nf,nr=KJ_[k]
                fc=max(-KM_,min(KM_,wr_(DIRA[nf]-DIRA[k])/k1)); rc=max(-KM_,min(KM_,wr_(DIRA[nr]-DIRA[k])/k2))      # as the script computes them
                if os.environ.get('FC') and k=='souf': fc=float(os.environ['FC'])
                if os.environ.get('RC') and k=='souf': rc=float(os.environ['RC'])
                print('BENDS',k,R,os.environ.get('SC',''),'c_av %.5f c_ar %.5f'%(fc,rc))
                def at(n_,x_):      # the animation file at the time the script sends for curvature x_ (linear between keys)
                    KK=ani(k,n_); q=20*(max(-KM_,min(KM_,x_))/KM_+1); q0=min(int(q),39); t=q-q0; return KK[q0]*(1-t)+KK[q0+1]*t
                for i in range(N):      # the elements as build.py drives them: end folds on their own end, the others on the mean then the half difference
                    K=at(f'{i}_ar',rc) if i==0 else at(f'{i}_av',fc) if i==N-1 else at(f'{i}_m',(fc+rc)/2)@at(f'{i}_d',(fc-rc)/2)
                    mn='soufflet_cadre' if (k=='souf' and i==N//2) else 'soufflet_bout_1' if i==0 else 'soufflet_bout_e' if i==N-1 else 'soufflet'+('_b' if i%2 else '')
                    ob=bpy.data.objects.new('pli',load(mn+('_lod1' if os.environ.get('LOD') and mn!='soufflet_cadre' else ''))); sc.collection.objects.link(ob); ob.matrix_world=M@Matrix(K.tolist())
                if k=='souf2': o2=bpy.data.objects.new('bj',load('bogie_j')); sc.collection.objects.link(o2); o2.matrix_world=M
                globals()['M_'+k]=M
            else: car(k,0,lod=2 if os.environ.get('LOD') else 0,MW=M@Matrix.Translation((sh,0,0))); globals()['M_'+k]=M      # LOD=1: the middle level of detail (lod1 meshes)
        tg=('droit' if not R else f'R{R}')+('_S' if os.environ.get('SC')=='S' else '')
        if os.environ.get('DIAG'):      # holes: outside = fluo pink (world, car shells, outward faces of the bellows), inside = fluo green; game-like backface culling
            w.node_tree.nodes['Background'].inputs[0].default_value=(1,1,0,1); w.node_tree.nodes['Background'].inputs[1].default_value=1
            def em(col):
                x=bpy.data.materials.new('d'); x.use_nodes=True; x.use_backface_culling=True; nt_=x.node_tree; nt_.nodes.clear()
                out=nt_.nodes.new('ShaderNodeOutputMaterial'); e_=nt_.nodes.new('ShaderNodeEmission'); lw=nt_.nodes.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.3
                mr=nt_.nodes.new('ShaderNodeMapRange'); mr.inputs[3].default_value=1; mr.inputs[4].default_value=.35; nt_.links.new(lw.outputs['Facing'],mr.inputs[0])
                mx=nt_.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=1
                if col=='souf':      # bellows: by the side the face looks to, from the axis of the gangway (object frame: y across, z up, axis at z 2.3)
                    tc=nt_.nodes.new('ShaderNodeTexCoord'); sp=nt_.nodes.new('ShaderNodeSeparateXYZ'); sn=nt_.nodes.new('ShaderNodeSeparateXYZ')
                    nt_.links.new(tc.outputs['Object'],sp.inputs[0]); nt_.links.new(tc.outputs['Normal'],sn.inputs[0])
                    m1=nt_.nodes.new('ShaderNodeMath'); m1.operation='MULTIPLY'; nt_.links.new(sp.outputs[1],m1.inputs[0]); nt_.links.new(sn.outputs[1],m1.inputs[1])
                    m2=nt_.nodes.new('ShaderNodeMath'); m2.operation='SUBTRACT'; nt_.links.new(sp.outputs[2],m2.inputs[0]); m2.inputs[1].default_value=2.3
                    m3=nt_.nodes.new('ShaderNodeMath'); m3.operation='MULTIPLY'; nt_.links.new(m2.outputs[0],m3.inputs[0]); nt_.links.new(sn.outputs[2],m3.inputs[1])
                    m4=nt_.nodes.new('ShaderNodeMath'); m4.operation='ADD'; nt_.links.new(m1.outputs[0],m4.inputs[0]); nt_.links.new(m3.outputs[0],m4.inputs[1])
                    gt=nt_.nodes.new('ShaderNodeMath'); gt.operation='GREATER_THAN'; gt.inputs[1].default_value=.3; nt_.links.new(m4.outputs[0],gt.inputs[0])
                    cm=nt_.nodes.new('ShaderNodeMix'); cm.data_type='RGBA'; cm.inputs[6].default_value=(0,1,.15,1); cm.inputs[7].default_value=(1,.45,0,1); nt_.links.new(gt.outputs[0],cm.inputs[0])
                    nt_.links.new(cm.outputs[2],mx.inputs[6])
                else: mx.inputs[6].default_value=col
                nt_.links.new(mr.outputs[0],mx.inputs[7]); nt_.links.new(mx.outputs[2],e_.inputs[0]); nt_.links.new(e_.outputs[0],out.inputs[0]); return x
            PINK,GREEN,SOUF=em((1,.05,.6,1)),em((0,.75,1,1)),em('souf')      # sky yellow, car shells pink, car insides cyan; bellows: outward faces orange, inward faces green
            for ob in list(sc.objects):
                if ob.type!='MESH': continue
                n=ob.data.name
                if 'glass' in n and os.environ.get('DIAG')=='sansvitre': bpy.data.objects.remove(ob); continue      # glass kept (pink, outside): only real holes show through
                mt=SOUF if n.startswith('soufflet') else GREEN if any(t in n for t in ('_interior','_seat','_floor','_court','_screen','_led','marche')) else PINK
                for sl in ob.material_slots: sl.link='OBJECT'; sl.material=mt
            if os.environ.get('PHOTO'): photo('diag_'+tg); continue
            for k in ('souf','souf2'):
                Mk=globals()['M_'+k]; O=Mk.translation; X=Vector((Mk[0][0],Mk[1][0],0)); Y=Vector((Mk[0][1],Mk[1][1],0)); h=Vector((0,0,FL+1.3))
                for nm,P_,T_,ln in (('dedans_g',O+h-Y*.3,O+h+Y*1.5,12),('dedans_d',O+h+Y*.3,O+h-Y*1.5,12),('dedans_haut',O+Vector((0,0,FL+.3)),O+Vector((0,0,3.5)),10),
                                    ('salle_ar',O-X*3+Vector((0,0,FL+1.6)),O+h,18),('salle_av',O+X*3+Vector((0,0,FL+1.6)),O+h,18),
                                    ('dehors_g',O+Y*4+Vector((0,0,2.4)),O+Vector((0,0,2.3)),24),('dehors_d',O-Y*4+Vector((0,0,2.4)),O+Vector((0,0,2.3)),24),('dehors_toit',O+Vector((0,0,8)),O+Vector((0,.001,3)),30)):
                    shot(f'trous_{k}_{tg}_{nm}',P_,T_,(800,560),ln)
                    if os.environ.get('PICK'):      # what the green/cyan pixels seen from outside are: ray from the camera, hit point in the gangway frame
                        import collections; im=bpy.data.images.load(f'{OUT}/trous_{k}_{tg}_{nm}.png'); Wd,Hd=im.size; px=np.array(im.pixels[:]).reshape(Hd,Wd,4)
                        dg=bpy.context.evaluated_depsgraph_get(); fr=[cam.matrix_world@v for v in cam.data.view_frame(scene=sc)]; cnt=collections.Counter(); Mi=Mk.inverted()
                        for yy in range(0,Hd,3):
                            for xx in range(0,Wd,3):
                                r_,g_,b_=px[yy,xx,:3]
                                if not (((g_>.45 and r_<.25) if nm.startswith('dehors') else (r_>.6 and b_<.25) or (r_>.6 and g_<.25))): continue
                                u_,v_=(xx+.5)/Wd,(yy+.5)/Hd; pt=fr[2]+(fr[1]-fr[2])*u_+(fr[3]-fr[2])*v_; d_=(pt-cam.location).normalized()
                                hit,loc,nor,fi,ob_,_=sc.ray_cast(dg,cam.location,d_)
                                cnt[(ob_.data.name if hit else 'CIEL',)+((tuple(round(v,2) for v in Mi@loc)) if hit and os.environ.get('PICK')=='xyz' else (round((Mi@loc).x,1) if hit else 0,))]+=1
                        print('PICK',k,tg,nm,sorted(cnt.items(),key=lambda t:-t[1])[:25])
            continue
        if os.environ.get('PHOTO') and not os.environ.get('DIAG'): photo(tg); continue
        for k in ('souf','souf2'):
            Mk=globals()['M_'+k]; O=Mk.translation; X=Vector((Mk[0][0],Mk[1][0],0)); Y=Vector((Mk[0][1],Mk[1][1],0))
            shot(f'plis_{k}_{tg}_dessus',O+Vector((0,0,12)),O+Vector((0,.001,0)),(900,700),ortho=4.2)
            for nm,x_,y_ in (('int_g',-3.2,.0),('int_d',3.2,.0),('int_biais',-2.0,-.9)):      # from inside the car behind (x<0) or in front (x>0), standing at the gangway
                P=O+X*x_+Y*y_+Vector((0,0,FL+1.6)); shot(f'plis_{k}_{tg}_{nm}',P,O+Vector((0,0,FL+1.2)),(960,600),16)
            for sg in (1,-1): shot(f'plis_{k}_{tg}_ext{"_g" if sg>0 else "_d"}',O+Y*sg*5+Vector((0,0,2.4)),O+Vector((0,0,2.2)),(900,600),30)
    sys.exit()
if MODE=='bj':      # cars and bellows set on an arc the way the game sets them (fake bogies on the track), short bellows over a Jakobs bogie
    cam.data.clip_start=.05; import outils.mod.specs as C_
    GAP_=.33; KM_=1/40
    def ani(n,k): return [np.array(tuple(map(float,z.split(',')))).reshape(4,4).T for z in re.findall(r'\{ ((?:[-\d.e]+, ){15}1),',open(f'{B}/ani/{n}_{k}.ani').read())]
    for n_,ka,kb,R,fl in (('souf2','dbl','sht',55,0),('souf2','dbl','sht',55,1),('souf2','dbl','sht',55,2)):
        clear(); c=1/R
        arc=lambda s:np.array((s,0.)) if c<1e-6 else np.array((math.sin(c*s)/c,(1-math.cos(c*s))/c))
        def frame(o,P):
            A_,B_=arc(o+P[0]),arc(o+P[-1]); u=(B_-A_)/np.linalg.norm(B_-A_); return A_+u*(0-P[0])*np.linalg.norm(B_-A_)/(P[-1]-P[0]),u
        def M_(O,u): return Matrix(((u[0],-u[1],0,O[0]),(u[1],u[0],0,O[1]),(0,0,1,0),(0,0,0,1)))
        for k,e in ((ka,1),(kb,-1)):
            L=C_.L_.get(k,C_.DBL) if hasattr(C_,'L_') else Ls[k]; L=Ls[k]; ext=L/2-GAP_; O,u=frame(e*(.25+ext),sorted(L/2-d for d in C_.PIV[k])); car(k,0,MW=M_(O,u))
        Os,us=frame(0,[-.25,.25]); MS=M_(Os,us); q=round(20*(c/KM_+1)) if fl==0 else (round(20*(-c/KM_+1)) if fl==1 else 20)
        for i,k in enumerate((1,6,11,16,21)):
            K=ani(n_,k)[q]; o=bpy.data.objects.new('pli',load('soufflet')); sc.collection.objects.link(o); o.matrix_world=MS@Matrix(K.tolist())
            if k in (1,21): o3=bpy.data.objects.new('bout',load('soufflet_bout_'+('1' if k==1 else 'e'))); sc.collection.objects.link(o3); o3.matrix_world=o.matrix_world
        o=bpy.data.objects.new('bj',load('bogie_j')); sc.collection.objects.link(o); o.matrix_world=MS
        tg=f'{n_}_{int(min(R,9999))}_{fl}'
        shot(f'bj_{tg}_haut',(Os[0],Os[1],9),(Os[0],Os[1]+.01,0),(900,700),30); shot(f'bj_{tg}_ext',(Os[0]+1.5,Os[1]-6,2.8),(Os[0],Os[1],2.0),(900,700),35)
    sys.exit()
if MODE=='arceau':      # long bellows from inside: the grey frame between both halves
    cam.data.clip_start=.05
    for x in (-1,1):
        l=bpy.data.objects.new('p',bpy.data.lights.new('p','POINT')); l.data.energy=40; l.location=(x,0,2.3); sc.collection.objects.link(l)
    o=bpy.data.objects.new('c',load('soufflet_cadre')); sc.collection.objects.link(o)
    for dx in (-.30,-.20,-.10,.10,.20,.30):
        o=bpy.data.objects.new('p',load('soufflet')); sc.collection.objects.link(o); o.matrix_world=Matrix.Translation((dx,0,0))
    shot('a_1',(-1.6,.3,2.2),(0,-.9,2.3),(1000,700),18); shot('a_2',(-.9,.6,1.9),(.3,-1.3,2.1),(1000,700),20)
    sys.exit()
if MODE=='cabv':      # driver's view of the desk, as the photo 'Pupitre vue d'ensemble'
    cam.data.clip_start=.03
    for x,y,z in ((7.0,0,3.2),(8.0,.8,2.8),(8.0,-.8,2.8)):
        l=bpy.data.objects.new('p',bpy.data.lights.new('p','POINT')); l.data.energy=40; l.location=(x,y,z); sc.collection.objects.link(l)
    car('lead',0); shot('cab_ens',(7.62,0,2.42),(8.6,0,2.02),(1600,900),14); shot('cab_g',(7.6,-.15,2.42),(8.4,.85,2.15),(1300,800),16); shot('cab_d',(7.6,.15,2.42),(8.4,-.85,2.15),(1300,800),16); shot('cab_jambes',(7.35,.35,1.80),(8.6,-.1,1.45),(1300,800),14); shot('cab_haut',(7.62,0,2.55),(8.6,0,3.15),(1300,800),16); shot('cab_aer',(7.9,.55,2.45),(8.4,1.15,2.40),(1300,800),24); shot('cab_tel',(7.55,-.15,2.40),(7.95,.85,2.0),(1300,800),18)      # seated driver's eye; knee space
    sys.exit()
if MODE=='calee':      # the cab seen from a camera fitted on a photo (outils/calage.py): CAM = json file
    import json
    J=json.load(open(os.environ['CAM'])); cam.data.clip_start=.03; cam.data.sensor_fit='HORIZONTAL'; cam.data.sensor_width=36
    y_,p_,r_=(math.radians(J[k]) for k in ('yaw','pitch','roll'))
    f=Vector((math.cos(p_)*math.cos(y_),math.cos(p_)*math.sin(y_),math.sin(p_))); l=Vector((-math.sin(y_),math.cos(y_),0)); u=f.cross(l)
    l,u=l*math.cos(r_)+u*math.sin(r_),u*math.cos(r_)-l*math.sin(r_)
    C_=J['C']; cam.matrix_world=Matrix(((-l[0],u[0],-f[0],C_[0]),(-l[1],u[1],-f[1],C_[1]),(-l[2],u[2],-f[2],C_[2]),(0,0,0,1))); cam.data.shift_x=cam.data.shift_y=0; sc.render.pixel_aspect_x=sc.render.pixel_aspect_y=1; sc.render.resolution_percentage=100
    W_,H_=J.get('res',(1920,1080)); cam.data.lens=J['f']*36/W_
    for x,y,z in ((7.0,0,3.2),(8.0,.8,2.8),(8.0,-.8,2.8)):
        l_=bpy.data.objects.new('p',bpy.data.lights.new('p','POINT')); l_.data.energy=40; l_.location=(x,y,z); sc.collection.objects.link(l_)
    car('lead',0); sc.render.resolution_x,sc.render.resolution_y=W_,H_; print('CAMDBG',cam.matrix_world,cam.data.lens,cam.data.sensor_fit,cam.data.sensor_width); sc.render.filepath=f'{OUT}/{os.environ.get("NOM","calee")}.png'; bpy.ops.render.render(write_still=True)
    sys.exit()
if MODE=='salle':
    clear(); car('dbl',0); shot('s_1',(1.9,0,1.75),(-3,0,1.45),(1300,800),16); shot('s_2',(1.9,0,3.65),(-3,0,3.45),(1300,800),16); shot('s_3',(.6,-.1,1.9),(-.9,-1.0,1.0),(1300,800),22); shot('s_4',(0,-9,2.2),(0,0,2.0),(1300,800),26)
    shot('s_5',(.8,-.1,3.7),(2.95,0,3.85),(1300,800),30); shot('s_6',(.6,.1,1.65),(1.2,-1.2,2.1),(1300,800),20); shot('s_7',(5.6,0,2.5),(2.0,-.2,1.6),(1300,800),16)
if MODE=='porte':
    for l_ in [o for o in sc.objects if o.type=='LIGHT' and o.name.startswith('p')]: pass
    clear(); car('dbl',0); car('sht',-((DBL+EXT)+SHT)/2)
    for x in (3.5,5.5):
        l=bpy.data.objects.new('p',bpy.data.lights.new('p','POINT')); l.data.energy=40; l.location=(x,0,3.0); sc.collection.objects.link(l)
    shot('d_1',(4.55,-1.05,2.75),(4.55,1.5,2.35),(1300,800),24); shot('d_2',(6.3,.9,2.75),(3.0,-.3,2.2),(1300,800),22); shot('d_3',(4.55,-.2,2.75),(4.55,1.5,3.55),(1300,800),24)
    shot('d_4',(4.55,7,2.3),(4.55,0,2.1),(1300,800),28); shot('d_5',(8,4.5,1.2),(4.55,1.4,1.6),(1300,800),30)
    clear(); car('dbl',0,open_=True); car('sht',-((DBL+EXT)+SHT)/2,open_=True); shot('d_6',(4.55,5,2.4),(4.55,0,2.2),(1300,800),32)
if MODE=='porte2':
    clear(); car('dbl',0); car('sht',-((DBL+EXT)+SHT)/2)
    shot('e_1',(-9.35,3.2,2.2),(-9.35,1.5,2.0),(1300,800),30); shot('e_2',(4.55,3.2,2.2),(4.55,1.5,2.0),(1300,800),30); shot('e_3',(-9.0,-.4,2.4),(-9.35,1.5,2.35),(1300,800),26); shot('e_4',(-8.0,3.2,.9),(-9.35,1.5,1.1),(1300,800),24)
if MODE=='epais':      # door seen from outside at a grazing angle, closed and open
    for o_ in (False,True):
        clear(); car('sht',-((DBL+EXT)+SHT)/2,open_=o_); n='o' if o_ else 'f'
        shot(f'x_{n}1',(-6.4,2.9,2.4),(-9.35,1.45,2.2),(1300,800),30); shot(f'x_{n}2',(-9.35,2.2,3.6),(-9.35,1.45,2.6),(1300,800),24); shot(f'x_{n}3',(-12.0,2.0,1.4),(-9.6,1.45,1.9),(1300,800),26)
if MODE=='boutons':      # every door button, outside and inside, close up (lead car: wheelchair button too)
    clear(); car('lead',0); xc=Ls['lead']/2-4.684
    for kk in (-1,1):
        xh=xc-kk*.10; n='a' if kk<0 else 'b'
        shot(f'bt_{n}e',(xh,2.05,2.45),(xh,1.4,2.45),(900,1100),42); shot(f'bt_{n}i',(xh,.75,2.45),(xh,1.5,2.45),(900,1100),42)
        shot(f'bt_{n}E',(xh,1.75,2.45),(xh,1.4,2.45),(900,1100),90)
    shot('bt_w',(xc,4.5,2.5),(xc,1.4,2.5),(1300,1100),40); shot('bt_wi',(xc,-.6,2.45),(xc,1.4,2.45),(1300,1100),26)
if MODE=='marq':      # lower body markings of the lead car, side on and from a platform
    clear(); car('lead',0); xm=Ls['lead']/2-9.2
    shot('mq_1',(xm,6,1.0),(xm,1.4,1.0),(1600,700),50); shot('mq_2',(xm+1.5,3.2,1.9),(xm,1.45,.95),(1600,900),40)
if MODE=='afp':      # display above the lead door: straight on, three-quarter from the platform, and a middle car
    clear(); car('lead',0); xc=Ls['lead']/2-4.684
    shot('af_1',(xc,4.2,3.6),(xc,1.3,3.6),(1600,900),55); shot('af_4',(xc+.4,2.3,4.6),(xc,1.25,3.6),(1600,900),35); shot('af_2',(xc+2.6,4.0,2.6),(xc,1.3,3.6),(1600,900),40)
    clear(); car('sht',0); xs=Ls['sht']/2-(SHT/2-3.48); shot('af_3',(xs-2.6,4.0,2.6),(xs,1.3,3.6),(1600,900),40)
if MODE=='linteau':      # door opening seen from the platform, and the band above the door from inside, red light out
    clear(); car('sht',0,open_=True); xs=Ls['sht']/2-(SHT/2-3.48)
    put_=lambda n,t:(lambda o:(sc.collection.objects.link(o),setattr(o,'matrix_world',Matrix.Translation(t))))(bpy.data.objects.new(n,load(n)))
    put_('voyant_lft',(xs-.06,0,-.04)); put_('ledporte_lft',(Ls['sht']/2-(SHT/2-3.48)-.926,0,0))
    shot('li_4',(xs,-1.2,2.75),(xs,1.4,2.8),(1600,900),26); shot('li_5',(xs+.9,-.2,2.6),(xs+.9,1.6,2.6),(1600,900),22);
    shot('li_1',(xs,5.5,2.2),(xs,0,2.6),(1600,900),40); shot('li_6',(xs+.6,3.4,2.4),(xs,1.4,3.15),(1600,900),30); shot('li_7',(xs+.5,1.5,2.7),(xs-.4,1.0,3.45),(1600,900),50); shot('li_8',(xs+.2,2.2,3.0),(xs-.2,1.4,3.19),(1600,900),20); shot('li_9',(xs+.4,2.6,2.75),(xs-.1,1.45,3.25),(1600,900),55); shot('li_2',(xs-.5,.2,2.0),(xs,1.3,3.3),(1600,900),30); shot('li_3',(xs-1.2,2.4,3.4),(xs-.926,1.3,3.61),(1600,900),45)
if MODE=='bogies':      # Jakobs bogie under the joint of two cars, and the motor bogie of the double-deck car, low as in the photos
    NOS=True; xj=-SHT/2; car('sht',0); car('dbl',-(SHT+(DBL+EXT))/2)
    o=bpy.data.objects.new('bj',load('bogie_j')); sc.collection.objects.link(o); o.location=(xj,0,0)
    for e in (-1.2,1.2):
        o=bpy.data.objects.new('wj',load('wheeln')); sc.collection.objects.link(o); o.location=(xj+e,0,.46)
    shot('bg_1',(xj+3.5,-3.2,.35),(xj,-.6,.7),(1600,900),24); shot('bg_2',(xj-6,-4.5,.5),(xj-2.5,0,.7),(1600,900),20)
if MODE=='dblm':      # middle and end double-deck cars from both sides
    NOS=True; car('dblm',0); car('dbl',-16)
    for n,(px,py) in (('dm_1',(0,-14)),('dm_2',(0,14)),('dm_3',(-16,-14))): shot(n,(px,py,2.2),(px,0,2.0),(1600,700),35)
    x_=DBL/2-4.85; shot('dm_4',(x_+3,-3.2,1.4),(x_,-1.5,1.4),(1600,900),30); shot('dm_5',(x_-2.5,-2.6,2.6),(x_,-1.5,1.4),(1600,900),30)
if MODE=='bouton':
    clear(); car('sht',-((DBL+EXT)+SHT)/2)
    shot('b_ext',(-9.25,1.95,2.03),(-9.25,1.5,2.02),(900,600),70); shot('b_int',(-9.25,.9,2.03),(-9.25,1.5,2.02),(900,600),70)
if MODE=='photos':
    import json
    CAMS=os.environ.get('CAMS'); ONLY=os.environ.get('ONLY','').split()
    clear(); cam.data.clip_start=.03; xc={'lead':0,'dbl':-(LEAD+(DBL+EXT))/2,'sht':-(LEAD+(DBL+EXT))/2-((DBL+EXT)+SHT)/2}
    car('lead',0); car('dbl',xc['dbl']); car('sht',xc['sht']); car('dbl',xc['sht']-((DBL+EXT)+SHT)/2)
    for k_,x0 in xc.items():
        for dx in np.arange(-Ls[k_]/2+1,Ls[k_]/2,2.0):
            for z in ((1.9,3.9) if k_=='dbl' else (3.2,)):
                l=bpy.data.objects.new('p',bpy.data.lights.new('p','POINT')); l.data.energy=18; l.data.use_shadow=False; l.location=(x0+dx,0,z-.9); sc.collection.objects.link(l)
    for n,k_,p,t,lens,res,roll in json.load(open(CAMS)):
        if ONLY and n not in ONLY: continue
        shot('ph_'+n,(p[0]+xc[k_],p[1],p[2]),(t[0]+xc[k_],t[1],t[2]),tuple(res),lens)
if MODE=='plan':
    clear(); xc={'lead':0,'dbl':-(LEAD+(DBL+EXT))/2,'sht':-(LEAD+(DBL+EXT))/2-((DBL+EXT)+SHT)/2}
    car('lead',0); car('dbl',xc['dbl']); car('sht',xc['sht'])
    sun.data.energy=4; sun.rotation_euler=(0,0,0)
    for n,k_,z,c0 in (('pl_bas','dbl',2.2,.1),('pl_haut','dbl',4.2,.1),('pl_sht','sht',3.5,.1),('pl_lead','lead',3.5,.1)):
        cam.data.clip_start=c0; cam.data.clip_end=z-0.05; shot(n,(xc[k_],0,z),(xc[k_],0,0),(2000,int(2000*3.4/(Ls[k_]+1))),50,Ls[k_]+1)
if MODE=='vitrine':
    # showcase: the train on ballasted track, sky, sun; daylight, night and interior views (1920 x 1080)
    ONLY=os.environ.get('ONLY','').split(); cam.data.clip_start=.05
    sc.render.film_transparent=False
    try: sc.eevee.taa_render_samples=128
    except Exception: pass
    for a_ in ('use_raytracing','use_gtao','use_shadows'):
        try: setattr(sc.eevee,a_,True)
        except Exception: pass
    wn=w.node_tree; sky=wn.nodes.new('ShaderNodeTexSky')
    for t_ in ('MULTIPLE_SCATTERING','NISHITA','HOSEK_WILKIE'):
        try: sky.sky_type=t_; break
        except Exception: pass
    try: sky.sun_elevation=math.radians(28); sky.sun_rotation=math.radians(215)
    except Exception: pass
    wn.links.new(sky.outputs[0],bg.inputs[0]); bg.inputs[1].default_value=.12
    try: sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Punchy'; sc.view_settings.exposure=.35
    except Exception:
        try: sc.view_settings.view_transform='Filmic'
        except Exception: pass
    sun.rotation_euler=(math.radians(62),0,math.radians(215-90)); sun.data.energy=4.5; sun.data.angle=math.radians(1.5); sun.data.color=(1,.95,.88)
    def flat(n,col,rough=.9,noise=0,scale=40):
        x,p=mat(n); p.inputs['Base Color'].default_value=(*col,1); p.inputs['Roughness'].default_value=rough
        if noise:
            t_=x.node_tree; nz=t_.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=scale; mx=t_.nodes.new('ShaderNodeMixRGB'); mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=noise
            mx.inputs[1].default_value=(*col,1); t_.links.new(nz.outputs[0],mx.inputs[2]); t_.links.new(mx.outputs[0],p.inputs['Base Color'])
        return x
    def box(n,mt,x0,x1,y0,y1,z0,z1):
        me=bpy.data.meshes.new(n); V=[(x,y,z) for x in (x0,x1) for y in (y0,y1) for z in (z0,z1)]
        me.from_pydata(V,[],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]); me.materials.append(mt)
        o=bpy.data.objects.new(n,me); sc.collection.objects.link(o); return o
    G=flat('grass',(.06,.11,.025),1,.7,6); BA=flat('ballast',(.16,.15,.14),1,.8,90); SL=flat('sleeper',(.25,.24,.23),.9); RA=flat('rail',(.35,.3,.27),.35); RT=flat('railtop',(.75,.75,.78),.2)
    def track(x0,x1,y=0):
        box('sol',G,x0-200,x1+200,-400,400,-.62,-.6); box('bal',BA,x0,x1,y-2.2,y+2.2,-.6,-.32); box('bal2',BA,x0,x1,y-1.7,y+1.7,-.32,-.22)
        for x in np.arange(x0,x1,.6): box('tr',SL,x-.13,x+.13,y-1.3,y+1.3,-.22,-.15)
        for s in (1,-1):
            box('ra',RA,x0,x1,y+s*.7175-.04,y+s*.7175+.04,-.15,-.02); box('rt',RT,x0,x1,y+s*.7175-.035,y+s*.7175+.035,-.02,0)
    def rame(x0=0):
        off=x0
        for i,c in enumerate(['lead','dbl','sht','dbl','sht','dbl','lead']):
            car(c,off-Ls[c]/2,i<6,tail=i==6); off-=Ls[c]
        return off
    def lights_in(xs):
        for k_,x0 in xs:
            for dx in np.arange(-Ls[k_]/2+1,Ls[k_]/2,2.0):
                for z in ((1.9,3.9) if k_=='dbl' else (3.2,)):
                    l=bpy.data.objects.new('p',bpy.data.lights.new('p','POINT')); l.data.energy=22; l.data.use_shadow=False; l.data.color=(1,.93,.82); l.location=(x0+dx,0,z-.9); sc.collection.objects.link(l)
    def want(n): return not ONLY or n in ONLY
    end=rame(0); track(end-60,60)
    if want('v_hero'): shot('v_hero',(13,-9.5,1.6),(-6,0,2.3),(1920,1080),32)
    if want('v_trois4'): shot('v_trois4',(24,-17,7),(-14,0,2),(1920,1080),35)
    if want('v_profil'): shot('v_profil',(-30,-48,3),(-30,0,2.2),(1920,1080),28)
    if want('v_face'): shot('v_face',(16,-1.2,2.4),(0,0,2.5),(1920,1080),60)
    if want('v_drone'): shot('v_drone',(20,22,18),(-22,0,1),(1920,1080),30)
    if want('v_portes'): shot('v_portes',(-14,-7.5,1.9),(-21,0,2.0),(1920,1080),35)
    if want('v_bogie'): shot('v_bogie',(-3.5,-4.2,.6),(-5.5,0,.9),(1920,1080),30)
    XS=-(LEAD+(DBL+EXT)+SHT/2)                  # roof and underside, at the angles of the photos
    if want('q_porte'): shot('q_porte',(XS-3.2,-3.4,3.0),(XS-3.48,0,2.95),(1920,1080),30)
    if want('q_porte2'): shot('q_porte2',(XS-3.48,-2.3,3.35),(XS-3.48,0,3.3),(1920,1080),22)
    if want('q_cab1'): shot('q_cab1',(-3.05,0,2.85),(-1.0,0,2.0),(1600,1000),26)
    if want('q_cab2'): shot('q_cab2',(-2.45,-.7,2.5),(-2.0,1.5,1.9),(1600,1000),26)
    if want('q_cab3'): shot('q_cab3',(-2.2,-.9,2.1),(-1.5,1.2,1.4),(1600,1000),24)
    if want('q_nez1'): shot('q_nez1',(-2.6,-4.2,2.4),(-0.2,0,2.1),(1600,1000),26)
    if want('q_nez2'): shot('q_nez2',(-1.2,-1.0,1.1),(1.0,-.3,2.3),(1600,1000),40)
    if want('q_cabside'): shot('q_cabside',(-2.2,-5.0,.9),(-4.4,0,1.5),(1600,1000),30)
    if want('q_porte3'): shot('q_porte3',(XS-1.2,-6.5,1.2),(XS-3.48,0,2.1),(1920,1440),32)
    if want('c_toit_dessus'): shot('c_toit_dessus',(-LEAD/2,-3,70),(-LEAD/2,0,0),(1920,1080),95)
    if want('c_toit34'): shot('c_toit34',(9,-13,17),(-15,0,3.5),(1920,1080),38)
    if want('c_toit_face'): shot('c_toit_face',(26,.6,19),(-22,0,2.5),(1920,1080),48)
    if want('c_dessous_sht'): shot('c_dessous_sht',(XS+4.5,-3.6,.9),(XS-3,0,1.3),(1920,1080),18)
    if want('c_dessous_tete'): shot('c_dessous_tete',(-LEAD+3.2,-2.4,.25),(-LEAD+.5,0,.9),(1920,1080),16)
    if want('c_dessous_sht2'): shot('c_dessous_sht2',(XS-2.2,-2.9,.35),(XS+1.2,0,.75),(1920,1080),20)
    XD=-(LEAD+(DBL+EXT)/2)                      # the other exterior photos
    for n_,e_,g_,l_ in (('p01',(-LEAD-1.6,-3.0,1.4),(-LEAD+7,0,2.7),17),('p03',(3.2,-4.6,.7),(-5,0,2.3),18),('p04',(30,1.2,2.6),(0,0,2.1),70),
                         ('p07',(-3.2,-8.5,1.0),(-3.2,0,2.0),32),('p09',(16,.8,4.2),(0,0,2.0),55),('p13',(-LEAD,-11,1.8),(-LEAD,0,2.2),55),
                         ('p16',(-LEAD/2,-34,1.4),(-LEAD/2,0,2.1),46),('p17',(XD+1.5,-12,1.6),(XD+1.5,0,2.0),30),('p18',(XD+4.6,-3.4,.6),(XD-4,0,2.6),20),
                         ('p02',(3.8,-4.4,1.5),(-3,0,2.2),20),('p03b',(3.4,-4.3,1.3),(-2.2,0,2.6),20)):
        if want(n_): shot(n_,e_,g_,(1920,1080),l_)
    if want('c_dessous_dbl'): shot('c_dessous_dbl',(-LEAD-2.5,-3.4,.7),(-LEAD-11,0,1.2),(1920,1080),20)
    if want('v_nuit'):
        bg.inputs[1].default_value=.012; sun.data.energy=0; lights_in([('lead',-LEAD/2),('dbl',-LEAD-(DBL+EXT)/2)])
        for o in sc.objects:
            if o.type=='MESH' and o.data.materials and o.data.materials[0] in (eh,): pass
        eh.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=25
        shot('v_nuit',(13,-9.5,1.6),(-6,0,2.3),(1920,1080),32)
    sys.exit()
if MODE=='vitrine_int':
    ONLY=os.environ.get('ONLY','').split(); clear(); cam.data.clip_start=.03
    try: sc.eevee.taa_render_samples=96
    except Exception: pass
    bg.inputs[0].default_value=(.8,.86,.95,1); bg.inputs[1].default_value=1.0
    xc={'lead':0,'dbl':-(LEAD+(DBL+EXT))/2,'sht':-(LEAD+(DBL+EXT))/2-((DBL+EXT)+SHT)/2}
    car('lead',0); car('dbl',xc['dbl']); car('sht',xc['sht']); car('dbl',xc['sht']-((DBL+EXT)+SHT)/2)
    for k_,x0 in xc.items():
        for dx in np.arange(-Ls[k_]/2+1,Ls[k_]/2,2.0):
            for z in ((1.9,3.9) if k_=='dbl' else (3.2,)):
                l=bpy.data.objects.new('p',bpy.data.lights.new('p','POINT')); l.data.energy=18; l.data.use_shadow=False; l.location=(x0+dx,0,z-.9); sc.collection.objects.link(l)
    V=[('vi_plateforme','dbl',(5.6,-.35,2.6),(2.3,.15,2.3),14),('vi_bas','dbl',(2.2,.35,1.75),(-3,-.1,1.35),15),('vi_haut','dbl',(2.6,0,3.75),(-3,0,3.45),14),
       ('vi_tete','lead',(2.2,0,2.6),(-6,0,2.3),16),('vi_sht','sht',(4.6,.3,2.65),(-3,-.2,2.2),15),('vi_porte','dbl',(4.55,-1.0,2.6),(4.55,1.5,2.4),18)]
    for n,k_,p,t,lens in V:
        if ONLY and n not in ONLY: continue
        shot(n,(p[0]+xc[k_],p[1],p[2]),(t[0]+xc[k_],t[1],t[2]),(1920,1080),lens)
    sys.exit()
if MODE=='match':
    # the model seen from the cameras recovered from the video (photogrammetry), to lay over the frames
    import json
    J=json.load(open(os.environ['MATCH'])); ONLY=os.environ.get('ONLY','').split()
    clear(); cam.data.clip_start=.03; cam.data.sensor_fit='HORIZONTAL'; cam.data.sensor_width=36
    sc.render.pixel_aspect_x=1; sc.render.pixel_aspect_y=J.get('aspect_y',1)
    if J.get('cars')=='lead':      # a photo of the lead car outside: daylight, the lead car and the next one
        car('lead',0); car('dbl',-(LEAD+(DBL+EXT))/2)
        sun=bpy.data.objects.new('sun',bpy.data.lights.new('sun','SUN')); sun.data.energy=4; sun.rotation_euler=(math.radians(50),0,math.radians(-150)); sc.collection.objects.link(sun)
        for n,M,lens in J['cams']:
            cam.matrix_world=Matrix(M); cam.data.lens=lens; cam.data.type='PERSP'; cam.data.clip_end=1000
            sc.render.resolution_x,sc.render.resolution_y=J['res']; sc.render.filepath=f'{OUT}/m_{n[2:6]}.png'; bpy.ops.render.render(write_still=True)
        sys.exit()
    car('dbl',0); car('sht',-((DBL+EXT)+SHT)/2); car('sht',((DBL+EXT)+SHT)/2,fwd=False)
    for k_,x0 in (('dbl',0),('sht',-((DBL+EXT)+SHT)/2),('sht',((DBL+EXT)+SHT)/2)):
        for dx in np.arange(-Ls[k_]/2+1,Ls[k_]/2,2.0):
            for z in ((1.9,3.9) if k_=='dbl' else (3.2,)):
                l=bpy.data.objects.new('p',bpy.data.lights.new('p','POINT')); l.data.energy=18; l.data.use_shadow=False; l.location=(x0+dx,0,z-.9); sc.collection.objects.link(l)
    for n,M,lens in J['cams']:
        if ONLY and n[2:6] not in ONLY: continue
        cam.matrix_world=Matrix(M); cam.data.lens=lens; cam.data.type='PERSP'
        sc.render.resolution_x,sc.render.resolution_y=1920,1080; sc.render.filepath=f'{OUT}/m_{n[2:6]}.png'; bpy.ops.render.render(write_still=True)
    sys.exit()
