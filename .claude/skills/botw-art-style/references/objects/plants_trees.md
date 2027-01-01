# Plants, trees, mushrooms
> Part "Plants and rocks": before you build, read all 2 files of it in full, not only this one. Rule and list: `SKILL.md`.

## What makes them recognisable
Few, large leaves in clear layers; a stem with one bend; a crown made of clouds. You should be able to name the plant from its outline and colour at 30 m. Grass, small flowers and leaf litter belong to the ground itself (the game scatters them, but flowers and ferns not on new land: "Greenery" in `../terrain/composition.md`); you make the plants that stand out.

## Proportions (metres)
| Kind | Size |
|---|---|
| Flowers to pick | 0.9 to 2.0 high; blossoms 0.3 to 0.4 across |
| Bushes | 2.7 to 4.6 wide, 1.4 to 2.8 high; fern 4.5 x 1.9; agave 3.3 x 2.1 |
| Reeds, pampas, corn | 1.9 to 2.0; lotus 4 with the stem |
| Small tree | 4.5 to 5.2 wide, 4.4 to 5.9 high; plum 3.7 |
| Normal tree | 10 to 16 wide, 12 to 22 high, trunk 1 to 2 m thick at the foot |
| Large tree | 21 to 31 wide, 19 to 26 high; giants 33 to 41 wide, 43 to 50 high |
| Conifer | 7.5 to 8.2 wide, 16 to 20 high |
| Palm | 11 wide, 21 high |

## Mesh and textures
- Flowers 130 to 680 triangles, bushes 90 to 730, small trees 550 to 1,250, normal 1,100 to 3,300, giants 3,000 to 7,700. 50 to 150 pixels per metre for trees, 110 to 650 for flowers.
- **Crown**: 30 to 60 domed cards (a disc of 8 to 14 triangles, bent like an umbrella), each showing one tuft of 256 to 512 pixels with a cut-out mask. Their normals point outward from the crown, so the whole reads as one lit cloud. Leaf colour nearly flat `#35502A` to `#4C6437`; the light does the rest. A separate see-through map lets sun shine through.
- **Trunk**: 6 to 10 sides, a clear twist or lean, roots like toes standing out 1 to 3 m, bark painted broad, moss on the shady side.
- Conifers: tiers of drooping cards, trunk bare below. Leaves of large plants: 4 to 12 triangles with a fold along the middle, paler rib and edge.
- Felled trees need a log, a stump and end grain.
- Wind: red, green or alpha of vertex colours and the material move the leaves; keep the stem foot still.

## Colour
Greens are olive and quiet (`#394C29` `#4C5F3A` `#1D3617`); the flower is the only bright thing, one hue with a pale rim. Season belongs to places: orange maples in Akkala, bare white birches in the snow, pink plums and pines in Kakariko, violet coral-like trees at the Zora, burnt black trunks round the castle, mossy ghosts with faces in the Lost Woods, mushroom-shaped rock trees on the ridge west of the castle.
Mushrooms: thick bent stem, uneven cap, light top fading to dark rim (or the reverse, when it glows).

## Look at these
Obj_TreeBroadleaf_A_L · Obj_TreeCherry_A_01 · Obj_TreePine_A_01 · Obj_TreeConiferous_A_01 · Obj_TreeDragonblood_A_01 · Obj_TreeGhost_A_01 · Obj_Plant_Agave_A_01 · Obj_FlowerPrincess_A_01 · Obj_MashroomIuminous_A_01.

## Do and don't
Do design the outline of the crown first, leave holes where sky shows, mix sizes in groups of 3 to 7. Don't model single leaves, make symmetrical crowns, neon greens, straight trunks, or cover everything with flowers.

## Check
Outline names the plant? Crown shaded as one mass? One accent colour? Fits the region file's plant list?
