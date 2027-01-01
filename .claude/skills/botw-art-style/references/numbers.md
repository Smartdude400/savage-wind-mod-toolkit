# Measured numbers
> Part "Basics": before you build, read all 3 files of it in full, not only this one. Rule and list: `SKILL.md`.

From 1,185 models of game version 1.9.0 (Switch files) with `refs.py stats`. Triples are "low / typical / high" (10th, 50th, 90th percentile). Up to 90 models per theme, picked at random, broken pieces and far-away versions left out.

| Theme | Triangles | Longest side, m | Triangles per m² | Middle edge, cm | Pixels per m | Value (dark/mid/bright) | Saturation |
|---|---|---|---|---|---|---|---|
| Kakariko | 117 / 608 / 10,033 | 0.8 / 5 / 20 | 3 / 24 / 147 | 9 / 18 / 60 | 114 / 148 / 252 | .19 .25 .46 | .16 / .21 / .35 |
| Hateno, stables | 182 / 698 / 17,199 | 0.9 / 4 / 24 | 3 / 31 / 95 | 10 / 22 / 57 | 78 / 123 / 180 | .25 .34 .55 | .15 / .30 / .40 |
| Gerudo | 145 / 2,588 / 12,065 | 1.7 / 13 / 88 | 1 / 10 / 75 | 10 / 29 / 83 | 111 / 176 / 294 | .39 .60 .67 | .27 / .38 / .42 |
| Goron | 127 / 520 / 6,266 | 1.2 / 4.4 / 31 | 2 / 14 / 119 | 12 / 32 / 106 | 50 / 127 / 209 | .25 .32 .47 | .05 / .26 / .49 |
| Zora | 166 / 1,727 / 22,783 | 1.8 / 9.5 / 109 | 2 / 10 / 98 | 14 / 33 / 83 | 82 / 113 / 260 | .40 .57 .74 | .33 / .46 / .54 |
| Rito | 149 / 539 / 10,939 | 1 / 4.2 / 143 | - / 18 / 148 | 9 / 20 / 144 | 98 / 132 / 255 | .23 .29 .51 | .32 / .36 / .46 |
| Korok | 209 / 696 / 16,378 | 1.1 / 4.8 / 40 | - / 35 / 313 | 9 / 26 / 266 | 42 / 90 / 172 | .24 .31 .40 | .41 / .53 / .79 |
| Lurelin | 114 / 430 / 8,813 | 0.8 / 5.4 / 25 | 3 / 20 / 184 | 11 / 25 / 76 | 86 / 173 / 266 | .24 .32 .45 | .17 / .35 / .49 |
| Ancient | 101 / 442 / 3,986 | 2 / 7.9 / 61 | 1 / 7 / 98 | 14 / 35 / 145 | 61 / 121 / 169 | .21 .43 .55 | .01 / .16 / .40 |
| Castle, ruins | 146 / 500 / 1,866 | 2.7 / 7.2 / 19 | 1 / 5 / 41 | 18 / 52 / 94 | 121 / 154 / 306 | .30 .38 .45 | .04 / .27 / .45 |
| Monster camps | 200 / 892 / 14,069 | 4.7 / 11 / 44 | - / 4 / 35 | 14 / 51 / 207 | 45 / 96 / 175 | .27 .38 .53 | .07 / .35 / .39 |
| Field props | 215 / 633 / 1,454 | 1.2 / 2.1 / 10 | 6 / 41 / 158 | 8 / 20 / 55 | 109 / 166 / 356 | .22 .34 .46 | .02 / .30 / .44 |
| Plants | 126 / 308 / 561 | 0.75 / 2 / 3.8 | 12 / 79 / 370 | 8 / 18 / 46 | 100 / 155 / 325 | .24 .35 .52 | .17 / .47 / .75 |
| Cooked food, meat | 192 / 294 / 446 | 0.4 / 0.8 / 1.3 | 144 / 301 / 825 | 5 / 9 / 13 | 113 / 155 / 230 | .22 .31 .45 | .15 / .48 / .75 |
| Swords, spears | 399 / 751 / 1,255 | 1 / 2 / 2.7 | 484 / 1,259 / 2,847 | 2 / 3.3 / 6 | 370 / 582 / 884 | .16 .24 .37 | .06 / .23 / .51 |
| Shields, bows | 596 / 1,043 / 1,492 | 0.6 / 0.9 / 1.7 | 899 / 1,381 / 2,376 | 2 / 3.2 / 4.5 | 401 / 540 / 759 | .16 .25 .38 | .09 / .34 / .53 |
| People (with small parts) | 199 / 6,906 / 16,454 | 0.4 / 2.2 / 6 | 129 / 847 / 2,556 | 2 / 3.8 / 10 | 116 / 232 / 485 | .18 .33 .51 | .14 / .40 / .70 |
| Enemies | 272 / 3,982 / 12,679 | 1.9 / 5 / 21 | 9 / 73 / 353 | 7 / 17 / 51 | 47 / 106 / 267 | .16 .29 .42 | .09 / .31 / .61 |

**World objects by longest side**: 0.5 to 1 m: 67 / 184 / 340 triangles · 1 to 2 m: 116 / 380 / 1,220 · 2 to 4 m: 94 / 326 / 894 · 4 to 8 m: 76 / 454 / 1,650 · 8 to 16 m: 211 / 967 / 6,012 · 16 to 40 m: 682 / 6,457 / 17,610.

**Texture sizes** (width x height, how many of them)
- World colour maps: 512x512 (310), 1024x1024 (188), 256x256 (186), 128x128 (111), then half-width versions. Normal maps: 256 (280), 512 (204), 128 (168).
- Weapons: colour 512 (131 of 152), normal 256, shine 128 or 256.
- People and enemies: colour 256 to 512 for body and face, 64 for eyes, 4 x 4 for one-colour hair; normal 256.
- Of about 1,200 world colour maps, 1,100 have a normal map, 122 a glow map, 112 a metal mask, 51 an `_Spm`.

**Normal map tilt / shine (blue) by material, world objects**: wood 0.10 / 0.19 · wall 0.13 / 0.19 · cloth 0.17 / 0.13 · rock 0.20 / 0.18 · metal 0.14 / 0.41 · plants 0.18 / 0.06 · glass 0.06 / 0.46. (Averages over whole sheets that often hold a few metal parts; pure wood is 0.)

**Shine map of weapons**: steel red about 0.75, green 1 · leather and wraps red 0.2 to 0.4 in stripes, green 0 · raw wood red 0 to 0.7 in patches, green 0.

**Vertex colours**: on nearly every world model. Red, green and blue are equal and hold painted shade: darkest corners about 0.3, on buildings the middle value is about 0.5, on small props mostly 1. Alpha is used to blend a second layer (moss, sand) or left at 1.

**Edges**: about a fifth of the edges meet at 70 degrees or more (sharp corners), a fifth to a quarter at 20 to 70 degrees (single cuts, facets of round parts). Very few in between, because bevels are one step.

**Sizes, metres (width x depth x height)**: crate 2.08 x 1.98 x 2.04 · barrel 1.07 x 1.07 high · field pot 0.69 x 0.62 high · wooden chest 1.53 x 1.19 x 0.95 · bucket 0.87 x 0.69 high · Kakariko fence piece 3.28 x 1.81 high · Kakariko shop sign 1.5 x 4.95 high (part is in the ground) · torch stand 4.57 high · hanging lantern 0.57 x 0.78 · Kakariko table 2.76 x 1.83 x 0.73 · chest shelf 2.54 x 0.99 x 1.27 · bed 2.16 x 3.45 · Hateno chair 0.6 x 0.76 x 1.14 · Hateno signpost 1.97 x 3.18 · lookout tower 4.8 x 7.2 · covered wagon 3.54 x 10.3 x 5.1 · apple 0.27 · pumpkin 0.69.
