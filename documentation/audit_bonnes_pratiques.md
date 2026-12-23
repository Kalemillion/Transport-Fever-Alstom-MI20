# Audit MI20 — bonnes pratiques TF3 (2026-12-17, 2e passe)

*Français · [English](audit_bonnes_pratiques.en.md)*

Référence : https://wiki.transportfever3.com/doku.php?id=modding:general:bestpractice (lue en entier).
La page est un guide : aucune règle « must ». Toutes les règles ci-dessous sont des **recommandations** ; les plus fortes sont « strongly recommended » ou « important ».
Source de vérité : `mod/build.py`. Vérification faite sur les 19 `.mdl` et les `.mtl` produits par un build complet (`textures.py` puis `build.py`, dans un dossier temporaire), avant et après modification.

## Matrice

| Règle du wiki (section) | Constat (fichiers livrés) | Statut | Suite |
|---|---|---|---|
| Retirer les matériaux transparents dès LOD1 (Polycount and Lods ; Draw Calls : « remove small detail materials such as glasses ») | Avant : verre de caisse, verre des portes (`mi20_glass` / `mi20_glass_c`) et numéro (`mi20_num`) présents de 60 à 400 m, dans les 16 modèles de voiture ; dans la livrée commerciale, `dbl_panfaces` aussi en verre | **Corrigé** | Verre de caisse et de portes en LOD0 seulement (build.py, `children`) ; `dbl_panfaces` retiré des LOD ≥ 1 en livrée commerciale (boucle `mi20c`) ; numéro en découpe alpha (`cutout = true`, `sorted = false`, forme de 185 matériaux du jeu), donc toujours visible jusqu'à 150 m |
| Couper les lumières à distance sur les LOD bas (Lights) | Avant : tous les bandeaux de cabine et de soufflet à `visibleTo = 1600`. Dans les trains du jeu, aucune lumière CYLINDRICAL de masque 32 n'est à 1600 (53 cas à 800, 9 à -1) | **Corrigé** | Cabines : 400 m (début du LOD lointain, qui n'a plus d'intérieur à éclairer), `fadeOutStart` 300. Soufflets : 800 m (valeur du jeu ; leur bloc lointain garde un cadre éclairé, choix d'origine) |
| Phares | SPOT, `visibleTo = 1600` | Conforme | Valeur majoritaire des trains du jeu (132 cas) |
| Portée des lumières ≤ ~32 (Lights) | rayons 25, 4 et 3 | Conforme | — |
| Lumières rattachées à leur mesh (Lights) | `meshId` = `headlights`, `<k>_body`, `souf_cadre` | Conforme | — |
| Minuscules pour fichiers et nœuds (Final Tips) | 0 fichier ; seul nœud : `RootNode`, nom de racine du moteur | Conforme / N/A | — |
| Icônes complètes avec cblend (Icons) | 19 modèles × 5 icônes, cblend compris | Conforme | — |
| cBlend (Icons) | masque `mi20_cdr.dds`, testé en jeu | Conforme | — |
| Intérieur et extérieur séparés (Draw Calls) | `mi20.mtl` / `mi20_int.mtl` ; intérieur réduit à une coque à 150 m | Conforme | — |
| LOD1 vers 50–100 m (Draw Calls) | 60 m | Conforme | — |
| Dernier LOD en un seul draw call (Draw Calls) | voitures et soufflets : 1 ; motrice : 6 (feux) | Écart **non corrigé** | Arbitrage : les feux allumés au loin sont un comportement voulu (« like the other trains »), et le wiki présente le seul draw call comme une cible optimale, pas une exigence |
| Deux LOD au-delà de la base suffisent (Polycount and Lods) | 3 LOD au-delà de la base | Incertain | « usually » : pas d'exigence. Avec moins de transparents, le LOD 150–400 diffère surtout par l'intérieur en coque ; à revoir avec les seuils de la page Guidelines |
| Polycount, ~1000 tris au dernier LOD | lointain : 1249 (motrice), 698, 546, 602 | Remis à la passe Guidelines | — |
| Patine, trim sheets, biseaux, tri des vitres | choix artistiques | N/A | — |
| Validateur et stats du Model Editor (Final Tips) | outils du jeu | Non vérifié | À faire en jeu |

## Validation
- `textures.py` puis `build.py`, avant et après : rc = 0, 1113 fichiers, triangles inchangés.
- `check_mod.py` : 2011 références, 19 « manquantes » dans les deux builds. Ce sont des faux positifs : le script ne résout pas le préfixe `kalemillion_alstom_mi20::/` (girouette.trf).
- Diff des builds : seuls 17 `.mdl` changent, uniquement par les nœuds de verre et `panfaces` retirés et par `visibleTo` / `fadeOutStart`.

## Risques et points à vérifier en jeu
- Au-delà de 60 m, les baies n'ont plus de verre : vérifier l'aspect (ouvertures sans teinte, intérieur visible).
- Le numéro en découpe alpha : bords plus nets.
- `export_tf2.py` réutilise `TREE` et les métadonnées : la version TF2 hérite des mêmes changements. Non reconstruite, non vérifiée.
- L'ancien `lod_sans_transparents.patch` a été supprimé : son contenu est appliqué et étendu dans `build.py`.

---

# Passe Guidelines (2026-12-17)

Référence : https://wiki.transportfever3.com/doku.php?id=modding:general:guidelines (lue en entier).
**La page ne donne aucun seuil de triangles par LOD.** Ses chiffres sont des ordres de grandeur « typiques ». Seule la section *Technical Requirements* est obligatoire (« must adhere »), avec la description en anglais de *Mod Metadata*.

## Triangles et draw calls mesurés (build complet, triangles = octets d'indices / 12)

| Modèle | LOD0 0–60 m | LOD1 60–150 m | LOD2 150–400 m | Lointain 400–1600 m | Facteurs de réduction |
|---|---|---|---|---|---|
| lead (motrice) | 73 008 / 69 dc | 25 692 / 27 dc | 15 287 / 24 dc | 1 287 / 6 dc | 2,8 · 1,7 · 11,9 |
| dbl (deux niveaux) | 52 764 / 49 dc | 24 260 / 21 dc | 8 054 / 18 dc | 698 / 1 dc | 2,2 · 3,0 · 11,5 |
| dblm (deux niveaux, milieu) | 47 148 / 46 dc | 22 870 / 18 dc | 6 934 / 15 dc | 602 / 1 dc | 2,1 · 3,3 · 11,5 |
| sht (courte) | 30 534 / 44 dc | 16 172 / 16 dc | 5 222 / 13 dc | 546 / 1 dc | 1,9 · 3,1 · 9,6 |
| souf (soufflet) | 4 796 / 11 dc | 1 796 / 11 dc (60–400) | — | 12 / 1 dc | 2,7 · 150 |

## Matrice

| Règle (section) | Force | Constat | Statut | Suite |
|---|---|---|---|---|
| Véhicules typiques : 20 000–50 000 triangles, jusqu'à 100 000 pour les plus grands (Modeling > Geometry) | indicatif | LOD0 30 500 à 73 000 par voiture | Conforme | La motrice et la voiture à deux niveaux dépassent 50 000 mais restent sous 100 000 ; voitures de 25 m, deux niveaux, intérieur complet |
| 1 à 3 LOD en plus de la base (LOD) | « typical » | 3 | Conforme | Lève l'incertitude de la passe précédente |
| Réduction typiquement ×4 par niveau (LOD ; best practice : « target 1/4 ») | « typically » | LOD0→1 : ×1,9 à ×2,8 ; motrice LOD1→2 : ×1,7 (les deux LOD partagent `lead_body_lod1`, 9 435 triangles) | **Écart (recommandation)** | Non corrigé : il faudrait de nouvelles géométries (`geo.py`), donc un choix de modélisation. Voir les options dans le compte rendu |
| Dernier LOD réduit au minimum, un seul mesh / matériau (LOD) | recommandation | 1 dc partout sauf la motrice (6, feux) | Écart validé | Arbitrage déjà validé : feux allumés au loin |
| Les LOD réduisent triangles et meshes / matériaux (LOD) | recommandation | dc : 44–69 → 16–27 → 13–24 → 1–6 | Conforme | — |
| Densité de texels 128–170 px/m (Texturing) | « aim for » | 212 px/m (`specs.py`, `PPM=212`) | **Écart (recommandation)** | Non corrigé : baisser la résolution change le rendu (choix artistique) |
| Marge de 32 px entre îlots UV (Texturing) | recommandation | non mesuré | Non vérifié | — |
| 1 à 3 jeux de textures (Texturing) | « avoid too many » | caisse, sièges, sols, vitres, numéro, page | Incertain | Pas de seuil ; non modifié |
| Arborescence `msh` / `mat` / `ani` / `mat/tex` (Folder Structure) | recommandation | conforme | Conforme | — |
| Bounding box contenant le modèle et les sources de lumière ; extent = modèle physique (Vehicle) | « must » | positions des lumières comprises dans `boundingInfo` | Conforme | — |
| Intérieur réduit visible à travers les vitres, transparence triée (Vehicle) | recommandation | intérieur en coque ; verre `sorted = true` au LOD0 | Conforme | — |
| Masques cblend / dirt (Vehicle) | recommandation | cblend présent ; pas de patine (choix artistique) | Partiel / N/A | — |
| Lumières < 2× la longueur du véhicule (Vehicle) | indicatif | rayons ≤ 25 m | Conforme | — |
| Essieux, faux bogies, sièges, labels des écrans (Vehicle) | « needed » | présents | Conforme | — |
| **Technical Requirements** | | | | |
| Blob du LOD le plus bas ≤ 256 Ko | exigence | max 134 Ko (`lead_far`) | Conforme | — |
| DDS avec mipmaps, puissance de 2 | exigence | 22/22 conformes | Conforme | — |
| UTF-8 sans BOM | exigence | 0 BOM, 0 fichier non UTF-8 | Conforme | — |
| Noms en minuscules, sans espace ni caractère spécial | exigence | conforme ; `@2x` des icônes = convention du Model Editor | Conforme | — |
| Pas d'exécutable, pas de fichier source / temporaire | exigence | .lua, .json, .mdl, .msh, .dds, .tga ; aucune police (le jeu n'accepte que Lato et Noto pour les textes, les autres le font planter) | Conforme | — |
| Taille ≤ 500 Mo | exigence | 128 Mo | Conforme | — |
| `severityRemove` défini dans mod.json | exigence | `"Warning"` | Conforme | — |
| .wav 16 bits / 48 kHz | exigence | aucun .wav | N/A | — |
| Ressources sans erreur ni avertissement ; validateur | exigence | `check_mod.py` : 0 référence manquante | Validateur du jeu non lancé | À faire en jeu |
| **Mod Metadata** | | | | |
| Description en anglais (obligatoire) | exigence | `modinfo.json` : description et résumé en français | **Corrigé** | build.py : textes anglais repris des textes publiés (`publication/tpf3/strings.json`, `publication/tpf2/strings.lua`) |
| Nom ≤ 32 caractères, Title Case | exigence | « MI20 - RER B » (12) | Conforme | — |
| Couverture 1920×1080, ≤ 8 Mo | exigence | galerie mod.io : 4 × 1920×1080, ≤ 3,2 Mo | Conforme | — |

## Validation (passe Guidelines)
- `build.py` complet : rc = 0, 1113 fichiers.
- `check_mod.py` : 2011 références, 0 manquante. `check_mod.py` a été modifié à 20:11 en dehors de cette session : les 19 faux positifs ont disparu.
- Diff avec le build de référence : `modinfo.json` et les `.mdl` de la passe précédente. Les `.dds` diffèrent aussi, parce que les textures du dossier temporaire ont été régénérées à 20:07 en dehors de cette session : ce n'est pas lié à `build.py`.

## Corrections demandées après la passe Guidelines (2026-12-17)

### Réduction par LOD : caisse allégée de la motrice au LOD2
- `build.py` : nouveau maillage `lead_body_lod2` (caisse légère avec le nez en version lointaine : contours grossiers, pare-brise peint), utilisé de 150 à 400 m à la place de `lead_body_lod1`.
- Motrice : LOD2 de 15 287 à 9 655 triangles ; facteurs ×2,8 · ×2,7 · ×7,5 (avant ×2,8 · ×1,7 · ×11,9). Même chose pour la livrée commerciale (9 623).
- Les autres voitures restent entre ×1,9 et ×3,3 par niveau : la cible ×4 n'est atteinte nulle part au LOD0→1. Recommandation « typically », non poursuivie.

### Densité de texels : maintenue à 212 px/m (décision du 2026-12-17)
- Essai à 170 px/m (`PPM=170`, avant de la motrice dans une 5e rangée), puis annulé à la demande : l'albédo reste un fichier 4096², donc aucune mémoire gagnée, et les cartes réduites à 2048 (métal / brillance / AO, normales, vitres) tombaient de 106 à 85 px/m, sous la plage du wiki.
- `specs.py` revient à `PPM=212`, `FRONT=(3100,3*SH)`, `SW_Y=4*SH+20`. Le motif est commenté sur la ligne de `PPM`.
- Contrôle : textures régénérées identiques au pixel près à celles d'origine (les octets des DDS varient d'une exécution à l'autre, même sans changement de code : encodeur).
- Écart à la recommandation « aim for 128–170 » assumé : la règle n'est pas une exigence.

### Validation
- `textures.py` puis `build.py` : rc = 0, 1115 fichiers (+2 : `lead_body_lod2.msh` / `.blob`).
- `check_mod.py` : 2016 références, 0 manquante.
- Dernier LOD inchangé (blob max 134 Ko ≤ 256).

## Version TF2 (2026-12-17)
- Build : `build.py <mod> <textures> <dossier TF2>` (appel de `export_tf2.export`). Il faut un `_metadata/0.png` dans le dossier TF3 : `build.py` ne le crée pas, et la vignette TF2 en est tirée. Pour le test : `publication/modio/galerie/01.png`.
- Héritent des corrections TF3 : verre en LOD0 seulement, caisse allégée de la motrice au LOD2 (9 351 triangles en TF2). La version TF2 n'a ni numéro de voiture ni sources de lumière : non concernée.
- **Corrigé dans `export_tf2.py`** : la livrée commerciale remettait `dbl_panfaces` en verre (`mi20_glass_c`) à tous les LOD. Désormais en LOD0 seulement, comme en TF3 (`commercial(..., far)`).
- `check_tf2.py` : à lancer avec `LUA_PATH=<tf2>/res/scripts/?.lua;;`, sinon il échoue sur `require("kalemillion_mi20/girouette")`. Résultat : 75 erreurs, toutes déjà présentes avec le `build.py` d'avant l'audit (77 alors : 2 erreurs de matériaux qui dépendent de l'échantillonnage du script) : 64 `label dbl_body` et 11 « clés inconnues » (paramètres des écrans `labelList` et parties des soufflets), propres au portage TF2. Non traitées : hors du périmètre des bonnes pratiques.
