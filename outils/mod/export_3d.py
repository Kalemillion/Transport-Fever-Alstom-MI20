"""usage: export_3d.py <mod folder> <texture folder> <output folder> [blender.exe]
Exports the MI20 out of the built mod, for reuse outside the game: every car at its finest LOD,
in both liveries, plus the two whole trains, as glTF 2.0 (.gltf + .bin, shared PNG textures)
and one Blender file. Run build.py and textures.py first.
Left out: the game's lights (head/tail lights, door indicators), the destination display text
(written by the game at run time), the animations and the coarser LODs."""
import os, sys, re, json, glob, subprocess, numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
MOD, TEX, OUT = (os.path.abspath(a) for a in sys.argv[1:4])
BLENDER = sys.argv[4] if len(sys.argv) > 4 else (glob.glob(r'C:\Program Files\Blender Foundation\Blender*\blender.exe') or ['blender'])[-1]
C = MOD + '/content/vehicle/train/mi20'
CARS = ['lead', 'dbl', 'sht', 'dblm']
MODELS = [f'{l}_{k}' for l in ('mi20', 'mi20c') for k in CARS] + ['mi20_souf', 'mi20_souf2']
TRAINS = {'mi20_rame_essais': 'mi20.mu.lua', 'mi20_rame_commerciale': 'mi20c.mu.lua'}
SKIP = re.compile(r'^(headlights|taillights|phare|pyramide|tete_.*|.*_ledporte\d.*|.*_voyant\d.*)$')

def lua(p): return json.loads(subprocess.check_output(['lua', HERE + '/lua_json.lua', p]))
def mat4(t): return np.array(t, float).reshape(4, 4).T          # .mdl transf: column-major

def straight(a):
    """bellows: the pose the game script sets on straight track (curvature 0, the middle key of the .ani)"""
    K = re.findall(r'\{ ((?:[-\d.e]+, ){15}[-\d.e]+), \}', open(f'{C}/{a}').read())
    return mat4([float(x) for x in K[len(K) // 2].split(',')])

def parts(node, M, acc):
    W = M @ mat4(node['transf']) if 'transf' in node else M
    for k, a in (node.get('animations') or {}).items():
        if k.startswith('pli_'): W = W @ straight(a['params']['id'])
    if 'mesh' in node and not SKIP.match(node.get('name', '')):
        acc.append({'name': node.get('name', ''), 'mesh': node['mesh'], 'mats': node.get('materials', []), 'm': W.tolist()})
    for c in node.get('children', []): parts(c, W, acc)
    return acc

models, used = {}, set()
for n in MODELS:
    d = lua(f'{C}/{n}.mdl'); bb = d['boundingInfo']
    models[n] = {'parts': parts(d['lods'][0]['node'], np.eye(4), []), 'bb': [bb['bbMin'][0], bb['bbMax'][0]]}
    used |= {m for p in models[n]['parts'] for m in p['mats']}
trains = {}
for t, f in TRAINS.items():
    vs = lua(f'{C}/{f}')['vehicles']; trains[t] = [(v['name'][:-4], v.get('forward', True)) for v in vs]
    for v, _ in trains[t]:
        if v not in models:              # a numbered car: same model, other number plate
            d = lua(f'{C}/{v}.mdl'); bb = d['boundingInfo']
            models[v] = {'parts': parts(d['lods'][0]['node'], np.eye(4), []), 'bb': [bb['bbMin'][0], bb['bbMax'][0]], 'train_only': True}
            used |= {m for p in models[v]['parts'] for m in p['mats']}

os.makedirs(OUT + '/textures', exist_ok=True)
done = {}
def tex(fn, kind):
    """a texture of the mod (game DDS) as a PNG ready for glTF / Blender; None for base-game textures"""
    if fn.startswith('::') or '::/' in fn: return None
    b = os.path.splitext(os.path.basename(fn))[0]; key = (b, kind)
    if key in done: return done[key]
    im = Image.open(f'{TEX}/{b}.dds'); im.load(); a = np.asarray(im.convert('RGBA'))
    if kind == 'orm':                    # game: R metal, G gloss, B occlusion -> glTF: R occlusion, G roughness, B metal
        a = np.stack([a[..., 2], 255 - a[..., 1], a[..., 0]], -1); name = b.replace('metal_gloss_ao', 'mga') + '_orm.png'
    elif kind == 'normal':               # game: 2 channels (BC5), Y down -> glTF: 3 channels, Y up
        x, y = a[..., 0] / 127.5 - 1, 1 - a[..., 1] / 127.5; z = np.sqrt(np.clip(1 - x * x - y * y, 0, 1))
        a = np.stack([x, y, z], -1) * 127.5 + 127.5; a = a.round().clip(0, 255).astype('uint8'); name = b + '_normal_gl.png' if not b.endswith('normal') else b + '_gl.png'
    else:
        if (a[..., 3] == 255).all(): a = a[..., :3]
        name = b + '.png'
    Image.fromarray(np.ascontiguousarray(a)).save(f'{OUT}/textures/{name}', optimize=False, compress_level=6)
    done[key] = 'textures/' + name; return done[key]

def sampler(params, key):
    for v in params.values():
        for s, x in (v.get('fragmentSamplers') or {}).items():
            if key in s.lower(): return x['fileName']

mats = {}
for m in sorted(used):
    d = lua(f'{C}/{m}'); P = d['params']; ty = d['type']
    e = {'type': ty, 'name': os.path.basename(m)[:-4]}
    if ty == 'EMISSIVE':
        f = sampler(P, 'emissive') or sampler(P, 'albedo'); e['emission'] = tex(f, 'color') if f else None
        sc = (P.get('emissive_scale', {}).get('fragmentProperties') or [{}])[0].get('emissiveScale', [1, 1, 1]); e['strength'] = float(max(sc))
    else:
        e['albedo'] = tex(sampler(P, 'albedo'), 'color')
        f = sampler(P, 'metal'); e['orm'] = tex(f, 'orm') if f else None
        f = sampler(P, 'normal'); e['normal'] = tex(f, 'normal') if f else None
        e['alpha'] = 'clip' if 'alpha_test' in P else 'blend' if 'TRANSPARENT' in ty else 'opaque'
    mats[m] = e

json.dump({'msh': C, 'models': models, 'trains': trains, 'mats': mats, 'out': OUT, 'export': MODELS},
          open(OUT + '/_scene.json', 'w'), indent=0)
subprocess.check_call([BLENDER, '-b', '--factory-startup', '-P', HERE + '/export_3d_blender.py', '--', OUT + '/_scene.json'])
os.remove(OUT + '/_scene.json')
