# Beach, sea floor, islands, rocky coast
> Part "Terrain": before you build, read all 11 files of it in full, not only this one. Rule and list: `SKILL.md`.

Measured at 16 places: Hateno bay, Lurelin, Eventide, Rist spiral, Palmorae, the south and east coast.

## Numbers to build with
**Sea level 105.9 m** everywhere (water kind 7, no flow). Two coasts: gentle beach (three quarters of the shore) and rocky coast.

| Metres from the waterline | Beach: height over the sea (typical, in brackets the middle half) | Rocky coast |
|---|---|---|
| 300 out | floor at 1 to 3 m above zero, 103 m deep | the same |
| 200 out | -68 (-15 to -80) | -99 |
| 150 out | -27 (-9 to -40) | -88 |
| 100 out | -7 (-5 to -16) | -80 |
| 60 out | -5.4 (-4.6 to -7) | -22 |
| 40 out | -3.9 (-2.8 to -5) | -17 |
| 20 out | -1.5 (-1.0 to -2.7) | -6 (-5 to -19) |
| 10 out | -0.5 | -5 |
| 5 out | -0.3 | -4.7 |
| 5 in | +0.2 | +9 |
| 10 in | +0.5 (0.3 to 0.6) | +14 |
| 20 in | +1.0 (0.6 to 1.7) | +22 |
| 30 in | +2.2 (1.1 to 3.5) | +31 |
| 40 in | +3.6 (2.4 to 7) | +44 |
| 60 in | +9 (4 to 19) | +61 |

- **The beach is almost level**: 1 degree at the waterline, 2 to 3 up to 20 m inland, then steeper. Most of it is a shelf at 106 to 109 m.
- **Underwater**: a wide shallow shelf 60 to 100 m out, 1 to 7 m deep, pale and visible through the water. Then it drops at 25 to 40 degrees to over 60 m, and on to the flat floor near zero. This edge, seen from above as light against dark blue, runs in calm curves parallel to the shore.
- **Sand width** from the water to the first green: 13 m typical (6 to 25), up to 40 and more in the bays.
- **Shape**: bays 150 to 400 m wide like bites, rounded tongues of sand between them, never a straight shore over more than 100 m. Spits curve like a hook, 20 to 60 m wide, 2 to 5 m high, with a strip of grass along the back.
- Detail on sand: flat ripples only, 5 to 15 cm at most. 2 m detail 0.1 to 0.2 m.

## Paint
| Where | Material |
|---|---|
| Sea floor, shelf, wet and dry sand | **7** (75 to 100 %), all one; no darker wet stripe is painted |
| From 10 m inland | 79 in patches (20 to 27 %), grass 0 from 30 m |
| Stony stretches, foot of rocks, round islets | 46 (gravel), islands of 5 to 20 m |
| Foot of cliffs and rocks at the water, on reefs below | **87** black barnacle rock, sprinkled with 7 and 46 |
| Cliff face | 17, or 55 in the cold north-east, 33 or 34 in Akkala, 42 or 77 on the shoulders |
Sand to gravel blends over 9 m (5 to 20), sand to grass 5 to 10 m. The gravel edge frays into single specks.

**Grass**: 25 % of the low land, height 40 to 255 (typical 164), colour `#183408`, from about 15 m inland. None on open sand.

## What stands there
| Thing | Per hectare | Notes |
|---|---|---|
| `Obj_TreePalmBeach_A_01`, `_02` (11 to 13 m wide, 18 to 21 m high) | 5.4 | in twos to fours, 4 to 6 m apart; 4 to 40 m from the water (typical 13), on 10 to 19 degrees: the **bank behind** the beach, not the flat sand |
| `Obj_TreePalmMini_A_01`, `_B_01` (5 to 7 m) | 0.8 | between the big ones |
| `Obj_TreeBanana_A_01` | 0.2 | Lurelin only |
| `FldObj_RockBeach_A_S_02` (16 x 14 x 8 high), `_A_M_01` (47 x 51 x 16), `_A_L_01` (56 x 43 x 17), `RockBeachLump_A_M_01` (20 x 15 x 3.5, flat) | 2.4 | half in the water, sunk 1 to 5 m; lines of them run out from a headland and get smaller |
| `FldObj_RockBeachWall_A_01`, `_02` (82 to 86 m wide, 38 to 71 high) | 0.4 | the cliff behind |
| `Obj_LiftRockWhite_A_01` (1.2 m) | 2.7 | |
| `FldObj_Coral_A_01` (20 x 20 x 6 high) | on the shelf | 226 in the whole game, round Lurelin and the south |
| Palm fruit, coconuts on the ground, bushes `HopBush_C` | 3.8, 0.7 | nothing small lies on the sand itself: the material adds beach stones |
Rocks: a third stand on ground over 25 degrees, 40 % are alone, the rest in heaps of 2 to 5.

## Recipe: palm shore (Eventide, 21 trees per hectare over the whole island)
134 palms and bananas on 7.7 ha, nearest neighbour 7 m (5 to 11), from 0 to 20 m above the sea, half of them above 10 m: **the palms climb the hill behind the beach**. `Obj_TreePalmBeach_A_01`, `_02` half, mini palms 29 %, `TreeBanana_A_01`, `TreeBananaMini_A_01` 16 %, then single `TreeBroadleaf_B_L_01` (37 m wide), `TreePalmJungle_A_LL_01`, `TreeDorian_A_01`, dead trees, a fallen trunk, stumps. Palm fruit under every third group.
Flowers and weeds come from area 28 (beach rose, balsam, marguerite, Osmunda, weeds). In the sea areas 43 and 58 there is nothing: by hand, as a proposal: 5 `Obj_Set_PlantSeasideArea`-like clumps per hectare of three to six plants (`Obj_FlowerRugosaRose_A`, `Obj_Plant_Weed_B`, `Obj_Plant_Osmunda_A_01`, `PlantPalmMini_A_S`) where sand turns to grass.

## Rocky coast
The land comes down at 65 to 75 degrees, drop 27 to 83 m (typical 51), with a shelf or two of 5 to 15 m covered in 42 or 77. At the foot lies a messy strip 10 to 30 m wide of 46, 87 and single rocks; the water there is 3 to 6 m deep at once. Arches and needles stand 20 to 60 m out.

## Islands, stacks, arches, caves
- **Real islands are few**: Eventide 7.7 ha, the maze island 5.4 ha, three needle islets off the east coast (1 to 3 ha, 100 to 280 m long, 190 to 280 m above the sea; 4690, -1316 · 4649, -1025 · 4649, -809). A good island of 7 ha has 120 m of height.
- **Stacks**: see the sea cliff recipe in `cliffs.md`: closed `RockBeach` models only, 1 to 11 m above the water, in twos to fives off headlands and at the ends of beaches.
- **Sea caves and sea arches**: none found as ready models; the game uses coves between walls instead (4560, 3800 on Eventide; 60 m wide, closed on three sides, chest, landing for a raft). If you want a cave, push `FldObj_CliffTropicsCave_A_01` or `CliffWhiteCave_A_03` into the cliff at water level and lower the ground inside (untested).
- **Things on Eventide's coast**: raft, crates of driftwood, octoroks close to the shore, two fires with foes on the beach, chests under water (4400, 3654 and 4539, 3803, about 6 m deep), an updraft at the cliff foot, ore at the water in the south, corals on the shelf.

Eventide (4600, 3650): about 400 m long, one side beach 30 to 60 m wide, the others rock; inside a hill to 110 m above the sea; shelf all round, 60 to 120 m wide. Small islets: a rock group on its own round shelf of 40 to 60 m.

## Places to study (x, z)
Wide bays with a tongue 4050, 2500 · fishing bay 2950, 3450 · island 4600, 3650 · sand spiral 4450, -2200 · river mouth 0, 3850 · rock coast 3550, 2600 · cliff with beach strip 4250, -2250 · shelf edge 3780, 3500.

## Don't
A beach sloping at 10 degrees like in real life · deep water right at the sand · a painted wet line, foam or shells as texture · palms on the flat sand by the water in rows · grey pebble noise over all the sand · straight shore.

## Check list
Water exactly 105.9 and kind 7? Shelf under 7 m deep for 60 to 100 m, then a clear edge? Sand 10 to 40 m wide, under 3 degrees? 79 between sand and grass? Dark 87 at every rock that touches the water? Palms on the bank in twos to fours? Rocks sunk and getting smaller outward?
