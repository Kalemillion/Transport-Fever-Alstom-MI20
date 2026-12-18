# MI20 — 3D model

*[Français](LISEZMOI.md) · English*

The model of the Transport Fever mod, exported for reuse in other software:
Blender, Unity, Unreal, Godot, an online glTF viewer…

## Files

| File | Contents |
|---|---|
| `mi20.blend` | Everything in a single Blender file: one collection per car and per train. Only the driving car is shown on opening. |
| `mi20_<car>.gltf` + `.bin` | One car, test livery. |
| `mi20c_<car>.gltf` + `.bin` | The same car, commercial livery. |
| `mi20_rame_essais.gltf`, `mi20_rame_commerciale.gltf` | The whole 13-vehicle train (test and commercial liveries), assembled as the game does. |
| `textures/` | The PNG textures, shared by all the files. |

The cars: `lead` driving car, `dbl` double-deck car, `dblm` middle double-deck car,
`sht` short car, `souf` long gangway bellows, `souf2` short bellows on a Jakobs bogie.

A `.gltf` file must stay next to its `.bin` file and the `textures/` folder.

## What is exported

- The finest level of detail (LOD0), doors closed, bellows in their straight-track
  position.
- glTF PBR materials: colour, metal/roughness, occlusion, normals, transparent
  windows, emissive screens.
- Units: metres. The game has Z up and the front of the car towards +X;
  the glTF is converted to Y up, as the format requires.

## What is not exported

- The lights (headlights, tail lights, door indicators) and the destination display text:
  the game produces them during play.
- The animations (doors, steps, bellows in curves) and the coarser levels of detail.
- The game's recolouring by vehicle colour, dirt and rust.

## Regenerating

After a change to the mod, from the `MI20` folder:

```
python outils/mod/textures.py <texture folder>
python outils/mod/build.py <mod folder> <texture folder>
python outils/mod/export_3d.py <mod folder> <texture folder> modele_3d
```

`build.py` and `textures.py` need `PYTHONPATH` set to the `MI20` folder.
`export_3d.py` needs `lua` and Blender (found on its own in `Program Files`,
or given as a 4th argument).
