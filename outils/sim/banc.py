"""Banc de mesure hors jeu : fait rouler la rame sur des voies types et mesure les plis d'extremite du script contre la verite (verite.py).
python banc.py <script.lua> [CORPS=bog|ext] [DIR=ext|corps] [ETATS=1] [ORDRE=hasard|liste] [SENS_TRAJET=+1|-1] [LISTE=normale|inversee] [SC=nom,...]
Ce n'est pas une mesure en jeu : les hypotheses de placement (CORPS, DIR) et de comportement des etats Lua sont celles du banc."""
import sys, os, random, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import verite as V
A = dict(a.split('=') for a in sys.argv[2:]); SCRIPT = sys.argv[1]
CORPS, DIR = A.get('CORPS', 'bog'), A.get('DIR', 'ext'); ETATS = int(A.get('ETATS', 1)); ORDRE = A.get('ORDRE', 'hasard')
TRAJET = int(A.get('SENS_TRAJET', 1)); LISTE = A.get('LISTE', 'normale'); MODELE = A.get('MODELE', 'plis1d')
k0 = 1/55
SCEN = {      # nom : (courbure k(s), tete de depart, tete d'arrivee) ; la rame fait 208 m
    'gauche':   (lambda s: k0, 0, 15),
    'droite':   (lambda s: -k0, 0, 15),
    'entree_g': (lambda s: k0 if s >= 0 else 0, -2, 225),
    'entree_d': (lambda s: -k0 if s >= 0 else 0, -2, 225),
    'clotho_g': (lambda s: k0*min(1, max(0, s/30)), -2, 250),
    'sortie_g': (lambda s: k0 if s < 0 else 0, -2, 225),
    'S':        (lambda s: (k0 if s < 60 else -k0) if s >= 0 else 0, -2, 290),
    'droit':    (lambda s: 0, 0, 10),
}
if 'SC' in A: SCEN = {k: SCEN[k] for k in A['SC'].split(',')}
crev = list(V.CREV)
if LISTE == 'inversee': crev = [1 - x for x in crev[::-1]]      # le jeu renumerote la liste depuis l'autre bout (hypothese a tester)
V.config(crev)
N = len(V.TRAIN); random.seed(5)
SOUF = [i for i, v in enumerate(V.TRAIN) if v['k'] in V.SG]
def main():
    tot = {}
    for nom, (kf, h0, h1) in SCEN.items():
        voie = V.Voie(kf); dt, vit = int(A.get('DT', 33)), 15.0      # DT : temps de jeu entre deux images (33 ms a x1 et 30 i/s, 133 ms a x4)
        # SENS_TRAJET=-1 : la rame recule (tete vers -s) ; le jeu donne alors landVehicle.reversed inverse (hypothese du script, a tester)
        heads = np.arange(h0, h1, vit*dt/1000) if TRAJET > 0 else np.arange(h1, h0, -vit*dt/1000)
        rev = [bool(x) != (TRAJET < 0) for x in crev]
        L = ['C ' + ' '.join(map(str, crev)), 'R ' + ' '.join('1' if r else '0' for r in rev)]
        if A.get('API', '1') == '1':      # l'API de voie du jeu, simulee avec la convention mesuree (harnais.lua)
            s0 = min(h0, h1) - 260; gs = np.arange(s0, max(h0, h1) + 40, .1)
            L.insert(0, 'K %.3f %.3f ' % (s0, .1) + ' '.join('%.7f' % x for x in np.interp(gs, voie.S, voie.TH)))
        P_ = {}
        for j, h in enumerate(heads):
            t = 1000000 + j*dt; P = V.poses(voie, h, CORPS, DIR); P_[t] = P
            order = list(range(N)); random.shuffle(order) if ORDRE == 'hasard' else None
            for i in order:
                d = P[i]['d']; head_dir = d*(-1 if V.TRAIN[i]['rev'] else 1); vv = head_dir*vit*TRAJET
                extra = ''
                if MODELE != 'plis1d': extra = ' ' + ' '.join('%.4f %.4f %.9f' % (f, b, x) for f, b, x in api_tab(voie, P[i], i))
                if A.get('API', '1') == '1' and MODELE == 'plis1d': extra = ' %.4f %d' % (P[i]['sc'], TRAJET)
                L.append('V %d %d %.9f %.9f %.6f %.6f%s' % (t, i, d[0], d[1], vv[0], vv[1], extra))
            L.append('F')
        R = V.lancer_script(SCRIPT, L, ETATS, ORDRE == 'hasard')
        st = {}
        for (t, i), em in R.items():
            if i not in SOUF: continue
            k = V.TRAIN[i]['k']; tag = (k, 'ret' if V.TRAIN[i]['rev'] else 'nor')
            vr, _ = V.vraie_face(P_[t], i, -1); va, _ = V.vraie_face(P_[t], i, 1)
            els = lire_elements(em, i)
            if els is None: st.setdefault(('absent', k), []).append(1); continue
            for cote, pred, vrai in ((1, els[-1], va), (-1, els[0], vr)):
                for (jeu, gl) in V.ecarts(pred, vrai, cote):
                    if abs(jeu) > float(A.get('SEUIL', 9)): print('   pire', nom, 't', t - 1000000, 'pos', i, k, tag[1], 'cote', cote, 'jeu %.3f' % jeu, 'angle vrai %.4f montre %.4f' % (vrai[2], pred[2]), 'src', em.get('src'))
                    st.setdefault(tag, []).append(abs(jeu)); tot.setdefault(nom, []).append(abs(jeu)); GL.setdefault(nom, []).append(abs(gl)); BJ.append((t - 1000000, abs(jeu), abs(gl)))
            # plis du milieu : ecart a leur place ideale entre les VRAIES faces (fold_at de build.py), ordre le long de chaque bord, rien au-dela des faces
            NE = V.NPd[k]
            for j in range(1, NE - 1):
                ide = V.fold_at(vr, va, j, NE, k == "souf")
                for s_ in (1, -1):
                    e = lambda p: np.array((p[0] - s_*V.WE*np.sin(p[2]), p[1] + s_*V.WE*np.cos(p[2])))
                    MIL.setdefault(nom, []).append(np.linalg.norm(e(els[j]) - e(ide))); BM.append((t - 1000000, MIL[nom][-1]))
            for s_ in (1, -1):
                e = lambda p: np.array((p[0] - s_*V.WE*np.sin(p[2]), p[1] + s_*V.WE*np.cos(p[2])))
                pts = [e(p) for p in els]; ua = pts[-1] - pts[0]; ua /= np.linalg.norm(ua)
                xs = [q @ ua for q in pts]
                if any(xs[j + 1] < xs[j] - .02 for j in range(NE - 1)): ORD.setdefault(nom, []).append((t, i, s_))
                for j in range(1, NE - 1):      # un pli du milieu ne passe pas une face : cote interieur de chaque face
                    for cote, vrai in ((1, va), (-1, vr)):
                        n_ = cote*np.array((np.cos(vrai[2]), np.sin(vrai[2]))); w = e(vrai)
                        if (w - pts[j]) @ n_ < -.02: PEN.setdefault(nom, []).append((t, i, j, s_))
        print('%-9s' % nom, '  '.join('%s/%s max %.3f p95 %.3f' % (k[0], k[1], max(v), np.percentile(v, 95)) if k[0] != 'absent' else 'ABSENT %s x%d' % (k[1], len(v)) for k, v in sorted(st.items())))
    for nom in tot: print('%-9s plis d extremite : glissement le long de la face max %.3f m p95 %.3f m' % (nom, max(GL[nom]), np.percentile(GL[nom], 95)))
    for nom in tot: print('%-9s plis du milieu : ecart a leur place ideale max %.3f m p95 %.3f m ; ordre casse %d ; pli au-dela d une face %d' % (nom, max(MIL.get(nom, [0])), np.percentile(MIL.get(nom, [0]), 95), len(ORD.get(nom, [])), len(PEN.get(nom, []))))
    J, M_ = np.array(BJ), np.array(BM); h = J[:, 0] >= 500; hm = M_[:, 0] >= 500
    f = lambda x: 'max %.3f p95 %.3f p99 %.3f' % (x.max(), np.percentile(x, 95), np.percentile(x, 99))
    print('BILAN hors demarrage (t >= 500 ms) | bouts, jeu : %s | bouts, glissement : %s | milieu, ecart : %s | ordre casse %d | pli au-dela d une face %d' % (f(J[h, 1]), f(J[h, 2]), f(M_[hm, 1]), sum(len(v) for v in ORD.values()), sum(1 for v in PEN.values() for x in v if x[0] - 1000000 >= 500)))
    print('BILAN demarrage (t < 500 ms, etats sans voisins vus) | bouts, jeu max %.3f, glissement max %.3f' % (J[~h, 1].max(), J[~h, 2].max()))
    a = np.concatenate([np.array(v) for v in tot.values()])
    print('TOUT : jeu max %.3f m, p95 %.3f m, p99 %.3f m, > 5 cm %.2f %%, > 10 cm %.2f %% (%d mesures)' % (a.max(), np.percentile(a, 95), np.percentile(a, 99), 100*(a > .05).mean(), 100*(a > .10).mean(), len(a)))
MIL, ORD, PEN, GL = {}, {}, {}, {}
BJ, BM = [], []
BUILD = A.get('BUILD', os.path.join(os.environ.get('TEMP', ''), 'claude', 's', '485438444963', 'scratchpad', 'build', 'mi20_rer_b', 'content', 'vehicle', 'train', 'mi20'))
_ANI = {}
def ani(nom):      # matrices 2D (3x3) d'un fichier .ani exporte par build.py, une par cle (temps 0, 50, ... 2000 ms)
    if nom not in _ANI:
        import re
        t = open(os.path.join(BUILD, 'ani', nom + '.ani')).read()
        M = []
        for z in re.findall(r'\{ ((?:[-\d.e]+, ){15}1),', t):
            v = list(map(float, z.split(',')))
            M.append(np.array(((v[0], v[4], v[12]), (v[1], v[5], v[13]), (0, 0, 1.))))
        _ANI[nom] = M
    return _ANI[nom]
def a_temps(M, tm):      # interpolation lineaire entre les cles (hypothese sur le jeu : il interpole les matrices)
    q = min(max(tm/50, 0), 40); q0 = min(int(q), 39); u = q - q0; return M[q0]*(1 - u) + M[q0 + 1]*u
def pose_de(M): return np.array((M[0, 2], M[1, 2], np.arctan2(M[1, 0], M[0, 0])))
def lire_elements(em, i):
    """poses (x, y, a) de tous les elements du soufflet i, dans son repere, telles que le jeu les montrerait d'apres les etats emis"""
    k = V.TRAIN[i]['k']; f, r = V.PAIR[k]; N = V.NPd[k]
    if 'pli_m' in em:      # modele a quatre etats : bouts sur leur propre bout, milieu = groupe (moyenne) contenant le maillage (demi-difference)
        g = lambda nm: float(em[nm])
        out = []
        for j in range(N):
            if j == 0: M = a_temps(ani(f'{k}_0_ar'), g('pli_ar'))
            elif j == N - 1: M = a_temps(ani(f'{k}_{j}_av'), g('pli_av'))
            else: M = a_temps(ani(f'{k}_{j}_m'), g('pli_m')) @ a_temps(ani(f'{k}_{j}_d'), g('pli_d'))
            out.append(pose_de(M))
        return out
    if 'pli_1' in em:      # ancien modele : 21 creneaux d'une courbure melangee (recalcule par fold_at, comme l'ancien build.py)
        out = []
        for j in range(N):
            sl = round(j/(N - 1)*20) + 1; c = V.KM*(float(em['pli_%d' % sl])/1000 - 1); c = max(-V.KM, min(V.KM, c))
            out.append(V.fold_at(V.jend(r, -1, c, V.SG[k]), V.jend(f, 1, c, V.SG[k]), j, N, k == 'souf'))
        return out
    return None
def api_tab(voie, Pi, i):
    return []
if __name__ == '__main__': main()
