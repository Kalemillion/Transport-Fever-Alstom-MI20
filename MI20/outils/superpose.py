"""Lay the lead car model over a photo of the cab: flat-shaded projection, painter's order, half blended with the photo.
usage: python superpose.py cam.json photo.png out.png [alpha]
cam.json: {"C":[x,y,z], "yaw":deg, "pitch":deg, "roll":deg, "f":px, "pp":[cx,cy]}   (model frame: x forward of the lead car, y left, z up)
also importable: load_tris(), project(cam, pts)"""
import sys, os, json, math, pickle
import numpy as np
SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'mod_source')
CACHE = os.path.join(os.environ.get('TEMP', '.'), 'mi20_lead_tris.pkl')

def load_tris(fresh=False):
    if not fresh and os.path.exists(CACHE) and os.path.getmtime(CACHE) > max(os.path.getmtime(os.path.join(SRC, f)) for f in ('geo.py', 'face.py', 'common.py')):
        return pickle.load(open(CACHE, 'rb'))
    sys.path.insert(0, SRC)
    import geo
    from face import nose
    old, otri = geo.Mesh.sw, geo.Mesh.tri
    def sw(s, p, name, out=None):
        s.cur = name; old(s, p, name, out); s.cur = '?'
    def tri(s, *a):
        n0 = len(s.t); otri(s, *a)
        if len(s.t) > n0: s.__dict__.setdefault('nm', []).append(getattr(s, 'cur', '?'))
    geo.Mesh.sw = sw; geo.Mesh.tri = tri
    geo.HI = True
    M, G, I, E, SC, fit = geo.body('lead', True)
    nose(M, G, I)
    T, N = [], []
    for m, kind in ((M, 'ext'), (G, 'glass'), (I, 'int'), (E, 'ext2'), (SC, 'scr')):
        nm = m.__dict__.get('nm', [])
        for i, t in enumerate(m.t):
            T.append(t); N.append((kind, nm[i] if i < len(nm) else '?'))
    r = (np.array(T, float), N)
    pickle.dump(r, open(CACHE, 'wb'))
    return r

def rot(cam):
    y, p, r = (math.radians(cam[k]) for k in ('yaw', 'pitch', 'roll'))
    f = np.array((math.cos(p) * math.cos(y), math.cos(p) * math.sin(y), math.sin(p)))      # forward
    l = np.array((-math.sin(y), math.cos(y), 0.))                                              # left
    u = np.cross(f, l)
    l, u = l * math.cos(r) + u * math.sin(r), u * math.cos(r) - l * math.sin(r)
    return f, l, u

def project(cam, P):
    f, l, u = rot(cam); C = np.array(cam['C']); d = P - C
    zc = d @ f; x = -(d @ l); y = -(d @ u)
    pp = cam.get('pp', (960, 540))
    with np.errstate(divide='ignore', invalid='ignore'):
        return np.stack((pp[0] + cam['f'] * x / zc, pp[1] + cam['f'] * y / zc), -1), zc

COL = {'desk': (40, 120, 255), 'cove': (255, 200, 0), 'black': (255, 0, 255), 'interior': (0, 255, 120), 'white': (0, 255, 255)}

def draw(cam, photo, out, alpha=.45, only=None):
    from PIL import Image, ImageDraw
    T, N = load_tris()
    im = Image.open(photo).convert('RGB'); W, H = im.size
    P, z = project(cam, T.reshape(-1, 3)); P = P.reshape(-1, 3, 2); z = z.reshape(-1, 3)
    ok = (z > .08).all(1)
    keep = [i for i in np.nonzero(ok)[0] if N[i][0] != 'glass' and (only is None or N[i][1] in only)]
    order = sorted(keep, key=lambda i: -z[i].mean())
    ov = Image.new('RGB', (W, H), (0, 0, 0)); mk = Image.new('L', (W, H), 0)
    d = ImageDraw.Draw(ov); dm = ImageDraw.Draw(mk)
    f_, l_, u_ = rot(cam)
    for i in order:
        q = [tuple(v) for v in P[i]]
        if max(abs(v[0]) for v in q) > 20000 or max(abs(v[1]) for v in q) > 20000: continue
        n = np.cross(T[i][1] - T[i][0], T[i][2] - T[i][0]); n /= (np.linalg.norm(n) + 1e-12)
        sh = .45 + .55 * abs(n @ np.array((-.3, .2, .93)))
        c = COL.get(N[i][1], (200, 200, 200)); c = tuple(int(v * sh) for v in c)
        if os.environ.get('FIL'):
            for a_, b_ in ((0, 1), (1, 2), (2, 0)):
                e_ = T[i][b_] - T[i][a_]
                if os.environ.get('FIL') == '2' and abs(e_[2]) < 1e-4 and False: continue
                d.line([q[a_], q[b_]], fill=c, width=1); dm.line([q[a_], q[b_]], fill=255, width=1)
        else: d.polygon(q, fill=c, outline=tuple(min(255, int(v * .5)) for v in c)); dm.polygon(q, fill=255)
    mk = mk.point(lambda v: int(v * alpha))
    im.paste(ov, (0, 0), mk); im.save(out)

if __name__ == '__main__':
    cam = json.load(open(sys.argv[1]))
    draw(cam, sys.argv[2], sys.argv[3], float(sys.argv[4]) if len(sys.argv) > 4 else .45, sys.argv[5].split(',') if len(sys.argv) > 5 else None)
