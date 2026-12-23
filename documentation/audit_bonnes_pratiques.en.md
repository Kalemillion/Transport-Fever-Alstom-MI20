# MI20 audit — TF3 best practice (2026-12-17, 2nd pass)

*[Français](audit_bonnes_pratiques.md) · English*

Reference: https://wiki.transportfever3.com/doku.php?id=modding:general:bestpractice (read in full).
The page is a guide: no "must" rule. All the rules below are **recommendations**; the strongest are "strongly recommended" or "important".
Source of truth: `mod/build.py`. Checked on the 19 `.mdl` and the `.mtl` files produced by a full build (`textures.py` then `build.py`, in a temporary folder), before and after the changes.

## Matrix

| Wiki rule (section) | Finding (delivered files) | Status | Follow-up |
|---|---|---|---|
| Remove transparent materials from LOD1 on (Polycount and Lods; Draw Calls: "remove small detail materials such as glasses") | Before: body glass, door glass (`mi20_glass` / `mi20_glass_c`) and car number (`mi20_num`) present from 60 to 400 m, in all 16 car models; in the commercial livery, `dbl_panfaces` in glass too | **Fixed** | Body and door glass in LOD0 only (build.py, `children`); `dbl_panfaces` removed from LOD ≥ 1 in the commercial livery (`mi20c` loop); car number as alpha cutout (`cutout = true`, `sorted = false`, the form of 185 game materials), so still visible up to 150 m |
| Switch off lights at a distance on low LODs (Lights) | Before: all cabin and bellows light strips at `visibleTo = 1600`. In the game's trains, no CYLINDRICAL light with mask 32 is at 1600 (53 cases at 800, 9 at -1) | **Fixed** | Cabins: 400 m (start of the far LOD, which no longer has an interior to light), `fadeOutStart` 300. Bellows: 800 m (the game's value; their far block keeps a lit frame, original choice) |
| Headlights | SPOT, `visibleTo = 1600` | Compliant | Majority value of the game's trains (132 cases) |
| Light range ≤ ~32 (Lights) | radii 25, 4 and 3 | Compliant | — |
| Lights attached to their mesh (Lights) | `meshId` = `headlights`, `<k>_body`, `souf_cadre` | Compliant | — |
| Lower case for files and nodes (Final Tips) | 0 files; only node: `RootNode`, the engine's root name | Compliant / N/A | — |
| Complete icons with cblend (Icons) | 19 models × 5 icons, cblend included | Compliant | — |
| cBlend (Icons) | mask `mi20_cdr.dds`, tested in game | Compliant | — |
| Interior and exterior separated (Draw Calls) | `mi20.mtl` / `mi20_int.mtl`; interior reduced to a shell at 150 m | Compliant | — |
| LOD1 around 50–100 m (Draw Calls) | 60 m | Compliant | — |
| Last LOD in a single draw call (Draw Calls) | cars and bellows: 1; driving car: 6 (lights) | Deviation **not fixed** | Decision: lights on at a distance are intended behaviour ("like the other trains"), and the wiki presents the single draw call as an optimal target, not a requirement |
| Two LODs beyond the base are enough (Polycount and Lods) | 3 LODs beyond the base | Uncertain | "usually": not a requirement. With fewer transparent parts, the 150–400 LOD differs mainly by the shell interior; to review with the thresholds of the Guidelines page |
| Polycount, ~1000 tris at the last LOD | far: 1249 (driving car), 698, 546, 602 | Deferred to the Guidelines pass | — |
| Weathering, trim sheets, bevels, window sorting | artistic choices | N/A | — |
| Model Editor validator and stats (Final Tips) | game tools | Not checked | To do in game |

## Validation
- `textures.py` then `build.py`, before and after: rc = 0, 1113 files, triangles unchanged.
- `check_mod.py`: 2011 references, 19 "missing" in both builds. These are false positives: the script does not resolve the `kalemillion_alstom_mi20::/` prefix (girouette.trf).
- Diff of the builds: only 17 `.mdl` change, only through the removed glass and `panfaces` nodes and through `visibleTo` / `fadeOutStart`.

## Risks and points to check in game
- Beyond 60 m, the windows have no glass: check the look (untinted openings, visible interior).
- The car number as alpha cutout: sharper edges.
- `export_tf2.py` reuses `TREE` and the metadata: the TF2 version inherits the same changes. Not rebuilt, not checked.
- The old `lod_sans_transparents.patch` was deleted: its content is applied and extended in `build.py`.

---

# Guidelines pass (2026-12-17)

Reference: https://wiki.transportfever3.com/doku.php?id=modding:general:guidelines (read in full).
**The page gives no triangle threshold per LOD.** Its figures are "typical" orders of magnitude. Only the *Technical Requirements* section is mandatory ("must adhere"), together with the English description of *Mod Metadata*.

## Measured triangles and draw calls (full build, triangles = index bytes / 12)

| Model | LOD0 0–60 m | LOD1 60–150 m | LOD2 150–400 m | Far 400–1600 m | Reduction factors |
|---|---|---|---|---|---|
| lead (driving car) | 73,008 / 69 dc | 25,692 / 27 dc | 15,287 / 24 dc | 1,287 / 6 dc | 2.8 · 1.7 · 11.9 |
| dbl (double-deck) | 52,764 / 49 dc | 24,260 / 21 dc | 8,054 / 18 dc | 698 / 1 dc | 2.2 · 3.0 · 11.5 |
| dblm (double-deck, middle) | 47,148 / 46 dc | 22,870 / 18 dc | 6,934 / 15 dc | 602 / 1 dc | 2.1 · 3.3 · 11.5 |
| sht (short) | 30,534 / 44 dc | 16,172 / 16 dc | 5,222 / 13 dc | 546 / 1 dc | 1.9 · 3.1 · 9.6 |
| souf (bellows) | 4,796 / 11 dc | 1,796 / 11 dc (60–400) | — | 12 / 1 dc | 2.7 · 150 |

## Matrix

| Rule (section) | Strength | Finding | Status | Follow-up |
|---|---|---|---|---|
| Typical vehicles: 20,000–50,000 triangles, up to 100,000 for the largest (Modeling > Geometry) | indicative | LOD0 30,500 to 73,000 per car | Compliant | The driving car and the double-deck car exceed 50,000 but stay under 100,000; 25 m cars, two decks, full interior |
| 1 to 3 LODs besides the base (LOD) | "typical" | 3 | Compliant | Settles the uncertainty of the previous pass |
| Reduction typically ×4 per level (LOD; best practice: "target 1/4") | "typically" | LOD0→1: ×1.9 to ×2.8; driving car LOD1→2: ×1.7 (both LODs share `lead_body_lod1`, 9,435 triangles) | **Deviation (recommendation)** | Not fixed: it would need new geometry (`geo.py`), so a modelling choice. See the options in the report |
| Last LOD reduced to the minimum, a single mesh / material (LOD) | recommendation | 1 dc everywhere except the driving car (6, lights) | Approved deviation | Decision already approved: lights on at a distance |
| LODs reduce triangles and meshes / materials (LOD) | recommendation | dc: 44–69 → 16–27 → 13–24 → 1–6 | Compliant | — |
| Texel density 128–170 px/m (Texturing) | "aim for" | 212 px/m (`specs.py`, `PPM=212`) | **Deviation (recommendation)** | Not fixed: lowering the resolution changes the look (artistic choice) |
| 32 px margin between UV islands (Texturing) | recommendation | not measured | Not checked | — |
| 1 to 3 texture sets (Texturing) | "avoid too many" | body, seats, floors, windows, number, page | Uncertain | No threshold; unchanged |
| `msh` / `mat` / `ani` / `mat/tex` tree (Folder Structure) | recommendation | compliant | Compliant | — |
| Bounding box containing the model and the light sources; extent = physical model (Vehicle) | "must" | light positions inside `boundingInfo` | Compliant | — |
| Reduced interior visible through the windows, sorted transparency (Vehicle) | recommendation | shell interior; glass `sorted = true` at LOD0 | Compliant | — |
| cblend / dirt masks (Vehicle) | recommendation | cblend present; no weathering (artistic choice) | Partial / N/A | — |
| Lights < 2× the vehicle length (Vehicle) | indicative | radii ≤ 25 m | Compliant | — |
| Axles, fake bogies, seats, screen labels (Vehicle) | "needed" | present | Compliant | — |
| **Technical Requirements** | | | | |
| Blob of the lowest LOD ≤ 256 KB | requirement | max 134 KB (`lead_far`) | Compliant | — |
| DDS with mipmaps, power of 2 | requirement | 22/22 compliant | Compliant | — |
| UTF-8 without BOM | requirement | 0 BOM, 0 non-UTF-8 files | Compliant | — |
| Lower-case names, no spaces or special characters | requirement | compliant; the icons' `@2x` = Model Editor convention | Compliant | — |
| No executables, no source / temporary files | requirement | .lua, .json, .mdl, .msh, .dds, .tga; no font (the game only accepts Lato and Noto for labels, others crash it) | Compliant | — |
| Size ≤ 500 MB | requirement | 128 MB | Compliant | — |
| `severityRemove` set in mod.json | requirement | `"Warning"` | Compliant | — |
| .wav 16-bit / 48 kHz | requirement | no .wav | N/A | — |
| Resources without errors or warnings; validator | requirement | `check_mod.py`: 0 missing references | Game validator not run | To do in game |
| **Mod Metadata** | | | | |
| Description in English (mandatory) | requirement | `modinfo.json`: description and summary in French | **Fixed** | build.py: English texts taken from the published texts (`publication/tpf3/strings.json`, `publication/tpf2/strings.lua`) |
| Name ≤ 32 characters, Title Case | requirement | "MI20 - RER B" (12) | Compliant | — |
| Cover 1920×1080, ≤ 8 MB | requirement | mod.io gallery: 4 × 1920×1080, ≤ 3.2 MB | Compliant | — |

## Validation (Guidelines pass)
- Full `build.py`: rc = 0, 1113 files.
- `check_mod.py`: 2011 references, 0 missing. `check_mod.py` was changed at 20:11 outside this session: the 19 false positives are gone.
- Diff with the reference build: `modinfo.json` and the `.mdl` files of the previous pass. The `.dds` files also differ, because the textures of the temporary folder were regenerated at 20:07 outside this session: not related to `build.py`.

## Fixes requested after the Guidelines pass (2026-12-17)

### Reduction per LOD: lighter driving-car body at LOD2
- `build.py`: new mesh `lead_body_lod2` (light body with the far version of the nose: coarse outlines, painted windscreen), used from 150 to 400 m instead of `lead_body_lod1`.
- Driving car: LOD2 from 15,287 to 9,655 triangles; factors ×2.8 · ×2.7 · ×7.5 (before ×2.8 · ×1.7 · ×11.9). Same for the commercial livery (9,623).
- The other cars stay between ×1.9 and ×3.3 per level: the ×4 target is reached nowhere at LOD0→1. A "typically" recommendation, not pursued.

### Texel density: kept at 212 px/m (decision of 2026-12-17)
- Tried at 170 px/m (`PPM=170`, front of the driving car in a 5th row), then reverted on request: the albedo stays a 4096² file, so no memory is saved, and the maps reduced to 2048 (metal / gloss / AO, normals, windows) fell from 106 to 85 px/m, below the wiki's range.
- `specs.py` back to `PPM=212`, `FRONT=(3100,3*SH)`, `SW_Y=4*SH+20`. The reason is commented on the `PPM` line.
- Check: regenerated textures identical to the original ones pixel for pixel (the DDS bytes vary from one run to the next, even without code changes: encoder).
- Deviation from the "aim for 128–170" recommendation accepted: the rule is not a requirement.

### Validation
- `textures.py` then `build.py`: rc = 0, 1115 files (+2: `lead_body_lod2.msh` / `.blob`).
- `check_mod.py`: 2016 references, 0 missing.
- Last LOD unchanged (max blob 134 KB ≤ 256).

## TF2 version (2026-12-17)
- Build: `build.py <mod> <textures> <TF2 folder>` (calls `export_tf2.export`). A `_metadata/0.png` is needed in the TF3 folder: `build.py` does not create it, and the TF2 thumbnail is taken from it. For the test: `publication/modio/galerie/01.png`.
- Inherit the TF3 fixes: glass in LOD0 only, lighter driving-car body at LOD2 (9,351 triangles in TF2). The TF2 version has neither car number nor light sources: not concerned.
- **Fixed in `export_tf2.py`**: the commercial livery put `dbl_panfaces` back in glass (`mi20_glass_c`) at every LOD. Now in LOD0 only, as in TF3 (`commercial(..., far)`).
- `check_tf2.py`: to run with `LUA_PATH=<tf2>/res/scripts/?.lua;;`, otherwise it fails on `require("kalemillion_mi20/girouette")`. Result: 75 errors, all already present with the pre-audit `build.py` (77 then: 2 material errors that depend on the script's sampling): 64 `label dbl_body` and 11 "unknown keys" (parameters of the `labelList` screens and parts of the bellows), specific to the TF2 port. Not handled: outside the scope of best practice.
