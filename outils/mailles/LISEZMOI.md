# Allègement des mailles

Appelé tout seul par `outils/mod/build.py` (1 à 2 min). `SANS_ALLEGER=1` le saute (essais rapides, mod plus lourd).

1. `build.par_niveau` donne à chaque niveau de détail sa copie des pièces : `X` (0-25 m), `X_r1` (25-60), `X_r2` (60-150), `X_r3` (150-400).
2. `visibles.py` (Embree) retire les triangles qu'aucun point de vue possible ne voit, dehors ou dedans (yeux à 0,6 m du sol au moins).
3. `simplifier.mjs` (meshoptimizer) simplifie ; `fidele.py` compare à l'original (position, couleur affichée dans toutes les livrées,
   éclairage) et verrouille les endroits fautifs ; on recommence, 14 tours au plus.

Réglages par distance et par pièce : `NIV`, `SPE`, `PERMIS`, `GRAVE` dans `alleger.py`. Bilan par pièce : `bilan.json`.
Triangles de la rame à chaque distance : `python outils/mod/triangles.py <mod>`.

Installation (une fois, depuis le dossier Trains) :

    uv venv -p 3.11 .venv-mailles
    uv pip install -p .venv-mailles/Scripts/python.exe numpy scipy pillow embreex
    mkdir .venv-mailles/node ; cd .venv-mailles/node ; npm init -y ; npm install --ignore-scripts meshoptimizer@1.3.0

Piège : juger sur des images, pas seulement sur le nombre de fautes. Une limite de couleur qui glisse sur une surface plate ne change
pas la géométrie mais se voit (nez, phares, cadres de fenêtres).
