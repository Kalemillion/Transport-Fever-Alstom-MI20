"""blender -b --factory-startup -P export_3d_blender.py -- <_scene.json written by export_3d.py>
Builds the scene (one collection per car and per train) from the game meshes, then writes the
Blender file and the glTF files. Materials: glTF-compatible Principled BSDF."""
import bpy, sys, os, re, json, math, numpy as np
from mathutils import Matrix
S = json.load(open(sys.argv[sys.argv.index('--') + 1]))
OUT, C = S['out'], S['msh']
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.unit_settings.system = 'METRIC'

images = {}
def img(rel, data=False):
    if rel not in images:
        im = bpy.data.images.load(os.path.join(OUT, rel)); im.filepath = '//' + rel.replace('\\', '/')
        if data: im.colorspace_settings.name = 'Non-Color'
        images[rel] = im
    return images[rel]

def occlusion_group():
    """the node group the glTF exporter reads ambient occlusion from"""
    g = bpy.data.node_groups.get('glTF Material Output')
    if g: return g
    g = bpy.data.node_groups.new('glTF Material Output', 'ShaderNodeTree')
    g.interface.new_socket('Occlusion', in_out='INPUT', socket_type='NodeSocketFloat')
    g.nodes.new('NodeGroupInput'); return g

mats = {}
def material(path):
    if path in mats: return mats[path]
    e = S['mats'][path]; m = bpy.data.materials.new(e['name']); m.use_nodes = True
    nt = m.node_tree; N, L = nt.nodes, nt.links; bs = N['Principled BSDF']
    def tn(rel, data=False, y=0):
        t = N.new('ShaderNodeTexImage'); t.image = img(rel, data); t.location = (-700, y); return t
    if e['type'] == 'EMISSIVE':
        bs.inputs['Base Color'].default_value = (0, 0, 0, 1)
        if e.get('emission'):
            t = tn(e['emission']); L.new(t.outputs[0], bs.inputs['Emission Color'])
        else: bs.inputs['Emission Color'].default_value = (1, 1, 1, 1)
        bs.inputs['Emission Strength'].default_value = min(e['strength'], 10)
    else:
        t = tn(e['albedo'], y=300); L.new(t.outputs['Color'], bs.inputs['Base Color'])
        if e['alpha'] == 'clip':
            r = N.new('ShaderNodeMath'); r.operation = 'ROUND'; r.location = (-350, 100)
            L.new(t.outputs['Alpha'], r.inputs[0]); L.new(r.outputs[0], bs.inputs['Alpha'])
        elif e['alpha'] == 'blend':
            L.new(t.outputs['Alpha'], bs.inputs['Alpha']); m.surface_render_method = 'BLENDED'
        if e.get('orm'):
            o = tn(e['orm'], True, 0); sp = N.new('ShaderNodeSeparateColor'); sp.location = (-400, 0)
            L.new(o.outputs['Color'], sp.inputs[0]); L.new(sp.outputs['Green'], bs.inputs['Roughness']); L.new(sp.outputs['Blue'], bs.inputs['Metallic'])
            g = N.new('ShaderNodeGroup'); g.node_tree = occlusion_group(); g.location = (-150, -400); L.new(sp.outputs['Red'], g.inputs['Occlusion'])
        if e.get('normal'):
            n = tn(e['normal'], True, -300); nm = N.new('ShaderNodeNormalMap'); nm.location = (-350, -300)
            L.new(n.outputs['Color'], nm.inputs['Color']); L.new(nm.outputs['Normal'], bs.inputs['Normal'])
    m.use_backface_culling = True; mats[path] = m; return m

meshes = {}
def mesh(path, matl):
    key = (path, tuple(matl))
    if key in meshes: return meshes[key]
    p = f'{C}/{path}'; t = open(p).read(); b = open(p + '.blob', 'rb').read()
    sub, va = t.split('vertexAttr')
    def attr(k, n):
        c, o = map(int, re.search(k + r' = \{\s*count = (\d+),\s*numComp = \d,\s*offset = (\d+)', va).groups())
        return np.frombuffer(b, '<f4', c // 4, o).reshape(-1, n)
    P, Nn, U = attr('position', 3), attr('normal', 3), attr('uv0', 2)
    I, mi = [], []
    for s, (c, o) in enumerate(map(lambda g: map(int, g), re.findall(r'position = \{\s*count = (\d+),\s*offset = (\d+)', sub))):
        x = np.frombuffer(b, '<u4', c // 4, o).reshape(-1, 3); I.append(x); mi.append(np.full(len(x), s))
    I, mi = np.concatenate(I), np.concatenate(mi)
    _, k = np.unique(np.sort(I, 1), axis=0, return_index=True); k.sort(); I, mi = I[k], mi[k]     # a few triangles stored twice in the game meshes: Blender rejects them
    me = bpy.data.meshes.new(os.path.basename(path)[:-4]); me.from_pydata(P.tolist(), [], I.tolist())
    lv = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', lv)
    uv = U[lv].copy(); uv[:, 1] = 1 - uv[:, 1]; me.uv_layers.new(name='UVMap').data.foreach_set('uv', uv.ravel())
    me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool)); me.polygons.foreach_set('material_index', mi.astype(np.int32))
    me.normals_split_custom_set_from_vertices(Nn.tolist())
    for m in matl: me.materials.append(material(m))
    meshes[key] = me; return me

def car(name, coll, M=Matrix.Identity(4)):
    for p in S['models'][name]['parts']:
        o = bpy.data.objects.new(p['name'] or 'part', mesh(p['mesh'], p['mats'])); coll.objects.link(o)
        o.matrix_world = M @ Matrix(p['m'])

root = sc.collection; colls = {}
for n in S['export']:
    c = bpy.data.collections.new(n); root.children.link(c); car(n, c); colls[n] = c
for t, vs in S['trains'].items():
    c = bpy.data.collections.new(t); root.children.link(c); x = 0      # vehicles end to end on their bounding boxes, as the game does
    for v, fwd in vs:
        x0, x1 = S['models'][v]['bb']
        cx = x - x1 if fwd else x + x0
        M = Matrix.Translation((cx, 0, 0)) @ (Matrix.Identity(4) if fwd else Matrix.Rotation(math.pi, 4, 'Z'))
        sub = bpy.data.collections.new(f'{t}_{len(c.children) + 1:02d}_{v}'); c.children.link(sub); car(v, sub, M)
        x -= x1 - x0
    colls[t] = c
    c.hide_viewport = True
for n in S['export'][1:]: colls[n].hide_viewport = True                # one car shown on opening

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'mi20.blend'), relative_remap=True, compress=True)
vl = bpy.context.view_layer
for n, c in colls.items():
    for x in colls.values(): x.hide_viewport = x is not c
    lc = vl.layer_collection.children[c.name]; vl.active_layer_collection = lc
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, n + '.gltf'), export_format='GLTF_SEPARATE',
                              export_texture_dir='textures', use_active_collection=True, use_active_collection_with_nested=True,
                              export_image_format='AUTO', export_apply=False, export_lights=False, export_cameras=False)
print('EXPORT_OK', len(meshes), 'meshes', len(mats), 'materials', len(images), 'images')
