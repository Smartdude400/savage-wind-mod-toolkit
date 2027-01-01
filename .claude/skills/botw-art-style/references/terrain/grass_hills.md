# Meadow, fields, hills
> Part "Terrain": before you build, read all 11 files of it in full, not only this one. Rule and list: `SKILL.md`.

Measured: Hyrule Field (five squares), Blatchery plain, and eight squares of hills in Necluda, Faron and on Satori Mountain.

## Meadow (Hyrule Field)
**Shape**
- Nearly everything between 122 and 160 m; 1 km differs by 20 to 90 m. Half the land under 6.4 degrees, 95 % under 25.
- Long swells: 12 m up and down over 100 m, 31 m over 250 m. From any spot the next crest is 100 to 300 m away and hides what comes.
- Very smooth: 11 cm of detail at 2 m, 40 cm at 8 m, 1.2 m at 32 m. What you see are soft folds 20 to 60 m apart, like a blanket.
- Every 300 to 600 m one **rock knoll** 80 to 150 m across and 20 to 40 m high (face 17, grass on top), or a pond, or a ruin. That is all the meadow needs.
- Ponds and roads lie in the low lines, ruins and trees on the swells.

**Paint**: 0 on 83 % of the flat ground, 11 in patches of 5 to 30 m (8 %: round trees, near roads, at camps), 37 and 11 on paths, 17 with a rim of 16 on the knolls.

| Slope | Materials |
|---|---|
| under 10 | 0 83 %, 11 8 % |
| 10 to 25 | 0 77, 11 9, 17 5 |
| 25 to 40 | 0 51, 17 22, 11 7, 16 7 |
| 40 to 55 | 17 44, 0 27, 28 9, 16 7 |
| over 55 | 17 61, 0 23 |

**Tall grass**: covers 93 %, height 139 to 255 (half of it the full 255), one colour `#183408`. Off on roads (see `roads_ruins.md`), rock, ponds; thinner over 11. Variation comes from height, not colour. The texture's own turf (10 cm) and its dandelions, clover and foxtail grow by themselves.

## Hills (Necluda and the like)
**Shape**
- 69 m of height inside 100 m, 144 m inside 250 m, 140 to 350 m inside 1 km. Middle slope 23 degrees: a mix of meadow shelves (under 20) and cliffs (over 60).
- **The typical hill is a stack of tilted shelves**: a grass top 50 to 200 m long that rises gently (3 to 10 degrees) to an edge, then a broken cliff of 25 to 85 m, then the next meadow. Tops are rounded, never peaked. Grass rolls over the edge for 3 to 10 m before the rock begins.
- Ridges bend and fork like fingers; between them are valleys 60 to 200 m wide with a stream or a road. One side of a ridge is a walkable ramp, the other a wall: there is always a way up without climbing.
- On long grass slopes rock breaks out in **rows of short ledges** along the contour lines, 2 to 6 m high, 10 to 40 m long, 20 to 40 m apart (Hateno; very pale 18 with 81 at the foot).

**Paint**

| Slope | Materials |
|---|---|
| under 10 | 0 63 %, 11 10, 17 4 |
| 10 to 25 | 0 57, 17 12, 16 8, 11 7 |
| 25 to 40 | 17 31, 0 30, 16 13, 28 5, 77 4 |
| 40 to 55 | 17 45, 0 15, 16 11, 28 6 |
| over 55 | 17 49, 0 16, 16 8, 18 4 |

So rock begins to win at 30 degrees, and even on walls a sixth stays green. Grass height 53 to 255 (typical 194); covers 77 % under 10 degrees, 68 to 25, 43 to 40, a quarter on the steep.

## What stands there
| Thing (size m: wide x high) | Field, per ha | Hills, per ha |
|---|---|---|
| `Obj_TreeBroadleaf_A_L` (14 x 15), the standard tree | 2.2 | 3.1 |
| `Obj_TreeBroadleaf_A_LL`, `_LL_02` (22 to 24 x 19 to 24), the landmark tree | 0.3 | 0.6 |
| `Obj_TreeBroadleafLow_A_01`, `_02` (5 x 6) at the edge of groups | 1.2 | 1.6 |
| `Obj_TreeWhiteBirch_A_01` to `_04` (10 x 21), own groves | 1.1 | 0.4 |
| `Obj_TreeApple_A_M_01` (7 x 10) near ruins and farms | 0.2 | 0.15 |
| dead and small ones (`BroadleafDead_B_L_01`, `Broadleaf_A_SS`) | 0.4 | 0.2 |
| Bushes `Obj_Plant_CypressLow_A_01`, `_02`, `Obj_Plant_HopBush_A_01`, `_02` (3 to 4.6 x 2 to 2.8) | 5.4 in equal parts | 5.5 |
| `Obj_LiftRockWhite_A_01` (1.2) | 0.13 | 0.25 |
| Cliff models `FldObj_CliffWhiteLumpRock_A_01` (55 x 38 x 16 deep), `CliffWhiteWall_A_01`, `_02`, `_05` | 0.05 | 0.8 |
| Middle rocks `RockWhite_B_L_03` (9 x 5), `RockLayerMossSet_A_04` (28 x 8), `CliffWhiteParts_A_03` (10 x 17) | 0.15 | 0.7 |
- **Trees**: 7 to 13 m apart inside a group; groups of 3 to 9 in the field, up to 60 to 100 in hill woods; on 5 to 16 degrees, rarely over 20. One in six alone.
- **Bushes**: 2.5 to 6 m apart, in twos to eights, at the sunny edge of trees and at rock feet, scale 0.9 to 1.06.
- **Rocks**: on the meadow 0.8 per hectare and 60 % of them alone. On hills 5 per hectare, at cliff feet and on shoulders (13 to 39 degrees).
- To pick: apples 3 m up in the trees, one or two mushrooms at a trunk, 1 to 2 things per hectare.

## Recipe: windy grass top, wood edge, cliff greenery
- **Windy top** (Necluda 1150, 1550; 21 ha): trees 4 per hectare, mostly low `TreeBroadleafLow_A_01`, `_02` (2.8), one `TreeBroadleaf_A_LL` per 3 hectares as a landmark, bushes 9 (`CypressLow` twice as many as `HopBush`), full-height grass 255 right up to the edge, loose pale ledges, a cooking place, ore under the edge. Trees mostly keep back from the cliff edge, bushes stand at it (by eye).
- **Flower meadow**: the flowers come from the area list (marguerite, forget-me-not, puffballs, oats, irises). Meadow areas with many flowers: 32 Hyrule Field, 36 Faron grassland, 20 Akkala, 42 Tabantha (lupins), 64 Satori. Placed flowers are rare: `Obj_FlowerWhite_A` 110 and `Obj_FlowerMarguerite_A_01` 44 in the whole game, in one field near Hateno, in groups with 2 to 4 m spacing.
- **Mixed slope** (Satori, 25 ha): 17 trees of 26 kinds (low trees 7, conifers 5, apples 1.4, birches 1, branch trees 1.3, dead 0.9), bushes 15, fruit and herbs 13 per hectare. The richest slope of the game: use it as the model for an impressive hill.
- **Cliff greenery**: bushes on ledges high up, 0.5 per hectare of cliff land; single low trees and conifers on shoulders up to 50 degrees; rushrooms on the face 0.4 to 0.7; birds' nests 0.2 to 0.4; ivy `Obj_Plant_IvyBurn_A_01` (3 x 4 m, hangs flat; `_Curtain` for openings) on ruins and cave mouths. Green on steep ground itself comes from the materials 16, 77 and 84 and from tall grass, which still covers a fifth to a quarter of walls.

## Places to study (x, z)
Plain -500, 450 · swells with crossroads 250, 550 · knoll -150, 1000 · lake in the meadow -500, 1150 · plain with ponds 2050, 1800 · hill country 2250, 2250 · farm hills 2950, 2150 · shelves and cliffs 1150, 1550 · Faron meadow bowl 450, 3450 · yellow terraces -2350, -50.

## Don't
Bumps of 1 to 3 m all over · dome-shaped hills · pointed tops · rock specks evenly over the meadow · flowers as models on old land (the area adds them; on **new** land you must place them, see "Greenery" in `composition.md`) · different grass colours side by side · trees on the crest line in a row · a slope of 35 degrees covered with plain grass over 50 m.

## Check list
Field: under 8 degrees on half of it, 12 m in 100 m, grass over 90 %? Hills: shelves and walls, a ramp up each one, 30-degree zone narrow? Main material 0 over half? A knoll, pond or ruin every 300 to 600 m? Groups with gaps, one big single tree?
