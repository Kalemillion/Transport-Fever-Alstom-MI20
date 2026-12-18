# MI20 gangway bellows — design

*[Français](conception_soufflets.md) · English*

17/12/2026. This document replaces the old handover note (deleted on 17/12).

Each statement carries one of these three marks:

- **[measured]**: figure obtained with a tool of the repository, with the command to redo it.
- **[seen in game]**: game screenshot.
- **[hypothesis]**: not proven. Each hypothesis is followed by an experiment that settles it (§7).

Nothing here was checked in game with the new version: it is not installed.

---

## 1. Frames of reference

Conventions used throughout the document:

| Frame | Definition |
|---|---|
| Frame of a model (.mdl) | +x towards the front of the model, +y to its left, +z up. Angles counted anticlockwise seen from above (+z towards the eye). |
| Position in the list | `positionInCarriageList`, from 0 (head of the list) to 25. A double unit = 2 × 13 vehicles. |
| Reversed vehicle | `carriagesReversed[pos+1]` true. Its +x points towards the **tail** of the list. Measured in the log: `outils/sim/resultats/crev4.txt` = `0 0 0 0 0 1 0 0 0 1 1 1 1` (×2). This matches `forward=0` in `order` (build.py:430). |
| Direction of travel | `landVehicle.reversed`: true when the vehicle runs towards its −x. The direction of the journey is this flag combined with `carriagesReversed`. |
| Heading | `vehicle.direction` gives the vehicle's +x axis in the world. Reading it as the "chord of the ends of the extent" comes from a fit in a previous session: rms error 0.1° against 0.6° for the chord of the fakeBogies. It remains a [hypothesis H2]. |
| Curvature sent | `c > 0`: the track turns towards the left (+y) of the bellows when going towards its +x. Bounded to ±KM, KM = 1/40 m⁻¹ (R 40 m). |
| Animation time | `t = 1000·(c/KM + 1)` ms, from 0 to 2000. Keyframe q (0…40) is at `50·q` ms, for `c = KM·(q/20 − 1)`. |

## 2. Actual order of the vehicles

View: from above, world +x to the right. The head of the list (pos 0) is on the right. An arrow `>` or `<` gives the direction of each model's +x. The train runs to the right when `reversed` is false for the non-reversed vehicles.

```
 tail of list                                                                                       head of list
 pos:  12      11     10     9      8      7      6       5      4      3      2      1      0
      lead7<  souf<  dbl6<  souf2< sht5>  souf3> dblm>  souf3<  sht>  souf2>  dbl>   souf>  lead>
      (rev.)  (rev.) (rev.) (rev.)               (not rev.)(rev.)
       \_________ long BM bellows (souf) between lead and dbl: pos 1 and 11 _______________________/
       short bellows: souf2 (dbl-sht, pos 3 and 9), souf3 (sht/dblm, pos 5 and 7)
 The 2nd unit (pos 13 to 25) repeats this pattern behind pos 12.
```

Each bellows is a vehicle in its own right. It has:

- an extent of ±SG (0.49 m for the long one, 0.25 m for the short ones);
- two fakeBogies at ±0.25 m (build.py:407);
- no physical link with its neighbours. It only "holds" to the cars because the game places them end to end along the track.

**Neighbour on the +x side of a bellows.** It is `pos−1` for a non-reversed bellows, and `pos+1` for a reversed one. This choice is made in the script, on the `fq, rq` line (mi20_afficheur.script.lua:194). The test bench checks it independently: `vraie_face` in outils/sim/verite.py derives the neighbour from the order and from `rev`.

## 3. One articulation

View: from above, in a left-hand curve. Bellows +x to the right, +y up. Dimensions in metres, along the track.

```
        car on the −x side of the bellows (dbl)    bellows (souf)         car on the +x side (lead)
   ──────────────────────────────────┐  ┌─┬─┬─┬─┬─╥─┬─┬─┬─┬─┐  ┌──────────────────────────────────
      pivot P2   (fakeBogies,        │  │ │ │ │ │ ║ │ │ │ │ │  │        (fakeBogies,     pivot P1
        ●         on the track)      │  │ │ │ │ │ ║ │ │ │ │ │  │         on the track)     ●
   ──────────────────────────────────┘  └─┴─┴─┴─┴─╨─┴─┴─┴─┴─┘  └──────────────────────────────────
                                 end   fold0      arch     fold10   end
                                 wall  (bout_1)  (cadre)  (bout_e)  wall
                      ◄── 0.33 (GAP) ──►◄── ±SG = ±0.49 ──►◄── 0.33 ──►
    overhang after the last pivot: lead 2.37 m (PIV in specs.py); dbl, sht, dblm see PIV
```

**Expected attachment points.** These are the contracts of the geometry:

- **fold0** (`souf_bout_1`) sits against the end wall of the car on the −x side. Its edge must neither move away from the wall (gap) nor go through it. **fold N−1** (`souf_bout_e`) does the same with the car on the +x side.
- The middle folds and the arch are spread between these two ends in order, each with its thickness (`fold_at` in build.py). The result is an accordion, never a fan.
- The long bellows has 11 elements: 2 × 5 folds and a central arch. The short ones have 5. These numbers do not change.

**Placement of the bodies.** In the game, a car sits **on its fakeBogies** set on the track ([hypothesis H1], supported by img_7, §7). Its end therefore overhangs towards the outside of the curve. In an S, the two faces of a bellows are offset sideways by 0.5 m at the inflection point (calculation below).

**What the script receives.** For each vehicle, it receives only its heading. It receives neither its position nor that of its neighbours. The bellows learns its neighbours' headings through a table shared in the Lua state (DIRS). This table is filled only for the vehicles the game has already called in **this** same Lua state. The log shows about ten per train.

## 4. From angle to animation

View: from above. Angles in radians, anticlockwise.

```
 heading of the +x neighbour (a_av)  ─┐
                                      ├─ wrap(a_av − θ) / K_av ──► c_av ∈ [−KM, KM]
 heading of the bellows (θ)  ─────────┤
                                      ├─ wrap(a_ar − θ) / K_ar ──► c_ar ∈ [−KM, KM]
 heading of the −x neighbour (a_ar)  ─┘
     K: angle per unit of curvature on a constant-radius arc, taken from the modelled placement (table [K] generated by build.py)

 animation states sent (time = 1000·(c/KM+1)):
     pli_ar = c_ar         → fold0 (−x end)             : single node
     pli_av = c_av         → fold N−1 (+x end)          : single node
     pli_m  = (c_av+c_ar)/2 ┐ middle folds and arch: group animated by pli_m,
     pli_d  = (c_av−c_ar)/2 ┘                         child mesh animated by pli_d
```

**Exact pose.** Let F(c_av, c_ar) be the pose `fold_at` gives an element when each car is placed as on an arc of curvature c_av or c_ar. The animations are keyframes with a single input, so the game cannot read F directly. It is decomposed as follows:

- **Ends**: fold0 = F(0, c_ar) and fold N−1 = F(c_av, 0). This is exact, since an end depends only on its car.
- **Middle**: F(m, m) · F(0,0)⁻¹ · F(d, −d), with m = (c_av+c_ar)/2 and d = (c_av−c_ar)/2. This is exact in a steady curve (d = 0) and at the inflection of an S (m = 0). The error is largest when one end is straight and the other curved: 1.5 cm (souf), 2.1 cm (souf2), 3.0 cm (souf3) at the edge, at |c| = KM, according to `python outils/sim/decomp.py` [measured].

**Rejected decompositions** [measured, same ±KM grid, error at the edge]:

| Decomposition | Steady curve | One end straight | S | Worst |
|---|---|---|---|---|
| A(c_ar)·B(c_av) (tried first) | 3.4 cm | 0 | 2.6 cm | 3.4 cm (souf), 4.0 cm (souf3) |
| A(c,c) exact on the front or rear side | 0 | 3.4–4.0 cm | 5.9–6.3 cm | 6.3 cm |
| **mean/difference (chosen)** | **0** | **1.5–3.0 cm** | **0** | **3.0 cm** |
| old model (1 blended curvature, 21 slots) | ≈0 | — | cannot represent two different ends | 26 cm in S on the bench |

## 5. Invariants and measurements

All the measurements come from the off-game bench: `cd sim && python banc.py <script> [options]`.

The bench works as follows:

- It runs **the real Lua script** through `harnais.lua`, call by call, in random order, with 1 or 10 Lua states.
- It reads **the real .ani files exported** by build.py and composes group × child as in the .mdl.
- It compares the result with the "true" end walls from `verite.py`: cars set on their fakeBogies along an integrated track.

Scenarios: R 55 m at 15 m/s, left curve, right curve, L/R entry, clothoid, exit, S, straight.

The figures below exclude the first 500 ms, when a Lua state starts without knowing any neighbour. That case is handled separately as limit L1.

| Invariant | Old (installed, SENS=−1) | New |
|---|---|---|
| 5 folds per bellows, ends included (11 for the BM, arch included) | yes | yes (.mdl structure unchanged, checked) |
| Folds in order (no fan or reversed fold) | 0 breaks | 0 breaks |
| No fold beyond a wall | 47,531 cases | **0** |
| End against its wall: normal clearance to the wall (gap > 0, penetration < 0), max / p95 | 0.58 m / 0.48 m | **0.053 m / 0.015 m** |
| End against its wall: sliding along the wall, max / p95 | 0.74 m / 0.58 m | **0.10 m / 0.016 m** |
| Middle folds: deviation from their ideal place, max / p95 | 0.73 m / 0.65 m | **0.09 m / 0.016 m** |
| Reversed direction of journey (`SENS_TRAJET=-1`), clearance / sliding / middle, max | identical | 0.053 / 0.099 / 0.088 m |
| List walked backwards (`LISTE=inversee`) | identical | identical to the base case |
| 10 Lua states, random calls (`ETATS=10`), p95 / p99 / max clearance | 0.46 / 0.56 / 0.68 m | 0.007 / 0.034 / 0.46 m |
| Heading hypothesis `DIR=corps` (heading = chord of the fakeBogies) | — | clearance max 0.043, sliding max 0.13 m |

Reading:

- The base case contains both types of bellows, the reversed vehicles, left and right curves, entry, exit and the S.
- The worst remaining cases are all in S or at entry. There are two kinds, detailed in §8:
  - the limits of a model that only knows angles (L2);
  - the Lua states that do not yet see a neighbour (L1).

## 6. Diagnosis

### 6.1 "All the bellows bend the wrong way"

**[measured]** The installed version multiplies the curvature by `SENS = −1`. On the bench, this version gives in a steady curve a deviation of 0.56 m at the end of the long bellows, and of 0.31 to 0.37 m on the short ones. The opposite sign gives 0.015 m. The defect is the same in every scenario, in both directions of travel, for reversed vehicles or not. This is indeed the "all" symptom.

**[hypothesis, supported]** A previous session had chosen SENS = −1 on the strength of screenshots. Those screenshots actually showed another defect: the one in §6.2. In img_7 (16/12 21:22, taken with SENS = +1), the end folds are parallel to their walls. It is the middle folds that are askew.

### 6.2 "Some come loose at the start of a curve"

Two causes add up.

1. **[measured]** The old model had **only one curvature** for the whole bellows: a u² blend of both ends, spread over 21 slots. So it cannot show one end straight and the other curved. Yet that is exactly the situation at a curve entry and in an S.
   - On the bench, the middle moves 13 cm from its place at entry and 26 cm in S, even with the right sign.
   - Seen in game (img_1, img_7): the block of folds stays in the middle or askew, detached from both cars.
2. **[measured]** A Lua state can be called for a bellows before it has seen its neighbours. The neighbour's heading is then guessed or stale. On the bench with 10 states:
   - 0.49 % of the measurements exceed 5 cm;
   - in S and at entry, the worst cases reach 0.46 m for a fraction of a second.

### 6.3 Causes examined and ruled out

| Cause | Verdict |
|---|---|
| Order of the vehicles, ±x neighbour | Correct. The bench derives the neighbour independently of the script, and both agree. |
| Reversed vehicles (pos 5, 9 to 12) | Correct. Reversed and non-reversed give the same deviations on the bench. |
| Direction of travel | Correct. `SENS_TRAJET=-1` gives the same results. |
| Definition of the bellows vehicles (extent ±SG, fakeBogies ±0.25) | Consistent with the geometry (GAP 0.33 + SG). No change needed. |
| Pivots / fakeBogies of the cars | They fix **where** the walls are. The build.py model assumes the bodies set on their fakeBogies (H1). With the other hypothesis, the clearance changes by only 3 cm, but the sideways sliding goes up to 0.34 m. H1 is therefore decisive for sliding, see §7. |

## 7. Hypotheses and experiments

| # | Hypothesis | Current support | Experiment that settles it |
|---|---|---|---|
| H1 | In game, a body sits on its fakeBogies: its ends overhang the track in a curve. | img_7 (S, long bellows): parallel end walls, offset sideways by about 0.6 to 0.7 m (measured on the image, body width used as scale). H1 predicts about 0.5 m at the inflection, the other hypothesis about 0 m. | Constant R 55 m curve, pause, camera at the zenith above the head of the train. Measure how far the rear wall of the lead sticks out of the track axis. H1 predicts 0.33 m outwards (verite.py calculation), the other hypothesis 0. |
| H2 | `vehicle.direction` is the chord of the extent. | Fit of a previous session on the log: rms 0.1° against 0.6°. | Replay `stdout.txt` with `outils/sim/banc.py ... DIR=corps`. Both are on the bench; the gap between them stays under 4 cm of clearance. Decisive experiment: `[MI20 mesure]` log on a constant curve, then compare the headings of neighbouring cars with the two predictions of verite.py. |
| H3 | The track API (`getAverageCurvature`, `getVehicleEdgeInfo`) answers for **the train**, not for the calling vehicle. | `entityId` = 11646 for the 26 positions of the log. An earlier session saw the same curvature everywhere, but on a constant curve. | At the time, the script logged `[MI20 api]` (curvatures A and E for 7 offsets, every 250 ms). On a curve entry, an analysis script (since deleted, with the logs) answered three questions: do the values depend on the position? on the offsets? what is their sign relative to the headings? If the offsets E(o) follow the track under each vehicle, L1 and L2 can be removed. **Result measured in game (17/12): hypothesis refuted.** The API answers for the calling vehicle. `getAverageCurvature(f,b)` is the mean curvature from b m behind to f m ahead of the middle of the vehicle, "ahead" = direction of travel. Sign: k_head = −g·API, with g = +1 if the train moves towards the head of the list. Against the track rebuilt from the 26 headings: r = 0.999 (0.998 in transition). The script now uses it first (see the ×4 fix below). |
| H4 | Animated group nodes without a mesh work. | The base game uses them: `avelia_liberty_middle1.mdl`, group `tilt`. | Visible at the first try. Without it, the middle folds stay frozen straight while the ends follow. |
| H5 | The game only calls the visible vehicles, spread over about ten states. | Log of 16/12: about 10 DIRS tables per train. | Count the `[MI20 mesure]` per instant and per position in the next log. |
| H6 | `positionInCarriageList` is renumbered when the train reverses at the terminus. | Unknown. | Let a train turn back at the terminus, then compare `pos` and `carriagesReversed` before and after in `[MI20 mesure]`. The script reads these two values again at every call, so both cases are handled if they are consistent with each other. |

## 8. Families of solutions compared

| Family | Defect targeted | Data assumed reliable | Behaviour when the curvature changes or at high speed | Check here | Choice |
|---|---|---|---|---|---|
| 1. Sign convention and front/rear order | 6.1 | Headings, list order, `carriagesReversed` | Does not handle 6.2: with a single curvature, the middle stays wrong at entry and in S. | Bench: ± sign, reversed list, direction of journey. | **Chosen** (SENS removed), but not enough on its own. |
| 2. Geometry from the two real ends | 6.2 (cause 1) | Headings of both neighbours (fresh < 300 ms, otherwise extrapolated or guessed) | Only angles are known, not the sideways offset: up to about 5 cm of clearance and 10 cm of sliding in S (L2). It also depends on how fresh the headings are (L1). | Full bench, `decomp.py`, Blender render. | **Chosen**: two curvatures, four animation states. |
| 3. Curvature or track-info API | L1 and L2 (each call would have its own data) | That the API answers for a point of the track under the vehicle. **Established in game on 17/12** (H3): this is the chosen solution, see the ×4 fix. | If it answers for the train, it is unusable: a single value for 26 vehicles. If the offsets work, it is good in transitions and no longer depends on the neighbours seen. | Impossible off-game. `[MI20 api]` log and `api_bilan.py`. | **Experiment only**, no use before measuring. |
| 4. Change the attachment: fakeBogies, pivots, bellows attached to a car | The bellows is attached to nothing | The game places the vehicles end to end. | Attached to a car, it would follow that car exactly, but the other end would fall back on the same angle problem, and the train layout (interior fittings, lengths) would have to be redone. The bellows' fakeBogies do not change the neighbours' walls. | Bench: CORPS and DIR change the clearance little (3 cm), so the attachment is not the cause. | **Ruled out**: high cost, nothing measured requires it. |

## 9. Remaining limits

| # | Limit | Size on the bench | Lead |
|---|---|---|---|
| L1 | Cold start: a Lua state called for a bellows before any neighbour shows it straight. | Up to 0.27 m for less than 500 ms, rare (a vehicle entering the screen). | Only through data specific to the call: H3. |
| L2 | Only angles are known, not the sideways offset of the walls. | Up to 5 cm of clearance and 10 cm of sliding in S and at entry. Less than 2 cm at p95. | H3, or a two-input K table if the curvature under each neighbour is known. |
| L3 | Hypotheses H1 and H2. | If H1 is wrong, 0.34 m of sliding everywhere in curves. | H1 experiment, then switch `jend(..., bog=False)` in build.py if needed. |
| L4 | The old tools (`bords.py`, `rejeu*.lua`, `bilan*.py`) read the old `pli_1..21` slots. | — | Deleted on 17/12. `banc.py` and `render.py plis` read the current format. |

## 10. Tools

| Tool | Role |
|---|---|
| `outils/sim/harnais.lua` | Runs the script as the game calls it (V/C/R/F frames) and outputs the animation states emitted. |
| `outils/sim/verite.py` | "True" pose of the cars (CORPS = bog or ext, DIR = ext or corps) and end walls in the frame of each bellows. |
| `outils/sim/banc.py` | Scenarios, running the script, reading the exported .ani files and report. Options: `CORPS=`, `DIR=`, `ETATS=`, `ORDRE=`, `SENS_TRAJET=`, `LISTE=`, `SC=`, `SEUIL=`, `BUILD=`. |
| `outils/sim/decomp.py` | Error of the mean/difference decomposition. |
| `mod/render.py ... plis` (`RR=55`, `SC=S`, `SI=`, `PHOTO=1 TOP=1 COTE=1`) | Blender render of lead + souf + dbl + souf2 + sht, with the curvatures computed as the script does. |

## Fix for the curve glitch at ×4 (17/12)

- **Cause, measured in the game log.** The folds came from neighbours' headings seen by *other* calls, with the fallback chain (extrapolation, odometer, guess, copying one end, HELD, 0,0) and the STALE reset. At ×2–×4, the game step per frame grows and these data age. One then saw straight bellows in the middle of a curve, ±KM stops and one end copied onto the other. In a steady curve at ×2–×4: 4.2 % of the lines were above 0.05 rad, with a maximum of 0.37 rad.
- **Fix.** In `mi20_afficheur.script.lua`, the folds are computed at every call from `landVehicleApi:getAverageCurvature`. For each neighbour: mean heading over its chord by Simpson's rule, minus the mean heading over the bellows' chord. The old chain is only used if the API is missing, which was never observed.
- **Measurement logs** (`[MI20 mesure]`, `[MI20 api]`) removed from the script after the check. The analysis below can therefore no longer be replayed as is: they would have to be put back.
- **Check in game**: game reloaded, 714 s of play, no 40–80 ms frame, same method as before (folds emitted compared with the true folds derived from the neighbours' headings at the same gameTime).

| Situation | Old script | New script |
|---|---|---|
| Steady curve, ×2–×4 | 4.2 % > 0.05 rad, max 0.37 rad | 0.16 % > 0.05 rad, max 0.066 rad |
| Curve entry/exit from straight | 13.7 % > 0.05 rad, max 0.27 rad | 0.17 % > 0.05 rad, max 0.053 rad |
| Reversal in S (out of scope) | p95 0.19 rad, max 0.37 rad | p95 0.08 rad, max 0.13 rad |

No more straight (0,0) or end-stop bellows lines in curves.
