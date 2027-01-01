# Forests and jungle
> Part "Terrain": before you build, read all 11 files of it in full, not only this one. Rule and list: `SKILL.md`.

Measured: Great Plateau wood, maple wood of Akkala, woods round Kakariko and Lake Hylia, the slope woods west of the castle, Lost Woods, five squares of Faron jungle.

## How thick is a wood?
Counted within 25 m round every tree, per hectare (low quarter, middle, high quarter): meadow groves 20, 36, 51 · hill woods 25, 46, 66 · Great Plateau 31, 46, 56 · Lost Woods 20, 31, 51 · Zora pines 20, 36, 56 · jungle 15, 20, 31 (but giant trees) · snow pines 14, 20, 31. **So a thick broadleaf wood is 45 to 65 trees per hectare, 9 m apart**; the densest one (Necluda 600, 1230) has 89 with its low trees. The player always sees between the trunks for 20 to 40 m and can ride through.

## Broadleaf and mixed wood
- **Ground**: 18 degrees in the middle, rolling: 45 m in 100 m, 98 m in 250 m. Woods cover slopes and humps the meadow leaves over; clearings are the flat parts (20 to 60 m, with a pond, camp or ruin).
- **Paint**

| Slope | Materials |
|---|---|
| under 10 | 0 26 %, leaf floor 14 and 85 (autumn), 11 8, 77 7, 41 5 |
| 10 to 25 | 77 28, 0 23, 41 13, 84 8, 67 8 |
| 25 to 40 | 77 20, 41 18, 84 14, 0 14, 67 11, 17 10 |
| 40 to 55 | 17, 41, 84, 77, 67 about equal |
  Choose **one** dark floor per wood: 77 (slopes west of the castle, Lake Hylia), 41 (moss), 40 or 39 (needles, leaves; Great Plateau), 85 with 14 (maple), 67 (Kakariko). Moss 41 and rock with moss 84 lie together on steep parts with a 3.4 m edge.
- **Round trunks** the meadow keeps its green; only 11 (worn earth) gets a little commoner (23 % at the trunk, 16 % at 24 m). No dark circles under trees.
- **Grass**: 72 % covered, lower than on the meadow (48 to 255, typical 166) and darker: `#071402` to `#112306` inside, `#183408` in clearings. The change of grass colour does half the work of "being in a forest".
- **Trees per kind**: `Obj_TreeBroadleaf_A_L` half of all; `_LL` one in six, `BroadleafLow_A_01`, `_02` one in five at the edge; dead trunks `BroadleafDead_B_L_01`, stumps and fallen trunks (`BroadleafMossStump_B_L_01`, `BroadleafFallenTree_A_M_01`) one per hectare. Conifers `Obj_TreeConiferous_A_01`, `_02` (8 x 19 to 22) stand on steeper ground (16 to 22 degrees) and do not mix much with the round trees. Scale up to 1.12. Stumps, hollow stumps, fallen trunks: 0.7 to 2.7 per hectare inside a real wood.
- **Bushes** 6 to 7 per hectare, 3 m apart in chains of 3 to 17 along the edge.
- Mushrooms and herbs 3 per hectare, in twos and threes at trunks; acorns 8 m up.

## Autumn wood (Akkala 3600, -1700)
17 trees per hectare: `Obj_TreeMaple_A_02`, `_B_02`, `_C_02` (14 x 14, three leaf colours; the A, B, C are the colours), dead trunks, low trees `BroadleafLow_B_02`, `_C_02`. Flat (4 degrees). Ground 85 with patches of 14, 20 to 60 m each, blended over 14 m; towards the edge 0. Grass thin and dark `#0A1703`, height 96 to 255. Bushes `HopBush_B`, `_C`, `_D`.

## Woods of Kakariko
Steep round hills 30 to 60 m wide like heads, 20 to 50 m high, covered in 67, pale-brown upright rock 66 in belts where it is over 42 degrees, meadow 0 in the valleys. 67 wins from 16 degrees. Hardly any trees on the hills themselves (1.3 per hectare); plum and pine stand in the village.

## Lost Woods and Korok Forest
- Floor nearly flat (range 14 to 39 m in 100 m), little humps of 1 to 3 m, mossy ground **41 over 87 %** of the flat part, alone, nothing else. 16 and 77 on banks.
- All round a wall and moat: face 60 (holed rock), 34 or 50 outside, 50 to 100 m down.
- 31 trees per hectare: `Obj_TreeGhost_A_01` (24 x 21) more than half, `_02`, `_04`, dead and bare ones `Obj_TreeDead_A_01`, `DeadLeaf_A_01`, low trees between. 12 m apart.
- Grass nearly everywhere (94 % of the flat), **full height 255**, blue-green grey `#192323`: the one place with cold grass. Near the Deku Tree `#183408` and lower.

## Jungle (Faron)
- **Shape**: flat floors at two to four levels (half under 14 degrees) cut by rounded walls: rooms of 40 to 120 m, each on its own level, 79 m of range in 100 m. Walls 18 to 66 m, only 9 m wide, 74 degrees and more, no skirt. River and pools on the lowest floor, paths 8 m wide winding along the walls.
- **Paint**

| Slope | Materials |
|---|---|
| under 10 | 69 28 %, 39 23, 42 16, 0 7, 11 5 |
| 10 to 25 | 39 27, 69 17, 0 12, 42 11 |
| 25 to 40 | 39 23, 17 14, 0 10, 69 9 |
| over 55 | 17 20, 69 20, 68 15, 39 14 |
  Wall rims are a thin red line of 68 or 74 (2 to 6 m) between green top and green floor. Paths: 9 and 25 with 39.
- **Grass** 63 %, height 59 to 255, dark `#071402` mixed with `#183408`.
- **Trees** 16 per hectare in three layers: giants `Obj_TreeTropical_A_LL_01` (41 wide, 43 high) 2 per hectare, 25 to 40 m apart; roof `Obj_TreePalmJungle_A_LL_01` (31 x 26) 4.7; below `Obj_TreeTropicalLow_A_01` (5 x 4) 2.8, `PalmMini` 1.8, `Dorian_A_01` (9 x 11), banana. Scale 0.85 to 1.05.
- **Buttress roots** `FldObj_TreeRootTropical_A_L_01` to `_04` (12 to 17 wide, 20 to 50 high) hang over the walls: 2 per hectare, always at 60-degree faces.
- **Rocks** 10 per hectare: wall pieces `FldObj_CliffTropicsWall_A_01`, `_03`, loose `CliffTropicsRock_A_02`, `_03` (7 to 10 m), flat shelves `CliffTropicsScaffold_A_01` on the walls. Bushes almost none (0.7): big leaves are picked plants `Item_Plant_G`, fruit under palms (4 per hectare).
- Zonai walls and pillars stand in 39 and 42, sunk 4 m and more, on slopes up to 38 degrees.

## How mixed is a wood?
121 real woods of 25 trees and more: **6 different tree models is typical** (3 to 13); in woods over 60 trees 8 (5 to 14). The commonest model makes **44 %** (low quarter 29, high quarter 62). Mossy, autumn and jungle woods are the most mixed (11 to 18 models, commonest 19 to 28 %); plain Hylian woods the least (one model 60 to 70 %), saved by low trees, dead wood, scattered plants and the ground. For a place that should impress take the mixed kind.

## Recipes (placed actors per hectare of wood floor, real counts)
What the area map adds by itself (ferns, flowers, big leaves) is listed in `composition.md`. **If your place lies in an area without plants, place that layer too**: amounts marked * are then a proposal of mine, not measured.

**Dense jungle** (Faron and Floria, 56 ha measured)
| Layer | Actors, per hectare | Spacing, place |
|---|---|---|
| Giants, 43 m | `Obj_TreeTropical_A_LL_01` 2.6 | 25 to 40 m, near pools and path bends, scale 0.85 to 1.05 |
| Roof, 26 m | `Obj_TreePalmJungle_A_LL_01` 6.4 | 10 to 18 m, on every level floor |
| Middle, 11 to 15 m | `Obj_TreeDorian_A_01` 0.8, `TreeBroadleaf_A_L` 1.3, `TreeBanana_A_01` | in threes, fruit under them |
| Low, 4 to 7 m | `Obj_TreeTropicalLow_A_01` 4.5, `TreePalmMini_A_01` 1.4, `_B_01` 1.2, `TreeBananaMini_A_01` 0.3 | 4 to 8 m, in front of walls and in gaps |
| Roots and hanging roots | `FldObj_TreeRootTropical_A_L_01` 0.5, `_02` 0.3, `_03` 0.4, `_04` 0.4, `_A_M_01`, `_03` 0.3 each, strings `FldObj_TreeRootTropicalParts_A_L_01` to `_04` (8 x 33 m) 0.9 together | on wall edges, hanging 10 to 35 m over the floor; **this is the game's "vines"** |
| Big leaves, ferns, flowers | real ones from the area list (29 or 59) · by hand*: `Plant_Fern_A`, `_B`, `_C` 20, `Obj_Plant_Tropical_A/B/C_01`, `Obj_Plant_Heliconia_A/B_01` 20, `Obj_Plant_Osmunda_A_01`, `_02` 10, `Obj_FlowerAmazonLily_A_01`, `Obj_FlowerOrchid_A_01` 8 | clumps of 3 to 7, 1.5 to 3 m apart, at wall feet, pools, trunks; never in the middle of the way |
| On the floor | fruit `Item_Fruit_D` 1.2, `_H` 1.0, thistles `Item_Plant_G` 0.8, mushrooms `Item_Mushroom_E`, `_M`, `_F` 1.2 | |
| Ground | 69, 39, 42; tall grass 60 %, dark `#071402` | bushes nearly none |

**Mixed broadleaf wood** (Plateau, Faron, Necluda)
`Obj_TreeBroadleaf_A_L` 25 to 30 · big `Obj_TreeBroadleaf_A_LL`, `_LL_02`, `_LL_Set_01` 2 to 7 · low `TreeBroadleafLow_A_01`, `_02` 6 to 10 · giant `TreeBroadleaf_B_L_01`, `_02` (37 x 33 m) 0.5 to 2 · dead `TreeBroadleafDead_B_L_01` 1 to 2 · stumps and trunks `TreeBroadleafMossStump_B_L_01`, `TreeBroadleafHoleStump_B_L_01`, `TreeStump_Broadleaf_A_01`, `TreeBroadleafFallenTree_A_M_01` 1 to 2.7 · roots `TreeBroadleafRoot_A_M_01`, `_A_L_01`, `_B_L_01` 1 to 2 · apple `TreeApple_A_M_01` 0.5 · bushes `CypressLow_A_01`, `_02`, `HopBush_A_01`, `_02` 5 to 14 (in one wood 33) · acorns 2 to 4 in the crowns, mushrooms 2 to 8, herbs 0.5 · the area adds ferns, irises, butterbur, junipers, oats.

**Autumn wood** (Akkala): 44 trees of 11 to 14 kinds: low `TreeBroadleafLow_C_01/_02`, `_B_01/_02`, `_A_01` 24, conifers 8, `TreeMaple_A`, `_B`, `_C` 11 · bushes 40: `HopBush_D_01`, `_02` 19, `_C` 9, `_A` 5, `CypressLow` 7 · mushrooms 6.

**Birch grove** (-690, 1260): `TreeWhiteBirch_A_01` to `_04` 16, mixed with broadleaf 12, low trees 6, apples 2.

## Places to study (x, z)
Plateau wood -980, 1650 · maple 3600, -1700 · mossy hill wood 850, -650 · Kakariko hills 1850, 1300 · Lost Woods 200, -2250 · Korok clearing 430, -2140 · jungle rooms 950, 2850 · river jungle 1350, 3300 · falls and pools 1950, 3150 · mossy spurs at the lake -100, 2800.

## Don't
Trees on a grid or evenly scattered · 150 trees per hectare · meadow green grass under a dark wood · several leaf colours mixed in one group (except maples) · dark painted discs under trees · jungle as one sloping hill · bushes inside the jungle.

## Check list
35 to 65 trees per hectare inside (up to 89 with low trees), gaps and clearings between? One floor material dominates? Darker, lower grass? Low trees and bushes form the edge? Two or three dead trunks per hectare? Jungle: level rooms, thin walls, three layers of trees?
