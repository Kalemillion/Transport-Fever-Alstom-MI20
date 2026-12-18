# MI20 — in-depth technical file

*[Français](dossier_technique.md) · English*

**Rolling stock:** MI20 / former MING project — interconnection stock for the RER B  
**Documentation status:** 10 December 2026  
**Scope:** train architecture, dimensions, bodies, doors, bogies, current collection, traction, braking, interior fittings, on-board systems, safety, testing and limits of the public documentation.  
**Documentation rule:** no Wikimedia source is used.

---

## Key warning on dimensional accuracy

A request for values "to the centimetre" requires telling apart **the precision with which a value is written** from **the precision its source actually guarantees**.

The official public documents available mainly give:

- a length of **104 m** for a single unit;
- an outside width of **3 m**;
- a floor height of **1,150 mm** in the 2017 infrastructure adaptation studies;
- a door width of **1.65 m** in the specialist railway press;
- a length of **19.25 m** for each of the end vehicles, also in *Rail Passion*.

These values are not all of the same kind. The first two are published as rounded nominal values, with no tolerance and no dimensioned definition drawing. The last two are more precise, but rest on a specialist press source and not on a public manufacturer's drawing.

**So, with the public documents found, it is not possible to honestly give every dimension of the MI20 to the centimetre.** In particular, I found no dimensioned general arrangement drawing, no overall drawing of the seven vehicles, no body drawing, no table of wheelbases and no dimensioned cross-section by Alstom/CAF.

In this file:

- **"published value"** means the figure appears in the source;
- **"conversion"** means the value was simply converted to centimetres, with no gain in precision;
- **"documented centimetre precision"** means the source gives a dimension with centimetre resolution;
- **"to be confirmed"** means a figure is in circulation, but is not backed by a strong enough primary source.

`104 m = 10,400 cm` must not be read as a guaranteed length of 10,400 cm. It is only the arithmetic conversion of the rounded value communicated.

## 1. Identification and general definition

The MI20 is the new interconnection stock meant to replace the MI79 and MI84 across the whole RER B. Its full name is **Matériel d'interconnexion commandé en 2020** (interconnection stock ordered in 2020). It was previously called **MING**, for Matériel interconnecté nouvelle génération (new-generation interconnected stock).

The contract is carried out by the **Alstom / CAF** consortium, for a RATP / SNCF Voyageurs purchasing group, with Île-de-France Mobilités as organising authority and funder. The firm tranche covers 146 trains: 79 for the RATP and 67 for SNCF Voyageurs. The contract was notified on 5 February 2021 and its final execution was confirmed in April 2021. The contract amount communicated is 2.56 billion euros.

### Summary sheet

| Parameter | Published value | Comment |
|---|---:|---|
| Designation | MI20 | Former project name: MING / MI NG |
| Line | RER B | Stock designed for line B |
| Manufacturers | Alstom / CAF | Industrial consortium |
| Operators | RATP / SNCF Voyageurs | Shared operation |
| Firm order | 146 trains | 79 RATP + 67 SNCF Voyageurs |
| Optional tranche | Up to 34 trains | Not to be confused with the firm tranche |
| Length of a single unit | About 104 m | Rounded official value |
| Formation | 7 short cars | Instead of 4 long ones on MI79/MI84 |
| Outside width | 3 m | Rounded nominal official value |
| Top speed | 120 km/h | Official characteristic |
| Power supply | 1,500 V DC / 25 kV AC, 50 Hz | Dual-voltage stock |
| Passenger capacity | 1,063 | Official sheet of 7 May 2026 |
| Seats | 342 | Official sheet of 7 May 2026 |
| Doors | 14 per side | Two doors per car and per side, according to the published description |
| Target entry into service | Late 2028 | Public target announced on 7 May 2026, to be told apart from a guaranteed date |

Main sources: [Alstom / IDFM / RATP / SNCF Voyageurs, press release of 7 May 2026](https://www.alstom.com/fr/press-releases-news/2026/5/le-mi20-futur-train-du-rer-b-se-devoile); [IDFM ICMA 2026 green financing report, October 2026](https://www.iledefrance-mobilites.fr/medias/portail-idfm/M0x4agE3_SSNYWBh_IDFM-ICMA-2026-FR-DEFINITIVE.pdf); [IDFM, final launch of the contract, 14 April 2021](https://presse.iledefrance-mobilites.fr/le-marche-des-nouveaux-trains-du-rer-b-est-definitivement-lance/?lang=fr).

## 2. Dimensions: precision table and state of the evidence

### 2.1 General dimensions of the single unit

| Dimension | Known value | Conversion to cm | Precision actually available | Status |
|---|---:|---:|---|---|
| Length of a single unit | 104 m | 10,400 cm | Official value rounded to the metre; no tolerance published | Confirmed, not dimensioned to the cm |
| Outside width | 3 m | 300 cm | Official value rounded to the metre; no measuring point or tolerance published | Confirmed, not dimensioned to the cm |
| Overall height | Not found | — | No dimensioned public manufacturer drawing | Unknown |
| Height of the body alone | Not found | — | No published dimension | Unknown |
| Roof height above rail | Not found | — | No published dimension | Unknown |
| Height with pantograph lowered | Not found | — | No published dimension | Unknown |
| Height with pantograph raised | Not found | — | No published dimension | Unknown |
| Maximum width at mirrors / fittings | Not found | — | No published dimension | Unknown |
| Length over buffers / couplers | Not found | — | No public manufacturer dimension | Unknown |
| Track gauge | 1,435 mm | 143.5 cm | Standard nominal value of the network; not a body dimension | Network reference |

The official communication of 7 May 2026 explicitly gives **104 m** and **3 m**. IDFM's ICMA 2026 report, published in October 2026, still uses the wording **"about 104 m"**. This wording confirms that the public value is an envelope or communication dimension, not a manufacturing dimension certified to the centimetre.

A value of **104.1 m** is also found in secondary tables on the Internet. I found no primary Alstom/CAF drawing or IDFM/RATP document establishing it. So it is not kept as a verified value in this file.

### 2.2 Dimensions of the end vehicles

*Rail Passion*, in its article of 14 July 2026 on the first run, states that the two end vehicles with a cab are **19.25 m** long each and each rest on two two-motor bogies.

| Item | Reported value | Conversion | Quality of evidence |
|---|---:|---:|---|
| End vehicle with cab | 19.25 m | 1,925 cm | Specialist press; no public dimensioned manufacturer drawing |
| Number of end vehicles | 2 | — | Visible and described architecture |
| Bogies per end vehicle | 2 | — | Specialist press |
| Motorisation of the end bogies | Two-motor | — | Specialist press; motor details not published |

**Important limit:** the individual lengths of the five intermediate vehicles are not published in the sources consulted. It would be wrong to share the rest of the total length between these five vehicles by a simple average: the single- and double-deck bodies may have different lengths and interfaces.

### 2.3 Doors and access

| Parameter | Value | Conversion / calculation | Status |
|---|---:|---:|---|
| Doors per side | 14 | — | Confirmed by Alstom / IDFM |
| Doors per car and per side | 2 | — | Deduced from the 7-car formation and the specialist description |
| Width of a door | 1.65 m | 165 cm | Reported by *Rail Passion* |
| Number of leaves | 2 | — | Double leaf according to *Rail Passion* |
| Sum of the nominal widths of the 14 doors on one side | 23.10 m | 2,310 cm | Arithmetic: 14 × 165 cm; does not correspond to an open body length |
| Share of the length given to access zones | 22 % | About 22.88 m out of 104 m | Official percentage; conversion for indication only |

The 23.10 m figure is a sum of nominal opening widths. It must not be confused with the 22 % of train length given to access zones: these are two different quantities.

That the MI20 has 14 doors per side, against 16 on MI79/MI84, does not mean its exchange capacity falls. The doors announced at 1.65 m are wider than those of the current stock. The 1.65 m width is however not given in the official identity sheet of 7 May 2026; it comes from the specialist press.

### 2.4 Passages and internal circulation

| Item | Known value | Comment |
|---|---:|---|
| Aisle of the single-deck intermediate cars | Almost 1 m | Official wording; exact value not published |
| Width of the gangways | Not dimensioned | Presented as wide and without classic partitioning |
| Clear height of the passages | Not published | No dimensioned section drawing found |
| Width of the stairs | Not published | No dimensioned drawing found |
| Width of the landings between decks | Not published | No dimensioned drawing found |
| Dimensions of the wheelchair spaces | Not published | Number of places given, but no dimensions |

### 2.5 Floor height and platform-train interface

A document of the Île-de-France Region approved in 2017 as part of the RER B adaptation studies gives an important technical dimension: the MING must suit stock with a **floor at 1,150 mm**, with platforms at a nominal height of **1,100 mm**.

| Parameter | Value in the 2017 document | Conversion |
|---|---:|---:|
| Reference floor height | 1,150 mm | 115 cm |
| Nominal platform height | 1,100 mm | 110 cm |
| Nominal difference | 50 mm | 5 cm |

**Caution:** this is a design and infrastructure-interface figure from the 2017 MING studies. I found no 2026 manufacturer sheet confirming that the final floor height of every MI20 car is strictly 115 cm above the running surface. Level access and the alternation of decks also make it necessary to tell apart the access level, the upper and lower floors of the double-deck cars, and the floor level relative to the rail.

The same 2017 documentation deals with platform adaptations in the absence of moving steps. On its own, it does not confirm the final design of a possible moving step on the final version of the MI20. The more recent design documents and presentations are not enough to give the stroke or kinematics of such a device.

### 2.6 Loading gauge and dynamic envelope

The 2016-2017 study documents mention a reference gauge **FR3.3**, linked to a double-deck stock hypothesis. The stock is described as taller and wider than the MI79/MI84.

FR3.3 is a railway gauge designation: **it is not a 3.30 m width** and must not be used as a body dimension.

The infrastructure adaptations identified in 2017 included:

- clearing the gauge in tunnels and structures;
- reworking the platforms in height and horizontal gap;
- strengthening some electrical installations;
- strengthening some engineering structures;
- treating gauge infringement points in the vaults between Port-Royal and Denfert-Rochereau (about 17 m of length identified) and between Bourg-la-Reine and Parc-de-Sceaux (about 10 m identified).

These structure treatment lengths are not train dimensions. They show the gauge constraint of the stock.

### 2.7 Bogie and running-gear dimensions: what is missing

I found no public primary source giving the following dimensions:

- bogie wheelbase;
- distance between bogie pivots of a car;
- new wheel diameter;
- minimum wheel diameter in service;
- tread width;
- axle length;
- lateral and vertical travel;
- coupling height;
- minimum admissible curve radius;
- maximum yaw angle;
- body displacement limits;
- exact dynamic gauge profile.

A bogie wheelbase of **2.40 m** is found in non-primary tables. I found no confirmation in an Alstom/CAF document, a bogie manual or an accessible approval file. So it is left **unverified**.

---

## 3. Mechanical formation and body architecture

### 3.1 Seven short cars

The MI20 is made of seven short cars, where the MI79 and MI84 have four longer cars. This architecture is not an aesthetic choice: it answers the curved platforms of the RER B, especially on the former Sceaux line.

A long body can show large platform-train gaps at its ends when stopped in a curve. Shorter bodies reduce the chord length and follow the local geometry of the track and platform better.

The RER B line committee presentation of 27 November 2023 contains a diagram comparing the long MI79/MI84 bodies with the short MI20 bodies. The document shows the benefit of this shorter body length in limiting gaps at curved platforms.

### 3.2 Alternation of decks

The train alternates single-deck spaces and double-deck cars. The official presentation sheet describes:

- wide level-access zones, meant for passengers with luggage, pushchairs and people with reduced mobility;
- double-deck zones, which offer more seats;
- short, open "metro"-type gangway zones, with longitudinal seats and grab bars.

The public documents confirm the alternation, but I found no dimensioned manufacturer drawing giving the exact length of each car or the detailed deck-by-deck sequence for the series version.

Not to be confused:

- **floor level**: height of a passenger floor relative to the rail;
- **single- or double-deck car**: organisation of the interior space;
- **outside gauge**: maximum envelope of the vehicle;
- **dynamic gauge**: envelope swept in motion, suspension included.

### 3.3 BOA architecture and gangways

The MI20 is presented as **BOA**-type stock (walk-through). The aim is to let passengers move freely from one car to the next, without the classic separations that lock the flow into each body.

The advantages put forward are:

- a more even distribution of passengers;
- a clear interior perspective;
- a sense of continuity of the train;
- fewer congestion areas at the car ends;
- a better chance of using the full capacity of the train.

Alstom's press release of May 2026 mentions a continuous ceiling between the first deck and the gangways, and aisles close to one metre in the single-deck intermediate cars.

I found no official document precisely describing the kinematics of the bellows, the gangway seals, the protections against relative movement, the sealing requirements or the exact geometry of the articulation.

**Jacobs bogies:** the term BOA is not enough to show that every articulation rests on Jacobs bogies. No complete public running-gear drawing was found; it would be going too far to describe the whole architecture as Jacobs bogies without that drawing.

### 3.4 End vehicles and cabs

*Rail Passion* reports that each end vehicle with a cab is 19.25 m long and rests on two two-motor bogies. Each end vehicle also carries a pantograph on its roof.

This is the only precise enough public information found on the leading vehicles. Still missing:

- the body drawing;
- the empty mass;
- the loaded mass;
- the position of the bogie pivots;
- the dimensions of the driving compartment;
- the volume of the equipment boxes;
- the full layout of underframe and roof equipment.

---

## 4. Bogies, axles and running gear

### 4.1 Documented information

| Item | Available data | Source / reservation |
|---|---|---|
| Bogies of the end vehicles | Two bogies per end car | *Rail Passion*, July 2026 |
| Motorisation of the end bogies | Two-motor bogies | *Rail Passion*, July 2026 |
| Axle load | About +8 % compared with existing passenger trains | RATP presentation at the IMGC technical day, 19 November 2026 |
| Total number of bogies | Not established | No public running-gear drawing |
| Total number of axles | Not established | No public running-gear drawing |
| Distribution of motor bogies | Not established | Only the bogies of the end vehicles are described in the specialist source consulted |
| Type of suspension | Not established | No public bogie manual |
| Wheel diameter | Not established | No public running-gear sheet |

### 4.2 Axle load

An RATP presentation of 19 November 2026 states an increase of about **8 % in axle load** compared with existing passenger trains.

This figure matters for engineering structures. It does not give the absolute load in tonnes per axle, however. To get that value, one would need at least:

- the empty and loaded mass of each car;
- the distribution of masses between bogies;
- the distribution of vertical forces between axles;
- the passenger load assumptions used;
- the manufacturing tolerances and weighing conditions.

No absolute mass per axle is given in the RATP presentation consulted.

### 4.3 Data needed for a real bogie sheet

The information below would be needed to model the train in railway software or to check its interaction with the track:

| Data expected | Use |
|---|---|
| Bogie general arrangement | Geometry, components, interfaces with the body |
| Wheelbase | Curving behaviour and geometric fit |
| Wheel diameter | Kinematics, braking, wear |
| Bogie mass | Unsprung mass / axle load |
| Type of primary suspension | Wheel-rail dynamics |
| Type of secondary suspension | Comfort and body movements |
| Admissible travel | Dynamic gauge check |
| Minimum radius | Compatibility with the RER B curves |
| Motors and gearboxes | Traction, maintenance and tractive effort at the wheel |
| Discs and calipers | Mechanical braking |

---

## 5. Current collection and power supply

### 5.1 Dual voltage

The MI20 is a dual-voltage EMU meant to run over the whole of line B:

| Domain | Supply |
|---|---|
| RATP network | 1,500 V DC |
| SNCF network | 25 kV AC, 50 Hz |

Dual-voltage compatibility is confirmed by IDFM's ICMA 2026 report and by the 2024 green financing report.

### 5.2 Pantographs

The *Rail Passion* article of 14 July 2026 states that a pantograph is fitted on the roof of each of the two end vehicles and that both are raised in normal operation.

| Item | Information available |
|---|---|
| Number of pantographs reported | 2 |
| Location | One per end vehicle, according to *Rail Passion* |
| Normal position reported | Both raised |
| Pantograph reference | Not published |
| Collector strip width | Not published |
| Contact force | Not published |
| Maximum admissible current | Not published |
| Control mode | Not published |

**Important correction:** I have no strong enough source to state that the MI20 raises a single pantograph under 25 kV and two under 1,500 V. On the contrary, the specialist source consulted states that both pantographs are raised in normal operation. The exact collection logic depending on the voltage, any restrictions and the electrical diagram are not available in the public documents consulted.

### 5.3 High-voltage chain

The following items were not found in the available public documents:

- type and reference of the main circuit breakers;
- configuration of the disconnectors;
- switching architecture between 1,500 V DC and 25 kV AC;
- characteristics of the main transformer;
- number and power of the auxiliary converters;
- rectification and filtering;
- internal DC bus voltages;
- surge protections;
- roof earthing;
- maximum current at the pantograph;
- power drawn from the catenary.

The stock must cross the supply boundary between the two networks without changing trains. The exact voltage transition procedure and its automation are not detailed in the public sheets.

---

## 6. Traction and performance

### 6.1 What is established

| Parameter | Value |
|---|---:|
| Top speed | 120 km/h |
| Motorisation | Electric |
| Supply | 1,500 V DC / 25 kV AC 50 Hz |
| End bogies | Two-motor, according to *Rail Passion* |
| Total continuous power | Not confirmed by a public primary source |
| Total number of motors | Not established |
| Acceleration | Not published |
| Starting tractive effort | Not published |
| Maximum effort at the wheel | Not published |
| Effort-speed curve | Not published |

A power of **4,800 kW** is found in some secondary online databases. I found no confirmation in Alstom/CAF technical documentation, an official presentation sheet or a precise enough RATP/IDFM document. So this value is not kept as a validated characteristic.

### 6.2 Unpublished performance

To compare the MI20 objectively with the MI79/MI84, one would need:

- effort-speed curve at 1,500 V and at 25 kV;
- continuous power and one-hour power;
- starting effort;
- acceleration depending on load;
- effort limitation depending on adhesion;
- transition speed between traction regimes;
- motorisation ratio;
- efficiency of the traction chain;
- consumption in kWh/train-km and kWh/seat-km.

None of these figures was found in the public documents used.

---

## 7. Braking

The 2024 IDFM report, taken up in the ICMA 2026 report, states that the MI20 relies **very largely on electric braking**. The stated aim is to reduce the particle emissions produced by mechanical parts.

This wording establishes that electric braking dominates, but does not allow one to deduce the exact type of electric brake or how the energy is dissipated or recovered.

### 7.1 Confirmed information

- electric braking dominates;
- dynamic braking tests are carried out at CEF2;
- the test campaigns must check braking performance and the train's behaviour up to 120 km/h.

### 7.2 Unpublished information

I found no figures on:

| Parameter | Availability |
|---|---|
| Service deceleration | Not published |
| Emergency deceleration | Not published |
| Stopping distance at 120 km/h | Not published |
| Deceleration curve | Not published |
| Electric / pneumatic brake split | Not published |
| Regenerative braking | Not explicitly confirmed |
| Rheostatic braking | Not confirmed |
| Parking brake | Not detailed |
| Emergency brake per car | Not detailed |
| Wheel-slide protection and slip logic | Not detailed |
| Number and dimensions of discs | Not published |
| Type of pads | Not published |
| Expected wear of parts | Not published |

"Mostly electric braking" must not be confused with "full energy recovery". The IDFM report does not say whether the energy is always returned to the network, dissipated in resistors or used in a mixed way.

---

## 8. Heated floor: detailed supplier documentation

A particularly interesting supplier technical document was found:

**SATYS Interiors Railway — "Heating floors – MI20", technical and commercial offer F.19016-OTC-02-G, reference 2066Q, addressed to CAF, revision G of 1 September 2022.**

The document is a **supplier offer** for the design, testing, industrialisation and manufacture of heated floor panels. It is neither the full definition file of the train nor proof that each option was kept as is in the series configuration. Some interfaces are explicitly described as "not finalised" in the offer.

Source available: [SATYS Interiors Railway Offer MI20, document F.19016-OTC-02-G, hosted on Scribd](https://www.scribd.com/document/750937219/F-19016-OTC-02-G).

### 8.1 Make-up of the sandwich panel

| Layer / item | Specification in the offer | Conversion to cm |
|---|---:|---:|
| Upper aluminium sheet | AW 5754 H44, thickness 1.5 mm | 0.15 cm |
| PET foam core | PET G100, thickness 12.5 mm | 1.25 cm |
| Lower aluminium sheet | AW 3005 H44, thickness 1.0 mm | 0.10 cm |
| Combined thickness of the three dimensioned layers | 15.0 mm | 1.50 cm |
| Thermoplastic bonding film | Present, thickness not stated | Cannot be calculated |
| WARMTACT heating film | Present, thickness not stated | Cannot be calculated |
| Finished floor covering | Outside the scope of the SATYS offer | Unknown |

The combined thickness of 15 mm is the sum of the three dimensioned layers. It is not necessarily the finished thickness of the floor: the bonding films, the heating film, any finishing layers, the tolerances and the support construction must still be taken into account.

### 8.2 Thermal insulation and supports

| Item | Specification in the offer | Conversion |
|---|---:|---:|
| Tecnosil insulation | Density 45 kg/m³ | — |
| Tecnosil thickness | 20 mm | 2 cm |
| Skirting profile | Treated aluminium | — |
| Skirting height | 150 mm | 15 cm |
| Floor support | Aluminium extrusions + silicone strips | — |
| Hardness of the support strips | Shore 58 according to NF ISO 7619-1 | — |

The offer describes two mounting solutions:

1. **Without stops:** panels levelled with shims, silicone profiles bonded to the body.
2. **With stops:** fully floating floor, without shims or bonding; the stops are within CAF's scope of supply.

The September 2022 document presents both options. On its own, it does not identify the final series configuration chosen.

### 8.3 Heating films

The offer mentions WARMTACT film circuits supplied at 400 V AC:

- three-phase circuits for the films numbered 4, 5, 7, 8, 9, 12 and 13;
- single-phase circuits for the films numbered 3, 14, 15 and 17;
- 1,500 mm of cable per film, i.e. **150 cm**;
- cables protected by a braided sleeve and identified by specific labels.

For the cab floor area, SATYS offers an extra heating film behind the driver's seat:

| Item | Source dimension | Conversion |
|---|---:|---:|
| Cab heating film | 700 × 350 mm | 70 × 35 cm |

### 8.4 Temperature sensors

The offer provides six PT1000 temperature sensors per car:

- one at each end of the car, in the areas near the bogies;
- four in the central part.

The sensors are placed in a tube built into the panel core. The tube is fixed in the side structure of the panel; the sensor and its cable can be slid into the tube to ease maintenance.

**Status:** configuration described in the supplier offer of September 2022; it is not equivalent to a final series bill of materials validated in 2026.

### 8.5 Gap filler panel

The document describes a gap filler panel designed from CAF's 3D models. After a finite element analysis dated 24 June 2022, SATYS states it increased the heated area with a film of:

| Item | Source dimension | Conversion |
|---|---:|---:|
| Gap filler heating film | 1,600 × 850 mm | 160 × 85 cm |

The proposal also provides double earthing, with two DUBUIS studs and two earth cables.

### 8.6 Grab-bar interface

For the interface with the grab bars, SATYS describes treated aluminium parts meant to meet the sealing requirements. The diameter given is **116 mm**, i.e. **11.6 cm**.

The same document states that the full design of these parts was not finalised at the time of the offer. So this dimension must not be presented as a final dimension of the base of every bar in the train.

### 8.7 Tests and standards planned for the floor

The supplier lists the following qualification operations:

- finite element calculation according to EN 12663;
- static and dynamic load tests on a final floor assembly;
- two fire/smoke tests according to EN 45545-2, level HL2;
- acoustic test on a 1 m² panel sample;
- electrical test on each car;
- temperature gradient test;
- vibration test according to EN 61373;
- drop test;
- sealing test.

The offer also lists as deliverables: STEP or CATPART 3D models, general arrangement drawings and bills of materials, sub-assembly drawings, earthing map, calculation notes, lists of non-metallic materials and electrical components, electrical diagrams, wiring list, power consumption, interfaces and system technical description.

This shows that engineering documents far more detailed than the offer consulted exist, but these deliverables are not all attached to the public version of the offer.

---

## 9. Passenger layout, capacity and accessibility

### 9.1 Capacity published in May 2026

The official Alstom / IDFM / RATP / SNCF Voyageurs sheet of 7 May 2026 announces:

| Parameter | Value |
|---|---:|
| Total capacity | 1,063 passengers |
| Seats | 342 |
| Priority seats | 90 |
| Wheelchair spaces | 4 |
| Share of priority seats | About 26 % of seats |

The IDFM report of October 2026 also states that 20 % of the fixed seats are reserved for people with reduced mobility. This wording is not necessarily the same as the notion of "priority seats" in the commercial press release.

### 9.2 Contradictions between documents

Several figures have been published over the course of the project:

| Source / date | Total capacity | Seats | Wheelchair / accessibility |
|---|---:|---:|---|
| Design consultation 2021 | 1,070 | 345 | 50 % of places accessible at floor level announced |
| RER B line committee 2023 | Target +30 to +35 % | +10 to +20 % | 2 wheelchair spaces in the car behind the active cab, in the design document of that phase |
| Alstom / IDFM, 7 May 2026 | **1,063** | **342** | **4 wheelchair spaces**, 90 priority seats |
| RATP IMGC presentation, 19 November 2026 | **1,071** | +20 % seats announced | 2 wheelchair spaces; about 50 % of places accessible at floor level |

The RATP presentation of 19 November 2026 is more recent than the May 2026 press release, but it only gives a short description of the stock in a talk about an engineering structure. It gives 1,071 passengers, 2 wheelchair spaces and an axle load about 8 % higher. The manufacturer's press release of May 2026 gives 1,063 passengers, 4 wheelchair spaces and 342 seats.

I cannot establish whether the gap comes from:

- a change of configuration between two dates;
- a different capacity calculation convention;
- a difference between the reference version and the presentation version;
- a copying error in one of the presentations.

For a descriptive sheet of the train shown to the public in May 2026, the figures 1,063 / 342 / 4 wheelchair spaces are the ones to use, explicitly credited to the Alstom-IDFM press release. For an engineering base, the nominal capacity and the wheelchair configuration must be confirmed by RATP/Alstom/CAF.

### 9.3 Doors and passenger flows

The official sheet states 14 doors per side and 22 % of the length given to access zones. *Rail Passion* specifies double-leaf doors 1.65 m wide.

The manufacturer presents three main types of zones:

1. **Wide level-access zones**: luggage, pushchairs, wheelchairs and quick exchanges.
2. **Double-deck zones**: more seats and quieter on longer journeys.
3. **Metro-type zones**: short gangways, longitudinal seats and many grab bars.

### 9.4 Seats and furniture

The 2021 design consultation let the public take part in choosing the interior atmospheres. The images of the train shown in 2026 show individual seats, longitudinal seats in some zones, grab bars and stairs serving the upper and lower decks.

The public data do not give:

- the usable width of a seat;
- the seat depth;
- the seat height;
- the pitch between rows;
- the aisle width to the centimetre;
- the distribution of the 342 seats by car;
- the mass and make-up of the seats;
- the mechanical strength or the details of the anchorages.

### 9.5 Screens, cameras and sockets

| Equipment | Announced quantity |
|---|---:|
| Long dynamic line-map screens | 28 |
| Short dynamic line-map screens | 20 |
| "Travel etiquette" screens | 28 |
| **Total screens** | **76** |
| CCTV cameras | 44 |
| Double USB-C sockets | 92 |

The cameras must allow real-time transmission to the line's supervision system. The official sheet states a 50 % increase compared with the current stock.

The public sources do not give the make and model of the screens, their diagonal, resolution or display technology, the topology of the on-board Ethernet network, the camera models or the characteristics of the video storage.

---

## 10. Heating, ventilation and air conditioning

The manufacturer announces air conditioning and a heated floor throughout the train. In its general presentation of transport equipment, the RATP uses the term "ventilation réfrigérée" (refrigerated ventilation) for the MI20.

These expressions are not enough to know the exact architecture of the HVAC system. Without a subsystem sheet, the following cannot be deduced:

- the number of air handling units;
- their location per car;
- their cooling capacity;
- their heating capacity;
- the type of refrigerant;
- the fresh-air flow;
- the air change rate;
- the filtration;
- the zone control strategies;
- the temperature set points;
- the noise levels of the fans and compressors.

The 2022 SATYS documentation, on the other hand, gives details on the heated floor: aluminium/PET sandwich panels, WARMTACT films, PT1000 sensors, Tecnosil insulation and supply of the films at 400 V AC, according to the variants described in the offer.

---

## 11. Driving cab and access security

A 2021 RATP public contract describes an access control subsystem specific to the MI20 driving cabs.

It provides in particular:

- a driver identification reader (LIC) installed on the desk;
- reading of the staff member's badge;
- transmission of the information to a computer system;
- an access control box (BCA);
- extra badge readers for the cab accesses.

The device described manages the three accesses mentioned in the contract: two outside doors and one inside access. The principle is to allow unlocking only if the badge has the matching rights.

This information establishes the presence of electronic cab access control, but does not tell:

- the reader reference;
- the badge protocol;
- the radio technology;
- the BCA model;
- the degraded-mode logic;
- the fallback mechanisms in case of power loss;
- the connection to the train's computer network;
- the access logging architecture.

The desk drawing, its dimensions, the screen layout, the traction and braking controls, the door opening controls and the cab geometry are not published in the sources consulted.

---

## 12. Signalling and control-command systems

The MI20 must be able to run on a line that belongs to two operating and signalling environments: the RATP domain and the national rail network operated by SNCF Voyageurs.

The project documents state the expected compatibility with several systems:

| System | Function / context | State of knowledge |
|---|---|---|
| KCVP | Speed control used on the RER B | Adaptations of the system planned in the infrastructure documents |
| KVB / KVBP | Speed control of the national rail network | Compatibility mentioned in the project documents |
| ERTMS | European train management system | Compatibility / on-board equipment announced in the specialist project documentation |
| NExTEO | Future semi-automatic driving system of the RER B and RER D | Compatibility planned; ground deployment separate from the MI20 schedule |

Three things must be told apart:

1. **The presence of on-board equipment** in the train.
2. **Functional compatibility** with a given ground system.
3. **Activation in passenger service** after validation and deployment of the ground equipment.

The arrival of the MI20 therefore does not mean that NExTEO is automatically operational at the same time. NExTEO is a separate system programme that needs ground equipment, interfaces and dedicated tests.

The sources consulted give neither the references of the signalling computers, the software versions, the antennas, the on-board balises, the safety interfaces, the redundant architectures nor the details of the fallback modes.

---

## 13. On-board networks, passenger information and telecommunications

### 13.1 Passenger information

The train has 76 announced screens, divided between long dynamic line maps, short maps and "travel etiquette" screens.

The content may include:

- the dynamic line map;
- connections;
- exits;
- running conditions;
- service information;
- travel etiquette messages.

The project communications also mention integration with the future Unified Control Centre (CCU) and the possibility of broadcasting operating information in real time.

### 13.2 CCTV

The train announces 44 cameras. The aim is to transmit the images to the supervision system in real time.

The RER B adaptation works therefore included ground-to-train equipment and telecommunications. The infrastructure documents identify the interfaces needed for the functions carried by the future stock, including CCTV and viewing of the passenger service.

### 13.3 USB-C

92 double USB-C sockets are announced. The public document does not say whether these are 92 blocks of two connectors, 92 pairs of connectors or another way of counting. The press release explicitly uses the wording "92 prises USB-C doubles" (92 double USB-C sockets); that is the wording to keep.

### 13.4 Non-public computer data

No complete public documentation was found on:

- the on-board Ethernet network;
- the TCMS architecture;
- the video network;
- passenger communication networks;
- communication protocols;
- servers and computers;
- cybersecurity;
- separation of critical and non-critical networks;
- redundancy of the computers;
- software updates;
- software maintenance and version management.

---

## 14. Materials, mass and environment

The manufacturer states that 25 % of the materials used are recycled. The public communication does not specify the calculation method: mass, volume, economic value, or scope of components.

The 2026 IDFM report stresses that the stock aims to optimise energy consumption, ownership costs and noise. It also states that braking is mostly electric.

### Unpublished mass data

I found no verified data on:

- empty mass of the single unit;
- mass of each of the seven cars;
- mass in working order;
- maximum loaded mass;
- mass per bogie;
- mass per axle;
- centre of gravity;
- vertical load per wheel;
- mass of the roof equipment;
- mass of the traction chain.

In November 2026 the RATP communicated an axle load about 8 % higher than that of existing passenger trains, without giving the absolute value.

---

## 15. Testing, qualification and approval

### 15.1 First run and production

The first assembled train was presented on 7 May 2026 at Alstom's Crespin site and made a first run on the industrial site. The press release then stated that ten trains were in production.

The industrial split mentioned in the communications is as follows:

- CAF works in particular on the end vehicle with cab;
- Alstom builds the double-deck passenger cars and carries out industrial assembly at its Crespin site.

### 15.2 CEF2 test campaign

The progress update published on 8 December 2026 states that ten trains are used in the test programme: seven under the manufacturer's responsibility for the approval tests and three for the tests of the RATP/SNCF group.

One train joined the Tronville-en-Barrois railway test centre (CEF2) for a campaign announced to last five months and cover 25,000 km, day and night, up to 120 km/h.

The checks cover in particular:

- braking;
- traction;
- adhesion;
- dynamic behaviour;
- general operation of the stock.

### 15.3 Gauge tests on line B

Another test train was due to be brought onto line B in spring 2027 for night-time speed and gauge tests, especially on the south of the line.

The gauge checks must verify that the real stock fits the platforms, tunnels and structures, taking body and suspension movements into account.

The RER B communication describes a check method using foam strips fixed to the sides of the train to spot any contact with the infrastructure during verification runs at controlled speed.

### 15.4 Approval: 2026 regulatory source

The thematic booklet no. 2 of the Autorité de régulation des transports (ART, French transport regulator), 2026 edition, lists the MI20 in its table of rolling stock. It states:

- start of testing: 2025;
- delay observed at the start of testing: six months to one year;
- estimated authorisation date: 2028.

The ART points out that approval, in the broad sense of all technical testing and conformity steps, must be told apart from the administrative authorisation to place on the market. Authorisation is not limited to dynamic tests; it requires a full file demonstrating conformity and safety.

---

## 16. Network adaptations linked to the dimensions and characteristics of the MI20

The MI20 is wider and taller than the previous stock, while keeping a single-unit length comparable to that of the existing fleet. The 2017 infrastructure studies state that the choice of a longer train (224 m hypothesis) was set aside in favour of a taller and wider stock, to the FR3.3 gauge.

The adaptations identified in the official documents include:

- adapting the platforms to a reference floor of 1,150 mm;
- reducing the horizontal platform-train gap;
- clearing the gauge in structures;
- treating infringement points in some vaults;
- raising some SNCF platforms;
- strengthening power supply installations;
- strengthening some engineering structures;
- adapting the signalling and speed control;
- safety and evacuation adaptations in stations;
- adapting the maintenance and washing installations;
- adapting the ground-to-train telecommunications equipment.

These works are indirect proof that the width, height, load and equipment of the MI20 have a direct impact on the infrastructure. They do not, however, give the dimensioned drawing of the train itself.

---

## 17. Maintenance and fleet architecture

The IDFM report of October 2026 describes the MI20 as made of two separable elements, to keep flexibility for stabling and maintenance.

A line committee document presents operation as a single unit (US) or as a multiple unit of two single units (2US). The maximum length of two 104 m single units is therefore about 208 m, subject to the exact configuration chosen and the operating rules.

The use of the expression "two separable elements" in the IDFM report is not accompanied by a precise enough public definition diagram to identify the physical interface concerned without ambiguity. This wording must not be confused with the seven cars of a single unit.

The maintenance adaptations identified include:

- adaptation of the Massy-Palaiseau site;
- adaptation of the washing machine;
- adaptation of the maintenance accesses;
- adaptation of the stabling tracks and sidings;
- protection of the stabling sites;
- maintenance of the new roof equipment and heated floors.

The maintenance intervals, the maintenance plan per component, the mileage between overhauls, the removal times and the predictive maintenance strategy are not publicly available in the sources consulted.

---

## 18. Contradictions and historical changes in the characteristics

The documents published since 2017 do not always describe the same version of the train. The changes in definition and the capacity assumptions must be taken into account.

| Period | Characteristics / figures published | Recommended reading |
|---|---|---|
| 2016–2017 | MING, FR3.3 gauge, reference floor 1,150 mm, length comparable to the existing fleet | Initial requirements and infrastructure studies |
| 2021 | 104 m, 7 short cars, 3 m, 1,070 passengers, 345 seats | Consultation and design phase; historical figures |
| 2023 | BOA, US/2US, single/double-deck alternation, capacity +30 to +35 %, two wheelchair spaces in the diagram shown | Line committee presentation; design phase |
| 2024 | About 104 m, dual voltage, 120 km/h, two separable elements, mostly electric braking | Official IDFM financial report |
| 7 May 2026 | 104 m, 3 m, 1,063 passengers, 342 seats, 90 priority seats, 4 wheelchair spaces, 14 doors per side | Official sheet of the train presented at Crespin |
| 19 November 2026 | 104 m, 7 short cars, 1,071 passengers, two wheelchair spaces, +8 % axle load | RATP technical presentation; unexplained divergence |
| 8 December 2026 | Ten test trains, 25,000 km at CEF2, braking/traction/adhesion tests | State of the test programme |

For the characteristics describing the stock presented in May 2026, the Alstom/IDFM sheet is the most complete reference. For the industrial state and the test schedule, the December 2026 information is the most recent.

---

## 19. List of exact dimensions still missing

To truly meet a requirement of dimensions to the centimetre, the following drawings or tables would have to be obtained from the manufacturer or the purchasing group.

### 19.1 Dimensioned general drawing of the train

- total length over buffers;
- length between coupler faces;
- length of each body;
- length of each gangway;
- maximum body width;
- width at the doors;
- body-roof height;
- total height with equipment;
- total height with pantograph lowered;
- total height with pantograph raised;
- position of the roof equipment;
- mass per body.

### 19.2 Dimensioned drawing of each car

For V1 to V7:

- body length;
- body width;
- lower floor height;
- upper floor height;
- interior clear height per deck;
- aisle width;
- stair dimensions;
- usable door width;
- door clear height;
- position of the technical equipment;
- position of the bogies;
- wheelbase and distance between pivots.

### 19.3 Bogie file

- general drawing;
- wheelbase;
- diameter of new and fully worn wheels;
- mass;
- primary and secondary suspension;
- motor and gearbox;
- brake and discs;
- travel;
- vertical load;
- curve constraints.

### 19.4 Current collection and traction file

- roof drawing;
- pantograph reference;
- 25 kV single-phase diagram;
- 1,500 V DC diagram;
- maximum power and current;
- transformer;
- converters;
- motors;
- gearboxes;
- effort-speed performance.

### 19.5 Braking file

- braking diagram;
- service and emergency deceleration;
- stopping distances;
- type of electric brake;
- recovery or dissipation strategy;
- pneumatic brake;
- parking brake;
- wheel-slide protection;
- approved test values.

---

## 20. Technical documents and sources to keep

The sources below were consulted to build this file. The links do not point to Wikimedia.

### S1 — Manufacturer / consortium sheet of the MI20, 7 May 2026

[Alstom — Le MI20, futur train du RER B, se dévoile](https://www.alstom.com/fr/press-releases-news/2026/5/le-mi20-futur-train-du-rer-b-se-devoile)

Central source for the identity sheet: nominal length of 104 m, width of 3 m, seven short cars, 1,063 passengers, 342 seats, 90 priority seats, four wheelchair spaces, 14 doors per side, 76 screens, 44 cameras, 92 double USB-C sockets, air conditioning, heated floor and recycled materials.

### S2 — IDFM Green Bond / ICMA 2026 report, October 2026

[Île-de-France Mobilités — ICMA 2026 green financing report (PDF)](https://www.iledefrance-mobilites.fr/medias/portail-idfm/M0x4agE3_SSNYWBh_IDFM-ICMA-2026-FR-DEFINITIVE.pdf)

Recent official source for the 146 trains, the 79/67 split, the dual-voltage supply, the 120 km/h, about 104 m as a single unit, the two separable elements, the mostly electric braking and the 20 % of fixed seats reserved for people with reduced mobility.

### S3 — IDFM Green Bond 2024 report

[Île-de-France Mobilités — 2024 green financing report (PDF)](https://www.iledefrance-mobilites.fr/medias/portail-idfm/Zw_C9YF3NbkBXhbj_IDFM-GREEN-BOND-2024-FR.pdf)

Cross-check source for the basic technical characteristics, the dual voltage, the approximate length, the single- and double-deck architecture and the electric braking.

### S4 — Infrastructure adaptation studies, Île-de-France Region, 2017

[Deliberation CP 2017-383 (PDF)](https://www.iledefrance.fr/actes/deliberations/CP2017-383DEL.pdf)

Source for the reference floor at 1,150 mm, the nominal platforms at 1,100 mm, the FR3.3 gauge, the adaptations of tunnels, platforms and engineering structures. This document covers the MING hypotheses of 2016–2017: it must not be assumed that each of its interface dimensions is unchanged on the 2026 series stock.

### S5 — RER B line committee, 27 November 2023

[Île-de-France Mobilités — RER B line committee presentation (PDF)](https://www.iledefrance-mobilites.fr/medias/portail-idfm/b88ddca7-6f30-4c0e-ad7b-02f0df4f4187_20231127_Comit%C3%A9%2Bde%2Bligne%2BB_vpres.pdf)

Source for the BOA architecture, operation as US/2US, the alternation of single- and double-deck cars and the comparison diagram between long and short bodies at curved platforms.

### S6 — RATP technical presentation at the IMGC, 19 November 2026

[RATP — Le RER B, presentation at the IMGC technical day (PDF)](https://imgc.fr/documents/fonds/JT2026-09-Avenue-Reille-RER-B_M.Rudinger_RATP.pdf)

Recent technical source. Its slide presenting the MING announces 104 m, seven short cars, 1,071 passengers, two wheelchair spaces, +35 % capacity and about +8 % axle load. These figures diverge from the official sheet of 7 May 2026 and must be kept as an unresolved documentary divergence.

### S7 — Specialist article, Rail Passion, 14 July 2026

[Rail Passion — RER B : premiers tours de roues pour le MI 20](https://www.railpassion.fr/transports-urbains/rer-b-premiers-tours-de-roues-pour-le-mi-20/)

Specialist source giving in particular 19.25 m for the end vehicles, two two-motor bogies per end vehicle, two pantographs (one on each end vehicle), both raised in normal operation, and a door width of 1.65 m. The article is paywalled after its opening; the data kept are those visible in the public excerpt.

### S8 — SATYS Interiors Railway technical offer, revision G, 1 September 2022

[SATYS — Heating floors – MI20, offer F.19016-OTC-02-G, hosted on Scribd](https://www.scribd.com/document/750937219/F-19016-OTC-02-G)

Supplier document addressed to CAF on the heated floor panels of the end vehicles. Source of the precise dimensions of the aluminium/PET layers, insulation, skirting, heating films, PT1000 sensors and planned tests. **This document is a technical offer, not a final "as built" file.**

### S9 — MI20 design consultation, 2021

[Île-de-France Mobilités — MI20 design press release (PDF)](https://www.iledefrance-mobilites.fr/medias/portail-idfm/47acbf09-3794-440e-893e-341c84e2737d_CP%20design%20RER%20B%20VF.pdf)

Historical source for the capacity assumptions and the passenger consultation on the interior layout. The figures of 1,070 passengers and 345 seats predate the presentation sheet of May 2026.

### S10 — Cab access control

[Public contract — Driver identification reader and access control box system MI20](https://fr.openprocurements.com/tender/2021-systeme-de-lecteur-d-identification-du-conducteur-et-boitier-de-controle-d-acces/)

Source for the driver identification reader, the access control box and the badge readers for the cab accesses.

### S11 — Autorité de régulation des transports, rolling stock thematic booklet 2026

[ART — Study on opening to competition, thematic booklet no. 2, rolling stock (PDF)](https://www.autorite-transports.fr/wp-content/uploads/2026/06/ec2026-cahier-thematique-2-materiels-roulants.pdf)

2026 regulatory source. The authorisation table lists the MI20: start of testing in 2025, delay observed at the start of testing of six months to one year, authorisation estimated in 2028.

### S12 — RATP / line B team, state of testing, 8 December 2026

[MI20 news: first steps on the rails — RER B](https://www.rerb-leblog.fr/)

The publication of 8 December 2026 is listed in the RER B news; it details the ten test trains, CEF2, the 25,000 km campaign over five months and the network tests planned for spring 2027. If the individual page is no longer available, search for the title "Le MI20 fait ses premiers pas sur les rails" on the RER B site.

### S13 — RATP, refrigerated ventilation systems

[RATP — Climate solutions for metro, tram, bus and RER](https://www.ratp.fr/decouvrir/coulisses/au-quotidien/solutions-climatiques)

Source for the RATP terminology of refrigerated ventilation on board the future MI20. It explains why the public term "air conditioning" is not enough on its own to identify the HVAC system.

### S14 — STIF deliberation 2017/141 on the MING functional requirements

[Collection of administrative acts no. 117, part 2 (PDF)](https://www.iledefrance-mobilites.fr/medias/portail-idfm/13754c19-c8b2-48b2-accf-3a950ca601d6_RAA-117-P2.pdf)

The document confirms that the STIF board approved, on 22 March 2017, the Expression fonctionnelle des besoins (EFB, functional requirements) for the MING. However, the public version of the collection reproduces the approval deliberation, not the full appended EFB. The collection states that some unpublished annexes can be consulted at the organisation. So the full technical content of the EFB could not be used from this public copy.

### S15 — First run and official presentation

[IDFM — Découvrez le futur train du RER B](https://www.iledefrance-mobilites.fr/actualites/rerb-nouveau-train-mi20)

Institutional source with official photographs of the train and a presentation of the interior fittings.

---

## 21. Technical conclusion

The public file now allows the general architecture of the MI20 to be described fairly precisely: a dual-voltage EMU of about 104 m, made of seven short cars, wider than the MI79/MI84 stock, combining single- and double-deck spaces, a BOA architecture, 14 doors per side and a heavily renewed passenger layout.

The most interesting technical information found beyond the communication sheets is:

1. **End vehicles:** reported length of 19.25 m, two two-motor bogies per vehicle and one pantograph per end vehicle (specialist source).
2. **Current collection:** both pantographs are stated as raised in normal operation by *Rail Passion*.
3. **Platform-train interface:** reference floor of 1,150 mm and nominal platforms of 1,100 mm in the 2017 MING studies.
4. **Load:** about +8 % axle load compared with the reference fleet, according to an RATP presentation of November 2026, with no absolute value.
5. **Braking:** mostly electric braking, confirmed by IDFM.
6. **Heated floor:** a 2022 SATYS offer gives very concrete construction details: 15 mm aluminium/PET sandwich for the three dimensioned layers, 20 mm insulation, 150 mm skirting, heating films, wiring and PT1000 sensors.
7. **Cab:** driver identification reader and electronic access control, described in a 2021 public contract.
8. **Testing:** programme of 25,000 km at CEF2 at 120 km/h, checking traction, braking and adhesion.

On the other hand, the public documentation still does not allow a complete dimensional sheet to the centimetre. The major unknowns remain the overall height, the exact lengths of the five intermediate cars, the bogie drawing, the wheelbases, the wheel dimensions, the mass per body and per axle, the traction power, the performance curves and the full dimensions of the doors, stairs, aisles and gangways.

To obtain these values without extrapolation, the document to request is a **dimensioned general definition drawing of the MI20**, with the **V1–V7 formation drawing**, the **bogie drawing**, the **cross-section and dynamic gauge**, the **power electrical diagram** and the **traction/braking manuals**. The STIF deliberation 2017/141 confirms approval of the initial EFB, but the public copy consulted does not contain its full functional report.

**Assessment of the centimetre request:** only some equipment dimensions and one end-vehicle length are published with centimetre resolution. The total length of 104 m and the width of 3 m remain rounded nominal values; the overall height, the detailed dimensions of the seven bodies and the bogie dimensions are not publicly documented in the sources found.
