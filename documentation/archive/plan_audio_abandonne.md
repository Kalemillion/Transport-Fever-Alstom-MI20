# Plan audio du MI20 (2026-12-18) — ABANDONNÉ

*Français · [English](plan_audio_abandonne.en.md)*

> Travail arrêté le 2026-12-18 après la passe de préparation. Seuls I1 et I2 (section 7) sont en place dans `build.py`.

Ce document est un plan. Seuls I1 et I2 sont réalisés (voir § 7).

## 1. Point de départ

`build.py` n'attribue au mod que des jeux de sons du jeu de base :

| Véhicule | Jeu de sons actuel | Conséquence |
|---|---|---|
| Motrices (`lead`) | `train_electric_modern.snd` | Traction, roulement, crissement, freins, joints de rail, klaxon `horn_11`. **Aucun son de portes** : ce jeu de sons n'a pas d'événement `openDoors`/`closeDoors`. |
| Voitures (`dbl`, `dblm`, `sht`) | `waggon_modern.snd` | Roulement, crissement, freins, joints, portes génériques. |
| Soufflets (`souf*`) | `waggon_modern.snd` (`build.py:415`) | Les soufflets jouent des **sons de portes alors qu'ils n'en ont pas**, et leurs joints de rail sont très faibles (500 kg pour une référence de 10 t par essieu). |

Les deux anomalies (motrices sans portes, soufflets avec portes) se corrigent sans créer un seul son.

## 2. Ce que permet le moteur

Sources : wiki TF3 ([soundsets](https://wiki.transportfever3.com/doku.php?id=modding:misc:soundsets), [soundeffects](https://wiki.transportfever3.com/doku.php?id=modding:misc:soundeffects), [Vehicle Basics](https://wiki.transportfever3.com/doku.php?id=modding:vehicles), [Guidelines](https://wiki.transportfever3.com/doku.php?id=modding:general:guidelines)) et les scripts du jeu (`scripts/soundsetutil.lua`, `scripts/soundset_default.script.tl`, `api/tealdef/api/type/transformator.d.tl`).

**Format exigé** : WAV, mono, 16 bits, 48 kHz. Le mono est requis pour la spatialisation, et Guidelines impose 16 bits / 48 kHz (« must »). Le wiki ne fixe aucune norme de niveau sonore (dB ou LUFS) : on calera sur les sons du jeu de base. La seule référence est `refDist`, la distance de normalisation.

**Deux mécanismes :**
- **Pistes**, jouées en boucle. Leur volume et leur hauteur suivent une courbe, ou un script personnalisé (`addTrackCustom`), déjà utilisé par le jeu de base, donc éprouvé.
- **Événements**, joués une fois par déclenchement. Le moteur déclenche seul ces clés : `openDoors` (arrivée en gare), `closeDoors` (avant le départ), `horn` (départ de gare), `clacks` (joints de rail, au fil du roulement).

**Variables lisibles par un script** (`VehicleScriptingInfo`, `RailVehicleScriptingInfo`) :
- `speed`, `speed01`, `power01`, `powerOutput`, `acceleration`, `brakeDecel`, `brakeDecelSmoothed` ;
- `doorAnimationInfo` (nom, temps, durée de l'animation des portes), `timeStanding`, `approachingStation` ;
- `inTunnel`, `curvature`, `sideForce`, `positionInCarriageList`, `carriageListLength`, `weight`, `numAxles` ;
- l'état de l'image précédente, pour un événement personnalisé.

**Limites :**
1. Le wiki affirme que les événements personnalisés ne sont pris en charge que via des déclencheurs posés sur la voie (« edge objects »). Pourtant le code du jeu contient `addEventCustom` avec `triggerEvent`, mais **aucun véhicule de base ne s'en sert**. Il faut donc un essai en jeu avant de compter dessus. En attendant, le contournement sûr est une **piste** dont le volume s'ouvre pendant la fenêtre voulue.
2. `horn` ne se déclenche qu'au départ de gare : pas de klaxon à l'entrée d'un tunnel ni à l'approche.
3. Un seul jeu de sons par véhicule, et le son part de l'origine du véhicule : impossible de placer le bruit d'un moteur sur un bogie précis.
4. Pas de gestion « intérieur de rame » : le joueur entend toujours la rame depuis l'extérieur.
5. Aucune variable ne donne la tension de la caténaire (1,5 kV ou 25 kV). `VehicleEdgeInfo.hasElectricTrack` existe dans l'API, mais rien n'indique qu'il soit transmis aux scripts sonores.
6. Le jeu de base ne contient **aucune annonce, aucun carillon, aucun bip de portes**.

## 3. Ce qu'on sait du MI20 réel

Source : [Wikipédia, MI 20](https://fr.wikipedia.org/wiki/MI_20), lu le 2026-12-18.

**Connu :**
- 7 caisses, à un et deux niveaux, avec intercirculation intégrale ;
- disposition des essieux Bo′Bo′+2′(2)′(2)′(2)′(2)′2′+Bo′Bo′ : les seuls bogies moteurs sont aux extrémités, plus des bogies Jakobs ;
- puissance continue 4 800 kW, vitesse maximale 120 km/h, bicourant 1,5 kV continu / 25 kV 50 Hz ;
- 2 portes de 1,65 m par face et par caisse ;
- climatisation ;
- en essais depuis mai 2026, service commercial annoncé fin 2028.

**Inconnu :**
- type de moteurs et d'onduleurs : c'est ce qui donne le « chant » d'accélération ;
- freinage électrique ou pneumatique, présence d'un frein magnétique ;
- type de portes et leur avertissement sonore ;
- son du klaxon ;
- annonces ;
- **aucun enregistrement public de référence identifié.**

Conséquence : tout son « signature » du MI20 serait une **interprétation**, à présenter comme telle. Pour l'instant, la crédibilité passe par la cohérence avec une automotrice moderne française, pas par la fidélité.

## 4. Liste priorisée

Légende :
- **Réutiliser** : un fichier ou un jeu de sons du jeu de base.
- **Composer** : un nouveau jeu de sons (`.snd.lua`) assemblé avec des WAV du jeu de base.
- **Créer** : un nouveau fichier WAV.

### Indispensables

| # | Son | Rôle | Déclenchement | Référence | Choix |
|---|---|---|---|---|---|
| I1 | Jeu de sons des soufflets | Ne plus jouer de portes, garder un roulement discret | Pistes de roulement et crissement, pas d'événement de portes | `waggon_modern.snd` sans portes | **Composer** : un `.snd.lua` du mod reprenant `waggon_modern` sans `openDoors`/`closeDoors` |
| I2 | Portes des motrices | Les motrices ont des portes mais restent muettes en gare | `openDoors`, `closeDoors` | `_waggon_modern_opendoor.wav` / `closedoor.wav`, comme le fait `cabcar_modern.snd` | **Composer** : jeu de sons des motrices = `train_electric_modern` + ces deux événements |
| I3 | Traction | Montée en régime au démarrage, puis tenue en vitesse | Piste `accelerate` pilotée par `speed01 × power01`, piste `drive` par `speed01` | `train_electric_modern_*.wav` | **Réutiliser**. Possibilité utile : un son d'onduleur propre (U1) |
| I4 | Roulement et joints de rail | Présence de la rame à toutes les vitesses | Piste sur `speed01`, événement `clacks` | `_waggon_modern.wav`, `clack/modern` | **Réutiliser** |
| I5 | Freinage et arrêt | Frottement en fin d'arrêt | Piste `Brake`, pilotée par `brakeDecelSmoothed` et `speed` | `train_electric_modern/_brakes.wav` | **Réutiliser** |

### Utiles

| # | Son | Rôle | Déclenchement | Référence | Choix |
|---|---|---|---|---|---|
| U1 | Chant des onduleurs | Signature d'une automotrice moderne, au démarrage et au ralentissement électrique | Piste personnalisée : volume selon `power01` ou `brakeDecel` (comme `accelerationOnlyTrackUpdate` / `decelerationOnlyTrackUpdate`), hauteur selon `speed01` | Aucune référence MI20. À calquer sur une automotrice Alstom récente, avec un enregistrement sous licence libre ou une synthèse | **Créer**, présenté comme une interprétation |
| U2 | Avertissement de fermeture des portes | Signal sonore avant le départ, très attendu sur un RER | Piste personnalisée ouverte pendant `doorAnimationInfo` (fermeture). Ou bien `closeDoors` avec un WAV qui commence par le bip puis enchaîne la fermeture | Les rames franciliennes émettent un signal avant fermeture, mais **celui du MI20 n'est pas documenté** | **Créer**, timbre générique et non attribué |
| U3 | Klaxon propre | Distinguer le MI20 | `horn` (départ de gare seulement) | Non documenté | **Réutiliser** un des 16 klaxons du jeu de base (`horn_1` à `horn_16`), choisi à l'oreille. Un son créé seulement si une source fiable apparaît |
| U4 | Compresseur et climatisation à l'arrêt | Bruit de fond en gare, rame vivante | Piste, volume ouvert quand `speed` est proche de 0 (ou selon `timeStanding`) | Climatisation attestée ; compresseur supposé | **Créer** une boucle douce. Le jeu de base n'en a pas |
| U5 | Masse des voitures à étage | Joints plus graves sur les caisses lourdes | `clacks` : la hauteur dépend déjà du poids | Calculé par le moteur | **Aucun son** : vérifier que les poids déclarés sont réalistes |

### Facultatifs

| # | Son | Rôle | Déclenchement | Référence | Choix |
|---|---|---|---|---|---|
| F1 | Crissement en courbe | Courbes serrées et aiguillages | Piste `Squeal`, déjà présente | `wheels_ringing1/2.wav` | **Réutiliser** (déjà en place) |
| F2 | Résonance en tunnel | Le RER B roule en souterrain | Piste personnalisée gardée par `inTunnel` | — | **Créer** une variante sourde du roulement. Nouveauté sans équivalent dans le jeu de base : à essayer |
| F3 | Annonce « prochain arrêt » ou carillon | Ambiance de ligne | Pas de déclencheur fiable à bord ; `approachingStation` existe, mais un événement personnalisé n'est pas garanti (limite 1) | Annonces réelles : voix d'agents ou d'opérateurs, **droits à respecter** | À écarter pour l'instant. Une piste « carillon » courte reste possible si l'essai de U2 réussit |
| F4 | Changement de tension (sectionnement) | Passage de 1,5 kV à 25 kV au nord de la ligne | Aucune variable disponible | — | **Non réalisable** dans le moteur |
| F5 | Pantographe | Claquement à la montée | Aucun événement de mise sous tension | — | **Non réalisable** |

## 5. Ordre de réalisation proposé

1. **I1, I2** : deux `.snd.lua` dans le mod, branchés par `build.py`, sans nouveau son. Corrige les deux anomalies.
2. **Essai technique** : une piste personnalisée gardée par `doorAnimationInfo`, et un `addEventCustom`. Il décide de la manière de faire U2 et F3.
3. **U2, U3, U4**.
4. **U1**, le plus long à rendre crédible.
5. **F2**, si le temps le permet.

Contrôles prévus à chaque étape : format WAV (mono, 16 bits, 48 kHz) vérifié par script, `check_mod.py`, et une écoute en jeu.

## 6. Version TF2

TF2 utilise ses propres jeux de sons (`train_electric_modern`, `waggon_modern`, klaxon `horn_2`, choisis dans `export_tf2.py`). Ses règles audio n'ont pas été étudiées ici : passe séparée.

## 7. Réalisé : I1 et I2 (2026-12-18)

- `build.py` génère deux jeux de sons dans `content/vehicle/train/mi20/sound/`, faits uniquement de WAV du jeu de base (chemins `::/`) :
  - `mi20_lead.snd.lua` : `train_electric_modern` à l'identique, plus les événements `openDoors`/`closeDoors` de `waggon_modern`, comme le fait `cabcar_modern`. Utilisé par les 5 modèles de motrice (`mi20_lead`, `mi20_lead7`, `mi20_lead_essai`, `mi20c_lead`, `mi20c_lead7`).
  - `mi20_souf.snd.lua` : `waggon_modern` sans les événements de portes. Utilisé par les 3 soufflets.
- Les voitures gardent `waggon_modern` du jeu de base.
- Contrôles : build rc = 0 ; `check_mod.py` : 0 référence manquante, 1117 fichiers (+2) ; les 33 fichiers cités dans les deux jeux de sons existent dans le jeu de base ; syntaxe Lua validée.
- Non vérifié en jeu : la résolution des chemins `::/` à l'intérieur d'un jeu de sons de mod (le jeu de base utilise des chemins relatifs, le DLC Concorde `::/scripts/...`).
- TF2 non concerné : `export_tf2.py` choisit ses propres jeux de sons.

## 8. Plan de production (2026-12-18)

### 8.1 Vérification en jeu de I1/I2 : non faite

Je n'ai pas lancé le jeu : le cadre interdit les tests coûteux et toute modification de la configuration du jeu, et le dossier staging n'est pas à jour. Protocole à suivre de ton côté, après reconstruction et installation :

1. Une rame MI20 sur une ligne de deux gares, caméra à moins de 10 m d'une motrice à l'arrêt : on doit entendre l'ouverture puis la fermeture des portes.
2. Même chose près d'un soufflet : aucun bruit de portes, seulement le roulement au passage.
3. Si une motrice ou un soufflet est muet, ou si le journal du jeu (`stdout.txt`) signale un fichier introuvable, alors `::/` n'est pas résolu dans un jeu de sons de mod. Repli : chemins `/vehicle/...`, que le jeu de base emploie et que le mod MI 2N emploie pour ses propres fichiers.

Indice favorable déjà acquis : le mod MI 2N installé charge un script de son préfixé par son identifiant (`mi2n_1::/vehicle/train/mi2n/sound/tf2_soundsets.script@track`). Le jeu résout donc bien les préfixes `<mod>::/` dans un jeu de sons. Le préfixe nu `::/`, lui, n'est pas encore prouvé.

### 8.2 Le mod local MI 2N (`mods/6443911`)

**Droits, à régler avant tout réemploi.** D'après sa description, le jeu de sons est de **Polatouche** et la conversion TF3 de **Lorenzo**. Les fichiers moteur portent le préfixe `z20500_`, donc des prises de Z 20500 d'origine inconnue. Aucune licence n'est indiquée. Il faut l'**accord écrit** des auteurs, avec mention dans les crédits du MI20. Sans accord, ce mod sert seulement de référence d'écoute.

**Ce qu'il prouve techniquement.** Un jeu de sons de mod peut piloter chaque piste par un script personnalisé (`addTrackCustom`), avec plusieurs couches moteur qui se relaient selon la vitesse et multipliées par la puissance (ou le freinage). C'est le schéma à reprendre pour U1.

**Analyse des 29 fichiers.** Tous sont en mono, 16 bits, 48 kHz : conformes. Aucun pic n'écrête de façon nette, mais plusieurs atteignent 0 dBFS : il faudra baisser le niveau de 3 dB au rééchantillonnage.

| Fichier(s) | Durée | Contenu mesuré | Usage pour le MI20 | Traitement |
|---|---|---|---|---|
| `ouverture_porte_mi2n` / `fermeture_porte_mi2n` | 3,9 / 4,3 s | Portes de MI 2N, famille RER à deux niveaux. Pic à 1 078 Hz dans la fermeture : bip d'avertissement probable, à confirmer à l'écoute | **I2 amélioré** et **U2** : remplacent les portes génériques du jeu de base | Couper les silences ; hauteur −0,5 demi-ton (portes plus larges : 1,65 m) ; si le bip est séparable, l'isoler pour U2, sinon garder le bloc |
| `sifflet_1` à `_8` | 0,5 à 2,6 s | Avertisseur à deux tons, entre 740 et 1 420 Hz | **U3** klaxon | Garder 3 variantes propres ; hauteur −1 demi-ton pour les distinguer du MI 2N ; normaliser à −14 dBFS RMS |
| `part_1` à `_8` + `silence` | 0,1 à 0,17 s | Chocs de joints entre 125 et 400 Hz | **I4** joints de rail | Repris tels quels, avec l'alternance silence (une sur deux) qui espace les chocs |
| `souffle_mi2n` | 8,1 s | Souffle de roulement entre 100 et 340 Hz | **I4** couche de roulement | Raccord de boucle à refaire (écart de 0,48) : fondu enchaîné de 0,5 s |
| `ventilation_mi2n` | 1,5 s | Ventilation, pics 380 et 1 150 Hz | **U4** climatisation | Trop courte : boucle portée à 8 s par superposition décalée et fondu ; filtre passe-bas 3 kHz |
| `wheel_ringing` | 3,1 s | Crissement | **F1** crissement | Raccord à refaire (0,81) |
| `brakes` | 2,4 s | Frottement aigu, 5–6 kHz | **I5** freinage | Tel quel, gain à régler en jeu |
| `z20500_moteur1bis2` à `4bis` | 2,9 à 5,9 s | Bourdonnement de moteurs entre 110 et 700 Hz, boucles déjà propres | **U1** couche mécanique (moteurs et engrenages) sous le chant des onduleurs | Gardés comme couche basse, gain réduit de moitié |
| `z20500_hacheur1` / `_2` | 4,0 / 4,6 s | Raie fixe à 597 Hz et harmoniques : hacheur à thyristors GTO | **Écarté** : signature d'une technologie que le MI20 n'a pas | — |

### 8.3 Enregistrements du Z 58000 à rechercher

Le Z 58000 (RER NG) est le plus proche parent disponible : Alstom, à deux niveaux, Île-de-France, en service depuis 2025. Que sa chaîne de traction soit proche de celle du MI20 reste **une hypothèse non sourcée**.

**Critères de qualité communs :**
- prise sans musique ni commentaire ;
- vent faible ;
- pas d'annonce sonore par-dessus le passage utile ;
- au moins 44,1 kHz à la source ;
- pour l'extérieur, micro immobile sur le quai, à 5–15 m de la voie ;
- pas d'écrêtage visible sur la forme d'onde.

| # | Phase | Ce qu'on extrait | Durée utile | Besoin | Critères propres |
|---|---|---|---|---|---|
| Z1 | Démarrage depuis le quai, 0 à 40 km/h | Montée du chant des onduleurs (→ U1, hauteur liée à la vitesse) | 15–25 s | Essentiel | Le train passe devant le micro ; prise sans le klaxon |
| Z2 | Arrivée et freinage électrique, 60 à 0 km/h | Chant descendant puis frottement final (→ U1 freinage, I5) | 15–20 s | Essentiel | Même position de micro que Z1 |
| Z3 | Passage sans arrêt à 80–120 km/h | Roulement et souffle (→ I4) | 5–10 s | Utile | Gare traversée sans arrêt ; peu d'effet Doppler exploitable |
| Z4 | Portes : ouverture, signal, fermeture | Signal sonore de fermeture (→ U2) | 5–8 s | Utile | Extérieur, près d'une porte ; signal sans voix par-dessus |
| Z5 | Arrêt en gare, portes fermées | Climatisation et compresseur (→ U4) | 20–30 s | Facultatif | Quai calme |
| Z6 | Klaxon | Avertisseur (→ U3) | 1–3 s | Facultatif | Isolé |
| Z7 | Intérieur, en marche | Référence d'écoute seulement : le moteur n'a pas de son intérieur | — | Référence | — |

**Sources trouvées le 2026-12-18 :**

| Source | Résultat | Réemploi |
|---|---|---|
| YouTube, recherche « Z58000 RER NG » | Au moins 19 vidéos, dont « RER E - Départ d'un Z58000 (RER NG) - Pantin » (Malick Express, 0:35, https://www.youtube.com/watch?v=HuCooqUxw8s : candidat Z1), « LES Z58000 (RER NG) DE LA LIGNE E DU RER » (yaan_tc_off, 10:23, https://www.youtube.com/watch?v=d-zqm3HhRKM), « RER NG (Z58000 et Z58500) : RER D et E » (Mad Train, 10:35, https://www.youtube.com/watch?v=KWboESs5M0A), et des trajets à bord de 10 à 62 min (Z7) | Licence YouTube standard : **tous droits réservés**. Le filtre Creative Commons ne renvoie **aucun résultat**. Réemploi seulement avec l'**accord écrit de chaque vidéaste**, crédit dans le mod. Téléchargement interdit par les conditions de YouTube, sauf fichier fourni par l'auteur |
| Freesound (« RER NG », « Z58000 », « RER E », « francilien ») | Aucun enregistrement de Z 58000 | — |
| Wikimedia Commons | Aucune vidéo pour « Z 58000 » ; catégorie inexistante ; recherche audio indisponible lors de l'essai | À refaire |
| Internet Archive | Non lisible sans navigateur complet | À refaire |

**Replis sous licence libre** (Freesound, vérifiés le 2026-12-18) :
- « Xtrap depart.mp3 » (Tanoseki), https://freesound.org/people/Tanoseki/sounds/69560/ : départ d'une X'Trapolis (Alstom) à Melbourne, CC BY 3.0. Même famille constructeur, **MP3** (qualité à vérifier) → U1.
- « RER_A_Gare_Lyon » (nicotep), https://freesound.org/people/nicotep/sounds/883496/ : arrivée et freinage d'un RER A, CC0 → I5, U1 freinage. Type de train non précisé.
- « 220531_1923_FR_TrainPlatform » et « 230106_2298_FR_TrainPlatform » (kevp888), https://freesound.org/people/kevp888/sounds/636730/ et /668665/ : quais de banlieue parisienne, prise binaurale, CC BY 4.0. Une prise binaurale doit être ramenée en mono → Z3, Z5.
- « Train - inside ambiance - calm - not moving and departure » (ValentinPetiteau), https://freesound.org/people/ValentinPetiteau/sounds/656621/ : intérieur à l'arrêt puis départ, CC0 → référence ou U4.

Pour les licences CC BY, le crédit est obligatoire dans la description du mod.

### 8.4 Outils

| Outil | État | Rôle |
|---|---|---|
| FFmpeg 9.1 (build complet) | **Installé** | Conversion en mono 16 bits / 48 kHz (`-ac 1 -ar 48000 -sample_fmt s16`) ; hauteur sans changer la durée (`rubberband`) ou avec (`asetrate`) ; filtres `equalizer`, `highpass`, `lowpass` ; débruitage (`afftdn`, `anlmdn`) ; mesure du volume (`loudnorm`) ; fondus (`acrossfade`) |
| Python 3.14 avec numpy, scipy, matplotlib | **Installé** | Analyse (niveaux, spectre, raccords), découpe, boucles par fondu, superposition des couches, spectrogrammes de contrôle, synthèse d'un chant d'onduleur de secours |
| Audacity | **Installé** | Écoute, repérage des passages, vérification à l'oreille |
| Lua 5.4 + luac | **Installé** | Syntaxe des jeux de sons et du script de pistes |
| `build.py`, `check_mod.py` | **Existants** | Génération des `.snd.lua` et copie des WAV ; contrôle des références (à étendre aux `.wav`) |
| pyloudnorm | À installer (`pip`), facultatif | Volume perçu (LUFS), si le RMS ne suffit pas pour homogénéiser |
| yt-dlp | **Non installé, à n'utiliser qu'avec l'accord écrit d'un vidéaste** | Récupérer la piste son d'une vidéo autorisée, quand l'auteur ne fournit pas lui-même le fichier |
| `audio/sources.csv` | À écrire | Registre de chaque source : URL, auteur, licence, accord, date, extrait utilisé |
| `audio_build.py` | À écrire | Chaîne reproductible : sources → découpe → traitement → WAV finaux dans `mod/sound/` ; un fichier par son, réglages en tête de script |
| `check_audio.py` | À écrire | Contrôle des WAV livrés : mono, 16 bits, 48 kHz, pas d'écrêtage, raccord de boucle des pistes, niveau RMS dans une plage commune |
| Script de pistes du MI20 (`.script.tl`) | À écrire | Courbes de U1 : couches onduleur et moteur selon `speed`, multipliées par `power01` (traction) ou `brakeDecel` (freinage), sur le modèle du MI 2N et de `multiplyTrackUpdate` |

### 8.5 Plan mis à jour

| Étape | Contenu | Dépend de |
|---|---|---|
| P0 | Test en jeu de I1/I2 (§ 8.1) | Toi |
| P1 | Demandes d'accord : Polatouche et Lorenzo (sons du MI 2N) ; 2 ou 3 vidéastes du Z 58000 pour Z1, Z2, Z4 | Toi : ce sont des messages envoyés en ton nom |
| P2 | Écrire `sources.csv`, `audio_build.py`, `check_audio.py` | — |
| P3 | Portes (I2 amélioré) et avertissement (U2) depuis le MI 2N, ou depuis Z4 | Accord P1, sinon portes du jeu de base gardées |
| P4 | Klaxon (U3) | P1, sinon un klaxon du jeu de base choisi à l'oreille |
| P5 | Roulement, joints, crissement, freins (I4, I5, F1) | P1, sinon jeu de base (déjà en place) |
| P6 | Traction (U1) : chant des onduleurs (Z1/Z2, ou X'Trapolis CC BY, ou synthèse) sur couche moteur, et script de pistes | P1 ; sinon replis libres ou synthèse |
| P7 | Climatisation à l'arrêt (U4) | P1 ou repli CC0 |
| P8 | Intégration dans `build.py`, contrôles, essai en jeu, crédits dans `modinfo.json` et la description | P3 à P7 |

**Inchangé :**
- **Événements personnalisés** : à valider par l'essai technique du § 5. Si l'essai échoue, U2 se fait dans le WAV de `closeDoors`, avec le bip en tête.
- **Annonces, sectionnement, pantographe** : écartés.
