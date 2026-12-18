"""Verite terrain hors jeu des soufflets MI20 (outil de mesure, pas une preuve en jeu).
Pose une rame de deux elements (ordre de build.py) sur une voie de courbure donnee, calcule ou sont reellement les faces d'about
des caisses dans le repere de chaque soufflet, fait tourner le VRAI script (harnais.lua) sur les caps que le jeu donnerait,
et mesure l'ecart entre les plis d'extremite animes et les faces d'about.

Hypotheses de placement (non mesurees en jeu, d'ou les options) :
  CORPS=bog : la caisse est posee sur la corde de ses fakeBogies (affirmation de la passation, capture du 16/12) ; CORPS=ext : sur la corde des bouts de son extent
  DIR=ext   : vehicle.direction = corde des bouts de l'extent (passation : 'verifie a 0,1 deg') ; DIR=corps : = axe de la caisse
Repere monde : x, y au sol, y a gauche de x (rotation directe), angles en radians, positifs dans le sens trigonometrique.
Repere d'un vehicule : +x = l'avant de son modele (vers la tete de la liste s'il n'est pas retourne), +y = sa gauche."""
import sys, os, subprocess, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.join(HERE, '..', '..', 'mod')
sys.path.insert(0, SRC)
from specs import LEAD, DBL, SHT, PIV
GAP = .33; KM = 1/40; WE = 1.37; TE = .14
L_ = {'lead': LEAD, 'dbl': DBL, 'sht': SHT, 'dblm': DBL}
SHS = {'lead': -(9.59 - (LEAD/2 - GAP))/2}
SG = {'souf': .49, 'souf2': .25, 'souf3': .25}
NPd = {'souf': 11, 'souf2': 5, 'souf3': 5}
PAIR = {'souf': ('lead', 'dbl'), 'souf2': ('dbl', 'sht'), 'souf3': ('dblm', 'sht')}      # (voisin cote +x du soufflet, voisin cote -x) dans build.py
KIND = ['lead', 'souf', 'dbl', 'souf2', 'sht', 'souf3', 'dblm', 'souf3', 'sht', 'souf2', 'dbl', 'souf', 'lead']*2
CREV = [0, 0, 0, 0, 0, 1, 0, 0, 0, 1, 1, 1, 1]*2      # order de build.py (0 = retourne) : souf3 pos 5, souf2/dbl6/souf/lead7 pos 9-12

def veh(k, rev):
    if k in SG: return dict(k=k, rev=rev, ext=SG[k], bog=(-.25, .25), wall=SG[k])
    sh = SHS.get(k, 0); L = L_[k]; ext = L/2 - GAP - sh
    return dict(k=k, rev=rev, ext=ext, bog=tuple(sorted(L/2 - d + sh for d in PIV[k])), wall=ext)
def config(crev):
    global TRAIN, HALF, MIDS, CREV_
    CREV_ = list(crev); TRAIN = [veh(k, bool(r)) for k, r in zip(KIND, crev)]
    HALF = [v['ext'] for v in TRAIN]
    MIDS = np.cumsum([0] + [2*h for h in HALF[:-1]]) + np.array(HALF)      # distance tete -> milieu
config(CREV)

class Voie:
    """voie definie par sa courbure k(s) (1/m, >0 = a gauche en allant vers +s), integree finement"""
    def __init__(s, kfun, s0=-600, s1=600, ds=.005):
        s.S = np.arange(s0, s1, ds); k = np.array([kfun(x) for x in s.S])
        s.K = k; th = np.concatenate([[0], np.cumsum((k[1:] + k[:-1])/2*ds)]); i0 = np.searchsorted(s.S, 0); th -= th[i0]
        s.TH = th; c, n = np.cos(th), np.sin(th)
        s.X = np.concatenate([[0], np.cumsum((c[1:] + c[:-1])/2*ds)]); s.Y = np.concatenate([[0], np.cumsum((n[1:] + n[:-1])/2*ds)])
    def P(s, x): return np.array((np.interp(x, s.S, s.X), np.interp(x, s.S, s.Y)))
    def avg(s, a, b):      # courbure moyenne sur [a, b] (abscisses), = variation de cap / longueur
        if abs(b - a) < 1e-9: return float(np.interp(a, s.S, s.K))
        return float((np.interp(b, s.S, s.TH) - np.interp(a, s.S, s.TH))/(b - a))

def poses(voie, head, CORPS='bog', DIR='ext'):
    """pour chaque vehicule : origine et axe (+x du modele) de la caisse, direction rapportee, et abscisse du milieu ; la tete avance vers +s"""
    out = []
    for v, m in zip(TRAIN, MIDS):
        sc = head - m; sg = -1 if v['rev'] else 1
        W = lambda p: voie.P(sc + sg*p)
        def chord(pa, pb):
            A, B = W(pa), W(pb); L = np.linalg.norm(B - A); u = (B - A)/L; return A + u*(-pa)*L/(pb - pa), u
        O, u = chord(*v['bog']) if CORPS == 'bog' else chord(-v['ext'], v['ext'])
        d = chord(-v['ext'], v['ext'])[1] if DIR == 'ext' else u
        out.append(dict(O=O, u=u, d=d, sc=sc, sg=sg))
    return out

def vraie_face(P, i, cote):
    """pose (x, y, a) dans le repere du soufflet i de la face d'about du voisin du cote cote (+1 : cote +x du soufflet)"""
    b = TRAIN[i]; nb = i - cote if not b['rev'] else i + cote
    v = TRAIN[nb]; Pb, Pn = P[i], P[nb]
    same = v['rev'] == b['rev']
    un = Pn['u'] if same else -Pn['u']      # axe du voisin oriente comme le +x du soufflet
    W = Pn['O'] + un*(-cote*v['wall'])      # sa face tournee vers le soufflet
    us = Pb['u']; ns = np.array((-us[1], us[0])); q = W - Pb['O']
    return np.array((q@us, q@ns, np.arctan2(un[1], un[0]) - np.arctan2(us[1], us[0]))), nb

# --- modele d'animation de build.py (copie de jend / fold_at, pour lire les plis que le jeu montre pour un temps d'animation)
def jend(k, e, c, G=GAP, bog=True):
    def arc(s): return np.array((s, 0.)) if abs(c) < 1e-9 else np.array((np.sin(c*s)/c, (1 - np.cos(c*s))/c))
    def frame(o, p):
        A, B = arc(o + p[0]), arc(o + p[-1]); u = (B - A)/np.linalg.norm(B - A); return A + u*(0 - p[0])*np.linalg.norm(B - A)/(p[-1] - p[0]), u
    sh = SHS.get(k, 0); L = L_[k]; ext = L/2 - GAP - sh if k == 'lead' else L/2 - GAP
    Os, us = frame(0, [-.25, .25] if bog else [-G, G])
    Oc, uc = frame(e*(G + ext), sorted(L/2 - d + sh for d in PIV[k]) if bog else [-ext, ext])
    P = Oc + uc*(-e*ext)
    nv = np.array((-us[1], us[0])); q = P - Os; a = np.arctan2(uc[1], uc[0]) - np.arctan2(us[1], us[0])
    return np.array((q@us, q@nv, a))

HF, HA = .095, .05
def fold_at(r, f, i, N, arch):      # copie de build.py
    if i in (0, N-1): return r if i == 0 else f
    hw = lambda k: TE if k in (0, N-1) else HA if (arch and k == N//2) else HF
    w = [hw(k)*(1 if k in (0, N-1) else 2) for k in range(N)]; pts = []
    for s in (1, -1):
        ed = lambda e: np.array((e[0] - s*WE*np.sin(e[2]), e[1] + s*WE*np.cos(e[2])))
        pa, pb = ed(r), ed(f); g = np.linalg.norm(pb - pa); play = (g - sum(w))/(N - 1)
        x = w[0] + i*play + sum(w[1:i]) + w[i]/2
        x = min(max(x, min(hw(i), g/2)), max(g - hw(i), g/2)); pts.append(pa + (pb - pa)*x/g)
    m = (pts[0] + pts[1])/2; d = pts[0] - pts[1]; return np.array((m[0], m[1], np.arctan2(-d[0], d[1])))
def ecarts(pred, vrai, cote):
    """ecart aux deux bords (y = +-WE) entre le pli d'extremite (pose pred) et la face (pose vrai) : (jeu le long de la normale de la face,
    > 0 = trou, < 0 = le pli entre dans la caisse ; glissement le long de la face) pour le bord gauche puis droit"""
    r = []
    for s in (1, -1):
        e = lambda p: np.array((p[0] - s*WE*np.sin(p[2]), p[1] + s*WE*np.cos(p[2])))
        d = e(vrai) - e(pred); n = cote*np.array((np.cos(vrai[2]), np.sin(vrai[2]))); t = np.array((-n[1], n[0]))
        r.append((d@n, d@t))
    return r

def lancer_script(script, lignes, etats=1, hasard=False):
    os.makedirs(os.path.join(HERE, 'resultats'), exist_ok=True)
    fi = os.path.join(HERE, 'resultats', 'trames.txt'); fo = os.path.join(HERE, 'resultats', 'sortie.txt')
    open(fi, 'w').write('\n'.join(lignes) + '\n')
    subprocess.run(['lua', os.path.join(HERE, 'harnais.lua'), script, fi, fo, str(etats)] + (['hasard'] if hasard else []), check=True, cwd=HERE)
    res = {}
    for l in open(fo):
        f = l.split(); t, pos = int(f[0]), int(f[1]); res[(t, pos)] = dict(x.split('=') for x in f[2:])
    return res
