---
name: botw-art-style
description: How things in Breath of the Wild look, measured from the game's own models, map and icons. Use it whenever you make, change or judge a model, texture, material, prop, building, weapon, armour, creature, food, sign, icon, room, level, landscape or terrain (height map, ground paint, beach, hills, cliffs, forest, river, desert, snow, volcano, roads) that has to belong in the game (Kakariko/Sheikah, Hateno, stables, Gerudo, Goron, Zora, Rito, Korok, Lurelin, ancient Sheikah technology, shrines inside and out, Hyrule Castle, ruins, Bokoblin camps), or when something "doesn't look like it's from the game".
---

# Making things that look like Breath of the Wild

You have probably never seen the game's models. Don't go from memory: look at a few real ones first (one command, below), then invent. Nothing here is a template. The rules say what makes an object *belong*; what you make is up to you.

**Look at real objects** (runs hidden, takes 5 to 20 seconds, then open the picture):

    python modkit/refs.py find Sheiker Sign
    python modkit/refs.py modkit/cache/refs/mine TwnObj_Village_SheikerFence_A_01 Obj_BoxWood_A --lineup --textures
    python modkit/refs.py modkit/cache/refs/mine C:/path/my_prop.blend <real object> <real object> --lineup
    python modkit/refs.py paint C:/path/my_Alb.png <real object>        (compares how strongly the colour is painted)

For weapons add `--views face,edge --wide 3 --bright 0.9`; several models as one (an armour set): `Armor_009_Upper+Armor_009_Lower+Armor_009_Head`. The pictures are Nintendo's: keep them under `modkit/cache/refs`.

## What to read: whole parts, never pieces

The guide is divided into named parts. **Before you make anything, read every file of every part that touches your job, in full, from the first line to the last. No grep, no head, no cut-off lines, no "I only need the table".** People who read one file and skipped its neighbours built things that were wrong for reasons written in the next file.

1. Read this page to its end.
2. Name the parts your job touches. Most jobs touch two or three: a sword = Basics + Items and weapons · a shop in Kakariko = Basics + Buildings and props + Regions · an island = Basics + Terrain + Regions + Plants and rocks · a shrine = Basics + Shrines + Buildings and props.
3. Read those parts completely. A file longer than one page of your reader is read page after page until its last line.
4. **Write into your notes or your plan which files you read** ("read in full: ..."), before the first shape. If a file is missing in that list, read it now. Whoever takes over the work checks this list and reads what is missing.
5. Only then invent, build, and go through the check list at the end of each file you read.

| Part | For | Files, all of them |
|---|---|---|
| **Basics** (read with every part) | Colours per people and material, measured sizes and triangle counts, names of good real models | in `references/`: `colours.md` · `numbers.md` · `real_models.md` |
| **Items and weapons** (anything carried, worn or eaten) | sword, club, axe, hammer, spear, bow, arrow, shield, clothes, hats, jewellery, food, bottles | in `references/objects/`: `swords.md` · `two_handed.md` · `spears.md` · `bows_arrows.md` · `shields.md` · `armour.md` · `food_dishes.md` |
| **Buildings and props** (anything built, and ancient machines) | house, tower, door, stairs, table, sign, stall, lamp, fence, bridge, crate, chest, cart, boat, tent, rope, statue, grave, ruin, guardian, shrine technology | in `references/objects/`: `houses.md` · `doors_windows_stairs.md` · `furniture.md` · `signs_shops.md` · `lamps_fire.md` · `fences_gates_bridges.md` · `containers.md` · `vehicles_tools.md` · `cloth_flags_rope.md` · `statues_ruins.md` · `ancient.md` |
| **Living things** (people, animals, monsters) | person, animal, horse, saddle, enemy, boss | in `references/objects/`: `villagers.md` · `animals_horses.md` · `enemies_small.md` · `enemies_large.md` |
| **Plants and rocks** (single models of trees, flowers, stones) | tree, flower, mushroom, boulder, cliff piece, ore | in `references/objects/`: `plants_trees.md` · `rocks_cliffs.md` |
| **Menus and screens** (everything on the screen) | menu icon, map symbol, gauge, meter, prompt, plate, text | in `references/objects/`: `icons_hud.md` · `screens.md` |
| **Shrines** (rooms inside shrines) | shrine room, puzzle room, test chamber | in `references/regions/`: `shrines.md` · `shrines_building.md` · `shrines_list.md` |
| **Regions** (where in Hyrule it stands) | the look, weather, plants, people of a place | in `references/regions/`: **`landscape.md` and the file of your region** (this pair is the part, not all of them; at a border also the neighbour's file): `great_plateau.md` · `central_hyrule.md` (castle) · `necluda.md` (Kakariko, Hateno) · `lanayru.md` (Zora) · `eldin.md` (Goron) · `akkala.md` (Tarrey Town) · `great_forest.md` (Korok) · `hebra_rito.md` · `tabantha.md` · `gerudo_highlands.md` (Yiga) · `gerudo_desert.md` (town) · `faron_lurelin.md` · `ancient_places.md` (towers, labs, shrines from outside) |
| **Terrain** (ground, landscape, whole places) | island, beach, hills, cliffs, forest, river, desert, snow, volcano, roads, height map, ground paint | in `references/terrain/`: `overview.md` · `composition.md` · `materials.md` · `coast.md` · `cliffs.md` · `grass_hills.md` · `forest_jungle.md` · `water.md` · `desert_canyon.md` · `snow_volcano.md` · `roads_ruins.md` |

**New piece of the map? Ask first.** Before the first shape, ask the user whether it should **match the land around it or look different on purpose** (wording and what follows from each answer: "Step 0" in `terrain/overview.md`). Before handing it over, do the collision check and the "does it make sense" check in the same file.

Terrain: start with `composition.md`, then `overview.md`; the rest in any order, but all of it. Ancient machines and shrine furniture are in `ancient.md` (Buildings and props).

## The look in short
Simple, chunky, readable shapes with a clear silhouette and a slightly wonky, hand-built feel. Few triangles, spent on the outline; surface detail is painted. Colours are muted and rather dark, with one or two small strong accents. The style is not "low poly" (edges are shaded smooth where a thing is round, and textures are rich), not "realistic" (no noise, no fine gloss, no photo texture), and not flat cartoon either. The game adds the cartoon part itself: strong sun, a shadow side in one or two steps, a bright rim, brushy highlights, haze. In sunlight the dark Kakariko wood comes out a warm light brown. **Leave all of that out of your textures.**

There are two schools. Decide first which one your object is in:

| | Things in the world (buildings, furniture, crates, pots, signs, chests, terrain) | Things that are carried or alive (weapons, shields, bows, armour, people, animals, enemies) |
|---|---|---|
| Colour texture | **Painted**: grain, dirt, darker joints, pale worn edges, hue changes | **Almost flat areas of plain colour**, hard borders between materials, hardly any shading |
| Detail lives in | colour texture first, normal map second | normal map and shine map |
| Shine | almost none; only metal, glaze, wet stone | `_Spm` map, with soft painted highlights where muscles, folds and edges catch light |
| Pixels per metre | 100 to 250 | weapons 400 to 900, people 200 to 500 |
| Triangles | 100 to 1,000 for a prop | weapon 400 to 1,250, person 6,000 to 16,000 |

Mixing them up is the commonest mistake: a sword with painted scratches and grime, or a flat-coloured crate, both look foreign.

## Hard rules
1. **Real size, in metres, Link is about 1.7 m.** The world is built big: a wooden crate is a 2 m cube (taller than Link), a barrel 1.1 m, a pot 0.6 to 1.9 m, an apple 0.3 m, a chair seat 0.5 m, a table 0.75 m high but 2.8 m long, a door 1.65 x 2.7 m, a signpost 2 to 5 m, a village fence 1.8 m, a small house 13 to 19 m wide, a big one 30 m. The map places these models at scale 1. Real-world sizes look like toys.
2. **Thick parts.** Posts 15 to 30 cm, planks 5 to 12 cm thick, handles fat enough for a glove. Nothing thinner than about 2 cm except cloth, rope and leaves.
3. **Triangle budget by size** (typical, and the usual top): under 1 m: 180 (350); 1 to 2 m: 380 (1,200); 2 to 4 m: 330 (900); 4 to 8 m: 450 (1,700); a house 5,000 to 20,000. Middle edge length 10 to 20 cm on props, 20 to 50 cm on buildings, 3 cm on weapons.
4. **Round things have 8 to 16 sides** (post 6 to 8, pot and barrel 12 to 16, lantern 8), shaded smooth; the corners show in the outline and that is right.
5. **Bevels are one single cut**, 1 to 4 cm on wood, and only on edges that show. Many flat boxes have no bevel at all; the pale edge is painted instead. No rounded multi-step bevels, no subdivision surface.
6. **Nothing is quite straight.** Bend long beams 1 to 3 degrees in two or three places, taper posts (5 to 20 % thinner at one end), let plank ends stick out unevenly by 1 to 5 cm, lean posts 2 to 6 degrees, nick one or two edges in the outline. Pots and tools stay symmetric but have big flat facets. Ancient technology and the castle are the exception: precise.
7. **Big shapes in the mesh, small shapes in paint.** In the mesh: anything that changes the outline or is thicker than about 3 cm. In paint/normal map: grain, gaps between planks on a flat side, nails, carved lines, stitches, weave, cracks. Torn cloth edges, broken wood splinters, grass, nets and leaves are flat cards with a cut-out texture.
8. **Muted colours.** Middle brightness (HSV value) of world objects is 0.25 to 0.35 (Gerudo stone and Zora blue: 0.55 to 0.6), bright parts 0.45 to 0.65, saturation 0.15 to 0.45. Kakariko wood is `#48413A`, darker than you'd think. The sun in the game is very strong; textures that look nice in Blender come out washed out. No pure black, no pure white: darkest about `#16110E`, lightest about `#CBC4B5`.
9. **Accents are small and few**: red rope, a coloured cloth, one painted sign. Under 10 % of the surface, and even they are dusty (`#76473A`, not `#FF0000`).
10. **Soft contrast inside one material**: wood only varies by 3 to 6 % of the full brightness range (standard deviation), stone 5 to 7 %, cloth and mixed sheets 10 to 14 %. Large soft patches and strokes, never even noise.
11. **Shade in the joints goes into vertex colours**, not into a shared texture: the red channel of the vertex colour is the game's painted shadow (1 = open, 0.3 to 0.5 in corners, under roofs and where parts meet). For a single prop with its own texture you can paint it into the texture instead.
12. **Same material, same pixels per metre** across the whole object. Never a sharp part next to a blurry one of the same wood.

## Textures
**Maps** (names end this way):
- `_Alb` colour. Alpha is used as cut-out. Usually 512 x 512 for a prop, 256 for small ones, 1024 for a building material. Weapons 512.
- `_Nrm` normal map, usually half the size of the colour map. Red and green are the tilt, **green points up** (Blender/OpenGL way, no flipping needed). On world objects **blue is not the third axis, it is the shine**: 0 for wood, cloth, plaster, leaves (so those maps look olive yellow), 0.4 to 1 for metal, glaze, wet or polished stone, jewels. On weapons and people the map looks like the usual lilac one.
- `_Spm` only on weapons, people, enemies, animals (and rarely on metal): red = where the highlight shows, green = metal (1) or not (0). `_Mtl` = metal mask on world objects. `_Emm` = glow, usually grey, tinted by a colour in the material.
- Normal maps are gentle: average tilt about 0.1 to 0.15 over a sheet, plain beam wood only 0.02 to 0.05; only rough rock and folded cloth go above 0.2.

**How the paint is built up, for world objects**
1. One base colour per material, from `references/colours.md`.
2. Value steps between parts: each plank, stone or tile gets its own brightness (up to 15 % lighter or darker) and its own slight tint. Kakariko wood wanders between red brown and blue grey; Hateno wood towards yellow brown.
3. Long strokes with the grain in two or three tones, 1 to 4 pixels wide, that start and stop. Now and then a knot the strokes flow round. Never straight ruler lines, never procedural noise you can recognise.
4. Dark line in the gaps and under overlaps, 1 to 3 pixels, warm dark brown, uneven, sometimes missing.
5. Pale worn edge: a broken line 1 to 4 pixels wide along the outer edges, 15 to 25 % lighter and yellower than the wood, strongest at corners, wobbling by a pixel or two. Crates and chests show it strongly, Kakariko fence posts as thin broken pale lines along the corners, big tiled building wood hardly at all.
6. Dirt or moss from below, sun-bleached above, as big soft patches.
7. A few hand-made marks: nail heads, a crack, a patch, a painted sign with worn paint.
Work at the final size. If a detail is finer than 2 pixels, leave it out.

**Measure your paint** with `refs.py paint`: it splits the brightness into fine strokes (up to 2 pixels), middle ones (up to 12) and broad patches, in steps of 255, and gives the average warm-cold difference (red minus blue) and how much it wanders. Aim within a quarter of the real thing. For orientation, fine / middle / broad / warm-cold: Kakariko wood 4 / 5 / 3 / 11, crate wood 5 / 6 / 5 / 36, iron 5 / 6 / 3 / 3, smooth sandstone 1 / 2 / 2 / 50, statue stone 5 / 6 / 6 / -3, moss 3 / 4 / 7 / 21. All three sizes must be there: only fine strokes looks like hair, only broad ones like plastic.

**For weapons, people, animals**: fill each material with one plain colour (value 0.15 to 0.4; steel as dark as `#363B39` because the shine brightens it), add only real markings (stripes, engraved ornament, a slightly lighter blade edge). Put wrapping, folds, engraving, dents in the normal map, and paint soft white shapes into the `_Spm` red channel where the light should catch: along edges, on the top of folds and muscles, zero in the creases.

**Using the sheet**: big buildings use shared tiling sheets (one wood, one plaster, one roof) laid over beams along the grain; a 512 sheet covers about 2.5 to 4 m. Keep a strip of end grain at its side (a few soft, wobbly rings and two or three cracks). Keep wood for beams free of gaps between planks; planks get their own sheet. Small props have their own sheet with straightened rectangular pieces. Mirrored and overlapping pieces are normal (three of four props reuse parts of the sheet). A pot repeats a quarter of its pattern four times.

## Working order in Blender
1. **Reference**: run `refs.py` on 4 to 8 real things of the same culture and kind, with `--lineup` and `--textures`. Write down their size, triangles, colours. Decide what is new about yours: one idea people would remember.
2. **Blockout** at real size beside a 1.7 m figure: three to seven big pieces. Look at it as a black silhouette from far away. If you can't tell what it is and which culture it's from, change the shapes now, not later with texture.
3. **Exaggerate**: thicken, taper, bend, let roofs and tops flare. Break the symmetry once or twice.
4. **Construction**: every part must be held by something you can see (tied with rope, pegged, nailed, iron strap, resting in a notch). Each culture has its own joints, see below.
5. **Clean mesh**: single cuts on visible edges, no hidden faces, triangles within budget. Smooth shading with sharp edges marked above about 40 degrees.
6. **UVs**: along the grain, equal pixels per metre, overlap what repeats.
7. **Paint**: as above. Drawing the sheet in Python (numpy/Pillow) works when you work in strokes, patches and per-plank tints; Blender's noise nodes give the wrong look. Bake ambient occlusion into vertex colours (red) or multiply it softly (30 to 50 %) into a prop's own sheet.
8. **Compare** with `refs.py`, your file in the middle of real things, and go through the checklist. Expect two or three rounds.

## Cultures and themes
Colours are typical painted colours, before the game's light. More in `references/colours.md`.

### Kakariko and the Sheikah (today)
- **Shapes**: heavy dark posts and beams, curved like a boat: ridge beams, sign tops and table ends sweep up at both ends like horns. Houses are thatched domes on stilts with a wide porch and a plank stair. Feet of furniture splay outward. Poles lean and are propped by two shorter ones.
- **Joints**: rope lashings, 3 to 6 turns, in rusty red (`#76473A`, `#5C2E25`) or straw (`#9D968E`); crossed poles tied where they meet. Hardly any iron. Square stone or wooden shoes under posts. Rope is made of real rings that hug the beam (6 to 8 corners, 2 to 3 cm thick, slightly tilted, no two alike), so that no light shows between rope and wood; it easily eats half of the triangles, so tie only where something is held.
- **Materials**: grey brown weathered wood `#3D3631` `#312722` `#4C423C`, grey green thatch `#535048` `#6C6A5F` with living grass, plaster `#949190`, linen, paper.
- **Accents**: red and white cloth swags, indigo pennants `#323546`, hanging strips of red-stained wood on strings, 15 to 20 cm wide and 40 to 70 cm long, salmon red `#9A5A50` `#A05E55` with dark ends (bird clappers), warm cream lanterns with a brown hood, brass eye `#B78B4D` only on important buildings.
- **Motifs**: a diamond with four dots, an eye with three lashes and one tear, nested triangles, a swirl of rounded lines, tall banners with a column of Sheikah letters, shop signs with one white symbol on dark red or dark blue. Frogs, chickens, carrots, pumpkins, plum trees.
- **Do** let things sag, lean and hang. **Don't** use bright lacquer red, shiny black wood, iron hoops, straight Japanese-temple precision or cherry-pink everywhere.

### Hateno and the stables
- **Hateno**: farm village. Cream plaster `#B5A898` on fieldstone corners, red clay shingles `#80665A` to dull orange, blue shutters, flower boxes, fat chimney that widens downward. Furniture from thick rounded slabs with chipped corners, pegged. Wood warmer: `#4B3F32` `#624D3D`. Iron lantern with a wide hat and a scrap of cloth. Motif: a pine tree, a four-part leaf or window sign, arrow-shaped boards.
- **Stables**: a round tent under a giant wooden horse head. Everything is tied, stitched and patched: striped canvas in wine red `#3C2223` and linen `#9F8F77`, teal and orange cloth scraps, tassels, bunting, horseshoes, rough branches with bark. The liveliest colours of Hylian things, still dusty.
- **General Hylian field props** (crates, barrels, chests, carts, signposts): brown wood `#554130` `#6A513D`, pale worn edges, blue-grey iron straps and square clips with one nail `#4F5257`, white-hot dots only on round rivets.

### Gerudo
- **Shapes**: soft-edged sandstone blocks, thick walls leaning inward, rounded corners, round arches, wide steps, tents on two poles. Edges look rubbed by sand.
- **Materials**: warm sand stone `#A3937B` `#C3AD99` `#9D8561`, blue and green broken-tile mosaic `#6280A9` `#A6CDB0`, heavy woven cloth, brass and gold `#B18D48`, tied palm rope, grey bleached poles.
- **Accents**: deep red `#5E3A2E` to `#8F5E48` with royal blue cloth, orange stripes, turquoise, jewels in gold.
- **Motifs**: rows of triangles, zigzags, a lens shape with a ring in the middle (snake eyes), square meanders, carved leaf bands on the base of stone furniture. Desert plants in jars.
- **Do** layer cloth over stone. **Don't** make thin wooden furniture or grey stone.

### Goron
- **Shapes**: enormous, blunt, squat. Boulders as houses, stools like stone cushions, everything two or three times thicker than needed.
- **Joints**: thick iron plates and bent I-beams with big bolts, chain links as large as a head. Wood is almost absent (it would burn).
- **Materials**: layered red-brown rock `#643A30` `#7F5F5B`, dark iron `#54544F` `#44433F` with rust spots `#491D12`.
- **Accents**: paint slapped on by hand in off-white, brick red, purple, or yellow on blue, brush marks and gaps showing. Glowing red stones as lamps.
- **Motifs**: concentric rings, spirals, triangles, hand prints, lozenges.
- **Don't** make fine details, thin rods, neat paint edges.

### Zora
- **Shapes**: flowing, precise and slender: pointed arches, fins, crescents, lily-shaped columns, tops flaring like a fluke. Symmetric.
- **Materials**: luminous blue stone `#3C627B` `#5B8298` `#3E81A0`, cloudy like water, with raised silver-white bands `#9AABB5` `#BEC4C9` about 5 to 10 cm wide that frame every panel. Shine in the blue channel nearly everywhere.
- **Accents**: turquoise jewels, a soft inner glow in blue panels at night. Even their wooden crate has curved corners and engraved waves.
- **Motifs**: overlapping pointed arcs, diamonds between curves, fish-scale lattice, crescents.
- **Don't** use brown, rope, cracks, or straight boxes without a curve.

### Rito
- **Shapes**: triangles and angular wedges, birds: stools with three corners, tables cut like arrowheads, round open houses hanging like bird cages, crossed roof beams like wings.
- **Materials**: dark brown planks `#3A2A21` `#4E3F36` with lighter edges, felt and wool rugs.
- **Accents**: strips of paint in blue, red and white on plank ends like feather bands; rugs in turquoise `#267178`, leaf green, brick, cream with stepped edges.
- **Motifs**: stepped diamonds, saw-tooth and zigzag rows, crescent with a small triangle, feather tips.
- **Don't** make round knobs or soft curves.

### Korok and the forest
- Everything has grown, nothing is built: mushrooms as tables, acorns as pots, leaves as blankets, curling vines with bean lamps. Leaf green `#547438` `#42562D`, bark `#3F4620`, with a few strong berry colours. Soft and round, a little too big. Leaf masks with cut eyes and mouth.

### Lurelin (sea village)
- Round huts, straw roofs in rings, driftwood `#4C4033` `#7A7063`, boats with fish-tail sterns, nets, floats, orange pennants `#97704D` with a white spiral, palm green.

### Ancient Sheikah technology (shrines, towers, guardians, terminals)
- **Shapes**: fat smooth bodies like clay vessels (bell, urn, drum), clean outlines, very precise. On them lies a thick rounded ribbon relief, 5 to 20 cm wide, winding in loops, hooks and spirals like icing or old Jomon pots; it covers the foot and thins out upward. Ring handles, knobs, spirals.
- **Materials**: near-black stone `#383531` `#2E2C26` with faint scratches, slightly shiny; ribbons in dull brown gold `#816E52` `#6C593B`, matt.
- **Light**: thin lines, dots and small letters that glow. Orange (tint 1, 0.35, 0.05) means waiting, blue (0.03, 0.4, 1) means active, pink-red to violet means infected. Glow colour comes from the material; the emission map is grey (with two colours in it, only red is light).
- **Shrine rooms**: polished warm-black blocks with a clay foot and a cap over blue letters, flat clay pillars, a white-blue ceiling, blue-green haze. No turquoise clouds on the pillars, no blue paint.
- **Motifs**: star constellations of dots joined by thin lines, the eye with tear, bands of square spiral letters, concentric rings.
- **Don't** add rivets, panels, pipes, screens or neon outlines. It is pottery that came alive, not science fiction.

### Hyrule Castle, temples, ruins
- **Royal**: tall, symmetric, carved mouldings and stepped plinths, wings, lions' feet; red upholstery `#5D2F23` with gold trim, dark oak `#403326`, weathered grey stone `#676865` `#4A4643`, gold leaf worn at the edges.
- **Ruins**: the same shapes, broken: large missing blocks, not many small cracks; stone goes blue-green grey `#51504E`, moss `#465C33` from above and in the joints as big soft patches (a second layer blended on top), ivy as cards. Broken wood ends are splinter cards.
- **Motifs**: the winged crest with the triangle, rows of square studs, arches with square coffers.

### Bokoblins and other monsters' camps
- Built by someone clever with bad hands: raw logs with cut-off branches, planks of different length split at the top, tied with olive fibre rope, never nailed; hides with ragged fur edges, skulls and big rib bones as decoration and structure, feathers, teeth. Wood `#453F2D` `#67553E` with very pale cut edges `#A2957F`, bone `#B6A68F`, daubed hand paint in cream or rust. Everything leans, everything has spikes in the outline.

### Everything else
Weapons, armour, plants, food, creatures and people each have their own file (table above). In one line: weapons are plain dark materials with one bold shape at the guard or head; food and flowers may be colourful; creatures are true proportions carved in few planes; people show their job.

## Check before you call it done
Render yours between three or more real objects (`--lineup` as well) and answer honestly:
- Would a stranger pick yours out of the row? What gives it away? Fix that first.
- Is it as big, thick and simple as its neighbours? Is the silhouette readable at 60 pixels?
- In the flat picture: same darkness and same saturation as the others? Any part lighter or cleaner than everything around it?
- In the wire picture: same density as the others, no lone detailed knob, no waste on flat sides?
- Is every part held by a joint this culture uses? Is there one asymmetry, one sign of use?
- Same pixels per metre as its neighbours? No recognisable noise, no visible repeats?
- `python modkit/refs.py stats <real object>` gives numbers to compare with yours.

## What makes it look "not from the game"
- Too bright, too clean or too saturated in Blender. The commonest one.
- Painted light: highlights, cast shadows or a bright top side in the colour texture.
- Even detail everywhere. The game keeps large calm areas and puts detail at ends, joints and edges.
- Thin, straight, right-angled, perfectly symmetric parts; real-world sizes.
- Realistic noise, scratches, rust maps, photo textures, wood shader rings.
- Rounded soft bevels, subdivision, or hard flat facets on round things.
- Shiny wood or cloth. Black outlines.
- Mixing cultures: iron hoops in Kakariko, rope in Zora's Domain, wood in Goron City.
- Real writing. Use invented marks or the game's own alphabets sparingly, one word or a symbol.
- Wood that is too red and too smooth: the first try usually is. Kakariko wood is grey first, brown second.
- Ropes that float, regular as a screw thread; rings in end grain like a target.
- Small fiddly hanging things. Make them fewer and twice as big.
- Copying a real object piece by piece. Take its way of building and make your own thing.

## After the look
This skill is only about how things look. Getting a model into the game (files, textures, icons, limits) is in `modkit/GUIDE.md`. A picture from Blender proves nothing about the game's light: when the tools for it are free, look at the object in the running test copy too, at noon and in shadow.
