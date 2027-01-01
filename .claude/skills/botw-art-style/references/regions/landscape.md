# How Hyrule is laid out (read this with any region file)
> Part "Regions": before you build, read `landscape.md` and the file of your region in full (at a border also the neighbour's). Rule and list: `SKILL.md`.

Counted from the map itself: every placed object of the 80 map squares, the ground's material map, heights, and the game's own area table (fauna, plants, climate).

- **Size**: 10 x 8 km. Coordinates: x grows to the east, z to the south, middle of the map near the castle's south. Height in metres; sea at about 105, Hyrule Field 127 to 214, highest places above 700.
- **Distances** (typical, to the nearest of the same kind): Korok puzzle 140 m · chest 60 m · enemy camp 360 m (between 120 and 600) · shrine 520 m (250 to 830, all 120) · signpost 380 m · stable 1,070 m · map tower 1 to 2 km. So every minute of walking shows something new, but two buildings are rarely in the same view unless it's a village.
- **Views**: from every raised spot you see two or three goals of different size: a tower or mountain far away, a ruin or bridge at middle distance, something odd close by. Hide small things behind a knoll, show big ones on the skyline. Paths bend round hills so that the goal disappears and comes back.
- **Slopes**: half of the land is gentler than 11 to 17 degrees, a tenth steeper than 50 (cliffs). Flat building ground of 20 m is rare: stilts, terraces and stone feet solve it.
- **Density of trees per km²**: Great Plateau 1,000, Great Forest 640, Hyrule Field 590, Akkala 530, Necluda 500, Faron 440, Lanayru 360, Hebra 210, Tabantha 135, Eldin 115, Gerudo highlands 57, desert 41. They stand in groups of 5 to 30 with open grass between, seldom evenly.
- **Along roads everywhere**: the paved old road as broken pieces of slab and kerb, low pillars, direction post at crossings, broken wagon, wooden fence remains, torch stand, a dead guardian, barrels and crates near water or camps, a lone apple tree.
- **A new place** belongs when it has a reason (water, crossing, view, shelter), one shape that shows from 200 m, an approach from below or round a bend, a messy edge (fence, field, stones, laundry) of 10 to 30 m, and nothing brand new: older ruins next to it or under it.
- **Light in the game** changes the colours of a region more than its textures do: each climate has its own tint, fog and weather, listed in the region files (tint numbers are red, green, blue; 1 is neutral).

Ground colours in the files are the painted textures before light. Make things for a place in the colours of its people and let the foot of the object take the ground's colour (moss, sand, snow, soot).

**What is certain**: counts, distances, heights, ground shares, weather, temperatures, tints and fauna lists are read from the game's data. "Feeling", "Out of place" and "New places" are design advice drawn from them, and descriptions of single landmarks are partly general knowledge of the game: check with `kit.py near` before building on a detail.

How to shape and paint ground yourself (height map, materials, grass, water, trees per hectare): `references/terrain/overview.md`.

Files: great_plateau, central_hyrule, necluda (Kakariko, Hateno), lanayru (Zora), eldin (Goron), akkala (Tarrey Town), great_forest (Lost Woods, Korok), hebra_rito, tabantha, gerudo_highlands, gerudo_desert, faron_lurelin, ancient_places (shrines from outside, towers, labs, divine beasts), shrines (inside).

Look at a real spot: `python modkit/kit.py near <x> <z> <radius> [word]` lists what stands there; then `refs.py` with those names.
