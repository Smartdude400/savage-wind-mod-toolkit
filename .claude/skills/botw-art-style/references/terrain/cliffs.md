# Cliffs, plateaus, mesas
> Part "Terrain": before you build, read all 11 files of it in full, not only this one. Rule and list: `SKILL.md`.

Measured on about 14,000 cross-sections through steep ground in eleven landscapes, and on all rock models standing there. What single rocks look like is in `objects/rocks_cliffs.md`.

## Two layers: ground and models
- **The ground is a real cliff by itself**: 65 to 80 degrees steep, in the rock material. **Models are pushed into it** and stick out as face, edge and shadow. Share of steep ground (over 50 degrees) with a rock surface in front of it, measured with the real meshes, 3 m tolerance: highland 95 %, Gerudo mesas 90, jungle 86, Zora 72, snow 62, volcano 57, hills 46, coast 43. So on white rock hills and coasts half of the steep ground shows bare, painted 17, 16, 18 or 55; in the jungle and the desert nearly none does.
  (An earlier version of this page said "three quarters or more everywhere": that was counted with outer boxes and was too high for hills and coast.)
- **A model never replaces the hill.** The hill is always there behind it, at full height. The commonest mistake is a wall model standing in front of low ground or as a back wall with nothing behind it.
- A fifth to a third of the gentle ground also has rock on it: backs and tops of the same models, half sunk.

## Backs: why real cliffs have no holes
Of 422 rock models that the game places at least six times, **205 are closed all round** and **217 are open**: shells without a back. Seen from the open side you look through them.
- **Rule for open models: the front looks to the model's own +z, the open back to -z** (and the two back corners). Seen from behind, 70 to 100 % of the picture is missing; seen from the front or straight from the side nothing. The top edge is a line of open edges too.
- Exceptions: open to **+z**: `FldObj_CliffAkkare_A_05`, `_06`, `CliffDeathMt_E_14`; open to **-x**: `CliffDeathMt_E_12`, `CliffOrangeWall_A_33`, `_A_34`; partly open to several sides: `RockBeach_A_L_01` (a third, +z), `CliffDeathMt_D_11`, `_D_15`.
- Many loose rocks are open **only below** (`Obj_RockSetSnow_A_03`, `RockSetYellow_A_03`, `RockSetDeathMt_C_05`, `RockAkkare_A_02`, `_04`, `_09`, `RockBeach_A_S_02`, `RockLayerMoss_A_L_03`): fine on the ground, never hang them or turn them over.
- **In the whole sample of 600 real placements (20 open models, 30 each) the back could not be seen from any direction**: 0 % of the back surface for 95 of 100; the worst model (`RockBeachWall_A_02`) 3.5 % in a tenth of its places. **100 % of the open edge lies under the ground or inside a neighbouring rock** (typical; the worst tenth 79 to 99 %).

**How deep is the open edge buried?** Metres below the ground surface at that point: worst twentieth, lower quarter, middle, upper quarter.

| Model (W x H) | Top edge | Side edges (the ends) | Lower edge |
|---|---|---|---|
| `CliffWhiteWall_A_01` 163x166 | 4, 15, **27**, 45 | 34, 55, **74**, 103 | 59, 77, 109, 162 |
| `CliffWhiteWall_A_02` 86x113 | 8, 20, **25**, 30 | 2, 20, **35**, 53 | 15, 34, 51, 80 |
| `CliffWhiteWall_A_03` 141x69 | 0, 3, **11**, 19 | 3, 19, **30**, 50 | 20, 30, 61, 75 |
| `CliffWhiteLumpRock_A_01` 56x38 | 0.5, 2, **4**, 8 | 2, 7, **11**, 16 | 10, 14, 18, 24 |
| `CliffWhiteLumpRock_A_02` 21x15 | 0.3, 2, **5**, 7 | 1, 4, **6**, 8 | 1, 4, 6, 10 |
| `CliffWhiteParts_A_03` 10x18 | 1, 5, **7**, 9 | 1, 5, **7**, 9 | - |
| `RockBeachWall_A_01` 87x71 | 1, 4, **10**, 17 | 10, 21, **30**, 40 | 24, 36, 53, 60 |
| `RockBeachWall_A_02` 82x38 | -8, 1, **3**, 7 | -3, 9, **16**, 22 | 0.5, 10, 17, 23 |
| `RockBeachLump_A_L_01` 36x11 | -6, -2, **1**, 2 | -3, 0, **1**, 3 | 0, 1, 2, 4 |
| `CliffTropicsWall_A_01` 108x123 | 0.4, 2, **4**, 17 | 33, 48, **67**, 84 | 19, 77, 91, 116 |
| `CliffTropicsWall_A_03` 53x22 | 0.2, 1, **2**, 4 | 0, 6, **10**, 15 | 1, 5, 8, 13 |
| `CliffYellowWall_A_04` 89x120 | -6, 3, **15**, 45 | -11, 36, **60**, 88 | 2, 40, 77, 112 |
| `CliffOrange_A_07` 136x74 | -8, 3, **6**, 17 | 6, 31, **46**, 63 | -20, 16, 35, 70 |
| `CliffSnowWall_D_27` 69x101 | -1, 6, **15**, 29 | -9, 9, **19**, 35 | -16, 26, 37, 67 |
| `RockZoraCliffWall_A_02` 63x102 | -23, 2, **12**, 28 | -22, 34, **55**, 75 | -9, 27, 52, 94 |
| `CliffDeathMt_D_10` 177x89 | 1, 8, **18**, 34 | 10, 22, **35**, 52 | 1, 10, 22, 42 |

Minus = above the ground: there another rock covers it. In short: **the upper edge ends 2 to 25 m under the ground behind the crest, the ends run 10 to 70 m into the hill, the foot goes down 10 to 100 m.** Only the front bulges out.

**Ends, corners, tops, lone rocks**
- **End of a wall**: the side edge turns into the hill, or a closed rock or a second wall overlaps it. Never a free end.
- **Row of walls**: next one at 0.4 to 0.7 of the combined half widths (so they overlap by a third to a half), turned by 18 to 90 degrees against each other (typical 40), a different model in half to two thirds of the cases, tipped by 10 to 45 degrees in white rock (`CliffWhiteWall` typical 24, lump rocks 42), 0 to 10 in jungle and Gerudo. Scale 1.0, now and then 0.8 to 1.2.
- **Outer corner**: two walls that cut into each other with their fronts 60 to 90 degrees apart, plus a closed rock in the seam.
- **Crest and summit**: the ground itself forms the top; walls end below it. If rock should crown it, use closed models: `FldObj_CliffWhiteTop_A_01` (94 x 41 x 87), `CliffWhiteMountain_A_02` (169 x 112 x 146), `CliffWhite_A_01`, `_A_03`, `_A_05` (72 x 36 x 67 to 82).
- **Every rock that stands free on land is a closed model.** Of 45 kinds found standing free, 43 are closed, two nearly.
- **Back wall of a place** (a cliff seen from both sides or against the sky): build a real ridge in the ground at least 25 m thick at the foot and 8 m at the top, and cover each side with its own walls. Or use closed mountains. Never a row of shells.

**Closed all round, safe from every side** (W x H x D)
- White: `FldObj_CliffWhite_A_01`, `_03`, `_05` about 73x36x70 · `CliffWhite_B_10` 82x32x79, `_B_11` 42x14x40, `_B_01` 22x19x21 · `CliffWhite_A_S_01` 34x10x29, `_A_S_02` 8x10x13, `_A_S_03` 29x13x21 · `CliffWhiteLumpRock_A_03` 33x7x22, `CliffWhiteLumpRock_C_M_01` 20x4x16 · `CliffWhiteRock_C_01` to `_C_03` 15x7, 11x7, 7x5 · `CliffWhiteBroken_A_01`, `_03`, `_04`, `_05` 7 to 20 · `CliffWhiteWall_A_06` 62x202x42 (the only tall closed wall) · `Obj_RockSetWhite_A_L_01`, `_B_L_02` 17x25x16 (good needles), `_B_M_01`, `_B_M_02` 8x5 · `RockWhite_B_L_01` to `_03` · `RockLayerMoss_A_LL_03` to `_05`, `_B_LL_02`.
- Coast: `FldObj_RockBeach_A_S_01` 16x10x17 · `_A_M_02` 13x15x13 · `_A_M_03` 17x28x17 (lies on its side) · `_A_M_04` 16x18x15 · `RockBeachLump_A_M_01` 20x4x16; nearly: `RockBeach_A_S_02`, `_A_M_01` 47x16x51 (open below).
- Jungle: `CliffTropicsRock_A_01` to `_04`, `CliffTropicsLumpRock_A_M_01`, `CliffTropicsWall_A_04` 29x120x35.
- Grey: `RockDislocation_A_01` to `_06`, `_B_01` 45x67x45, `_D_01` to `_05` · `CliffCheeseRock_A_01` 24x20x25 · `Obj_RockSetGray_A_L_01` 17x27x17.
- Gerudo: `GerudoDesertRock_A_01`, `_04`, `_05`, `_07`, `_10` to `_12`, `_30` to `_32` · `RockOrangePillar_A_02` 10x46x10 · `RockOrangeStone_A_01`, `_02` · `RockOrange_A_M_01`, `_02`, `_A_L_02` · `CliffOrangeMountain_A_02` 164x216x188, `_04`. Yellow: `CliffYellowPillar_A_01` 26x45x26, `Obj_RockSetYellow_A_L_01` to `_05`.
- Akkala: `RockAkkare_A_01` 43x51x51, `_03`, `_08`, `RocksetAkkare_A_01` to `_04`. Zora: `CliffZora_A_01` to `_06`, `RockZoraCliffWall_A_01` 74x104x63, `RockZora_A_L_02`, `RockZoraSet_A_02`, `_03`, `_05`. Snow: `CliffSnowWall_D_02`, `_18`, `_22`, `Obj_RockSetSnow_A_01`, `_02`, `_04`, `_05`, `GerudoHighlandRock_A_01` to `_C_06`. Volcano: `CliffDeathMt_C_01`, `_C_04`, `_D_06`, `_D_07`, `_D_08`, `Obj_RockSetDeathMt_C_01` to `_04`, `RockDeathMt_D_L_01`.
- **Open shells that must have a hill behind them**: all other `CliffWhiteWall`, `CliffWhiteLumpRock_A_01`, `_A_02`, all `CliffWhiteParts`, `RockBeachWall`, `RockBeachLump_A_L_01`, `CliffTropicsWall` (but `_04`), `CliffYellowWall`, `CliffYellowRock_A_01`, `CliffOrange_A`, `CliffGrayParts`, `CliffGashamahi`, `CliffCheeseWall`, most `CliffSnowWall`, `RockZoraLump`, `CliffZoraWall`, `RockYellowOcher_A_L_02`, all `Scaffold` pieces, the Sheikah village cliffs.

## Loose rocks: how they really stand
For twelve directions round each rock: its lowest outer point against the ground **right below that point** (or inside a bigger rock).

| Rock | Held in how many directions (worst tenth, typical) | Highest gap of a real one (typical, worst tenth) | Surface under the ground |
|---|---|---|---|
| `Obj_RockSetWhite_B_M_01`, `CliffWhite_A_S_01`, `RockBeach_A_M_01`, `_A_M_03`, `RockBeachLump_A_M_01`, `CliffTropicsRock_A_02`, `RockSetYellow_A_L_05`, `RockSetDeathMt_C_04`, `RockSetSnow_A_02` | 100 %, 100 % | none: every side 1 to 8 m deep | 64 to 84 %, at least 40 |
| `RockBeach_A_L_01`, `RockZora_A_L_02`, `RockOrangeStone_A_01`, `CliffWhite_A_S_02` | 58 to 83, 98 to 100 % | 0, up to 4 m | 45 to 75 % |
| Shapes with an overhang: `Obj_RockWhite_B_L_03`, `RockBeach_A_S_01`, `_A_S_02`, `RockLayerMossSet_A_04` | 44 to 83, 79 to 92 % | 0.6 to 3, up to 6 m | 45 to 66 % |
- On ground over 25 degrees they are sunk **deeper**, not less: the downhill side 0.3 to 9 m, the uphill side far more. No real loose rock touches a steep wall in one point.
- Tip them: 15 to 45 degrees is usual for white and orange rocks, 0 to 15 for coast and jungle.

## Heights and angles (middle half in brackets)
| Landscape | Drop, m | Width of the steep part | Average angle | Steepest 2 m | Just above the edge | Just below the foot |
|---|---|---|---|---|---|---|
| White limestone hills | 47 (25-86) | 15 | 70 | 80 | 9° | 8° |
| Coast | 51 (27-83) | 18 | 67 | 78 | 9° | 14° |
| Jungle | 37 (18-66) | **9** | 74 | 82 | 2° | 6° |
| Gerudo mesas | 72 (44-108) | 16 | 76 | 84 | 8° | 8° |
| Yellow highland | 65 (37-169) | 19 | 76 | 83 | 8° | 7° |
| Snow mountains | 63 (34-103) | **30** | 64 | 76 | 13° | 17° |
| Gerudo snow plateau | 68 (35-104) | 13 | 77 | 85 | 11° | 8° |
| Volcano | 61 (34-94) | **26** | 66 | 76 | 4° | 12° |
| Zora | 71 (30-153) | 12 | 80 | 85 | 3° | water |
| Great Plateau wall | 29 (19-46) | 9 | 70 | 79 | 4° | 10° |
| Kakariko, woods | 35 (14-65) | 13 | 67 | 78 | 13° | 12° |
| Dueling Peaks | 120 (54-221) | 23 | 75 | 83 | 2° | river |

(Measured within 55 m to both sides, so the very highest walls are a little underrated.)

## Shape
- **Above**: the ground comes at 2 to 13 degrees and rolls over the edge within 3 to 8 m. Grass reaches over.
- **Below**: a skirt of 10 to 25 m, 8 to 17 degrees, with fallen rocks, then the flat. Jungle and Zora walls have almost no skirt.
- **In plan** walls run in lobes: bulges of 30 to 80 m with narrow gullies (5 to 15 m) between them. Gullies carry a stream, a ramp or a way to climb. Nowhere a straight wall over 80 m, except old stonework (plateau wall, mazes).
- **Steps**: a wall over 60 m is broken by one to three ledges, 4 to 15 m deep, often with a single tree, ore or a bird's nest. Link's climbing breath ends after about 30 to 40 m (rough figure from play), so ledges are resting places too.
- **Layers** of a region lean all in one direction, 5 to 15 degrees.

## Paint
| Landscape | Face | First metres on top | Foot |
|---|---|---|---|
| Limestone | 17 48 %, 0 15, 18 8, 16 7 | 0 38, 17 32, 16 10 | 17 37, 0 19 |
| Coast | 17 40, 55 12, 0 11, 34 9 | 0 33, 17 28 | 17, 55, 7 |
| Jungle | 69 22, 68 21, 39 16, 17 13 | 69 31, 39 17, 42 12 | 39, 69, 9 |
| Gerudo | 21 36, 28 35, 71 15 | 21 36, 71 30, 28 22 | 28 54, 21 27 |
| Yellow highland | 62 51, 0 21, 28 15 | 62 57, 28 16, 0 14 | 62 36, 0 29, 28 19 |
| Snow | 55 57, 8 33, 49 7 | 8 56, 55 35 | 8 47, 55 41 |
| Gerudo snow | 8 72, 70 23 | 8 88 | 8 74, 70 16 |
| Volcano | 34 59, 50 36 | 34, 50 | 34, 50 |
| Zora | 51 54, 58 25, 0 14 | 51 50, 58 31 | 51, 0 |
| Dueling Peaks, castle | 12 78 | 12 49, 0 22, 16 12 | 12 66 |
Under the models keep the ground in the same rock material: it shows in every gap. Rock textures on the models take the picture number, not the material number (see `materials.md`).

## Models per region (how many in the game, width x height x depth in metres)
- **Limestone**: `FldObj_CliffWhiteWall_A_01` 163x166x67, `_02` 86x113x40 (291), `_05` 241x210x138, `CliffWhiteLumpRock_A_01` 55x38x16 (563, the work horse), `CliffWhiteParts_A_03` 10x17x8, `_06` 53x38x30, `CliffWhite_A_S_01` 34x10x29.
- **Gerudo**: `FldObj_CliffOrange_A_03` 168x169x69, `_07` 136x73x42, `_01` 76x47x33, `CliffOrangeWall_A_33` 85x124x256, loose: `RockOrange_A_M_01`, `_02` 11 to 14 x 5 to 10, `RockOrangeStone_A_01`, `_02`.
- **Yellow**: `FldObj_CliffYellowWall_A_01` 339x270x106, `_04` 89x119x53 (140), `_11` 98x79x78, `CliffYellowRock_A_01` 44x48x32, feet: `Obj_RockSetYellow_A_L_03`, `_05` 32 to 35 x 7 to 14.
- **Snow**: `FldObj_CliffSnowWall_D_27` 69x101x31 (186), `CliffSnowLargeWall_D_02` 163x170x69 (118), feet: `Obj_RockSetSnow_A_02`, `_05`.
- **Volcano**: `FldObj_CliffDeathMt_D_10` 177x89x61 (124), `_D_06` 123x146x130, `_E_12` 42x93x58, feet: `Obj_RockSetDeathMt_C_03` (677), `_C_04` (798).
- **Jungle**: `FldObj_CliffTropicsWall_A_01` 108x123x53, `_03` 53x22x23, `CliffTropicsRock_A_01` to `_03` 7 to 15.
- **Zora**: `FldObj_RockZoraCliffWall_A_02` 63x102x33, `RockZoraLump_A_01`, `_02`, `RockZoraSet_A_01` 27x15x18.
- **Lost Woods edge, grey**: `FldObj_CliffCheeseWall_A_01`, `_02`, `CliffGrayParts_A_04` to `_08`. **Woods west of Zora**: `CliffGashamahi_A_01` to `_05`. **Kakariko**: `TwnObj_Village_SheikerCliff_A_01` to `_03` 13 to 18 x 18.
**Placing**: 4.5 to 12 large pieces per hectare in cliff country; turns, overlap and depth as in "Backs" above; two or three models per wall; loose rocks 3 to 15 m at the foot every 5 to 15 m, getting smaller outward.

## Plateau and mesa
- **Plateau** (Great Plateau: 119 to 250 m, top half under 10 degrees): top as gentle as a meadow with its own swells of 20 to 40 m, rim slightly raised or broken, wall 20 to 50 m, one or two ramps or gaps.
- **Mesa** (Gerudo): a flat top 50 to 200 m long with smooth rounded outline like a bean or a tongue, level within 5 m; wall 40 to 110 m; often two or three stacked, each smaller and turned; top 21 or 71, foot 28. Forms follow each other like waves with passages of 20 to 60 m.
- **Yellow terraces** (Tabantha, -2350, -50): steps of 5 to 12 m height, 20 to 40 m apart, each with a bright rock lip (62) and grass on the tread, running along the contours and fading out at the ends.

## Recipe: sea cliff (measured at Hateno, Akkala, the south coast)
1. **Ground**: drop 27 to 83 m (typical 51), 67 degrees on average, 18 m wide; the sea floor at the foot is 3 to 6 m deep at once, 17 m at 40 m out. Break walls over 40 m with a green shelf half way (Hateno: 160 m high, 20 to 60 m wide, grass height full).
2. **Lowest storey, 0 to 20 m above the sea**: `FldObj_RockBeachWall_A_01` and `_02`, fronts to the sea, lower edge 20 to 60 m under the ground (that is below the sea floor too), ends run into the hill. In front of every seam a closed `RockBeach_A_M_02`, `_M_04` or `_A_S_01`.
3. **Upper storeys**: rock of the land (`CliffWhiteWall_A_01`, `_02`, `_05`, `CliffWhiteLumpRock_A_01`), set back 5 to 20 m, tipped 10 to 30 degrees.
4. **Foot**: a strip of 10 to 30 m of 46 and 87 with `RockBeach_A_L_01`, `RockBeachLump_A_M_01`; or straight into deep water.
5. **Stacks in the sea**: only closed models: `RockBeach_A_S_02` (43 real ones), `_A_M_02` (22), `_A_S_01` (20), `_A_M_04` (15), `_A_M_03` (13), `_A_M_01` (5), `CliffWhiteBroken_A_01`, `_03`. Top 1 to 11 m above the sea (typical 3 to 5), foot 5 to 20 m below it, water 2 to 9 m deep around: the foot is always under the sea floor. Scale 1.0. The game has **no** natural needle of 20 m and more made from a model; higher ones are ground (islets at 4650, -1000 to -600 with tops 270 m above the sea) clad all round.
6. **Ends of the island's back wall**: the sea side is seen by everyone who sails or glides. Treat it as a front. Both sides of a headland need their own walls with solid ground between.

## Recipe: inland cliff in six steps
1 ground at 65 to 80 degrees in the rock material, lobes of 30 to 80 m · 2 walls with their back inside, top edge 2 to 25 m under the crest · 3 second row turned 20 to 60 degrees over the seams · 4 closed rocks on shoulders and ends · 5 half sunk rocks at the foot, smaller outward · 6 green: `HopBush`, `CypressLow` on ledges (on the real map 0.2 each per hectare stand on rocks high above the ground), rushrooms `Item_Mushroom_D` 0.4 to 0.7 per hectare of cliff land, birds' nests `FldObj_BirdNest_A_01`.

## Caves, tunnels, arches (ready models, pushed into a hill; the ground must be lowered inside)
`FldObj_CliffWhiteCave_A_01` 73x48x63, `_A_02` 71x36x66, `_A_03` 65x20x54 (-193, 1842 · 386, 132 · 3013, 555) · `CliffWhiteTunnel_A_01` 79x53x78, closed outside (2241, 1551 · 3228, 2661 · 3087, 2877) · `CliffTropicsCave_A_01` 68x42x61 (1957, 3026 behind a fall) · `FldObj_CaveEntrance_A_M` 18x17x18 (-931, 2208) · small moss tunnels `Obj_RockLayerMoss_A_Tunnel_01` 19x14x19, `_02` 44x10x37, cave `Obj_RockLayerMoss_B_Cave_01` 20x9x19 · yellow tunnel `CliffYellowTunnel_A_01` 45x37x63 (24 of them) · orange bridge `RockOrangeBridge_A_01` 165x48x47 (-3132, 2142) with `RockOrangeBridgeBase_A_01` · overhanging shelves `CliffWhiteScaffold_A_01` 15x25x12, `CliffTropicsScaffold_A_01` 17x30x12 (open backs: into the wall). The height map itself can hold no overhang. No ready model of a **sea** cave or sea arch turned up in a search by names.

## Checks that find the two big mistakes
**Holes** (target: zero)
1. For every open model take points all along its open edges, every 1 to 2 m. Each must be at least 0.3 m under the ground **at its own x, z**, or inside another rock's mesh. Report the share per rock; under 97 % = fix.
2. Back faces: from 60 points on each rock's inner side send 10 rays outward over the back half space. A ray that reaches 60 m without hitting ground or rock = the hole is visible. Real result: 0.
3. Look from **everywhere a player can be**: a ring on the sea at 30, 80 and 200 m, above at 20 and 60 m (paraglider), from the beach, from every ledge, from behind the back wall. With back faces off, or painted bright red.
4. The same for the rim: no wall may stick out above the ground behind it unless it is a closed model.

**Floating rocks**
1. Split the outline into 12 directions. In each, take the lowest point of the outer half of the rock and compare it with the ground (or a bigger rock) **at that x, z**. One touching point proves nothing.
2. Pass: 11 of 12 directions held (10 for shapes with an overhang), no gap over 1 m (2.5 m for those), 40 % or more of the surface under the ground (30 at least).
3. On ground over 35 degrees: no loose rock at all unless it is at least half inside the wall.
4. After any change of the height map run it again: most floating rocks come from ground that moved later.

**Cover**: share of ground over 50 degrees with rock in front of it: at least 40 % on white cliffs and coasts, 85 % in jungle and desert; the rest in a rock material, never stretched grass.

## Places to study (x, z)
Limestone 1150, 1550 · pale ledges 3000, 2350 · Dueling Peaks 1350, 1800 · plateau wall -500, 2000 · mesas -1650, 2950 · bowl with walls -3700, 1900 · ledge hills -3600, -850 · Zora rock 3250, -350 · jungle walls 1800, 3400.

## Don't
A cliff made only of smooth ground · shells as a back wall · a loose rock touching a slope in one point · an even 45-degree slope as "cliff" · zigzag noise on the edge · one model repeated in the same direction · models standing on top of the ground with a visible bottom edge · a sharp 90-degree edge between meadow and wall · rock of another region.

## Check list
Drop, angle and skirt near the table? Steep ground covered by rock or rock paint, no stretched grass? Open edges all buried, back faces invisible from every side, sea and air? Loose rocks held in 11 of 12 directions? Lobes and gullies in plan? Ledges on walls over 60 m? Same rock on ground and model? Loose rocks at the foot? One way up?
