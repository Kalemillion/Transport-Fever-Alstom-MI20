"""Schéma de conception du bogie moteur MI20 : photo annotée, élévation et plan (coordonnées du modèle).
python schema_bogie.py  ->  schema_conception.png (dans ce dossier)"""
import os, numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, Polygon
from PIL import Image
D = os.path.dirname(os.path.abspath(__file__))
# Photo 3 (profil, cabine à gauche) -> modèle. Règle horizontale : les deux centres d'essieu (x photo 441 et 765) = empattement du
# modèle 2,4 m ; règle verticale : rail (y photo 1180) -> 0, centre d'essieu (y 1115) -> 0,46 m. x du modèle vers la cabine = vers la gauche.
XC, SX, YR, SZ = 603, 324 / 2.4, 1180, 65 / .46
xp = lambda x: XC - x * SX
yp = lambda z: YR - z * SZ
f = lambda t: (1 - np.cos(np.pi * np.clip(t, 0, 1))) / 2
T = lambda a: .53 + .24 * f((a - .55) / .40)          # dessus du longeron, a = |x|
B = lambda a: np.interp(a, [0, .50, .56, .62, .69, .78, .90, 1.0, 1.62], [.23, .23, .245, .28, .37, .44, .56, .64, .64])      # dessous du longeron, mesuré colonne par colonne sur la photo
VIS, SUP = '#1a9850', '#e66101'                        # visible / supposé
PARTS = [  # n°, libellé, statut, position (x, z) dans le modèle pour la photo
    (1, 'Longeron : haut au-dessus des boîtes (z 0,64-0,77), col de cygne, partie basse profonde entre roues (z 0,23-0,53, dessous plat jusqu\'à |x| = 0,50 puis remontée raide)', VIS, [(0, .38), (-.75, .55)]),
    (2, "Boîte d'essieu ronde, capuchon noir au centre (déjà au modèle, gardée)", VIS, [(1.2, .46), (-1.2, .46)]),
    (3, "Bras de boîte d'essieu : palier à deux boulons sur le col de cygne", VIS, [(.92, .52), (-.88, .50)]),
    (4, "Ressort primaire hélicoïdal côté extérieur de la boîte (|x| ≈ 1,5) : vu à l'essieu arrière, supposé à l'avant", VIS, [(-1.55, .52)]),
    (5, 'Amortisseur primaire vertical gris (étiquette rouge), |x| ≈ 1,4', VIS, [(-1.47, .56), (1.64, .56)]),
    (6, "Montant d'extrémité gris clair (vu à l'arrière ; rôle supposé)", SUP, [(-1.73, .55)]),
    (7, "Ressort pneumatique posé sur le longeron, un par côté au centre : plaque claire visible (z ≈ 0,53-0,56), soufflet noir dans l'ombre (forme supposée, photo d'atelier)", SUP, [(.02, .56)]),
    (8, "Amortisseur secondaire vertical sur patte en U (x ≈ +0,38 côté photo ; côté opposé supposé en symétrie centrale)", VIS, [(.39, .60)]),
    (9, 'Tige de valve de nivellement, étiquette blanche (x ≈ -0,31)', VIS, [(-.31, .67)]),
    (10, 'Bossage rond sur la partie basse (rôle inconnu)', VIS, [(-.07, .41)]),
    (11, 'Plaque CAF', VIS, [(.17, .33)]),
    (12, 'Toiles de roues beiges/jaunes (disques de frein sur toile)', VIS, [(1.20, .21), (-1.24, .21)]),
    (13, 'Moteurs de traction et réducteurs, à l\'intérieur : cachés, gardés du modèle actuel', SUP, []),
    (14, 'Traverses du châssis en H : cachées, supposées', SUP, []),
]
fig = plt.figure(figsize=(17, 24))
# --- A : photo annotée --------------------------------------------------------------------------------------------------------
ax = fig.add_axes([.03, .69, .94, .28])
im = Image.open(os.path.join(D, 'photo_profil.jpg')).crop((330, 1030, 905, 1192))
ax.imshow(im, extent=(330, 905, 1192, 1030))
for n, _, c, pts in PARTS:
    for x, z in pts:
        ax.add_patch(Circle((xp(x), yp(z)), 6.5, fc=c, ec='white', lw=1.2, alpha=.92)); ax.text(xp(x), yp(z), str(n), color='white', ha='center', va='center', fontsize=9, weight='bold')
for x in (1.2, -1.2): ax.plot([xp(x)] * 2, [1030, 1192], ':', c='white', lw=.8)
ax.set_xlim(330, 905); ax.set_ylim(1192, 1030); ax.set_xticks([]); ax.set_yticks([])
ax.set_title("A — Photo 3 (vue de profil, côté visible de la rame), zoom sur le bogie moteur avant de la voiture de tête.\n"
             "Cabine à GAUCHE. Pointillés blancs : centres d'essieu. Vert = visible sur la photo ; orange = en partie caché ou interprété.", fontsize=11, loc='left')
# --- B : élévation ------------------------------------------------------------------------------------------------------------
ax = fig.add_axes([.06, .38, .9, .28])
a = np.linspace(0, 1.62, 60); xs = np.r_[-a[::-1], a[1:]]
ax.fill(np.r_[xs, xs[::-1]], np.r_[B(abs(xs)), T(abs(xs[::-1]))], fc='#4a4e55', ec='k', lw=1.2, label='longeron proposé (1)')
old = [(-1.62, .66), (-.85, .66), (-.6, .46), (.6, .46), (.85, .66), (1.62, .66), (1.62, .84), (.85, .84), (.6, .70), (-.6, .70), (-.85, .84), (-1.62, .84)]
ax.add_patch(Polygon(old, closed=True, fill=False, ls='--', ec='#888', lw=1.6, label='longeron actuel (identique au bogie porteur)'))
for e in (-1, 1):
    ax.add_patch(Circle((e * 1.2, .46), .46, fill=False, ec='#333', lw=1.2)); ax.add_patch(Circle((e * 1.2, .46), .40, fc='#cdbf8a', ec='none', alpha=.8)); ax.add_patch(Circle((e * 1.2, .46), .22, fc='#3a3a3a', ec='none'))
    ax.add_patch(Circle((e * 1.2, .46), .17, fc='#6a6e75', ec='k', lw=.8)); ax.add_patch(Circle((e * 1.2, .46), .055, fc='k'))
    ax.add_patch(Rectangle((e * .9 - .1, .44), .2, .18, fc='#6a6e75', ec='k', lw=.8))
    for k in range(7): ax.add_patch(Rectangle((e * 1.5 - .085, .38 + k * .037), .17, .022, fc='#2b2b2b', ec='none'))
    ax.add_patch(Rectangle((e * 1.4 - .04, .34), .08, .26, fc='#6a6e75', ec='k', lw=.8)); ax.add_patch(Rectangle((e * 1.4 - .025, .60), .05, .12, fc='#9a9ea3', ec='k', lw=.6))
    ax.add_patch(Rectangle((e * 1.605 - .035, .36), .07, .30, fc='#9a9ea3', ec='k', lw=.8))
ax.add_patch(Polygon([(-.26, .56), (.26, .56), (.30, .61), (.31, .70), (.30, .80), (.27, .87), (-.27, .87), (-.30, .80), (-.31, .70), (-.30, .61)], fc='#111', ec=SUP, lw=1.5, ls='--'))
ax.add_patch(Rectangle((-.30, .53), .60, .03, fc='#c8cacc', ec='k', lw=.6)); ax.add_patch(Rectangle((-.29, .87), .58, .07, fc='#6a6e75', ec='k', lw=.6))
ax.add_patch(Rectangle((.38 - .045, .52), .09, .44, fc='#6a6e75', ec='k', lw=.8)); ax.add_patch(Rectangle((.30, .46), .16, .06, fc='#6a6e75', ec='k', lw=.8))
ax.plot([-.31, -.31], [.53, .96], c='#bbb', lw=2); ax.add_patch(Rectangle((-.33, .72), .04, .06, fc='white', ec='k', lw=.5))
ax.add_patch(Circle((-.07, .40), .065, fc='#6a6e75', ec='k', lw=.8)); ax.add_patch(Rectangle((.02, .28), .21, .09, fc='white', ec='k', lw=.6))
ax.axhline(0, c='k', lw=2); ax.axhline(.97, c='#999', lw=1, ls=':'); ax.text(1.95, .985, 'dessous de caisse ≈ 0,97 (supposé)', fontsize=8, color='#666')
ax.plot(0, .58, 'r+', ms=14, mew=2); ax.annotate('voyants rangés dans le ressort\n(0, ±0,97, 0,58)', (0, .58), (.95, .86), color='r', fontsize=8, ha='center', arrowprops=dict(arrowstyle='->', color='r', lw=.8))
for n, _, c, pts in PARTS:
    for x, z in pts[:1]:
        if n in (6,): continue
        ax.add_patch(Circle((x, z + (.0 if n != 12 else .02)), .045, fc=c, ec='white', lw=1, zorder=5)); ax.text(x, z + (.0 if n != 12 else .02), str(n), color='white', ha='center', va='center', fontsize=8, weight='bold', zorder=6)
ax.set_xlim(2.0, -2.0); ax.set_ylim(-.05, 1.1); ax.set_aspect('equal'); ax.grid(alpha=.25); ax.legend(loc='upper left', fontsize=9)
ax.set_xlabel("x (m) : axe longitudinal du bogie, +x vers la cabine = vers la GAUCHE (comme sur la photo)"); ax.set_ylabel('z (m) au-dessus du rail')
ax.set_title("B — Élévation, vue depuis le côté +y (extérieur, même côté que la photo), repère du bogie : origine au centre, z = 0 au rail.\n"
             "Gris pointillé : longeron actuel. Trait orange pointillé : forme supposée.", fontsize=11, loc='left')
# --- C : plan -----------------------------------------------------------------------------------------------------------------
ax = fig.add_axes([.06, .05, .42, .3])
for s in (-1, 1):
    ax.add_patch(Rectangle((-1.62, min(s * .88, s * 1.06)), 3.24, .18, fc='#4a4e55', ec='k'))
    ax.add_patch(Circle((0, s * .97), .29, fc='#111', ec=SUP, ls='--', lw=1.4, alpha=.85))
    for e in (-1, 1):
        ax.add_patch(Rectangle((e * 1.2 - .46, min(s * .68, s * .80)), .92, .12, fc='#cdbf8a', ec='k'))
        ax.add_patch(Rectangle((e * 1.2 - .17, min(s * .84, s * 1.16)), .34, .32, fc='#6a6e75', ec='k'))
        ax.add_patch(Circle((e * 1.5, s * .97), .085, fc='#2b2b2b', ec='k'))
for e in (-1, 1):
    ax.plot([e * 1.2] * 2, [-.8, .8], c='k', lw=3)
    ax.add_patch(Rectangle((min(e * .45, e * .95), -.52), .5, 1.02, fc='none', ec=SUP, ls='--', lw=1.5, hatch='//'))
    ax.add_patch(Rectangle((min(e * .8, e * 1.3), .36), .5, .2, fc='none', ec=SUP, ls='--', lw=1.5))
    ax.add_patch(Rectangle((min(e * 1.55, e * 1.62), -.9), .07, 1.8, fc='#4a4e55', ec='k'))
for x0 in (-.30, .14): ax.add_patch(Rectangle((x0, -.9), .16, 1.8, fc='none', ec=SUP, ls='--', lw=1.5))
ax.text(.70, 0, '13', color=SUP, ha='center', fontsize=12, weight='bold'); ax.text(0, -.6, '14', color=SUP, ha='center', fontsize=12, weight='bold')
ax.set_xlim(2.0, -2.0); ax.set_ylim(1.45, -1.45); ax.set_aspect('equal'); ax.grid(alpha=.25)
ax.set_xlabel('x (m), +x vers la cabine = vers la GAUCHE'); ax.set_ylabel('y (m), +y (côté photo) vers le BAS')
ax.set_title('C — Plan, vu de dessus (z vers le lecteur).\nOrange pointillé : pièces cachées, supposées.', fontsize=11, loc='left')
ax = fig.add_axes([.52, .05, .46, .3]); ax.axis('off')
y = 1.0
for n, t, c, _ in PARTS:
    ax.add_patch(Circle((.02, y - .012), .012, fc=c, ec='none', transform=ax.transAxes)); ax.text(.02, y - .012, str(n), color='white', ha='center', va='center', fontsize=7, weight='bold', transform=ax.transAxes)
    import textwrap
    w = textwrap.wrap(t, 70); ax.text(.05, y, '\n'.join(w), va='top', fontsize=9, transform=ax.transAxes); y -= .028 * len(w) + .018
ax.text(0, y - .01, "Retirés du bogie moteur (absents des photos) : amortisseur horizontal blanc le long du longeron,\nressorts clairs à l'intérieur des boîtes (|x| = 0,8), ressort noir unique au centre.\n"
        "Non reproduits (ambigus ou propres à la caisse / à un seul bout) : cadre rectangulaire et boîtier bas\ndevant la roue côté cabine, attelage et sa bielle diagonale.", va='top', fontsize=9, transform=ax.transAxes, color='#444')
fig.savefig(os.path.join(D, 'schema_conception.png'), dpi=90)
