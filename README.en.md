# MI20 — Transport Fever mod

*[Français](README.md) · English*

Working folder of the **MI20** mod (RER B): mod sources (Transport Fever 3, with a
Transport Fever 2 export), off-game measurement tools, texts of the published versions,
documentation and visual references.

## Layout

| Folder | Contents |
|---|---|
| `documentation/` | Project documentation: `dossier_technique.md` (technical file), `conception_soufflets.md` (gangway bellows design), `audit_bonnes_pratiques.md` (best-practice audit). Each document has an English version next to it (`*.en.md`). `archive/`: abandoned documents and historical traces (`plan_audio_abandonne.md`, `renommage_images.csv`). |
| `outils/mod/` | Mod sources: generation of the geometry, textures, animations, models, shop texts and icons; embedded Lua scripts. |
| `outils/` | Off-game analysis tools, in three families: `photo/` (camera calibration, overlaying the model on a photo, rectification), `reconstruction/` (photogrammetry from the video, COLMAP + OpenMVS), `sim/` (bellows test bench; output in `sim/resultats/`). |
| `modele_3d/` | The 3D model exported for other software: glTF 2.0 per car and per train, Blender file, PNG textures. See `modele_3d/README.md`. |
| `publication/` | Content of the online versions, as published: `tpf3/` (mod.io 6591319: `mod.json`, `strings.json`) and `tpf2/` (mod.io 6592269: `mod.lua`, `strings.lua`, `modio_fileid.txt`) — the texts of the online packages, without the packages themselves — plus `modio/` (logo, gallery) and `icones_boutique/` (shop icons). |
| `references/` | Reference material: `logos/` (SVG), `photos/` (by area of the train), `planches/` (montages, photo/render comparisons), `videos/`. |

## Entry points

- `outils/mod/build.py <mod folder> <texture folder> [TF2 folder]`: builds the mod folder
  (TF2 variant included when the 3rd argument is given).
- `outils/mod/export_3d.py <mod folder> <texture folder> <output folder>`: 3D model as glTF
  and as a Blender file (`modele_3d/`), from the built mod.
- `outils/mod/textures.py <output folder>`: DDS atlas and textures. `outils/mod/render.py`: Blender scenes.
- `outils/mod/build_icons.py <mod folder> <renders folder>`: game icons from the renders.
- `outils/mod/check_mod.py <mod folder>`, `outils/mod/check_tf2.py <TF2 folder>`: reference checks.
- `outils/mod/girouette/`: sources of the destination display (fonts, texts, Lua scripts);
  `outils/mod/girouette/build_codes.py` regenerates the compression table of station names.
- `references/photos/bogies/moteur_ref/schema_bogie.py`: redraws `schema_conception.png`.

The tools in `outils/photo/` run from their own folder (they import their neighbours
through `sys.path.insert(0, '.')`).

## Naming conventions

1. **Lower case, no accents or spaces**: ASCII `snake_case` for folders, scripts,
   documents and reference images.
2. **Exceptions: names imposed by the game** — `*@2x.tga`, `*_cblend@2x.tga`,
   `mod.script.lua`, `mi20_girouette.*.lua`, `mi20_afficheur.script.lua`, `icons_jeu/*.tga`,
   `mi20_plaque_<n>.ttf`, `doto.ttf` — as well as the files copied as they are from the
   online packages (`publication/tpf2/*`).
3. **One folder = one role**; one more sub-folder when a role covers several families
   (`outils/photo`, `outils/reconstruction`, `outils/sim`, `documentation/archive`).
4. **The name tells the role**: `build.py` (build), `specs.py` (shared dimensions and
   constants), `textures.py` (atlas), `check_mod.py` (checks), `export_tf2.py` (TF2 export),
   `shop_texts.py` (shop texts), `build_icons.py` (icons). The short names already used as
   identifiers throughout the code (`geo`, `face`, `render`) are kept.
5. **Reference images**: descriptive name in French, ASCII slug; the number of the original
   photo is kept when there is one (`..._alstom_samuel_dhote_1710400.webp`). Screenshots
   are named after their content.
6. **Output and temporary files**: `outils/sim/resultats/`; `_j.lua` and `_b.lua`
   (written by the checks) are ignored by git.
7. **Documentation in two languages**: French in `<name>.md`, English in `<name>.en.md`
   (`README.md` / `README.en.md` at the root; `LISEZMOI.md` / `README.md` in `modele_3d/`).

## Miscellaneous

- `.gitattributes`: `* -text` (no line-ending conversion).
- The visual references are WebP (quality 80), made from the original PNG and JPEG files.
