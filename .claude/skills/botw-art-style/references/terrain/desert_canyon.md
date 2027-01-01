# Sand desert, oasis, rock desert, canyon, dry highland
> Part "Terrain": before you build, read all 11 files of it in full, not only this one. Rule and list: `SKILL.md`.

Measured: five squares each of Gerudo sand, Gerudo mesas, Tanagar and Gerudo canyons, and Tabantha / Ridgeland.

## Sand desert
**Shape**: the calmest ground of the game. 11 m of height in 100 m, 27 m in 250 m, 40 m in 1 km; half under 6.4 degrees, 99 % under 17 to 21. Detail at 2 m only 6 cm.
- **Dunes are low and broad**: 5 to 7 m above their surroundings, 100 to 250 m long, one every 120 to 200 m. Ridges run as long soft S-lines, not parallel waves; one side 15 to 20 degrees, the other 3 to 8. The steep sides of one area look the same way, in the next area another way.
- Around ruins, rocks and bones the sand forms a drift on one side and a hollow of 1 to 3 m on the other. Small ring walls (20 to 30 m) and sunken bowls of 30 to 60 m give landmarks.
- The **small ripples are in the texture** (59: 12.5 m per repeat), never in the ground.

**Paint**: 59 on 61 %, 6 on 35 %, in clouds of 50 to 200 m; that is all. Dark 38 as round patches of 8 to 15 m where ruins or bones lie. Road: 57 as a thin band (pink pebbles).
**Grass**: 1 %, at water only, sandy `#8A6231`.
**Things**: 0.8 trees (`Obj_TreeCactusMini_A_01` 1.4 x 3.7, scattered; palms only at water), 1.0 rocks (`FldObj_GerudoDesertRock_A_05`, `_30`, `_31` 11 to 19 x 6, `_06` 77 x 20, pillar `RockOrangePillar_A_02` 10 x 45) sunk by a third, 0.5 plants (melon vines), cactus fruit. 690 sand-buried ruin pieces over the whole desert stand on ground that varies 3.4 m within 20 m.
**Edge**: the sand meets the rock wall directly; 5 to 20 m of 28 or 71 at the foot.

## Oasis (-3250, 2570)
A star of low rocks 200 m across, inside a bowl of cracked ground 78, ring of 57, pond 60 x 50 m (kind 6), palms `Obj_TreePalm_A_01`, `_02` (10 x 17 to 19) 6 to 15 to a group, 5 to 22 m from the water, 4 to 7 m apart.

## Rock desert, mesas (Gerudo highlands east and south)
**Shape**: 106 m in 100 m, 228 m in 250 m. Flat tongues and beans (30 % under 10 degrees) with walls of 44 to 108 m, 76 degrees; see "mesa" in `cliffs.md`. Edges are smoother and rounder than anywhere else; lines of neighbouring mesas run parallel like something poured.
**Paint**

| Slope | Materials |
|---|---|
| under 10 | 21 34 %, 28 31, 71 21, 78 10 |
| 10 to 25 | 28 54, 71 19, 21 16 |
| 25 to 40 | 28 69, 21 12 |
| over 55 | 28 36, 21 33, 71 15, 19 6 |
Tops orange 21, yellow bands 71 along the upper edge, 28 on everything that has slid down. 28 to 71 blends over 10 m, 21 to 71 over 8 m.
**Things**: 6 rocks per hectare, in heaps of 3 to 8 at feet and on ledges (`FldObj_RockOrangeStone_A_01`, `_02`, `RockOrange_A_M_01`, `_02`, scale 1.0 to 1.3); 3 bushes `HopBush_C_01`, `_02`, `_B_01`, each alone, 9 to 22 m apart (the only land where bushes don't clump); hardly a tree (baobab `Obj_TreeBaobab_A_01`, 19 x 16, one per 15 hectares). Grass 11 %, sandy brown `#886230`, height 38 to 248.

## Canyon
Two kinds:
- **Road canyon** (Gerudo, -1700, 2050 to -2800, 2200): bottom 30 to 80 m wide and nearly level, winding every 100 to 200 m, walls 60 to 150 m with one or two shelves; floor 71 with the road as a grey-pink thread of 57 and 78 in the middle.
- **Gorge** (Tanagar, -3100, -600): 150 to 220 m wide, bottom at 1 to 40 m above zero while the land beside it lies at 190 to 330; walls 65 to 80 degrees, loose ridges and steps inside. Bottom 28 (55 %) and 62 (37 %), gently uneven (12 degrees). Rim pale 62 for 10 to 40 m, then grass 0 at once. Side ravines are 60 to 80 m wide and end 100 m higher up (-2250, -1250).

| Slope | Canyon land, both kinds |
|---|---|
| under 10 | 0 32 %, 71 16, 21 11, 28 10, 77 8, 62 8 |
| 10 to 25 | 0 20, 28 19, 71 13, 77 13, 62 12 |
| over 55 | 62 31, 28 19, 0 11, 21 11 |

## Dry highland (Tabantha, Ridgeland)
Table land at 230 to 330 m with meadow on top: 0 on 41 % of the flat, 62 25, 28 20; walls 62 (51 %), 0, 28. Long terraces with bright lips (see `cliffs.md`), broad worn areas of 28 and 78 between grass, blended over 10 to 20 m. Trees 2.2 per hectare, half of them alone: round trees, and the stone-like `Obj_TreeDragonblood_A_01` to `_03` (41 x 50, 28 x 30, 7 x 15) standing in shallow water or on tops. Bushes 4.2. Rocks 5.2: `Obj_RockSetYellow_A_L_03`, `_L_05`, `_A_01`, `_A_03` at ledges. Grass 50 %, `#183408`, in the ridge land olive `#141904`.

## What makes dry land interesting (500 m squares, terms as in `composition.md`)
| Place | 50 / 100 / 250 m range | Calm land | Up and down per 100 m | Level storeys | Points of interest per ha, gap | Closed in on a third |
|---|---|---|---|---|---|---|
| Canyon with side valleys (-2800, 1950) | 53 / 124 / 237 | 3 % | 79 m | 14 | 1.2, 37 m | typical view 70 m |
| Mesa bowl (-3900, 1700) | 61 / 121 / 388 | 8 % | 88 m | 14 | 0.9, 40 m | typical view 215 m |
| Tabantha ledges (-3900, -1050) | 46 / 78 / 149 | 5 % | 55 m | 9 | 1.3, 39 m | typical view 49 m |
| *quiet:* oasis (-3500, 2300) | 7 / 11 / 18 | 53 % | 9 m | 1 | 0.4, in the oasis only | open |
- **Canyon as a room chain**: floor 135 to 168 m (2 ha and 0.9 ha), shelves at 218 to 293, tops at 343 to 463 m. 53 points of interest per km², foes above throw down on the road, plank stages link floor and shelves, ruins and ore on the shelves.
- **Plain sand works by distance**: one goal each 300 to 500 m with a different outline (palms, tower, bones, ruin row, storm). Around the goal it gets dense: 16 buildings, water, shops and palms inside 100 m.
- **Plants the area adds**: sand desert (21) succulents `Obj_Plant_FlowerSucculent_A_01`, `_A_02`, `_B_01`, grey junipers, desert sets, big agave `Obj_Plant_Agave_D_01`, reeds at water · oasis (72) the same with yellow junipers, ferns, bushes · mesas and canyon (73) junipers green, grey and yellow 200 together, succulents, `Obj_Plant_Weed_C`, bushes · dry highland (23) junipers, agave, oats. So even bare-looking rock has knee-high tufts all over: a new place without an area list must get them by hand (proposal: 15 to 30 per hectare, in threes, at rock feet).

## Places to study (x, z)
Dune ridge -4050, 3550 · flat sand -4350, 2950 · buried ruins -2850, 3150 · oasis -3250, 2570 · bowl in the mesas -3650, 1950 · poured mesas -1650, 2950 · road canyon -2550, 2200 · gorge -3100, -600 · side ravine -2250, -1250 · terraces -2350, -50 · dry table -3250, -250.

## Don't
High dunes (20 m and more) like in films · modelled ripples · stones spread over the sand · grass or grey rock in the sand · sharp zigzag mesa edges · mesas all of one height · canyon walls as one even slope.

## Check list
Sand: 6 degrees typical, dunes 5 to 7 m, two materials in big clouds, one thing per hectare? Mesas: smooth outline, flat top, 21 on top, 28 below? Canyon: floor level, winding, shelves? Bushes alone, not in groups?
