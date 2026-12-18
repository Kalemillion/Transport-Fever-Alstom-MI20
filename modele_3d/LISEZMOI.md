# MI20 — modèle 3D

*Français · [English](README.md)*

Le modèle du mod Transport Fever, exporté pour être repris dans un autre logiciel :
Blender, Unity, Unreal, Godot, un visualiseur glTF en ligne…

## Fichiers

| Fichier | Contenu |
|---|---|
| `mi20.blend` | Tout dans un seul fichier Blender : une collection par voiture et par rame. Seule la motrice est affichée à l'ouverture. |
| `mi20_<voiture>.gltf` + `.bin` | Une voiture, livrée d'essais. |
| `mi20c_<voiture>.gltf` + `.bin` | La même voiture, livrée commerciale. |
| `mi20_rame_essais.gltf`, `mi20_rame_commerciale.gltf` | La rame complète de 13 véhicules, comme le jeu l'assemble. |
| `textures/` | Les textures PNG, partagées par tous les fichiers. |

Les voitures : `lead` motrice, `dbl` voiture à étage, `dblm` voiture à étage du milieu,
`sht` voiture courte, `souf` soufflet long, `souf2` soufflet court sur bogie Jakobs.

Un `.gltf` doit rester à côté de son `.bin` et du dossier `textures/`.

## Ce qui est exporté

- Le niveau de détail le plus fin (LOD0), portes fermées, soufflets dans leur position en
  voie droite.
- Matériaux PBR glTF : couleur, métal/rugosité, occlusion, normales, vitres
  transparentes, écrans émissifs.
- Unités : mètres. Le jeu a l'axe Z vers le haut et l'avant de la voiture vers +X ;
  le glTF est converti en Y vers le haut, comme le veut le format.

## Ce qui n'est pas exporté

- Les feux (phares, feux arrière, voyants de porte) et le texte de la girouette : le jeu les
  produit pendant la partie.
- Les animations (portes, marchepieds, soufflets en courbe) et les niveaux de détail moins fins.
- La recoloration par la couleur du véhicule, la saleté et la rouille du jeu.

## Régénérer

Après une modification du mod, depuis le dossier `MI20` :

```
python outils/mod/textures.py <dossier textures>
python outils/mod/build.py <dossier mod> <dossier textures>
python outils/mod/export_3d.py <dossier mod> <dossier textures> modele_3d
```

`build.py` et `textures.py` demandent `PYTHONPATH` sur le dossier `MI20`.
`export_3d.py` a besoin de `lua` et de Blender (trouvé tout seul dans `Program Files`,
ou donné en 4e argument).
