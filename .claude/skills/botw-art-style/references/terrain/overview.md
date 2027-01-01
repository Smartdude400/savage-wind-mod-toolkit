# Terrain: how to build a piece of Hyrule
> Part "Terrain": before you build, read all 11 files of it in full, not only this one. Rule and list: `SKILL.md`.

Read `composition.md` first: it decides whether the place is worth walking through. Then this page, `materials.md`, and **all other files of this part**: an island needs coast, cliffs, water, hills and wood at once. The numbers on this page are averages over whole landscapes: **a check at the end, never a goal**. A place built to meet them comes out flat and dull. Everything below was measured from the game's own height, ground, grass and water maps and its object lists (version 1.9.0), several sample squares of 500 x 500 m per kind. Numbers in tables, paint shares, names, sizes and counts are measured. Shape descriptions (lobes, gullies, ledges, island sizes, how layers lean) were read by eye from shaded pictures of the real height maps: good to about a third. What is a plain guess says so.

| Question | File |
|---|---|
| what makes a place interesting, budgets, layouts, where greenery comes from | `composition.md` (before everything) |
| which ground number, file layout, how to blend | `materials.md` (always) |
| beach, island, sea floor, rocky coast | `coast.md` |
| meadow, field, hills | `grass_hills.md` |
| cliff, rock wall, plateau edge, mesa | `cliffs.md` |
| forest, Lost Woods, autumn wood, Kakariko woods, jungle | `forest_jungle.md` |
| river, lake, pond, wetland, bog, waterfall, hot spring, lava | `water.md` |
| dunes, oasis, rock desert, canyon, dry highland | `desert_canyon.md` |
| snow mountain, volcano | `snow_volcano.md` |
| road, path, village ground, ruins | `roads_ruins.md` |

## The five things that make it look right
1. **Big form first, on many levels.** Hyrule is smooth at the small scale. On meadows the ground differs from its own 2 m average by only 11 cm, on hills by 60 cm; the drama is in forms of 15 to 200 m: shelves, bowls, towers, walls. Never lay noise over everything, and never mistake "smooth" for "flat".
2. **Flat or steep, little between.** Walkable land lies under 25 degrees, cliffs stand at 65 to 80. The 25 to 55 zone is a narrow band at the foot and on the shoulder.
3. **Cliffs are two layers**: ground that is itself a 65 to 80 degree wall in rock material, and rock models pushed into it. Half of the walls are covered on white hills and coasts, nine tenths in jungle and desert. Most wall models are **open shells without a back**: they need the hill behind them (`cliffs.md`).
4. **Painted in broad calm areas**: one main material over 50 to 80 %, a half-and-half one on shoulders, rock on steep ground, one or two accents. Changes are about 5 m wide and frayed.
5. **Things stand in groups on gentle ground**, upright, at scale 1.0 (0.9 to 1.1). Trees at about 8 degrees, bushes the same, rocks at 15 to 30 degrees with half to four fifths of their surface under the ground.

## All kinds side by side (averages: for the check at the end)
Whole squares of 500 m with their dull parts. A place people should remember lies clearly above these values in range and below them in level ground: use the budgets in `composition.md`.

Slope shares in % of land. Range = highest minus lowest inside a square of that size (typical). Small detail = average deviation from the mean of the surrounding 2 m, 8 m, 32 m and 128 m.

| Kind | under 10° | 10-25 | 25-40 | 40-55 | over 55 | Range 100 m | 250 m | 1 km | Detail 2 / 8 / 32 / 128 m |
|---|---|---|---|---|---|---|---|---|---|
| Hyrule Field | 69 | 26 | 3 | 1 | 1 | 12 | 31 | 20-90 | 0.11 / 0.4 / 1.2 / 4 |
| Sand desert | 72 | 26 | 1 | 0 | 0 | 11 | 27 | 35-45 | 0.06 / 0.3 / 1.0 / 3.4 |
| Castle town, field ruins | 63 | 26 | 7 | 3 | 1 | 11 | 25 | 30-80 | 0.27 / 0.8 / 2.4 / 4 |
| Beach (land up to 12 m) | 66 | 22 | 8 | 3 | 2 | - | - | - | 0.18 / 0.7 / 2.2 / - |
| Great Plateau | 49 | 28 | 12 | 6 | 6 | 38 | 90 | 190-240 | 0.5 / 1.8 / 4.5 / 10 |
| Lost Woods (with its moat cliffs) | 43 | 27 | 13 | 8 | 8 | 39 | 150 | 170-400 | 0.37 / 0.8 / 3.2 / 17 |
| River valleys | 36 | 37 | 15 | 7 | 5 | 32 | 69 | 110-220 | 0.6 / 1.5 / 3.9 / 10 |
| Forest | 31 | 36 | 18 | 8 | 7 | 45 | 98 | 120-330 | 0.5 / 1.7 / 4.7 / 13 |
| Jungle | 39 | 28 | 13 | 7 | 13 | 79 | 165 | 190-325 | 1.0 / 3.1 / 8.2 / 19 |
| Hills of Necluda | 22 | 32 | 19 | 13 | 14 | 69 | 144 | 140-350 | 0.6 / 2.2 / 7 / 19 |
| Canyon land | 32 | 36 | 14 | 7 | 12 | 79 | 178 | 320-370 | 0.6 / 2.3 / 7.6 / 22 |
| Dry highland (Tabantha) | 32 | 33 | 13 | 7 | 15 | 82 | 196 | 330-550 | 1.4 / 3.3 / 11 / 29 |
| Rock desert (Gerudo mesas) | 30 | 36 | 12 | 6 | 16 | 106 | 228 | 360-530 | 0.9 / 3.5 / 11 / 28 |
| Zora mountains | 24 | 30 | 16 | 9 | 20 | 137 | 310 | 270-510 | 1.6 / 5.6 / 17 / 38 |
| Snow mountains | 13 | 27 | 22 | 18 | 20 | 110 | 245 | 415-640 | 0.9 / 3.0 / 8.3 / 21 |
| Volcano | 9 | 20 | 20 | 22 | 28 | 95 | 209 | 220-515 | 0.4 / 1.7 / 6 / 23 |

(The detail numbers contain the cliffs of the area; open ground between them is as smooth as the field.)

## What stands there, per hectare (100 x 100 m)
| Kind | Trees | Bushes, big plants | Rocks and ore | Things to pick | Tall grass covers |
|---|---|---|---|---|---|
| Hyrule Field | 5.7 | 5.5 | 0.8 | 1.3 | 93 % |
| Hills | 6.5 | 5.7 | 5.0 | 2.2 | 54 % |
| Forest (walls of bare ground included) | 8.7 | 6.6 | 6.0 | 3.4 | 72 % |
| Great Plateau | 11 | 4.9 | 3.6 | 2.8 | 66 % |
| Lost Woods | 18 | 2.2 | 3.4 | 1.0 | 82 % |
| Jungle | 16 | 0.7 | 10 | 4.1 | 63 % |
| Beach | 6.7 | 1.1 | 13 | 3.8 | 25 % |
| Rivers, lakes | 9 to 10 | 8 to 10 | 4 | 2 to 3 | 65 to 70 % |
| Sand desert | 0.8 | 0.5 | 1.0 | 1.8 | 1 % |
| Rock desert | 0.1 | 3.0 | 5.9 | 1.7 | 11 % |
| Canyon, dry highland | 2 | 4 to 7 | 5 to 6 | 1.8 | 50 to 55 % |
| Zora mountains | 8 | 3.9 | 14 | 3.0 | 60 % |
| Snow | 2.0 | 1.1 | 5.8 | 1.6 | 0 |
| Volcano | 1.4 | 0.7 | 13 | 0.6 | 2 % |

Inside a real wood the count is two to four times the average, because trees clump: nearest neighbour 7 to 10 m nearly everywhere, then a gap of 30 to 100 m. Four of five trees stand within 15 m of another; the fifth stands alone and matters for the view.

## Step 0: ask the user, match the surroundings or not?
**Always ask this before the first shape of a new piece of the map**, also when it lies in the sea: the coast opposite is seen from it. Skip the question only if the user has already answered it. Ask once, in plain words, and name what is really there, for example:
> "The land around it is grey rock with green meadows and round trees. Should the new part **match that**, look **different on purpose** (say which: jungle, desert, snow ...), or **match at the edges and change towards the middle**?"

Look before you ask: `kit.py near <x> <z> 500` for trees and rocks, the ground numbers and heights round the spot, the region file, the area number (weather, animals). If nobody can answer, match the surroundings and say so at handover.

| Answer | What to do |
|---|---|
| **Match** | Rock colour, ground numbers, tree and bush kinds, grass colour, ruins and weather of the neighbours. Height and paint meet at the seam without a step. Borrow pieces only from the same region |
| **Different** | Still the game's own look, one region as the model, not a mix of several. Give the change a reason and a border: sea, cliff, river, gorge (next section). Tell the user what will be seen side by side |
| **Match at the edges** | The outer 50 to 100 m as the neighbours, then the steps of "How one landscape turns into another" |

Write the answer into the project's notes, and check the finished place against it: one picture from the new land to the old, one from the old to the new.

## Order of work
1. **Rooms**: draw the chain of 6 to 9 spaces with their heights, links, goals and views (`composition.md`). Name the one thing each room is remembered for.
2. **Plan at 1 km**: high things, water, one open place, one way between them. Contours as lobes, S-curves, bowls. No straight lines, no circles (except craters and mazes).
3. **Height map**: big forms, then the **levels and walls of 6 to 30 m that separate the rooms**, then shelves and shoulders (20 to 60 m), then a soft unevenness of 30 to 50 cm at 8 to 30 m. No finer noise. Cut road, stream and pools into it. **Measure the minimum column of the budget now**, before any model is placed.
4. **Cliffs**: ground walls at 65 to 80 degrees first, rock models pushed in, open backs buried, both sides of every ridge (`cliffs.md`).
5. **Paint**: slope decides the first pass, then fray the edges, then paths, tree foots, wet banks.
6. **Water**, then **tall grass** (by material and slope, off on roads and rock), then **trees** in groups of several kinds, **low trees and bushes** at their edges, **scattered plants** (area map or by hand), **loose rocks** at cliff feet, dead wood.
7. **Life**: chests at water, koroks on humps, ore at walls, a camp with a back wall, ruins, animals.
8. **Checks**: budget, holes, floating rocks, **collision**, **does it make sense** (both below), averages last. Walk it in pictures at Link's height, from the sea and from the air, beside a real place.

Link stands 1.7 m, runs about 200 m in half a minute (rough figure): something new every 25 to 40 m in a rich place, at least every 70 m.

## How one landscape turns into another
- **Meadow to rock**: 0, then 16 (or 77, 84), then 17. The step 0 to 17 directly also happens, 5 m wide.
- **Meadow to forest**: three steps over 30 to 100 m: single trees in the grass, grass 0 mixed with 77 or 41, then the dark floor. The two greens blend over 8 to 15 m.
- **Meadow to beach**: 0, then 79 (sand with grass patches) over 10 to 20 m, then 7.
- **Meadow to snow**: a belt of 50 to 100 m in height in which snow lies only on the flat; rock with snow (49) between. Snow line by region in `snow_volcano.md`.
- **Meadow to dry land**: 0, then 28 or 62 in patches, dry grass 32 as a veil; 10 to 30 m wide, the softest change of all.
- **Meadow to volcano**: dry grass 32 over red rock 34, trees get burnt, grass height falls to nothing within 100 m.
- **Desert to rock**: the sand runs up against the wall without any step; the foot is 28 or 71 for 5 to 20 m.
- Where two regions would look bad together, the game puts a **river, a cliff or a gorge** between them (plateau wall, Tanagar canyon, the moat round the Lost Woods, the rivers round Hyrule Field). Prefer that to a long blend.

## Collision check: is everything solid that should be?
What you see and what Link bumps into are separate files. A copied rock, tree or ruin is **not** solid by itself, and a hole in the solid ground cannot be seen. Check all of it, by script first and then in the hidden test copy:
1. **Ground**: put Link down at 20 to 30 places (each level, each seam between pieces, paths, beach, lake beds). He must stand within about half a metre of the height map. He may slide on steep slopes.
2. **Every object**: list what has no solid shape. Rocks, walls, ruins, trunks and buildings need one. Grass, flowers, ferns and bushes do not. Chests, barrels, foes and things to pick up bring their own. Compare with the same object in the game: if it has none there (`Obj_TreeTropicalLow_A_01`), that is right.
   - Known trap: an original near the edge of a map quarter can have its solid shape in the **neighbouring** quarter's file. On one new island six things in a valley (a statue, two rocks, a root, two trees) could be walked through for this reason.
3. **Solid but not seen**: nothing invisible in the way. A moved, turned or deleted object must take its solid shape along. Size and turn must be the same in both.
4. **Walk into it**: for each kind of wall, rock, trunk and ruin, run against it once and climb once. Stand on flat tops. Jump down where a player would.
5. **Traps**: gaps between rocks and ground where Link can fall in and not get out, water without a way to climb out, places under the ground.
6. **Paths**: free from end to end, wide enough, not through a trunk or a rock.

Script: write a small one of your own with `modkit/lib/solids.py` (item 2). Report what was checked by script, what in the game, and what not at all.

## Does it make sense? Ask "why is this here?" of everything
Go through the finished place once as somebody who lives there. Each thing needs a cause that can be **seen or guessed on the spot**. If there is none, add the cause or take the thing away.

| Thing | Question | Good answers |
|---|---|---|
| Waterfall | Where does the water come from, where does it go? | a river or stream flows into the lake above; a spring out of a rock wall; a higher fall; snow. Below: a pool and a way out to the sea |
| Lake, pond | What fills it, what holds it? | an inflow, a spring, or a closed hollow for rain. Banks higher than the water all round, an outlet at the lowest point |
| River, stream | Does it run downhill from a source to an end? | source, bends, mouth; wider and slower below; never starts or stops in a meadow |
| Small island or hilltop | Is it big enough for that much water? | a big fall needs a big lake or a visible spring: a thin fall on a small hill is more believable than a wide one |
| Beach, cliff, valley | What made it? | waves on the open side, water or a break in the valley, fallen rocks under the cliff |
| Plants | Does this grow here? | jungle low, wet, out of the wind; short grass and single bent trees on windy tops; palms at the beach; no snow next to palms |
| Path | From where to where, who walks it? | links two places people or monsters use, takes the easy way, ends at something |
| Ruin | What was it? | a wall, gate, house or lookout with a plan one can still guess, and a reason for the spot: view, water, crossing |
| Camp | Why here? | water, shelter at the back, a view of the way in, something to guard |
| Chest, ore | Who put it there, why there? | guarded, hidden, washed up; ore at rock |
| Bridge, stairs, raft | Does it lead anywhere? | both ends reach ground |
| Animals | Food, water, room? | herons at shallow water, gulls at the coast |
| Light, smoke, sound | Is the source there? | fire under the smoke, water where one hears it |

Also: how does a player get here, up and away again? Does weather fit the look? Does the same rock go on under the ground and on the other side of the hill?
Found something without a cause? **Fix it, or tell the user.** Do not leave it out of the report.

## Tools
`lib/terrain.py` (`height(x, z)`, `heights(i, j, level)`, `tile(i, j, kind, level)`); `python modkit/kit.py near <x> <z> 60 Tree` lists what really stands at an example place. Its `height` treats samples as corners instead of cell middles: a shift of half a sample (12 to 25 cm in fine tiles), no matter for placing things.

## Don't
Averages as a goal · all height in one back wall · one tree model · a bare place in a sea area · noise over everything · slopes of 30 to 45 degrees everywhere · one even scatter of trees · trees scaled 0.5 to 2 · rock texture on flat meadows · painted cliffs without rock models · more than 6 materials in 125 m · hard, straight borders of materials · lakes without a shore form.

## Check list
Budget of `composition.md` met, minimum in every line? Nothing flat, bare or plain by its limits? Only then: slope shares not wildly off the table? Main material over half? Trees in groups with real gaps, several models? Cliffs clad, no holes, nothing floating? Everything on scale 0.9 to 1.1? Two goals in view from every high spot? **User asked whether to match the surroundings, and the answer kept? Everything solid that should be (collision check)? A cause for every water, path, ruin and camp (sense check)?**
