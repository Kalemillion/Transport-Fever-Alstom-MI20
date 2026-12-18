# MI20 audio plan (2026-12-18) — ABANDONED

*[Français](plan_audio_abandonne.md) · English*

> Work stopped on 2026-12-18 after the preparation pass. Only I1 and I2 (section 7) are in place in `build.py`.

This document is a plan. Only I1 and I2 are done (see § 7).

## 1. Starting point

`build.py` gives the mod only base-game sound sets:

| Vehicle | Current sound set | Consequence |
|---|---|---|
| Driving cars (`lead`) | `train_electric_modern.snd` | Traction, rolling, squeal, brakes, rail joints, `horn_11` horn. **No door sounds**: this sound set has no `openDoors`/`closeDoors` event. |
| Cars (`dbl`, `dblm`, `sht`) | `waggon_modern.snd` | Rolling, squeal, brakes, joints, generic doors. |
| Bellows (`souf*`) | `waggon_modern.snd` (`build.py:415`) | The bellows play **door sounds although they have no doors**, and their rail joints are very faint (500 kg against a reference of 10 t per axle). |

Both anomalies (driving cars without doors, bellows with doors) can be fixed without creating a single sound.

## 2. What the engine allows

Sources: TF3 wiki ([soundsets](https://wiki.transportfever3.com/doku.php?id=modding:misc:soundsets), [soundeffects](https://wiki.transportfever3.com/doku.php?id=modding:misc:soundeffects), [Vehicle Basics](https://wiki.transportfever3.com/doku.php?id=modding:vehicles), [Guidelines](https://wiki.transportfever3.com/doku.php?id=modding:general:guidelines)) and the game's scripts (`scripts/soundsetutil.lua`, `scripts/soundset_default.script.tl`, `api/tealdef/api/type/transformator.d.tl`).

**Required format**: WAV, mono, 16-bit, 48 kHz. Mono is required for spatialisation, and Guidelines imposes 16-bit / 48 kHz ("must"). The wiki sets no loudness standard (dB or LUFS): levels will be matched to the base-game sounds. The only reference is `refDist`, the normalisation distance.

**Two mechanisms:**
- **Tracks**, played in a loop. Their volume and pitch follow a curve, or a custom script (`addTrackCustom`), already used by the base game, so proven.
- **Events**, played once per trigger. The engine triggers these keys on its own: `openDoors` (arrival at a station), `closeDoors` (before departure), `horn` (departure from a station), `clacks` (rail joints, while rolling).

**Variables a script can read** (`VehicleScriptingInfo`, `RailVehicleScriptingInfo`):
- `speed`, `speed01`, `power01`, `powerOutput`, `acceleration`, `brakeDecel`, `brakeDecelSmoothed`;
- `doorAnimationInfo` (name, time, duration of the door animation), `timeStanding`, `approachingStation`;
- `inTunnel`, `curvature`, `sideForce`, `positionInCarriageList`, `carriageListLength`, `weight`, `numAxles`;
- the state of the previous frame, for a custom event.

**Limits:**
1. The wiki states that custom events are only supported through triggers placed on the track ("edge objects"). Yet the game's code contains `addEventCustom` with `triggerEvent`, but **no base vehicle uses it**. So it needs a test in game before relying on it. Meanwhile, the safe workaround is a **track** whose volume opens during the wanted window.
2. `horn` only triggers at departure from a station: no horn at a tunnel entrance or on approach.
3. A single sound set per vehicle, and the sound comes from the vehicle's origin: impossible to place the noise of a motor on a given bogie.
4. No "inside the train" handling: the player always hears the train from outside.
5. No variable gives the catenary voltage (1.5 kV or 25 kV). `VehicleEdgeInfo.hasElectricTrack` exists in the API, but nothing shows it is passed to sound scripts.
6. The base game contains **no announcement, no chime, no door beep**.

## 3. What is known about the real MI20

Source: [Wikipedia, MI 20](https://fr.wikipedia.org/wiki/MI_20), read on 2026-12-18.

**Known:**
- 7 bodies, single- and double-deck, with full walk-through gangways;
- axle arrangement Bo′Bo′+2′(2)′(2)′(2)′(2)′2′+Bo′Bo′: the only motor bogies are at the ends, plus Jakobs bogies;
- continuous power 4,800 kW, top speed 120 km/h, dual voltage 1.5 kV DC / 25 kV 50 Hz;
- 2 doors of 1.65 m per side and per body;
- air conditioning;
- in testing since May 2026, passenger service announced for late 2028.

**Unknown:**
- type of motors and inverters: this is what gives the acceleration "song";
- electric or pneumatic braking, presence of a magnetic track brake;
- type of doors and their warning sound;
- sound of the horn;
- announcements;
- **no public reference recording identified.**

Consequence: any MI20 "signature" sound would be an **interpretation**, to be presented as such. For now, credibility comes from consistency with a modern French EMU, not from fidelity.

## 4. Prioritised list

Key:
- **Reuse**: a base-game file or sound set.
- **Compose**: a new sound set (`.snd.lua`) assembled from base-game WAV files.
- **Create**: a new WAV file.

### Essential

| # | Sound | Role | Trigger | Reference | Choice |
|---|---|---|---|---|---|
| I1 | Bellows sound set | No longer play doors, keep a discreet rolling | Rolling and squeal tracks, no door event | `waggon_modern.snd` without doors | **Compose**: a mod `.snd.lua` taking `waggon_modern` without `openDoors`/`closeDoors` |
| I2 | Driving-car doors | The driving cars have doors but stay silent at stations | `openDoors`, `closeDoors` | `_waggon_modern_opendoor.wav` / `closedoor.wav`, as `cabcar_modern.snd` does | **Compose**: driving-car sound set = `train_electric_modern` + these two events |
| I3 | Traction | Revving up at start, then holding speed | `accelerate` track driven by `speed01 × power01`, `drive` track by `speed01` | `train_electric_modern_*.wav` | **Reuse**. Useful option: a dedicated inverter sound (U1) |
| I4 | Rolling and rail joints | Presence of the train at all speeds | Track on `speed01`, `clacks` event | `_waggon_modern.wav`, `clack/modern` | **Reuse** |
| I5 | Braking and stopping | Friction at the end of the stop | `Brake` track, driven by `brakeDecelSmoothed` and `speed` | `train_electric_modern/_brakes.wav` | **Reuse** |

### Useful

| # | Sound | Role | Trigger | Reference | Choice |
|---|---|---|---|---|---|
| U1 | Inverter song | Signature of a modern EMU, at start and during electric braking | Custom track: volume by `power01` or `brakeDecel` (like `accelerationOnlyTrackUpdate` / `decelerationOnlyTrackUpdate`), pitch by `speed01` | No MI20 reference. To be modelled on a recent Alstom EMU, with a freely licensed recording or synthesis | **Create**, presented as an interpretation |
| U2 | Door-closing warning | Sound signal before departure, very much expected on an RER | Custom track opened during `doorAnimationInfo` (closing). Or `closeDoors` with a WAV that starts with the beep then runs into the closing | Paris-region trains give a signal before closing, but **the MI20's is not documented** | **Create**, generic and unattributed tone |
| U3 | Own horn | Make the MI20 distinct | `horn` (departure from a station only) | Not documented | **Reuse** one of the 16 base-game horns (`horn_1` to `horn_16`), chosen by ear. A created sound only if a reliable source appears |
| U4 | Compressor and air conditioning when stopped | Background noise at stations, a living train | Track, volume opened when `speed` is near 0 (or by `timeStanding`) | Air conditioning attested; compressor assumed | **Create** a soft loop. The base game has none |
| U5 | Mass of the double-deck cars | Deeper joints on the heavy bodies | `clacks`: the pitch already depends on weight | Computed by the engine | **No sound**: check that the declared weights are realistic |

### Optional

| # | Sound | Role | Trigger | Reference | Choice |
|---|---|---|---|---|---|
| F1 | Squeal in curves | Tight curves and switches | `Squeal` track, already present | `wheels_ringing1/2.wav` | **Reuse** (already in place) |
| F2 | Tunnel resonance | The RER B runs underground | Custom track guarded by `inTunnel` | — | **Create** a muffled variant of the rolling. A novelty with no equivalent in the base game: to be tried |
| F3 | "Next stop" announcement or chime | Line atmosphere | No reliable trigger on board; `approachingStation` exists, but a custom event is not guaranteed (limit 1) | Real announcements: voices of staff or operators, **rights to respect** | Set aside for now. A short "chime" track remains possible if the U2 test succeeds |
| F4 | Voltage change (phase break) | Change from 1.5 kV to 25 kV in the north of the line | No variable available | — | **Not feasible** in the engine |
| F5 | Pantograph | Clunk when raised | No power-on event | — | **Not feasible** |

## 5. Proposed order of work

1. **I1, I2**: two `.snd.lua` in the mod, wired by `build.py`, with no new sound. Fixes both anomalies.
2. **Technical test**: a custom track guarded by `doorAnimationInfo`, and an `addEventCustom`. It decides how to do U2 and F3.
3. **U2, U3, U4**.
4. **U1**, the longest to make credible.
5. **F2**, if time allows.

Checks planned at each step: WAV format (mono, 16-bit, 48 kHz) checked by script, `check_mod.py`, and a listen in game.

## 6. TF2 version

TF2 uses its own sound sets (`train_electric_modern`, `waggon_modern`, `horn_2` horn, chosen in `export_tf2.py`). Its audio rules were not studied here: separate pass.

## 7. Done: I1 and I2 (2026-12-18)

- `build.py` generates two sound sets in `content/vehicle/train/mi20/sound/`, made only of base-game WAV files (`::/` paths):
  - `mi20_lead.snd.lua`: `train_electric_modern` unchanged, plus the `openDoors`/`closeDoors` events of `waggon_modern`, as `cabcar_modern` does. Used by the 5 driving-car models (`mi20_lead`, `mi20_lead7`, `mi20_lead_essai`, `mi20c_lead`, `mi20c_lead7`).
  - `mi20_souf.snd.lua`: `waggon_modern` without the door events. Used by the 3 bellows.
- The cars keep the base game's `waggon_modern`.
- Checks: build rc = 0; `check_mod.py`: 0 missing references, 1117 files (+2); the 33 files named in the two sound sets exist in the base game; Lua syntax validated.
- Not checked in game: resolution of `::/` paths inside a mod sound set (the base game uses relative paths, the Concorde DLC `::/scripts/...`).
- TF2 not concerned: `export_tf2.py` chooses its own sound sets.

## 8. Production plan (2026-12-18)

### 8.1 In-game check of I1/I2: not done

I did not launch the game: the brief forbids costly tests and any change to the game's configuration, and the staging folder is not up to date. Protocol for you to follow, after rebuilding and installing:

1. An MI20 train on a two-station line, camera less than 10 m from a stopped driving car: the doors must be heard opening then closing.
2. Same thing near a bellows: no door noise, only the rolling as it passes.
3. If a driving car or a bellows is silent, or if the game log (`stdout.txt`) reports a missing file, then `::/` is not resolved in a mod sound set. Fallback: `/vehicle/...` paths, which the base game uses and which the MI 2N mod uses for its own files.

Favourable clue already obtained: the installed MI 2N mod loads a sound script prefixed by its identifier (`mi2n_1::/vehicle/train/mi2n/sound/tf2_soundsets.script@track`). So the game does resolve `<mod>::/` prefixes in a sound set. The bare `::/` prefix is not proven yet.

### 8.2 The local MI 2N mod (`mods/6443911`)

**Rights, to settle before any reuse.** According to its description, the sound set is by **Polatouche** and the TF3 conversion by **Lorenzo**. The motor files carry the `z20500_` prefix, so recordings of a Z 20500 of unknown origin. No licence is given. The authors' **written consent** is needed, with a mention in the MI20's credits. Without consent, this mod is only a listening reference.

**What it proves technically.** A mod sound set can drive each track through a custom script (`addTrackCustom`), with several motor layers taking over from each other by speed and multiplied by power (or braking). This is the pattern to reuse for U1.

**Analysis of the 29 files.** All are mono, 16-bit, 48 kHz: compliant. No peak clips clearly, but several reach 0 dBFS: the level will need lowering by 3 dB when resampling.

| File(s) | Length | Measured content | Use for the MI20 | Processing |
|---|---|---|---|---|
| `ouverture_porte_mi2n` / `fermeture_porte_mi2n` | 3.9 / 4.3 s | MI 2N doors, double-deck RER family. Peak at 1,078 Hz in the closing: probable warning beep, to confirm by listening | **Improved I2** and **U2**: replace the base game's generic doors | Cut the silences; pitch −0.5 semitone (wider doors: 1.65 m); if the beep can be separated, isolate it for U2, otherwise keep the block |
| `sifflet_1` to `_8` | 0.5 to 2.6 s | Two-tone horn, between 740 and 1,420 Hz | **U3** horn | Keep 3 clean variants; pitch −1 semitone to tell them apart from the MI 2N; normalise to −14 dBFS RMS |
| `part_1` to `_8` + `silence` | 0.1 to 0.17 s | Joint knocks between 125 and 400 Hz | **I4** rail joints | Taken as they are, with the silence alternation (one in two) that spaces the knocks |
| `souffle_mi2n` | 8.1 s | Rolling rush between 100 and 340 Hz | **I4** rolling layer | Loop seam to redo (gap of 0.48): 0.5 s crossfade |
| `ventilation_mi2n` | 1.5 s | Ventilation, peaks at 380 and 1,150 Hz | **U4** air conditioning | Too short: loop extended to 8 s by offset overlap and fade; 3 kHz low-pass filter |
| `wheel_ringing` | 3.1 s | Squeal | **F1** squeal | Seam to redo (0.81) |
| `brakes` | 2.4 s | High-pitched friction, 5–6 kHz | **I5** braking | As is, gain to set in game |
| `z20500_moteur1bis2` to `4bis` | 2.9 to 5.9 s | Motor hum between 110 and 700 Hz, loops already clean | **U1** mechanical layer (motors and gears) under the inverter song | Kept as a low layer, gain halved |
| `z20500_hacheur1` / `_2` | 4.0 / 4.6 s | Fixed line at 597 Hz and harmonics: GTO thyristor chopper | **Rejected**: signature of a technology the MI20 does not have | — |

### 8.3 Z 58000 recordings to look for

The Z 58000 (RER NG) is the closest relative available: Alstom, double-deck, Île-de-France, in service since 2025. That its traction chain is close to the MI20's remains **an unsourced hypothesis**.

**Common quality criteria:**
- recording without music or commentary;
- little wind;
- no announcement over the useful passage;
- at least 44.1 kHz at the source;
- for outdoor recordings, microphone still on the platform, 5–15 m from the track;
- no visible clipping on the waveform.

| # | Phase | What is extracted | Useful length | Need | Specific criteria |
|---|---|---|---|---|---|
| Z1 | Start from the platform, 0 to 40 km/h | Rise of the inverter song (→ U1, pitch tied to speed) | 15–25 s | Essential | The train passes the microphone; recording without the horn |
| Z2 | Arrival and electric braking, 60 to 0 km/h | Falling song then final friction (→ U1 braking, I5) | 15–20 s | Essential | Same microphone position as Z1 |
| Z3 | Non-stop pass at 80–120 km/h | Rolling and rush (→ I4) | 5–10 s | Useful | Station passed without stopping; little usable Doppler effect |
| Z4 | Doors: opening, signal, closing | Closing warning signal (→ U2) | 5–8 s | Useful | Outside, near a door; signal without voice over it |
| Z5 | Stopped at a station, doors closed | Air conditioning and compressor (→ U4) | 20–30 s | Optional | Quiet platform |
| Z6 | Horn | Warning horn (→ U3) | 1–3 s | Optional | Isolated |
| Z7 | Inside, running | Listening reference only: the engine has no interior sound | — | Reference | — |

**Sources found on 2026-12-18:**

| Source | Result | Reuse |
|---|---|---|
| YouTube, search "Z58000 RER NG" | At least 19 videos, including "RER E - Départ d'un Z58000 (RER NG) - Pantin" (Malick Express, 0:35, https://www.youtube.com/watch?v=HuCooqUxw8s: Z1 candidate), "LES Z58000 (RER NG) DE LA LIGNE E DU RER" (yaan_tc_off, 10:23, https://www.youtube.com/watch?v=d-zqm3HhRKM), "RER NG (Z58000 et Z58500) : RER D et E" (Mad Train, 10:35, https://www.youtube.com/watch?v=KWboESs5M0A), and on-board journeys of 10 to 62 min (Z7) | Standard YouTube licence: **all rights reserved**. The Creative Commons filter returns **no results**. Reuse only with the **written consent of each video author**, credited in the mod. Downloading forbidden by YouTube's terms, unless the author provides the file |
| Freesound ("RER NG", "Z58000", "RER E", "francilien") | No Z 58000 recording | — |
| Wikimedia Commons | No video for "Z 58000"; category does not exist; audio search unavailable at the time | To redo |
| Internet Archive | Not readable without a full browser | To redo |

**Freely licensed fallbacks** (Freesound, checked on 2026-12-18):
- "Xtrap depart.mp3" (Tanoseki), https://freesound.org/people/Tanoseki/sounds/69560/: departure of an X'Trapolis (Alstom) in Melbourne, CC BY 3.0. Same manufacturer family, **MP3** (quality to check) → U1.
- "RER_A_Gare_Lyon" (nicotep), https://freesound.org/people/nicotep/sounds/883496/: arrival and braking of an RER A, CC0 → I5, U1 braking. Train type not stated.
- "220531_1923_FR_TrainPlatform" and "230106_2298_FR_TrainPlatform" (kevp888), https://freesound.org/people/kevp888/sounds/636730/ and /668665/: Paris suburban platforms, binaural recording, CC BY 4.0. A binaural recording must be brought down to mono → Z3, Z5.
- "Train - inside ambiance - calm - not moving and departure" (ValentinPetiteau), https://freesound.org/people/ValentinPetiteau/sounds/656621/: interior when stopped then departure, CC0 → reference or U4.

For CC BY licences, credit in the mod's description is mandatory.

### 8.4 Tools

| Tool | Status | Role |
|---|---|---|
| FFmpeg 9.1 (full build) | **Installed** | Conversion to mono 16-bit / 48 kHz (`-ac 1 -ar 48000 -sample_fmt s16`); pitch without changing length (`rubberband`) or with it (`asetrate`); `equalizer`, `highpass`, `lowpass` filters; denoising (`afftdn`, `anlmdn`); loudness measurement (`loudnorm`); fades (`acrossfade`) |
| Python 3.14 with numpy, scipy, matplotlib | **Installed** | Analysis (levels, spectrum, seams), cutting, loops by crossfade, layering, check spectrograms, synthesis of a fallback inverter song |
| Audacity | **Installed** | Listening, locating passages, checking by ear |
| Lua 5.4 + luac | **Installed** | Syntax of the sound sets and of the track script |
| `build.py`, `check_mod.py` | **Existing** | Generation of the `.snd.lua` files and copying of the WAV files; reference checks (to extend to `.wav`) |
| pyloudnorm | To install (`pip`), optional | Perceived loudness (LUFS), if RMS is not enough to even out levels |
| yt-dlp | **Not installed, to use only with a video author's written consent** | Get the audio track of an authorised video, when the author does not provide the file |
| `audio/sources.csv` | To write | Register of each source: URL, author, licence, consent, date, excerpt used |
| `audio_build.py` | To write | Reproducible chain: sources → cutting → processing → final WAV files in `mod/sound/`; one file per sound, settings at the top of the script |
| `check_audio.py` | To write | Check of the delivered WAV files: mono, 16-bit, 48 kHz, no clipping, loop seams of the tracks, RMS level within a common range |
| MI20 track script (`.script.tl`) | To write | U1 curves: inverter and motor layers by `speed`, multiplied by `power01` (traction) or `brakeDecel` (braking), modelled on the MI 2N and `multiplyTrackUpdate` |

### 8.5 Updated plan

| Step | Content | Depends on |
|---|---|---|
| P0 | In-game test of I1/I2 (§ 8.1) | You |
| P1 | Consent requests: Polatouche and Lorenzo (MI 2N sounds); 2 or 3 Z 58000 video authors for Z1, Z2, Z4 | You: these are messages sent in your name |
| P2 | Write `sources.csv`, `audio_build.py`, `check_audio.py` | — |
| P3 | Doors (improved I2) and warning (U2) from the MI 2N, or from Z4 | Consent P1, otherwise base-game doors kept |
| P4 | Horn (U3) | P1, otherwise a base-game horn chosen by ear |
| P5 | Rolling, joints, squeal, brakes (I4, I5, F1) | P1, otherwise base game (already in place) |
| P6 | Traction (U1): inverter song (Z1/Z2, or X'Trapolis CC BY, or synthesis) over a motor layer, and track script | P1; otherwise free fallbacks or synthesis |
| P7 | Air conditioning when stopped (U4) | P1 or CC0 fallback |
| P8 | Integration in `build.py`, checks, in-game test, credits in `modinfo.json` and the description | P3 to P7 |

**Unchanged:**
- **Custom events**: to be validated by the technical test of § 5. If the test fails, U2 goes into the `closeDoors` WAV, with the beep first.
- **Announcements, phase break, pantograph**: set aside.
