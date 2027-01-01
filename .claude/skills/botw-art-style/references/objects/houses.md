# Houses, roofs, towers
> Part "Buildings and props": before you build, read all 11 files of it in full, not only this one. Rule and list: `SKILL.md`.

Look: `refs.py <out> TwnObj_Village_SheikerHouse_A_01 TwnObj_Village_HatenoHouse_A_S_01 ... --lineup`.

## What makes one recognisable
One big roof or body shape you could draw with a single line, sitting on something heavier than needed (stilts, fieldstone, a trunk, a rock). Each people has one such shape; variation comes from size, turned parts and what hangs on it, not from new styles. The roof takes half to two thirds of the height.

## Parts and proportions
- Small house 12 to 21 m wide, 9 to 16 high; large 23 to 31 wide, 24 high; a mayor's house 30 to 45. Town blocks of stone up to 90 m long in one model, 10 high.
- Doorway 1.65 x 2.7 m; one storey about 4 to 5 m to the eaves; porch or steps 1 to 3 m above ground; eaves stick out 1.5 to 4 m.
- Roof tiles are enormous: 0.6 to 0.9 m each, wavy rows, corners chipped. Beams 30 to 60 cm, chimneys 3 to 5 m wide at the foot.
- Inside and outside are modelled in one piece in most villages; furniture sets, doors and lamps are separate models.

## Mesh and textures
5,000 to 15,000 triangles, big ones to 31,000. 80 to 130 pixels per metre, all from shared tiling sheets of 512 or 1,024 (wood, plaster, roof, stone, end grain) plus one trim sheet with symbols and borders. Vertex colours carry the shade: 0.3 to 0.5 under eaves and in corners, 1 in the open. Moss or sand as a second layer. Grass tufts, straw fringe and broken plaster edges are cut-out cards along the edge. No shine except glass and tiles.

## By people
- **Kakariko**: thatched dome like a sleeping animal, horned ridge beam 0.5 to 1 m thick, round dormers like eyes, dark deck on 6 to 8 square stilts, plank stair, cloth swags on important ones.
- **Hateno**: cream plaster box with stone corners and a stone foot, red shingles (or grey slate), chimney as tall as the house, vines over the door, wooden terrace, props leaning on the wall. The newer Bolson houses there and in Tarrey Town: rounded cubes, white frames, red and green planks, stackable.
- **Lurelin**: round hut under a two-ring straw hat with a living palm through the middle; big ones are half ships. Ropes with pegs hold them down.
- **Rito**: open bird cages with ten ribs, plank roof in painted stripes, hung from the rock by a chain or standing; no walls.
- **Zora**: round halls on lily columns, everything open, roof is a terrace. **Goron**: a hollow boulder with an iron frame at the hole. **Gerudo**: streets of sandstone blocks with water running on the roofs over blue mosaic, cloth across alleys.
- **Snow lodge, hunter's hut**: logs or dark planks on fieldstone, plain gable. **Stable**: round tent with the horse head, 33 m high in all.
- **Ruins**: the Hateno type without roof: corner stones, a chimney, burnt beams (see `statues_ruins.md`).

## Rank and story
Rich: more cloth, carving on the ridge, lamps at the entrance, a gate. Poor: patches, fewer parts, a sagging roof. Lived in: firewood, jars, laundry, vegetables at the door; that costs little and tells most.

## Look at these
SheikerHouse_A_01 (one line roof) · SheikerPharmacy_A_01 (dressed up as a shop) · HatenoHouse_A_M_01 (chimney as the main thing) · HatenoSakuradaHouse_A_01 (modern joke) · FishingMayerHouse_A_01 (boat as house) · RitoHouse_A_02 · GoronHouse_A_01 · HunterHouse_A_01 (all start with TwnObj_, villages with TwnObj_Village_).

## Do and don't
Do start with the roof silhouette; let the ground go up and down under it; put one lamp and one sign near the door. Don't make straight ridges, equal windows in rows, thin eaves, small tiles, or doors at real size. Don't mix wall types.

## Check
Recognisable as a black shape? Door 2.7 m? Does the roof dominate? Shade under the eaves in vertex colours? Something personal at the door?
