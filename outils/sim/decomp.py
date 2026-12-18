"""Erreur de la decomposition des plis du milieu (build.py, pli) : pose = F(m,m)·F(0,0)^-1·F(d,-d), m = (c_av+c_ar)/2, d = (c_av-c_ar)/2,
contre la pose exacte F(c_av, c_ar) de fold_at ; ecart max aux bords (y = +-WE) sur une grille de courbures |c| <= KM, et sur les lignes types."""
import numpy as np, verite as V
def M3(p): x, y, a = p; return np.array(((np.cos(a), -np.sin(a), x), (np.sin(a), np.cos(a), y), (0, 0, 1.)))
def pose(M): return np.array((M[0, 2], M[1, 2], np.arctan2(M[1, 0], M[0, 0])))
def err(Ma, Mb):
    a, b = pose(Ma), pose(Mb)
    return max(np.linalg.norm(np.array((a[0] - b[0] - s*V.WE*(np.sin(a[2]) - np.sin(b[2])), a[1] - b[1] + s*V.WE*(np.cos(a[2]) - np.cos(b[2])))) ) for s in (1, -1))
C = np.linspace(-V.KM, V.KM, 21)
for n, (f, r) in V.PAIR.items():
    N = V.NPd[n]; res = dict(courbe_etablie=0, un_bout_droit=0, inflexion_S=0, grille=0)
    for i in range(1, N - 1):
        P = lambda cf, cr: M3(V.fold_at(V.jend(r, -1, cr, V.SG[n]), V.jend(f, 1, cf, V.SG[n]), i, N, n == 'souf')); I0 = np.linalg.inv(P(0, 0))
        for cf in C:
            for cr in C:
                m, d = (cf + cr)/2, (cf - cr)/2; e = err(P(m, m) @ I0 @ P(d, -d), P(cf, cr)); res['grille'] = max(res['grille'], e)
                if abs(cf - cr) < 1e-12: res['courbe_etablie'] = max(res['courbe_etablie'], e)
                if abs(cf) < 1e-12 or abs(cr) < 1e-12: res['un_bout_droit'] = max(res['un_bout_droit'], e)
                if abs(cf + cr) < 1e-12: res['inflexion_S'] = max(res['inflexion_S'], e)
    print(n, '  '.join('%s %.3f m' % kv for kv in res.items()))
