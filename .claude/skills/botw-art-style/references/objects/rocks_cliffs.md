# Rocks, boulders, cliffs, ore
> Part "Plants and rocks": before you build, read all 2 files of it in full, not only this one. Rule and list: `SKILL.md`.

## What makes them recognisable
Rocks are drawn with planes: big flat faces, a few clear breaks, one direction of layers. Each region has its own rock colour and its own way of breaking, and you see where you are by it.

## Sizes (metres)
Stone to lift 1.2 to 1.4 (88 triangles) · boulder 3.4 to 4 (175) · rock groups 5 to 15 · Korok puzzle stones like the small ones · ore vein 1.5 to 2 with crystals · cliffs come as wall pieces of 30 to 200 m, pushed into the ground and into each other, turned and tipped so nobody sees the repeat.

## Mesh and textures
- 25 to 60 triangles per visible side; facets 0.3 to 1.5 m on small, 3 to 10 m on cliffs; shaded smooth with some hard breaks. Undersides left open.
- **No own texture.** Rocks take their colour from the shared ground sheet of 83 materials (1,024 pixels, laid from three sides in world space, 4 to 10 m per repeat) and mix in a second one on top: grass, moss, snow or sand where the face looks up. So a rock always matches the ground it stands on. If you make one with its own texture, copy these colours.

| Rock | Colour | Where |
|---|---|---|
| White-grey limestone, streaked | `#515151` lit edges `#696968`, with moss `#546048` | plateau, Necluda, Faron |
| Blue-grey slate, sharp | `#504F4D` `#3B3C3C` | Hyrule Field, snow mountains |
| Dark blue wet stone | `#2E3F4C` | Zora's Domain, Lanayru |
| Black lava and red strata | `#2F2D2A` `#5D423A` `#6B4335` | Eldin |
| Ochre and yellow, broad blocks | `#85663A` `#826F4E` `#968D69` | Tabantha, Gerudo highlands |
| Pink-red layers | `#81554E` | upper highlands |
| Red-brown | `#67403E` `#6A4641` | Faron jungle cliffs |
| Beach black | `#211E1B` | coasts |
| Brown bark-like, upright | `#656054` | round Kakariko |
| Holed, sponge-like | `#4C4E45` | Lost Woods surroundings |

- **Half of the game's big rock models have no back** (open at their own -z): they must stand in a hill. Which ones, how deep, and which are closed all round: `references/terrain/cliffs.md`.
- Snow is a rounded lip 0.3 to 1 m thick on ledges plus icicles.
- Ore: dark rock with a few large clean crystals, six-sided, sparkle and flat colour; gems have their own hue and a lighter facet.

## Shapes by region
Limestone: tilted slabs with rounded grass caps. Kakariko: tall pillars with creeping green. Gerudo: tables and mushrooms cut by wind, horizontal bands. Zora: upright shards leaning together. Eldin: stacked plates, lumps like dough, crater rims. Akkala: long horizontal shelves. Snow: broad walls, few details.

## Look at these
Obj_LiftRockWhite_A_01 · FldObj_RockSheiker_A_M_01 · FldObj_GerudoDesertRock_A_08 · FldObj_RockZoraLump_A_01 · Obj_RockGray_A_L_01 · Item_Ore_A. (The pictures show the form only, in plain grey.)

## Do and don't
Do give all rocks of a place the same tilt; bury half or more of the surface (real ones: 45 to 85 %); put small ones at the foot of large ones. Don't use noise displacement, round pebbles, cracks drawn everywhere, or a rock colour from another region.

## Check
Three big planes readable? Colour of its region? Top face carries the local ground? Triangles under 200 for a boulder?
