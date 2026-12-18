# Soufflets d'intercirculation du MI20 — conception

*Français · [English](conception_soufflets.en.md)*

17/12/2026. Ce document remplace l'ancienne note de passation (supprimée le 17/12).

Chaque affirmation porte l'une de ces trois marques :

- **[mesuré]** : chiffre obtenu par un outil du dépôt, avec la commande pour le refaire.
- **[vu en jeu]** : capture d'écran du jeu.
- **[hypothèse]** : non prouvé. Chaque hypothèse est suivie d'une expérience qui la tranche (§7).

Rien ici n'a été vérifié en jeu avec la nouvelle version : elle n'est pas installée.

---

## 1. Repères

Conventions utilisées dans tout le document :

| Repère | Définition |
|---|---|
| Repère d'un modèle (.mdl) | +x vers l'avant du modèle, +y vers sa gauche, +z vers le haut. Angles comptés dans le sens trigonométrique vu de dessus (+z vers l'œil). |
| Position dans la liste | `positionInCarriageList`, de 0 (tête de la liste) à 25. Une rame double = 2 × 13 véhicules. |
| Véhicule retourné | `carriagesReversed[pos+1]` vrai. Son +x pointe vers la **queue** de la liste. Mesuré dans le log : `outils/sim/resultats/crev4.txt` = `0 0 0 0 0 1 0 0 0 1 1 1 1` (×2). Cela correspond à `forward=0` dans `order` (build.py:430). |
| Sens de marche | `landVehicle.reversed` : vrai quand le véhicule roule vers son −x. Le sens du trajet est ce drapeau combiné avec `carriagesReversed`. |
| Cap | `vehicle.direction` donne l'axe +x du véhicule dans le monde. La lecture « corde des extrémités de l'extent » vient d'un ajustement d'une session précédente : écart rms 0,1° contre 0,6° pour la corde des fakeBogies. Elle reste une [hypothèse H2]. |
| Courbure envoyée | `c > 0` : la voie tourne vers la gauche (+y) du soufflet en allant vers son +x. Bornée à ±KM, KM = 1/40 m⁻¹ (R 40 m). |
| Temps d'animation | `t = 1000·(c/KM + 1)` ms, de 0 à 2000. L'image clé q (0…40) est à `50·q` ms, pour `c = KM·(q/20 − 1)`. |

## 2. Ordre réel des véhicules

Vue : de dessus, +x du monde vers la droite. La tête de liste (pos 0) est à droite. Une flèche `>` ou `<` donne le sens du +x de chaque modèle. La rame va vers la droite quand `reversed` est faux pour les véhicules non retournés.

```
 queue de liste                                                                                     tête de liste
 pos:  12      11     10     9      8      7      6       5      4      3      2      1      0
      lead7<  souf<  dbl6<  souf2< sht5>  souf3> dblm>  souf3<  sht>  souf2>  dbl>   souf>  lead>
      (ret.)  (ret.) (ret.) (ret.)               (non ret.)(ret.)
       \_________ soufflet long BM (souf) entre lead et dbl : pos 1 et 11 ______________________/
       soufflets courts : souf2 (dbl-sht, pos 3 et 9), souf3 (sht/dblm, pos 5 et 7)
 La 2e unité (pos 13 à 25) répète ce schéma derrière la pos 12.
```

Chaque soufflet est un véhicule à part entière. Il a :

- un extent de ±SG (0,49 m pour le long, 0,25 m pour les courts) ;
- deux fakeBogies à ±0,25 m (build.py:407) ;
- aucune liaison physique avec ses voisins. Il ne « tient » aux voitures que parce que le jeu les place bout à bout le long de la voie.

**Voisin côté +x d'un soufflet.** C'est `pos−1` pour un soufflet non retourné, et `pos+1` pour un soufflet retourné. Ce choix est fait dans le script, à la ligne `fq, rq` (mi20_afficheur.script.lua:194). Le banc le vérifie de façon indépendante : `vraie_face` dans outils/sim/verite.py dérive le voisin de l'ordre et de `rev`.

## 3. Une articulation

Vue : de dessus, en courbe à gauche. +x du soufflet vers la droite, +y vers le haut. Les cotes sont en mètres, le long de la voie.

```
        voiture côté −x du soufflet (dbl)        soufflet (souf)          voiture côté +x (lead)
   ──────────────────────────────────┐  ┌─┬─┬─┬─┬─╥─┬─┬─┬─┬─┐  ┌──────────────────────────────────
      pivot P2   (fakeBogies,        │  │ │ │ │ │ ║ │ │ │ │ │  │        (fakeBogies,     pivot P1
        ●         sur la voie)       │  │ │ │ │ │ ║ │ │ │ │ │  │         sur la voie)      ●
   ──────────────────────────────────┘  └─┴─┴─┴─┴─╨─┴─┴─┴─┴─┘  └──────────────────────────────────
                                face   pli0      arche     pli10   face
                                d'about (bout_1)  (cadre)  (bout_e) d'about
                      ◄── 0,33 (GAP) ──►◄── ±SG = ±0,49 ──►◄── 0,33 ──►
    porte-à-faux après le dernier pivot : lead 2,37 m (PIV de specs.py) ; dbl, sht, dblm voir PIV
```

**Points d'attache attendus.** Ce sont les contrats de la géométrie :

- **pli0** (`souf_bout_1`) est collé à la face d'about de la voiture côté −x. Son bord ne doit ni s'écarter de la face (trou) ni la traverser. **pli N−1** (`souf_bout_e`) fait de même avec la voiture côté +x.
- Les plis du milieu et l'arche se répartissent entre ces deux bouts dans l'ordre, chacun avec son épaisseur (`fold_at` dans build.py). Le résultat est un accordéon, jamais un éventail.
- Le soufflet long a 11 éléments : 2 × 5 plis et une arche centrale. Les courts en ont 5. Ces nombres ne changent pas.

**Placement des caisses.** Dans le jeu, une voiture se cale **sur ses fakeBogies** posés sur la voie ([hypothèse H1], appuyée par img_7, §7). Son extrémité déborde donc vers l'extérieur de la courbe. En S, les deux faces d'un soufflet sont décalées en travers de 0,5 m au point d'inflexion (calcul ci-dessous).

**Ce que le script reçoit.** Pour chaque véhicule, il ne reçoit que son cap. Il ne reçoit ni sa position ni celle de ses voisins. Le soufflet apprend le cap de ses voisins par une table partagée dans l'état Lua (DIRS). Cette table n'est remplie que pour les véhicules que le jeu a déjà appelés dans **ce** même état Lua. Le log en montre une dizaine par rame.

## 4. De l'angle à l'animation

Vue : de dessus. Angles en radians, sens trigonométrique.

```
 cap du voisin +x (a_av)  ─┐
                           ├─ wrap(a_av − θ) / K_av ──► c_av ∈ [−KM, KM]
 cap du soufflet (θ)  ─────┤
                           ├─ wrap(a_ar − θ) / K_ar ──► c_ar ∈ [−KM, KM]
 cap du voisin −x (a_ar)  ─┘
     K : angle par unité de courbure sur un arc de rayon constant, tiré du placement modélisé (table [K] générée par build.py)

 états d'animation envoyés (temps = 1000·(c/KM+1)) :
     pli_ar = c_ar         → pli0 (bout −x)            : nœud unique
     pli_av = c_av         → pli N−1 (bout +x)          : nœud unique
     pli_m  = (c_av+c_ar)/2 ┐ plis du milieu et arche : groupe animé par pli_m,
     pli_d  = (c_av−c_ar)/2 ┘                           maillage enfant animé par pli_d
```

**Pose exacte.** Notons F(c_av, c_ar) la pose que `fold_at` donne à un élément quand chaque voiture est posée comme sur un arc de courbure c_av ou c_ar. Les animations sont des images clés à une seule entrée, donc le jeu ne peut pas lire F directement. On la décompose ainsi :

- **Bouts** : pli0 = F(0, c_ar) et pli N−1 = F(c_av, 0). C'est exact, car un bout ne dépend que de sa voiture.
- **Milieu** : F(m, m) · F(0,0)⁻¹ · F(d, −d), avec m = (c_av+c_ar)/2 et d = (c_av−c_ar)/2. C'est exact en courbe établie (d = 0) et à l'inflexion d'un S (m = 0). L'erreur est maximale quand un bout est droit et l'autre courbé : 1,5 cm (souf), 2,1 cm (souf2), 3,0 cm (souf3) au bord, à |c| = KM, d'après `python outils/sim/decomp.py` [mesuré].

**Décompositions écartées** [mesuré, même grille ±KM, erreur au bord] :

| Décomposition | Courbe établie | Un bout droit | S | Pire |
|---|---|---|---|---|
| A(c_ar)·B(c_av) (essayée en premier) | 3,4 cm | 0 | 2,6 cm | 3,4 cm (souf), 4,0 cm (souf3) |
| A(c,c)-exacte côté avant ou arrière | 0 | 3,4–4,0 cm | 5,9–6,3 cm | 6,3 cm |
| **moyenne/différence (retenue)** | **0** | **1,5–3,0 cm** | **0** | **3,0 cm** |
| ancien modèle (1 courbure mélangée, 21 créneaux) | ≈0 | — | ne sait pas représenter deux bouts différents | 26 cm en S au banc |

## 5. Invariants et mesures

Toutes les mesures viennent du banc hors jeu : `cd sim && python banc.py <script> [options]`.

Le banc fonctionne ainsi :

- Il exécute **le vrai script Lua** par `harnais.lua`, appel par appel, dans un ordre aléatoire, avec 1 ou 10 états Lua.
- Il lit **les vraies .ani exportées** par build.py et compose groupe × enfant comme dans le .mdl.
- Il compare le résultat aux faces d'about « vraies » de `verite.py` : voitures posées sur leurs fakeBogies le long d'une voie intégrée.

Scénarios : R 55 m à 15 m/s, courbe à gauche, courbe à droite, entrée G/D, clothoïde, sortie, S, droit.

Les chiffres ci-dessous excluent les 500 premières ms, où un état Lua démarre sans connaître aucun voisin. Ce cas est traité à part en limite L1.

| Invariant | Ancien (installé, SENS=−1) | Nouveau |
|---|---|---|
| 5 plis par soufflet, bouts compris (11 pour le BM, arche comprise) | oui | oui (structure .mdl inchangée, vérifiée) |
| Plis dans l'ordre (pas d'éventail ni de pli inversé) | 0 rupture | 0 rupture |
| Aucun pli au-delà d'une face | 47 531 cas | **0** |
| Bout contre sa face : jeu normal à la face (trou > 0, pénétration < 0), max / p95 | 0,58 m / 0,48 m | **0,053 m / 0,015 m** |
| Bout contre sa face : glissement le long de la face, max / p95 | 0,74 m / 0,58 m | **0,10 m / 0,016 m** |
| Plis du milieu : écart à leur place idéale, max / p95 | 0,73 m / 0,65 m | **0,09 m / 0,016 m** |
| Sens de trajet inversé (`SENS_TRAJET=-1`), jeu / glissement / milieu, max | identique | 0,053 / 0,099 / 0,088 m |
| Liste parcourue à l'envers (`LISTE=inversee`) | identique | identique au cas de base |
| 10 états Lua, appels aléatoires (`ETATS=10`), p95 / p99 / max du jeu | 0,46 / 0,56 / 0,68 m | 0,007 / 0,034 / 0,46 m |
| Hypothèse de cap `DIR=corps` (cap = corde des fakeBogies) | — | jeu max 0,043, glissement max 0,13 m |

Lecture :

- Le cas de base contient les deux types de soufflets, les véhicules retournés, les courbes à gauche et à droite, l'entrée, la sortie et le S.
- Les pires cas restants sont tous en S ou en entrée. Il y en a deux sortes, détaillées en §8 :
  - les limites d'un modèle qui ne connaît que des angles (L2) ;
  - les états Lua qui ne voient pas encore un voisin (L1).

## 6. Diagnostic

### 6.1 « Tous les soufflets se courbent dans le mauvais sens »

**[mesuré]** La version installée multiplie la courbure par `SENS = −1`. Au banc, cette version donne en courbe établie un écart de 0,56 m au bout du soufflet long, et de 0,31 à 0,37 m aux courts. Le signe opposé donne 0,015 m. Le défaut est le même dans tous les scénarios, dans les deux sens de marche, pour les véhicules retournés ou non. C'est bien le symptôme « tous ».

**[hypothèse, appuyée]** Une session précédente avait choisi SENS = −1 sur la foi de captures. Ces captures montraient en fait un autre défaut : celui de la §6.2. Dans img_7 (16/12 21:22, prise avec SENS = +1), les plis de bout sont parallèles à leurs faces. Ce sont les plis du milieu qui sont de travers.

### 6.2 « Certains se détachent au début d'un virage »

Deux causes s'additionnent.

1. **[mesuré]** L'ancien modèle n'avait **qu'une seule courbure** pour tout le soufflet : un mélange u² des deux bouts, réparti sur 21 créneaux. Il ne peut donc pas montrer un bout droit et l'autre courbé. Or c'est exactement la situation en entrée de courbe et dans un S.
   - Au banc, le milieu s'écarte de sa place de 13 cm en entrée et de 26 cm en S, même avec le bon signe.
   - Vu en jeu (img_1, img_7) : le bloc de plis reste au milieu ou de travers, décollé des deux voitures.
2. **[mesuré]** Un état Lua peut être appelé pour un soufflet avant d'avoir vu ses voisins. Le cap du voisin est alors deviné ou périmé. Au banc avec 10 états :
   - 0,49 % des mesures dépassent 5 cm ;
   - en S et en entrée, les pires cas atteignent 0,46 m pendant une fraction de seconde.

### 6.3 Causes examinées et écartées

| Cause | Verdict |
|---|---|
| Ordre des véhicules, voisin ±x | Correct. Le banc dérive le voisin indépendamment du script, et les deux concordent. |
| Véhicules retournés (pos 5, 9 à 12) | Correct. Retournés et non retournés donnent les mêmes écarts au banc. |
| Sens de marche | Correct. `SENS_TRAJET=-1` donne les mêmes résultats. |
| Définition des véhicules soufflets (extent ±SG, fakeBogies ±0,25) | Cohérente avec la géométrie (GAP 0,33 + SG). Aucune modification nécessaire. |
| Pivots / fakeBogies des voitures | Ils fixent **où** sont les faces. Le modèle de build.py suppose les caisses posées sur leurs fakeBogies (H1). Avec l'autre hypothèse, le jeu normal ne change que de 3 cm, mais le glissement latéral passe à 0,34 m. H1 est donc décisive pour le glissement, voir §7. |

## 7. Hypothèses et expériences

| # | Hypothèse | Appui actuel | Expérience qui la tranche |
|---|---|---|---|
| H1 | En jeu, une caisse est posée sur ses fakeBogies : ses bouts débordent de la voie en courbe. | img_7 (S, soufflet long) : faces d'about parallèles, décalées en travers d'environ 0,6 à 0,7 m (mesuré sur l'image, largeur de caisse prise comme échelle). H1 prédit environ 0,5 m à l'inflexion, l'autre hypothèse environ 0 m. | Courbe de R 55 m constante, pause, caméra au zénith au-dessus de la tête de rame. Mesurer de combien la face arrière du lead sort de l'axe de la voie. H1 prédit 0,33 m vers l'extérieur (calcul verite.py), l'autre hypothèse 0. |
| H2 | `vehicle.direction` est la corde de l'extent. | Ajustement d'une session précédente sur le log : rms 0,1° contre 0,6°. | Rejouer `stdout.txt` avec `outils/sim/banc.py ... DIR=corps`. Les deux sont au banc ; l'écart entre elles reste sous 4 cm de jeu. Expérience décisive : log `[MI20 mesure]` sur une courbe constante, puis comparer les caps de voitures voisines avec les deux prédictions de verite.py. |
| H3 | L'API de voie (`getAverageCurvature`, `getVehicleEdgeInfo`) répond pour **la rame**, pas pour le véhicule appelant. | `entityId` = 11646 pour les 26 positions du log. Une session antérieure a vu la même courbure partout, mais sur une courbe constante. | À l'époque, le script loggait `[MI20 api]` (courbures A et E pour 7 décalages, toutes les 250 ms). Sur une entrée de courbe, un script de dépouillement (supprimé depuis, avec les logs) répondait à trois questions : les valeurs dépendent-elles de la position ? des décalages ? quel est leur signe par rapport aux caps ? Si les décalages E(o) suivent la voie sous chaque véhicule, on peut supprimer L1 et L2. | **Résultat mesuré en jeu (17/12) : hypothèse réfutée.** L'API répond pour le véhicule appelant. `getAverageCurvature(f,b)` est la courbure moyenne de b m derrière à f m devant le milieu du véhicule, « devant » = sens de marche. Signe : k_tête = −g·API, avec g = +1 si la rame avance vers la tête de liste. Contre la voie reconstruite par les 26 caps : r = 0,999 (0,998 en transition). Le script l'utilise désormais en priorité (voir § correctif ×4 ci-dessous). |
| H4 | Les nœuds groupes animés sans maillage fonctionnent. | Le jeu de base l'utilise : `avelia_liberty_middle1.mdl`, groupe `tilt`. | Visible au premier essai. Sans cela, les plis du milieu restent figés droits alors que les bouts suivent. |
| H5 | Le jeu n'appelle que les véhicules visibles, réparti sur une dizaine d'états. | Log du 16/12 : environ 10 tables DIRS par rame. | Compter les `[MI20 mesure]` par instant et par position dans le prochain log. |
| H6 | `positionInCarriageList` est renumérotée quand la rame rebrousse au terminus. | Inconnu. | Laisser une rame faire demi-tour au terminus, puis comparer `pos` et `carriagesReversed` avant et après dans `[MI20 mesure]`. Le script relit ces deux valeurs à chaque appel, donc les deux cas sont gérés s'ils sont cohérents entre eux. |

## 8. Familles de solutions comparées

| Famille | Défaut visé | Données supposées fiables | Comportement quand la courbure change ou à grande vitesse | Vérification ici | Choix |
|---|---|---|---|---|---|
| 1. Convention de signe et ordre avant/arrière | 6.1 | Caps, ordre de la liste, `carriagesReversed` | Ne traite pas 6.2 : avec une seule courbure, le milieu reste faux en entrée et en S. | Banc : signe ±, liste inversée, sens de trajet. | **Retenue** (SENS supprimé), mais insuffisante seule. |
| 2. Géométrie à partir des deux bouts réels | 6.2 (cause 1) | Caps des deux voisins (frais < 300 ms, sinon extrapolés ou devinés) | Seuls des angles sont connus, pas le décalage latéral : jusqu'à environ 5 cm de jeu et 10 cm de glissement en S (L2). Elle dépend aussi de la fraîcheur des caps (L1). | Banc complet, `decomp.py`, rendu Blender. | **Retenue** : deux courbures, quatre états d'animation. |
| 3. API de courbure ou d'information de voie | L1 et L2 (chaque appel aurait sa propre donnée) | Que l'API réponde pour un point de la voie sous le véhicule. **Établi en jeu le 17/12** (H3) : c'est la solution retenue, voir le correctif ×4. | Si elle répond pour la rame, elle est inutilisable : une seule valeur pour 26 véhicules. Si les décalages marchent, elle est bonne en transition et ne dépend plus des voisins vus. | Impossible hors jeu. Log `[MI20 api]` et `api_bilan.py`. | **Expérience seulement**, pas d'usage avant mesure. |
| 4. Changer l'attache : fakeBogies, pivots, soufflet attaché à une voiture | Le soufflet n'est attaché à rien | Le jeu place les véhicules bout à bout. | Attaché à une voiture, il suivrait exactement celle-ci, mais l'autre bout retomberait sur le même problème d'angle, et la ligne de rame (aménagement intérieur, longueurs) serait à refaire. Les fakeBogies du soufflet ne changent pas les faces des voisins. | Banc : CORPS et DIR changent peu le jeu (3 cm), donc l'attache n'est pas la cause. | **Écartée** : coût élevé, rien de mesuré ne l'exige. |

## 9. Limites restantes

| # | Limite | Ampleur au banc | Piste |
|---|---|---|---|
| L1 | Démarrage à froid : un état Lua appelé pour un soufflet avant tout voisin le montre droit. | Jusqu'à 0,27 m pendant moins de 500 ms, rare (un véhicule qui entre dans l'écran). | Seulement par une donnée propre à l'appel : H3. |
| L2 | Seuls des angles sont connus, pas le décalage latéral des faces. | Jusqu'à 5 cm de jeu et 10 cm de glissement en S et en entrée. Moins de 2 cm au p95. | H3, ou une table K à deux entrées si l'on connaît la courbure sous chaque voisin. |
| L3 | Hypothèses H1 et H2. | Si H1 est fausse, glissement de 0,34 m partout en courbe. | Expérience H1, puis basculer `jend(..., bog=False)` dans build.py si besoin. |
| L4 | Les anciens outils (`bords.py`, `rejeu*.lua`, `bilan*.py`) lisaient les anciens créneaux `pli_1..21`. | — | Supprimés le 17/12. `banc.py` et `render.py plis` lisent le format actuel. |

## 10. Outils

| Outil | Rôle |
|---|---|
| `outils/sim/harnais.lua` | Exécute le script tel que le jeu l'appelle (trames V/C/R/F) et sort les états d'animation émis. |
| `outils/sim/verite.py` | Pose « vraie » des voitures (CORPS = bog ou ext, DIR = ext ou corps) et faces d'about dans le repère de chaque soufflet. |
| `outils/sim/banc.py` | Scénarios, exécution du script, lecture des .ani exportées et bilan. Options : `CORPS=`, `DIR=`, `ETATS=`, `ORDRE=`, `SENS_TRAJET=`, `LISTE=`, `SC=`, `SEUIL=`, `BUILD=`. |
| `outils/sim/decomp.py` | Erreur de la décomposition moyenne/différence. |
| `mod/render.py ... plis` (`RR=55`, `SC=S`, `SI=`, `PHOTO=1 TOP=1 COTE=1`) | Rendu Blender de lead + souf + dbl + souf2 + sht, avec les courbures calculées comme le script. |

## Correctif du glitch en courbe à ×4 (17/12)

- **Cause, mesurée dans le log du jeu.** Les plis venaient de caps de voisins vus par *d'autres* appels, avec la chaîne de secours (extrapolation, odomètre, guess, recopie d'un bout, HELD, 0,0) et la remise à zéro STALE. À ×2–×4, le pas de jeu par image grandit et ces données vieillissent. On voyait alors des soufflets droits en pleine courbe, des butées ±KM et un bout recopié sur l'autre. En courbe établie à ×2–×4 : 4,2 % des lignes faisaient plus de 0,05 rad, avec un maximum de 0,37 rad.
- **Correctif.** Dans `mi20_afficheur.script.lua`, les plis sont calculés à chaque appel à partir de `landVehicleApi:getAverageCurvature`. Pour chaque voisin : cap moyen sur sa corde par Simpson, moins le cap moyen sur la corde du soufflet. L'ancienne chaîne ne sert que si l'API manque, ce qui n'a jamais été observé.
- **Logs de mesure** (`[MI20 mesure]`, `[MI20 api]`) retirés du script après la vérification. Le dépouillement ci-dessous n'est donc plus rejouable tel quel : il faudrait les remettre.
- **Vérification en jeu** : partie rechargée, 714 s de jeu, pas de trame 40–80 ms, même méthode qu'avant (plis émis comparés aux plis vrais tirés des caps des voisins au même gameTime).

| Situation | Ancien script | Nouveau script |
|---|---|---|
| Courbe établie, ×2–×4 | 4,2 % > 0,05 rad, max 0,37 rad | 0,16 % > 0,05 rad, max 0,066 rad |
| Entrée/sortie de courbe depuis le droit | 13,7 % > 0,05 rad, max 0,27 rad | 0,17 % > 0,05 rad, max 0,053 rad |
| Inversion en S (hors périmètre) | p95 0,19 rad, max 0,37 rad | p95 0,08 rad, max 0,13 rad |

Plus aucune ligne de soufflet droit (0,0) ni en butée en courbe.

