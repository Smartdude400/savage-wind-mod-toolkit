# Building a shrine room: sizes, blocks, paint, light
> Part "Shrines": before you build, read all 3 files of it in full, not only this one. Rule and list: `SKILL.md`.

Measured in the files of all 120 shrines (`DgnMrgPrt_DungeonNNN` is the finished room, `DgnObj_Hrl_*` in the map are the single parts it was put together from). Ideas and composition: `shrines.md`.

## Halls
Every room stands in one of a few ready halls: outer wall of blocks, pillars, beams, ceiling.

| Hall (its name in the map) | Shrines | Inside | Ceiling above the floor |
|---|---|---|---|
| `BaseRoom60x60x20_A` | 38 (29 of them Blessings) | 68 x 68 m | 34.5 m |
| `BaseRoom60x180x20_A` | 34 | 188 x 68 | 34.5 |
| `BaseRoom60x180x20_B`, `_C` | 19 | 188 x 68 | a pit: 134 m from bottom to ceiling (`_C`: 200) |
| `BaseRoom60x60x60_A` | 12 | 68 x 68 | 64.5 |
| `BaseRoom160x160x80_A` | 5 | 168 x 168 | 84.5 |
| `BaseRoom160x160x80_B`, `_C`, `_D` | 12 | 168 x 168 | a pit: 156 to 320 m from bottom to ceiling |

Under the ceiling: beams from 2.8 to 10.5 m below it, and a 4 m high band of wave ornament round the top of the walls. (Kam Urog has two 50 x 50 rooms inside its hall.)

## Grid
64,100 blocks counted: 94 % stand on half metres in both directions (97 % counted per direction, 81 % on whole metres); 70 % of the heights are steps of 2 m. 99.7 % are turned by a multiple of 90 degrees, 99.6 % stand at scale 1. **Build in 4 m, then 2 m, then 1 m. Never stretch a part.**

## The block family
Names give width x depth x height. 4x4x6 is by far the commonest (a third of all blocks), then 4x4x2, 4x4x4, 8x8 floor covers, 2x2x2 to 2x2x6, 1x1x4. A wall is a stack: `Under` (foot), `Center` (plain, repeated), `Top` (cap). Neighbours differ in height or stand a little forward or back, so a wall looks like organ pipes. Joints are fine grooves, mostly every 4 m.

- **Foot (wainscot)**: 0.90 m high, 4 m long pieces. A smooth clay base up to 0.26 m; a thin groove with tiny letters; then a relief of rolling clouds, one repeat 2 m, tops at 0.65 to 0.90 m. Stands a little out from the wall. On nearly every block that rises from a floor.
- **Cap**: from the top down 0.20 m of floor slab, 0.05 m clay lip, **letter band 0.30 m high** (0.25 to 0.55 m below the top, one repeat 1.95 m), then black. On free upper edges, also of platforms.
- **Floor**: slabs of 4 x 4 and 8 x 8 m, mixed with 2 and 1 m; brown field, lighter border like a comb, faint rings.
- **Carpet** (`Road4x4`, `RoadCurve`, `RoadTJunction`, `RoadCross`, `RoadEnd`): 4 m wide, only straight pieces, corners and ends.
- **Ramps and stairs**: 27 degrees (1 up, 2 along) or 20 degrees, seldom 35 or 45. Dark treads between two clay side walls that end in a blunt knob. Sizes: 4 wide and 2 up, 8 wide and 4 up.
- **Bars** 4 wide, 6 high: tapering black posts on a clay foot. **Lattice**: clay cloud pattern in a black frame, 4 x 4.
- **Clay pillars**: flat, 4 m wide, 1.5 or 3.5 m deep, often over the whole height, at uneven distances, in ones and twos; at the top they lean inward and become beams.
- **Panels**: 4 x 6 m wall fields where the black looks torn away and clay with rings shows; one to four together, stepped, never a full row.

## Fixed places
- **Lift**: disc 2.95 m across with a back plate; it comes down 10 m; pillar parts 6 and 14 m above the floor.
- **Stage** (`DgnObj_Hrl_GoalSystem_A_01`): 10 x 12 m, 14.5 high with the hanging lantern roof, 6,400 triangles, stairs in front, four bud lamps. The monk sits 3 m above the floor in the blue cage. Always scale 1 with free space round it.
- **Gate**: frame 4 x 4 x 0.8 m, opening 3.2 m, five white metal bars that move (53 shrines). Wide one 12 x 4 (9). Locked one: clay slab with an orange stepped line and a keyhole (12). Doors 6 to 12 m wide are rare.
- **Rune stand** (4 shrines): its hanging part always grows out of a ceiling. Blocks begin 7 m above the floor, slanting pieces (5 to 7 m) at the sides. Never in the open.
- **Chests** 1.3 x 1.1 x 1.1 m; floor switch 2.6; ball 1.0; crate 2; magnetic cube 2 or 4; crystal switch 1.1 x 2.5; small lift 4 x 4; arena lift 16 x 16.
- Hazards: pit in 25 shrines, water in 53 (all Blessings among them), lava in 5.

## Paint
| Part | Mean, dark, light | Contrast | Shine (blue of the normal map) | One repeat | Pixels per m |
|---|---|---|---|---|---|
| Black wall | `#353330` `#312F29` `#3F3B36` | 1.2 % | .67 | 2 m | 125 |
| Black wall with clay part | `#403B34`, clay `#8F795C` | 9 % | .59 | 8.5 m | 118 |
| Pillar clay | `#846B4C` `#6C5438` `#A99373` | 6 % | .04 | 7 m | 140 |
| Smooth clay (foot, frames) | `#857152` `#7F6C4C` `#8C795B` | 1.4 % | .16 | 2 m | 120 |
| Floor slab | `#60513C` `#51432E` `#7E6F59` | 4 % | .73 | 4 to 8 m | 110 |
| Carpet | `#4E422F` `#201C15` `#756849` | 7.5 % | .32 | 8 m | 130 |
| Lattice | `#715F49` `#4B3B2A` `#958369` | 8 % | .11 | 4 m | 130 |
| Ceiling | `#CDC3B5` `#BEB6A7` `#E0D6C7` | 3 % | .15 | 39 m | 13 |

- Normal maps: black wall almost flat (average tilt .02), floor .07, carpet and ceiling strong (.33 to .38). The clay relief is mostly normal map; only foot, cap edge and frames are mesh.
- **Glow maps**: letters, stars, eyes and ceiling are grey and get their colour from the game. Pillars, beams and panels hold dots in **red**, and that alone is light. The clouds in green and blue are never visible in the game: leave them out of every render and never copy them as glow.
- **Shade is baked** into one grey map per room, not into the paint and not into vertex colours: those are white here, unlike in the rest of the world. Typical brightness 1.0 on open floors, .7 on walls, about .4 in the dark tenth.
- A finished room: 54,000 to 306,000 triangles, 129,000 in the middle, one mesh per paint sheet.

## Light
From the game's own settings; which set shrines use was traced through the program. Numbers linear, as stored.
- **Main light**: blue `0.2, 0.7, 1.0`, strength 3.75, from steep above (65 degrees), diagonal to the walls (135 degrees in 92 shrines, turned in the others). It falls in as visible beams and lies on floor and walls in patches with hard edges.
- **Haze**: `0.41, 0.88, 0.78` at 30 %, begins 20 m away and is full at 200, 400, 800 or 1,200 m for shrine size S (38), M (47), L (23), XL (12): a bigger shrine has thinner haze. **Light in the air**: `0.125, 0.65, 1.0`, very strong, drifting in soft clouds.
- **Ceiling**: glows white with a strong blue bloom round it; the ribbon ornament shows as slightly darker lines. The brightest thing in the room by far.
- **Bud lamps**: `0.05, 0.5, 1` with strength 2, 7 or 20, flickering 7 to 10 %.
- **What arrives on the screen** (sampled in pictures of two shrines): black wall `#43808F` in a beam, `#367080` far away, `#3A5A5B` shaded, `#203639` dark corner; clay pillar `#4F6153` to `#527565`; floor `#5B8B79` lit, `#465646` shaded; ceiling `#F0F9FE`.
- Judge paint in neutral light against the table above, and the mood only in the game. A Blender picture with plain light looks far too brown and black.

## Order of work
1. Choose the hall. 2. Draw the carpet on 4 m squares from lift to stage. 3. Set floors and levels in steps of 2 m. 4. Wall the way with stacked blocks, uneven heights. 5. Add feet and caps. 6. Pillars and panels where a wall gets too long, bars and lattice where a view helps. 7. One eye sign over the gate, stars beside it, lamps along the way. 8. Bake the shade. 9. Riddle objects last, on plinths, with nothing else near them.
