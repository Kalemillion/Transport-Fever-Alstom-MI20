"""screens of the desk: corners picked on the photo -> 3D on the band (a cone round the driver: radius Rb at the desk top, leaning back by th), fit Rb, th so that each screen comes out a rectangle"""
import sys, json, numpy as np
from scipy.optimize import least_squares
sys.path.insert(0, '.'); import superpose as s
cam = json.load(open(sys.argv[1])); X0, Zt = 7.375, 1.972
SC = {'s1': [(371.4, 452.8), (544.8, 411.5), (576.9, 514.7), (409.4, 562.8)],
      's2': [(721.2, 368.7), (882.5, 366), (882.5, 492), (722, 494)],
      's3': [(933, 362), (1094.3, 359.6), (1094.3, 486), (937.3, 487)],
      's4': [(1284.7, 382), (1451.4, 402.9), (1435.7, 522.7), (1261.3, 475.8)]}
f_, l_, u_ = s.rot(cam); C = np.array(cam['C']); pp = cam.get('pp', (960, 540))
def ray(p): x = (p[0] - pp[0]) / cam['f']; y = (p[1] - pp[1]) / cam['f']; d = f_ - x * l_ - y * u_; return d / np.linalg.norm(d)
def hit(p, Rb, th):
    d = ray(p); g = lambda t: np.hypot(C[0] + t * d[0] - X0, C[1] + t * d[1]) - (Rb + (C[2] + t * d[2] - Zt) * np.tan(th))
    a, b = .2, 4.
    for _ in range(60):
        m = (a + b) / 2
        if g(a) * g(m) <= 0: b = m
        else: a = m
    return C + a * d
def res(v):
    Rb, th = v; r = []
    for k, P in SC.items():
        Q = [hit(p, Rb, th) for p in P]; e = [np.linalg.norm(Q[(i + 1) % 4] - Q[i]) for i in range(4)]
        r += [e[0] - e[2], e[1] - e[3], np.linalg.norm(Q[2] - Q[0]) - np.linalg.norm(Q[3] - Q[1])]
    return np.array(r)
RB=float(sys.argv[2]) if len(sys.argv)>2 else None
if RB: sol = least_squares(lambda v: res([RB, v[0]]), [.3], bounds=([-.2], [1.2])); Rb, th = RB, sol.x[0]
else: sol = least_squares(res, [1.08, .3], bounds=([.9, -.2], [1.4, 1.2])); Rb, th = sol.x
print('Rb %.3f  inclinaison %.1f deg  residus %s' % (Rb, np.degrees(th), np.round(sol.fun, 3)))
for k, P in SC.items():
    Q = np.array([hit(p, Rb, th) for p in P]); c = Q.mean(0); a = np.degrees(np.arctan2(c[1], c[0] - X0))
    w = (np.linalg.norm(Q[1] - Q[0]) + np.linalg.norm(Q[2] - Q[3])) / 2; h = (np.linalg.norm(Q[3] - Q[0]) + np.linalg.norm(Q[2] - Q[1])) / 2
    print(k, 'angle %.1f  z %.3f  R %.3f  largeur %.3f  hauteur %.3f' % (a, c[2], np.hypot(c[0] - X0, c[1]), w, h))
