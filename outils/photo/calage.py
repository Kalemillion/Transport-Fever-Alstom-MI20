"""fit the camera of a cab photo: pillar edges (points on the photo against the projected outline of the windscreen glass), air vent centre, vanishing point of the track
usage: python calage.py points.json start_cam.json out_cam.json"""
import sys, json, numpy as np
from scipy.optimize import least_squares
sys.path.insert(0, '.'); import superpose as s, lignes as L
K = ('yaw', 'pitch', 'roll', 'f')
def pack(c): return np.r_[c['C'], [c[k] for k in K]]
def unpack(v, pp): return {'C': list(v[:3]), 'yaw': v[3], 'pitch': v[4], 'roll': v[5], 'f': v[6], 'pp': pp}
def segdist(p, A, B):
    d = B - A; t = np.clip(((p - A) * d).sum(1) / ((d * d).sum(1) + 1e-9), 0, 1); return np.min(np.linalg.norm(A + d * t[:, None] - p, axis=1))
def fit(pts, c0):
    E = L.glass_edges(); A3 = np.array([e[0] for e in E]); B3 = np.array([e[1] for e in E]); pp = c0.get('pp', [960, 540])
    def res(v):
        c = unpack(v, pp); r = []
        A, za = s.project(c, A3); B, zb = s.project(c, B3); ok = (za > .05) & (zb > .05)
        for side, P in (('gauche', pts.get('gauche', [])), ('droite', pts.get('droite', []))):
            sel = ok & ((A3[:, 1] > 0) if side == 'gauche' else (A3[:, 1] < 0))
            for p in P: r.append(segdist(np.array(p, float), A[sel], B[sel]))
        for X3, p in pts.get('points', []):
            q, _ = s.project(c, np.array([X3], float)); r += list(q[0] - p)
        if 'fuite' in pts:
            f_, l_, u_ = s.rot(c); d = np.array((1., 0, 0)); x = -(d @ l_) / (d @ f_); y = -(d @ u_) / (d @ f_)
            r += list(.3 * (np.array((pp[0] + c['f'] * x, pp[1] + c['f'] * y)) - pts['fuite']))
        return np.array(r)
    FIX = c0.get('fixe', [])      # parameters kept as given: indices in C x, y, z, yaw, pitch, roll, f
    v0 = pack(c0); free = [i for i in range(7) if i not in FIX]
    def r2(w): v = v0.copy(); v[free] = w; return res(v)
    sol = least_squares(r2, v0[free], x_scale=np.array([.1, .1, .1, 2, 2, 2, 50])[free]); v = v0.copy(); v[free] = sol.x
    return unpack(v, pp), res(v)
if __name__ == '__main__':
    c, r = fit(json.load(open(sys.argv[1])), json.load(open(sys.argv[2])))
    print(json.dumps({k: (np.round(v, 4).tolist() if isinstance(v, list) else round(float(v), 4)) for k, v in c.items()})); print('residus px', np.round(r, 1))
    json.dump(c, open(sys.argv[3], 'w'))
