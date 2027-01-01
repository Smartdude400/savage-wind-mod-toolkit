# Rivers, lakes, ponds, wetland, bog, waterfalls, hot springs, lava
> Part "Terrain": before you build, read all 11 files of it in full, not only this one. Rule and list: `SKILL.md`.

Measured along the banks at 2 m to 40 m from the waterline in 60 squares. The sea is in `coast.md`, file layout and water kinds in `materials.md`.

## Rules for every water
- **Every water has a source and an end that can be seen.** Plan it from top to bottom before the height map: spring, snow or inflow, then stream, lake, fall, pool, outlet, sea. Cutting a fall out of the real map cuts off its river: then build a new source (a stream from higher ground, a smaller fall, a spring at a rock wall) or make the fall smaller. Too little room for a source means no fall there.
- The sheet is **level within one body**. Height changes happen in steps at falls and rapids: water-by-water like stairs. Slow rivers lose under 1 m in 500 m.
- Ground dips **below** the sheet; the sheet reaches 10 to 50 m under the land, so the waterline is simply where the two meet. Never end the sheet at the shore.
- Banks are not uniform: a flat side with gravel or sand faces a steep side with rock. Inside of a bend = flat, outside = cliff.
- Paint changes little at the waterline: what is above goes on below. Only the bed of large rivers and lakes is 63 (sand) with 46 and 9.
- Tall grass stops 1 to 3 m before the water on gravel, but runs to the edge in ponds and wetland.

## Numbers
Height above (+) or below (-) the water at a distance from the waterline; typical, in brackets the middle half.

| Kind | Width, m | Depth in the middle | 2 m out | 7 m out | 2 m in | 7 m in | 15 m in |
|---|---|---|---|---|---|---|---|
| River in the plain | 35 (16-58), widest 85 to 120 | 5.4, at most 13 | -0.6 (-0.3 to -2.2) | -2.6 | +0.6 (0.2-2.2) | +2.7 (0.7-8) | +6 |
| Stream, jungle river | 17 (13-26) | 3.5, at most 11 | -2.6 | -5 | +2.5 | +5 (1-19) | +9 |
| Lake | 75 to 400 | 6, large ones 15 to 40 | -1.3 | -3.8 | +1.2 | +4 | +9 |
| Pond | 18 (8-28) | 3.5 | -1.4 | -6 or flat | +0.9 | +2.7 | +5 |
| Wetland | 42 and more, one sheet | **0.3** | -0.2 | -0.3 | +0.3 | +1.3 | +3.6 |
| Bog | 28 (14-46) | 5 | -1.8 | -5 | +0.9 | +2.9 | +5 |
| Zora lake | 80 to 300 | 8 to 13, some bottomless | -7.6 | -11 | +10 | +35 | +42 |
| Hot spring | 26 to 60 | 2.1, at most 4 | -1.3 | -2.1 | +1.8 | +7 | +25 |
| Icy river | 100 to 140 | 6.8 | -2.6 | -6.8 | +0.8 | +1.5 | +2 |
| Lava | 26 and more | 3.4 | -2.3 | -4 | +2 | +9 | +19 |

So: 15 to 20 degrees under water on a gentle river bank, 25 to 35 degrees on a steep one; land rises 15 to 20 degrees.

**Flow** (32768 = still; numbers are the difference): plain rivers 100 to 350, fast parts 450 to 500, highest 800; lakes, ponds, wetland, sea 0 to 20; icy rivers 170 to 440; lava 200 to 480. The arrow follows the bed, splits round islands and turns with the bends.

## River
- Bed like a lazy S, a bend every 150 to 300 m; width changes all the time between 20 and 80 m. Islands 20 to 130 m long, flat-topped, with trees.
- Valley bottom 60 to 200 m wide, sides of 50 to 70 m. 
- **Bank paint** (first 2 m): 17 17 %, 0 15, 63 10, 9 8, 3 8. At 10 m: 0 35. Gravel strip of 9 and 46 3 to 10 m wide on the flat side, beach of 63 or 7 up to 40 m in big bends (1250, 1150).
- Rocks at the steep side: `FldObj_CliffWhiteLumpRock_A_01`, small ones in the water. Trees 9.6 per hectare from 5 m off the bank, bushes 8.
- A road goes along nearly every river, 15 to 60 m from it, 3 to 10 m above.

## Lake and pond
- Outline of lobes with one or two small islands; one side cliff, one side meadow or beach. Lake Hylia 1,000 m, meadow lakes 200 to 400 m.
- Ponds on the meadow: 8 to 30 m, edge 0 up to the water, a few `Obj_Plant_Lotus_A_01` (4 m, in 0.2 to 0.8 m of water), reeds picked as plants, a fish shoal. Groups of three to eight ponds (2050, 1800).
- Clear water (kind 6) for ponds and mountain lakes, kind 0 for lakes of the plain.

## Wetland (Lanayru 1600, 300)
One water sheet at 30 cm over an almost dead flat floor of **39** (95 %); flat islands of 20 to 120 m, 2 to 7 m high with soft rounded banks: edge 39, 67 for 2 to 5 m, then 0. Grass **stands in the water** (88 % at the waterline, height 99 to 241, `#183408` with dark `#071403`). White birches and round trees on islands only, 7 per hectare; bushes, lotus 0.6 per hectare.
Flower ponds of Tabantha (-1850, -500): kind 6, bed 79 and 78 in cloudy patches.

## Bog (mud, kind 5)
Typhlo 300, -3200 · Ash Swamp pools · forest pools 600, 650 and 850, -1550. Round or bean-shaped, 15 to 60 m, no flow. Floor and rim 42, 80 or 28 with 11; a rim of 0.5 to 1 m, no grass in the first metre, 35 % beyond. Dead trees (`ConiferousDead_A_01`, `_02`), moss stumps, ivy curtains. Bog water looks brown and dull: make the rim darker than the meadow.

## Waterfall
- **Parts**: an upper sheet, a lower sheet and the gap between them (3 to 5 m of steep ground, over 70 degrees), a fall model, a splash at the foot (`FldObj_WaterFallBottom_A_01`, `_02`: 121 of them), two rock cheeks from the region's cliff models, mist.
- **Sizes** (width x height): small 12 to 18 x 27 to 32 (`FldObj_WaterFallHateru_A_01`, `_A_S_03`) · usual 26 to 40 x 28 to 40 (`FldObj_CliffWhiteWaterFall_A_01`, rock included) · 40 x 70 (`FldObj_WaterFall_A_M_01`) · large 48 x 137 (`WaterFallAkkare_A_02`) · giant 118 x 199 (`WaterFallLakeFloria_A_03`), 160 x 222 (`WaterFallLanayru_A_02`), 113 x 207 (first big fall of the plateau). Set the scale to 0.7 to 1.25 to fit.
- The river gets narrower before the edge; below lies a pool two to four times as wide as the fall, 5 to 12 m deep.
- Falls come in chains in the same valley (Floria 1750, 3100 to 3450: 70, 100, 199, 55 m). One every 1 km in the mountains, none on the plain.

- **What is at a real fall** (90 fall parts, things within 30 m): a splash model under almost every one, a `BoxWater` volume (77: the falling water one can swim up or that wets the player), **chests 43**, ore 27, rushrooms and violets, low branch trees, koroks 10. So: something behind, beside or under every fall.
- **Ready falls with their rock**: `FldObj_CliffWhiteWaterFall_A_01` (30 x 32 x 23, effect `FX_CliffWhiteWaterFall_01` at the same place), `_A_02`, `_B_01`, `FldObj_CliffTropicsWaterFall_A_01` (157 x 180). Plain water: `FldObj_WaterFall_A_S_02`, `_A_S_03`, `_A_M_01`, `_A_M_03`, `WaterFallHateru_A_01` (12 x 27, the smallest), `WaterFallAkkare_A_01` to `_03`, `WaterFallLanayru_A_01` to `_05`, `WaterFallLakeFloria_A_S_01`, `_A_S_02`.
- **Water stair**: pools at different heights, each its own level sheet. Floria: 363, 350, 318, 303, 288, 275, 243, 215, 203, 180, 160 m. Steps of 12 to 32 m, pools 60 to 150 m long, outlet 10 to 30 m wide.

## Stream on a slope
- Bed 4 to 8 m wide, cut 1 to 2 m into the ground, in S-bends of 30 to 60 m; the water sheet goes down in **steps of 0.5 to 3 m** with a pool of 8 to 20 m after each step (by eye from Kakariko, Hateno and Satori; the cells of 2 m make a soft step).
- Bed 9 and 63, banks 0 and 11, moss 41 or 77 in woods, rocks of 1 to 3 m on the steps, stones of the material 9 by themselves. River edge models exist for larger rivers: `FldObj_RiverEdge_A_01` 80 x 13 x 54, `_A_02` 40 x 11 x 32, `_A_03` 19 x 4 x 8 (26 in the game).
- Put a stream in every green place over 3 hectares: it makes the line from the top to the sea, and chests like water (44 % lie within 10 m of it).

## Hot spring (kind 1) and icy water (kind 4)
Hot: pale rock **4** under and round the water in 34 or 50, rim only 2 to 6 m, shallow. North Akkala (3200, -3450) has white 7 and yellow 71 round it. Icy: 49 and 8 to the edge, 17 and 55 below.

## Lava (kind 3)
See `snow_volcano.md`. Bank 50 (60 %) and 34, island blocks of 40 to 100 m with steep sides of 5 to 20 m.

## Places to study (x, z)
River island 850, 900 · bend with beach 1100, 1150 · gorge river -1080, -480 · Lake Hylia -150, 2550 · meadow lake -450, 1200 · valley lake 3000, 2150 · wetland 1700, 250 · Zora lake 3300, -450 · hot pools 2200, -1400 · Floria 1750, 3250.

## Don't
Water ending at the waterline · a tilted sheet · one width and one bank angle all along · deep wetland · reeds as grass colour changes · a river without flow · a pond cut with a hard edge into flat ground · waterfalls without a pool.

## Check list
Sheet level and wider than the water? Flat side against steep side? Depths as above? Flow along the bed, 0 in lakes? Bed 63, 46 or 9? Wetland 30 cm? Falls: two sheets, model, splash, pool? Where does the water come from, and where does it go? Banks higher than the water everywhere?
