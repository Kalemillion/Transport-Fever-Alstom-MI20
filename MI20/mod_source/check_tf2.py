"""usage: check_tf2.py <TF2 mod folder> : syntax, key names against the game's own trains, references, animations, textures"""
import sys,os,re,zipfile,subprocess,json,glob
M=sys.argv[1]; G='C:/Games/Transport Fever 2/res/'; R=M+'/res/'
LUA='''local f=loadfile(arg[1]); f(); local function j(v) local t=type(v); if t=="table" then if #v>0 or next(v)==nil then local o={} for i,x in ipairs(v) do o[i]=j(x) end return "["..table.concat(o,",").."]" end local o={} for k,x in pairs(v) do o[#o+1]=string.format("%q",k)..":"..j(x) end return "{"..table.concat(o,",").."}" elseif t=="string" then return "\\""..v:gsub("\\\\","\\\\\\\\"):gsub("\\"","\\\\\\""):gsub("\\n","\\\\n").."\\"" else return tostring(v) end end
_=function(s) return s end; function _G._(s) return s end; print(j(data()))'''
open('_j.lua','w').write(LUA)
def lua(p): 
    r=subprocess.run(['lua','_j.lua',p],capture_output=True); assert r.returncode==0,(p,r.stderr); return json.loads(r.stdout.decode('utf8'))
def keys(o,p=''):
    s=set()
    if isinstance(o,dict):
        for k,v in o.items(): q=p+'.'+k if k not in('children',) else p; s.add(q); s|=keys(v,q)
    elif isinstance(o,list):
        for v in o: s|=keys(v,p)
    return s
Z={n:zipfile.ZipFile(G+f'models/{n}.zip') for n in('model','mesh','material','animation')}; names={n:set(z.namelist()) for n,z in Z.items()}
base=set()
for n in ('twindexx_front_v2','twindexx_middle1_v2','tgv_front_v2','ice1_front_v2'): open('_b.lua','wb').write(Z['model'].read(f'model/vehicle/train/{n}.mdl')); base|=keys(lua('_b.lua'))
bad=0
def err(*a):
    global bad; bad+=1; print('!!',*a)
norm=lambda s:{re.sub(r'\.animations\.\w+','.animations.*',k) for k in s}
def exists(kind,ref):
    return os.path.exists(R+f'models/{kind}/{ref}') or f'{kind}/{ref}' in names[kind]
def walk(n): yield n; [None]; 
def nodes(n):
    out=[n]
    for c in n.get('children',[]): out+=nodes(c)
    return out
for f in sorted(glob.glob(R+'models/model/**/*.mdl',recursive=True)):
    o=lua(f); d=norm(keys(o))-norm(base); d={x for x in d if not x.startswith('.metadata.description')}
    if d: err(os.path.basename(f),'cles inconnues',sorted(d))
    miss=norm({k for k in base if k.startswith('.metadata.') and k.count('.')<=3})-norm(keys(o)); print(os.path.basename(f),'absent chez nous:',sorted(miss)[:20])
    for i,l in enumerate(o['lods']):
        N=nodes(l['node']); tri=0
        for n in N:
            if 'mesh' in n:
                if not exists('mesh',n['mesh']): err('mesh',n['mesh'])
                p=R+'models/mesh/'+n['mesh']; m=lua(p); b=os.path.getsize(p+'.blob'); v=m['subMeshes'][0]['indices']['position']; tri+=v['count']//12
                if v['count']==0 or v['offset']+v['count']>b: err('blob',n['mesh'])
                if len(n['materials'])!=len(m['subMeshes']): err('materiaux',n['name'])
            for x in n.get('materials',[]):
                if not exists('material',x): err('material',x)
            for a in n.get('animations',{}).values():
                if not exists('animation',a['params']['id']): err('ani',a['params']['id'])
        c=o['metadata']['railVehicle']['configs'][i]; print('  lod',l['visibleFrom'],l['visibleTo'],len(N),'noeuds',tri,'tri',{k:[N[j]['name'] for j in v] for k,v in c.items() if k.endswith('Parts') and v},c['axles'],len(c['fakeBogies']))
        for x in c['axles']:
            if x not in {n.get('mesh') for n in N}: err('essieu',x)
    N=nodes(o['lods'][0]['node']); nm={n['name'] for n in N}
    for s in o['metadata']['seatProvider']['seats']: assert s['group']<len(N)
    for l in o['metadata'].get('labelList',{}).get('labels',[]):
        if l['childId'] not in nm: err('label',l['childId'])
    print('  sieges',len(o['metadata']['seatProvider']['seats']),{N[s['group']]['name'] for s in o['metadata']['seatProvider']['seats']},'textes',len(o['metadata']['labelList']['labels']))
for f in glob.glob(R+'models/material/**/*.mtl',recursive=True):
    o=lua(f); bk=set()
    for n in names['material']:
        if n.endswith('.mtl') and 'vehicle/train' in n:
            t=Z['material'].read(n).decode('utf8','replace')
            if f'type = "{o["type"]}"' in t: open('_b.lua','w').write(t); bk|=keys(lua('_b.lua'))
        if len(bk)>60: break
    if bk and keys(o)-bk: err(os.path.basename(f),sorted(keys(o)-bk))
    for x in re.findall(r'fileName = "([^"]+)"',open(f,encoding='utf8').read()):
        if not os.path.exists(R+'textures/'+x) and not os.path.exists(G+'textures/'+x): err('texture',x)
for f in glob.glob(R+'models/animation/**/*.ani',recursive=True): o=lua(f); assert len(o['times'])==len(o['transfs'])
for f in glob.glob(R+'config/multiple_unit/*.lua'):
    for v in lua(f)['vehicles']: assert os.path.exists(R+'models/model/'+v['name']),v
lua(M+'/mod.lua'); os.remove('_j.lua'); os.remove('_b.lua'); print('erreurs',bad)
