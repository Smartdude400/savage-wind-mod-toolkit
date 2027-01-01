# Snow mountains and volcano
> Part "Terrain": before you build, read all 11 files of it in full, not only this one. Rule and list: `SKILL.md`.

Measured: eight squares of Hebra, Mount Lanayru and the Gerudo snow plateau; six squares of Death Mountain.

## Snow mountains
**Shape**
- 110 m of height in 100 m, 245 in 250 m, 415 to 640 in 1 km. Half the land over 31 degrees, yet 40 % is under 25: broad snow fields and bowls between walls.
- Forms are **large and soft**: ridges like thick folded blankets, curled bowls 200 to 300 m across, long slides of 15 to 25 degrees (200 to 500 m, made for shield surfing). Walls lean more than elsewhere (64 degrees, 30 m wide). Peaks are blunt.
- The snow surface itself is smooth; where 36 (lumpy snow) lies you see knobs of 1 to 2 m, 5 to 10 m apart.
- Rims of snow hang over the walls as a rounded lip.

**Paint**

| Slope | Materials |
|---|---|
| under 25 | 8 80 %, 55 6 to 10 |
| 25 to 40 | 8 64, 55 24, 49 5 |
| 40 to 55 | 8 47, 55 43, 49 6 |
| over 55 | 55 48, 8 39, 49 6 |
Snow lies up to 50 degrees in this game; only real walls are dark. 8 to 55 blends over 5.6 m, 8 to 49 over 5.8 m. The dark rock is in big connected bands, and around them specks of 2 to 6 m. 36 with 8 on 2 %; paths 9 or 34.

**Snow line**: share of gentle ground that is white, by height.

| | starts | half | nearly all |
|---|---|---|---|
| Hebra | from the foot (100 m) | - | 300 m: 92 % |
| Mount Lanayru | 250 m (39 %) | 275 m | 350 to 500 m: 76 to 87 % |
| Gerudo plateau | 450 m (24 %) | 475 m | 550 m: 98 % |
| Great Plateau peak | 200 m (19 %) | 250 m | 300 m: 93 % |
The change takes 50 to 100 m of height. Walls stay 20 to 35 % less white than flat ground at the same height.

**Gerudo snow plateau**: table land, snow 8 with edges of pink-red strata 70 (23 % of the walls), 77-degree walls 35 to 104 m.

**Things per hectare**: trees 2.0: `Obj_TreeConiferous_A_Snow_01`, `_02`, `_03` (8 x 19, 9 x 23, 12 x 30), `ConiferousLow_A_Snow_01`, white birches, in loose groups of 3 to 7, 10 m apart, on 10 to 25 degrees in the lee of walls. Rocks 5.8: `Obj_RockSetSnow_A_01` to `_05` (8 to 35 m wide, 4 to 17 high, sunk 2 to 7 m), `FldObj_GerudoHighlandRock_C_01` to `_03`. Bushes 1.1 with snow (`HopBush_C_Snow_01`, `_02`, `CypressLow_B_01`), red berries `Item_Fruit_B`. **No grass** (0 %). Ore on walls.
Water is icy (kind 4); hot springs are small, with pale 4 round them.

## Volcano (Eldin)
**Shape**
- Only 9 % under 10 degrees, half over 40: the steepest land on average, but without the sharp single cliffs: slopes of 30 to 65 degrees, 26 m wide steps, like piled dough. Surface smooth (39 cm at 2 m).
- Three zones: outer feet with ridges like roots running downhill (30 to 60 m apart, gullies between); shelves of black rock with lava lakes (the city, mines); the cone with a round crater: lava lake 210 m across at 763 m, rim 20 to 40 m wide at about 795 m (800 is the highest the height map can hold).
- Lava lies in lakes of 100 to 400 m with island blocks 40 to 100 m long, 5 to 20 m high, flat-topped, steep-sided, 15 to 50 m apart: stepping stones. Levels in the lakes: 384, 429, 505, 626 m, joined by falls (`FldObj_DeathMtLavaFall_A_03`, `_B_03`: over 110 pieces in all).

**Paint**

| Slope | Materials |
|---|---|
| under 10 | 50 46 %, 34 28, 35 10, 27 6 |
| 10 to 25 | 50 50, 34 26, 27 7, 35 6 |
| 25 to 40 | 50 51, 34 37 |
| over 40 | 34 50 to 61, 50 33 to 44 |
**Black 50 on the flat and in low places, red-brown 34 on slopes and heights**, blend 7 m (4 to 15). 35 (clods) for paths and worn ground, 27 as torn red accents in the east, 32 dry grass at the edge, 4 (pale) at hot springs. Lava banks: 50 60 %, 34 31, 27 8; 2 m above the lava at 2 m distance, 9 m at 7 m.

**Things per hectare**: rocks 13, the most of all lands: `Obj_RockSetDeathMt_C_01` to `_05` (10 to 35 x 2 to 14), flat plates `Obj_RockDeathMt_C_L_06`, `_07` (9 to 12 x 2), in heaps of 6 to 14, 2 to 6 m apart, on 15 to 47 degrees; ore 1.5. Trees 1.4, only low down: burnt trunks `Obj_TreeBurned_A_01`, `_A_02`, `_B_01`, `_B_02` in groups of 5 to 16. 227 little craters `FldObj_SmallCrater_S_01` (9 m wide, 2 high). No grass (2 %).
**Foot of the mountain**: dry grass 32 and yellow rock with stripes, then meadow; grass returns within 100 m.

## What makes them interesting (500 m squares, terms as in `composition.md`)
| Place | 50 / 100 / 250 m range | Calm land | Up and down per 100 m | Level places per ha | Points of interest per ha, gap | Typical view |
|---|---|---|---|---|---|---|
| Hebra bowl (-3300, -3300) | 39 / 74 / 163 | 1 % | 45 m | 0.9, on 8 storeys 480 to 702 m | 0.7, 54 m | 46 m |
| Hebra lake side (-4400, -3000) | 57 / 108 / 218 | 0 | 75 m | 1.3, 10 storeys 90 to 383 m | 0.5, 59 m | 58 m |
| Lava islands (1500, -3000) | 37 / 53 / 60 | 0 | 51 m | 2.4, all under 1,700 m² | 3.9, 31 m | 136 m |
| Goron City (1450, -2700) | 51 / 81 / 149 | 0 | 70 m | 2.2, 8 storeys 437 to 630 m | 2.6, 33 m | 66 m |
- **Snow** is emptier (a point of interest each 54 to 59 m) but never flat: white rooms with dark walls on three sides; the view opens only on ridges. Reward of the climb: a slide of 200 m and more, a hot spring, a cave, a lodge.
- **Lava**: many small islands instead of large places; the glowing lake is the open space, stepping over it the tension; iron, ruins and ore give something every 30 m.
- **Plants the area adds**: Hebra (3) dead oats `Obj_Plant_OatsGrass_B_01` 100, pampas `Obj_Plant_PampasGrass_A_01`, `_02`, alpine flowers through the snow `Obj_FlowerAlpine_A_Snow_01`, skunk cabbage, snow sets · Mount Lanayru (38) pampas 40, snow junipers, alpine flowers 30 · Gerudo snow (0) snow junipers 50, sets 20, agave. So "no grass" means no green tall grass: thin brown tufts do stand in the snow. Eldin (66, 67, 92): **nothing at all**, the volcano flowers `Obj_FlowerVolcano_A_01` belong to three other areas.

## Places to study (x, z)
Hebra bowl -3000, -3050 · slides -3650, -2650 · ridge fold -2450, -2750 · Lanayru 4050, 1550 · Gerudo snow edge -4050, 950 · crater 2540, -2610 · lava islands 1750, -2750 · red slopes 2050, -1350 · hot pools 2650, -1650.

## Don't
Spiky alpine peaks · snow only on top of meadow green with a straight line · white without dark bands · grass through snow · painted cracks of glowing lava (glow comes only from the lava water) · lava at the same level everywhere · black and red in even noise.

## Check list
Snow: 8 on 80 % of gentle ground, 55 in connected bands, slides of 200 m and more, no grass? Snow line by region, 50 to 100 m wide? Volcano: black low, red high, rocks in heaps, lava in levels with islands, hardly a tree?
