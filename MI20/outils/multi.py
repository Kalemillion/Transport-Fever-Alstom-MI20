"""other photos of the desk: 3D anchors from the fitted overview photo (band points through bandeau.hit, desk-top points from the flat photo),
camera of another photo by PnP (focal scanned), and triangulation of points seen on both"""
import sys, json, numpy as np, cv2
sys.path.insert(0, '.'); import superpose as s
O = 'C:/Users/Kalem/AppData/Local/Temp/claude/s/742100054695/scratchpad/sup'
cam4 = json.load(open(O + '/c4f.json')); X0, Zt = 7.375, 1.972; TH = np.radians(19.4); RB = 1.08
f_, l_, u_ = s.rot(cam4); C4 = np.array(cam4['C'])
def ray(cam, p):
    f, l, u = s.rot(cam); pp = cam.get('pp', (960, 540)); x = (p[0] - pp[0]) / cam['f']; y = (p[1] - pp[1]) / cam['f']; d = f - x * l - y * u; return np.array(cam['C']), d / np.linalg.norm(d)
def band(p):          # a pixel of the overview photo on the screen band
    C, d = ray(cam4, p); g = lambda t: np.hypot(C[0] + t * d[0] - X0, C[1] + t * d[1]) - (RB + (C[2] + t * d[2] - Zt) * np.tan(TH)); a, b = .2, 4.
    for _ in range(60):
        m = (a + b) / 2
        if g(a) * g(m) <= 0: b = m
        else: a = m
    return C + a * d
def top(x, y): return np.array((X0 + x, y, Zt))
def pnp(P3, P2, W=1920, H=1080):
    best = None
    for f in np.arange(500, 2600, 10):
        K = np.array([[f, 0, W / 2], [0, f, H / 2], [0, 0, 1]], float)
        ok, rv, tv = cv2.solvePnP(np.array(P3, float), np.array(P2, float), K, None, flags=cv2.SOLVEPNP_ITERATIVE)
        if not ok: continue
        q, _ = cv2.projectPoints(np.array(P3, float), rv, tv, K, None); e = np.linalg.norm(q.reshape(-1, 2) - np.array(P2), axis=1).mean()
        if best is None or e < best[0]: best = (e, f, rv, tv)
    e, f, rv, tv = best; R, _ = cv2.Rodrigues(rv); Cw = (-R.T @ tv).ravel()
    fw = R.T @ np.array((0, 0, 1.)); dn = R.T @ np.array((0, 1., 0))      # camera forward, image down, in the world
    yaw = np.degrees(np.arctan2(fw[1], fw[0])); pitch = np.degrees(np.arcsin(fw[2]))
    l0 = np.array((-np.sin(np.radians(yaw)), np.cos(np.radians(yaw)), 0)); u0 = np.cross(fw, l0); u = -dn
    roll = np.degrees(np.arctan2(u @ (-l0) * -1, u @ u0)) * -1
    cam = {'C': Cw.tolist(), 'yaw': yaw, 'pitch': pitch, 'roll': 0., 'f': f, 'pp': [W / 2, H / 2]}
    # roll: try both signs, keep the one that projects best
    bestr = None
    for r in np.arange(-30, 30.01, .25):
        cam['roll'] = r; q, _ = s.project(cam, np.array(P3, float)); e2 = np.linalg.norm(q - np.array(P2), axis=1).mean()
        if bestr is None or e2 < bestr[0]: bestr = (e2, r)
    cam['roll'] = bestr[1]
    return cam, e, bestr[0]
def tri(camA, pA, camB, pB):
    (Ca, da), (Cb, db) = ray(camA, pA), ray(camB, pB); w = Ca - Cb; a, b, c, d, e = da @ da, da @ db, db @ db, da @ w, db @ w
    t = (b * e - c * d) / (a * c - b * b); u = (a * e - b * d) / (a * c - b * b); P = (Ca + t * da + Cb + u * db) / 2
    return P, np.linalg.norm((Ca + t * da) - (Cb + u * db))
