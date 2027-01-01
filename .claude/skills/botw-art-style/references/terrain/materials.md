# Ground materials, and how the terrain is stored
> Part "Terrain": before you build, read all 11 files of it in full, not only this one. Rule and list: `SKILL.md`.

Read this before you build or change ground. Everything was read from game version 1.9.0 and checked with scripts, unless a line says "guess". The names in the table are the game's own: they are stored beside the textures.

## The files
`Terrain/A/MainField/5<level><8 hex digits>.<kind>.sstera` (Yaz0 + SARC, up to 4 tiles in one file, named after the first). `lib/terrain.py`: `tile(i, j, kind, level)`; kinds `hght`, `mate`, `grass.extm`, `water.extm`.
- **Tiles**: level 8 = 62.5 m wide, 7 = 125 m, 6 = 250 m, 5 = 500 m ... 0 = 16 km. i = (x + 8000) / width, j = (z + 8000) / width, rounded down. The hex number is i and j with their bits mixed (i first).
- **Not every place has the fine levels.** All of Hyrule has level 5; level 7 (0.49 m per sample) covers most of it, level 8 (0.24 m) only villages, cliffs, ruins, rivers. Water and grass are often missing at a fine level: then the next coarser tile counts (concluded from the open sea and the meadow, which are stored only coarsely there). When you make a fine tile, keep all coarser ones in step: a coarse sample is the plain average of its 2 x 2 finer ones (heights: measured to within 1 cm).
- **Samples are cell middles**: cell a of 256 lies at (a + 0.5) / 256 of the width. Neighbouring tiles do not share a row of samples, so two tiles must simply carry on from each other.
- `hght`: 256 x 256 numbers, u16, metres = value x 800 / 65535 (one step = 1.2 cm).
- `mate`: 256 x 256 x 4 bytes: **material A, material B, blend, extra**. Blend 0 = only A, 255 = only B. "Extra" is 0 on 97.4 % of the map; it is painted softly in deep chasms, the inside of the castle and lava valleys. Meaning unknown (guess: baked darkness). Write 0.
- `grass.extm`: 64 x 64 x 4 bytes: **height, red, green, blue** of the tall grass, one cell about 2 m at level 7. 0 or 1 = none. Where there is none the colour is mostly 24, 52, 8. How many metres 255 means is not known (guess from the game's look: about Link's waist).
- `water.extm`: 64 x 64 cells x 4 numbers u16: **height** (same scale; 0 or 1 = no water), **flow x, flow z** (32768 = still; + is east / south), and **type**. Type = kind x 256 + (kind + 3); in many tiles the low part is simply 0 and it works too. Kinds: 0 water, 1 hot spring, 2 poison, 3 lava, 4 icy water, 5 bog (mud you sink in), 6 clear water, 7 sea. Water shows wherever its height is above the ground's, so the sheet runs on under the banks by 10 to 50 m. Typical flow: rivers 100 to 350 away from 32768, fast ones 500.
- `MainField.tscb` (numbers big-endian) lists 88 materials (repeats per metre in x and z, two more values of unknown use) and 9,033 tiles: middle x and z and width in units of 500 m, lowest and highest ground (0 to 1 = 0 to 800 m), lowest and highest water, number of extra maps and their kind (0 grass, 1 water), file name. **A tile that gets its first water or grass map, or new heights outside the old range, needs its entry here changed too** (not tried out).
  Layout, checked on all 9,033: header 48 bytes (number of materials at 0x18, of tiles at 0x1C), a length, then 88 offsets and 88 materials (number, x, z, two values), then from 0x874 the offsets and the tiles. Every offset counts from its own position. A tile: 7 floats (x, z, width, lowest and highest ground, lowest and highest water; without water 1 and 0), number of maps, offset of the name, 0, 0, then for no map nothing, for one `4 4 3 k 1 0`, for two `4 8 20 3 k 1 0 3 k 1 0` with k = 0 grass, 1 water.

## How the ground is painted
- **Each cell knows only two materials.** A third can come in only where the blend hides the change: change A where the blend is near 255, change B where it is near 0. In the game's tiles B changes at a typical blend of 5 and A at 233. Anything else gives a hard, jagged line.
- **Width of a change from one to the other** (0 to 255), typical: 5 m (quarter: under 3 m, quarter: over 11 m). Grass to cliff 5 m, grass to worn earth 4 m, moss to cliff 3.5 m, rock to rock 4 to 7 m, sand to gravel 9 m, pebbly earth to landslide 10 m, dry grass to earth 19 m, two greens 8 to 15 m. 65 % of all cells are practically pure.
- **Materials per 125 m tile: 4** (2 to 6), counting those over 2 %. More looks like a sampler sheet.
- **Steep ground takes the rock, flat ground takes the green**, and between them stands the "half and half" material (16 cliff with grass, 84 mossy rock, 49 rock with snow, 47 gravel with weeds). Numbers per landscape are in the other files.
- **The edge is not a slope line.** It frays: fingers of grass run up gullies, rock shows as islands of 3 to 15 m in the grass. Take slope plus a soft uneven pattern of 5 to 20 m.
- **The material decides what grows by itself.** The game's list (`vege.bvege` in `Pack/TitleBG.pack//Terrain/System/tera_resource.Nin_NX_NVN.release.ssarc`) gives each material a turf (short blades 4 to 20 cm), small flowers, pebbles and fallen leaves. You don't place those: paint the right number and they come. **Flowers, ferns, weeds and bushes that you can see from afar are not among them**: they come from the area map, and an area can also swap the turf of a material (see "Greenery" in `composition.md`). "x0.6" in the table is the game's density from 0 to 1. Tall grass is separate (`grass.extm`).
- To keep an area bare (floor, road, building), the game puts shapes called `NonAutoGenArea` in `Pack/Bootup.pack//Map/MainField/Static.smubin` (2,618 of them).
- The material also decides footstep sound, and whether Link sinks in (6, 59 heavy sand; 8, 36 heavy snow).
- **Textures** are `Pack/TitleBG.pack//Model/Terrain.Tex.sbfres`: `MaterialAlb` (1,024) and `MaterialCmb` (512), 83 pictures. Material number is not picture number: 0 to 28 are the same, 32 to 62 minus 3, 64 to 75 minus 4, 77 to 87 minus 5; 29 uses 17, 30 uses 18, 31 and 76 use 0, 63 uses 7. Rock models name the **picture** number (their material values `texture_array_index0` to `5`: Zora rock 48, beach rock 82), the map the **material** number (51, 87).

## All 88 materials
Colour = average of the texture before light. "m" = metres per repeat. "%" = share of the whole stored map (with sea floor and the dark rim outside). "Slope" = degrees at the lower quarter, middle, upper quarter of where it lies. "Beside" = its commonest partners. A name ending in B, C, D is a variant. Bold: the ones that cover most land.

| No. | Name in the game | Looks like | Colour | m | % | Slope | Beside | Comes by itself | Example x,z |
|---|---|---|---|---|---|---|---|---|---|
| **0** | Plant_GreenGrassField | even meadow green, the base of everything | `#4C6437` | 10 | 16.8 | 5-11-20 | 17 11 62 | turf 10 cm x1 #6C8851, dandelion, low clover flower, green foxtail, green ryegrass, 4-leaf clover, clover | Hyrule Field -256,722 |
| 1 | Rock_NoisyRock | grey-olive rubble rock | `#5E5E53` | 20 | <0.1 | 23-32-51 | 41 0 | - | Docks -27,-1722 |
| 2 | Rock_RedCubeRock | ochre block rock with strata (reserved, not used) | `#7E602E` | 10 | 0 | - | - | - | - |
| 3 | Rock_RoughRock | blue-grey sharp slate with rust | `#51504E` | 25 | 1.4 | 4-23-41 | 0 77 45 | - | Forgotten Temple -720,-2277 |
| 4 | Rock_WhiteRock | pale grey cracked rock | `#696969` | 20 | 0.3 | 2-7-17 | 34 7 19 | - | Lomei Labyrinth Island 4339,-3640 |
| 5 | Sand_BrownSoilAndGrass | dark olive hard soil | `#363F32` | 10 | <0.1 | 6-15-27 | 3 11 0 | turf 10 cm x0.6 #779750, white 6-petal, blue 6-petal, white foxtail, jagged leaf, 4-leaf clover, clover, low clover flower | Inogo Bridge 2616,-260 |
| **6** | Sand_SandBeige | smooth beige desert sand, dimples | `#7A6959` | 20 | 2.1 | 3-7-13 | 59 | turf 12 cm x0.18 patchy #999073, sand lumps x0.05 | Kara Kara Bazaar -3285,2737 |
| **7** | Sand_SandBeach | pale grey-beige beach sand, dimples | `#817C6D` | 20 | 6.3 | 1-5-15 | 0 17 6 | beach stones x0.45 | Eventide Island 4247,3247 |
| **8** | Snow_SnowPowder | flat snow, soft ripples | `#959494` | 10 | 8.7 | 8-18-36 | 55 70 36 | turf 20 cm x0.13 patchy #E6E6E6, dead grass, snow lumps x0.1 | Statue of the Eighth Heroine -4253,753 |
| 9 | Rock_GravelStone | grey gravel with rust bits | `#524F47` | 10 | 0.8 | 2-10-24 | 17 0 62 | many small stones x1 | Floria Bridge 1782,3159 |
| 10 | Sand_HardMad | light brown trodden earth | `#766550` | 20 | 0.1 | 12-21-32 | 28 62 0 | small brown stones x0.5 | Yiga Clan Hideout -3162,640 |
| **11** | Plant_GreenGrassAndMad | grass and bare earth mottled | `#4C573C` | 11.1 | 2.3 | 4-9-16 | 0 37 | turf 10 cm x0.25 patchy #5A8032, round leaf, jagged 3-leaf, dead grass, blue 4-petal, jagged leaf, round weed, spiky weed, stones x0.25 | Castle Town Watchtower 206,-287 |
| 12 | Rock_FutagoRock | blue-black upright cliff (Dueling Peaks, castle) | `#424345` | 20 | 0.5 | 2-29-67 | 80 0 16 | - | Dueling Peaks Tower 1251,1784 |
| 13 | Floor_StoneTilesAndMoss | mossy cobbles | `#605F46` | 9.1 | 0 | 1-4-10 | 11 37 9 | white foxtail | Hateno Village 3401,2146 |
| 14 | Plant_FallenLeafAndGrass | brown leaf litter with green | `#403525` | 5 | 0.4 | 1-5-12 | 85 8 39 | turf 11 cm x0.1 patchy #4F5512, big ryegrass, dead grass, small golden wheat, jagged leaf, round leaf, jagged 3-leaf, horsetail, broadleaf litter x0.6 | Tarrey Town 3667,-1705 |
| 15 | Rock_RockAndGrass | dark stone with moss spots | `#424138` | 7.1 | <0.1 | 16-29-45 | 11 9 0 | - | Ancient Tree Stump -1109,431 |
| **16** | Rock_LargeCliffAndGrass | white-grey cliff half under grass | `#556048` | 20 | 1.5 | 17-28-42 | 0 17 81 | - | Gleeok Bridge -1205,679 |
| **17** | Rock_LargeCliff | white-grey limestone cliff, the normal cliff | `#515252` | 20 | 4.6 | 18-36-53 | 0 16 77 | stones x0.25 | Lanayru Promenade 2753,1234 |
| 18 | Rock_LargeCliff B | very pale cliff with moss joints | `#6C6E64` | 20 | 0.2 | 19-38-51 | 0 81 16 | - | Hateno Village 3198,1751 |
| 19 | Rock_RedRockSoft | pink-brown bark-like cliff | `#7B655D` | 20 | 0.4 | 1-13-56 | 0 34 50 | - | Rito Village -3681,-1824 |
| 20 | Rock_RoundRockAndSand | round beige rocks in sand | `#7E7464` | 20 | 0.1 | 15-24-40 | 78 32 71 | - | Spring of Power 3354,-3259 |
| 21 | Rock_OrangeCubeCliff | orange-ochre smooth block cliff | `#85663A` | 14.3 | 0.9 | 6-14-44 | 71 28 20 | - | Wasteland Tower -1758,2778 |
| 22 | Rock_NoisyRock B | blue-grey rubble slate | `#535251` | 14.3 | <0.1 | 25-36-48 | 39 77 45 | - | Zonai Ruins 868,2755 |
| 23 | Sand_HardSoilRed | pink-red hard soil, lines | `#7D5F56` | 20 | 0.1 | 4-7-11 | 34 11 | - | East Sokkala Bridge 3778,-1277 |
| 24 | Sand_FarmMad | very dark brown soil (fields; also hidden bottoms outside the map) | `#241811` | 6.7 | 5.2 | 0-1-4 | 33 34 55 | soil clods x0.28 | Sherfin's Secret Hot Spring -4759,-3757 |
| 25 | Sand_HardMadAndStone | dark grey hard mud with small stones | `#3F3F39` | 10 | 0.1 | 4-11-21 | 9 74 3 | - | Serenne Stable -1234,-1646 |
| 26 | Plant_GreenGrassAndStone | white stones lying in grass | `#5A6A4B` | 10 | <0.1 | 12-21-35 | 0 18 | - | Hateno Village 3566,2125 |
| 27 | Rock_RoughRock B | dark red torn rock | `#4B362F` | 14.3 | 0.4 | 25-41-54 | 50 19 34 | - | Shadow Hamlet Ruins 3233,-2781 |
| **28** | Sand_LandSlide | ochre landslide: sand, lumps, gravel | `#826F4F` | 25 | 5.7 | 12-21-36 | 71 0 62 | small brown stones x0.5 | Ancient Columns -3222,257 |
| 29 | Rock_LargeCliff | = 17, reserved | `#515252` | 20x6.3 | <0.1 | 23-44-64 | 0 16 28 | - | Akkala Span 2874,-1080 |
| 30 | Rock_LargeCliff B | = 18, reserved, only the crater at the east | `#6C6E64` | 33.3 | 0.1 | 4-10-21 | 34 | - | Gut Check Rock 2745,-3410 |
| 31 | Plant_GreenGrassField | = 0, unused | `#4C6437` | 20 | 0 | - | - | - | - |
| 32 | Plant_DriedGrassField | dry olive-yellow grass | `#6B622F` | 20 | 0.9 | 9-19-33 | 34 50 71 | turf 16 cm x0.35 patchy #4C511F, cotton flower, green wheat, green ryegrass, spiky weed, small brown stones x0.5 | Inogo Bridge 2310,-662 |
| 33 | Rock_WorldEnd | black-brown upright rock of the map's edge | `#3B3430` | 33.3 | 0.9 | 17-44-60 | 7 24 17 | - | Lomei Labyrinth Island 4319,-3839 |
| **34** | Rock_DeathMountain B | dark red-brown volcano rock, broad planes | `#5D423A` | 20 | 5.4 | 19-38-56 | 50 0 19 | volcano rocks x0.4 | North Lomei Labyrinth -1250,-3221 |
| 35 | Rock_DeathMountain C | dark brown clods | `#38271D` | 2.2 | 0.3 | 8-16-35 | 34 50 32 | volcano clods x0.55 | Shadow Hamlet Ruins 2671,-2328 |
| 36 | Snow_SnowBumpy | lumpy snow | `#A29E9E` | 5 | 0.2 | 14-22-32 | 8 | snow lumps x0.1 | Statue of the Eighth Heroine -4722,777 |
| 37 | Sand_BrownSoil | olive-brown packed soil, the usual footpath | `#5E4D21` | 10 | 0.3 | 3-6-10 | 11 0 | brown soil crumbs x0.3 | Dueling Peaks Stable 1759,1817 |
| 38 | Sand_SolidSoil | dark clods, very fine repeat | `#423A31` | 1.7 | 0.1 | 3-9-20 | 6 28 11 | white foxtail, dark rough stones x0.6 | Sarjon Bridge 1198,3071 |
| 39 | Plant_FallenLeafAndGrass B | dark moss with fallen leaves | `#292E1E` | 6.7 | 1.1 | 0-2-11 | 42 0 17 | turf 8 cm x0.2 #475D41, small lotus leaf, horsetail, small bindweed leaves, dead leaves x0.2 | Goponga Village Ruins 1733,247 |
| 40 | Plant_FallenLeafAndGrass C | very dark grass blades and needles | `#212D17` | 5 | 0.1 | 3-7-12 | 0 11 69 | turf 8 cm x0.2 #475D41, small lotus leaf, horsetail, small bindweed leaves, conifer litter x1 | Great Plateau -931,1661 |
| **41** | Plant_MossField | bright leafy moss | `#2D4018` | 2.9 | 1.6 | 2-9-21 | 0 84 62 | turf 10 cm x1 #5A7B47, jagged leaf, horsetail, green ryegrass, pink 5-petal | Korok Forest 202,-2281 |
| 42 | Plant_MossField B | yellow-green moss with twigs | `#394512` | 5 | 1.0 | 6-17-35 | 34 28 0 | turf 8 cm x1 #5A613B, dandelion, horsetail, big ryegrass, yellow aster, pink 5-petal | Korok Forest 269,-3183 |
| 43 | Sand_CrackSoil | cracked dried mud | `#564D43` | 10 | 0.1 | 5-14-27 | 8 78 0 | turf 10 cm x0.55 patchy #7D755A, whitish pebbles x0.32 | North Lomei Labyrinth -1177,-3312 |
| 44 | Wall_TerraZoraBridge | Zora bridge ornament (for models) | `#225067` | 6.7 | 0 | - | - | - | - |
| 45 | Sand_BrownSoilAndStone | grey-brown soil with stones | `#514D40` | 5 | 0.8 | 7-16-27 | 28 77 62 | grey pebbles x0.3 | Tabantha Bridge Stable -2681,-789 |
| 46 | Rock_GravelStone B | coarse mixed gravel, dark and light | `#635D56` | 6.7 | 0.7 | 4-9-18 | 7 63 0 | many small stones x1 | Spring of Wisdom 4598,1698 |
| 47 | Sand_GraySoilAndGrass | grey fine gravel with weeds | `#6D6E70` | 5 | 0.2 | 3-8-15 | 0 17 11 | turf 10 cm x0.25 patchy #5A8032, round leaf, jagged 3-leaf, dead grass, blue 4-petal, jagged leaf, round weed, spiky weed, many small stones x1 | Dueling Peaks Tower 811,1735 |
| 48 | Rock_HorizontallyCliff | red-orange horizontal strata (only on walls) | `#6C4436` | 20 | 0 | 65-80-83 | 62 71 43 | - | Hebra Tower -2107,-1898 |
| 49 | Rock_LargeCliffSnow | white cliff with snow in the cracks | `#626262` | 20 | 0.4 | 27-41-57 | 8 55 17 | black stones x0.2 | Spring of Wisdom 3747,1203 |
| **50** | Rock_RedRockDark | black cooled lava, hairline cracks | `#2F2D2A` | 20 | 4.0 | 13-27-45 | 34 7 27 | lava bits x0.55 | Abandoned North Mine 1255,-2755 |
| 51 | Rock_RockZora | dark blue wet Zora rock | `#2F404D` | 20 | 1.0 | 0-19-49 | 58 0 | - | East Reservoir Lake 3714,-222 |
| 52 | Sand_PebblySoil | pale yellow pebbly sand | `#AE9B7C` | 20 | <0.1 | 6-13-21 | 62 28 63 | turf 10 cm x0.25 patchy #5A8032, round leaf, jagged 3-leaf, dead grass, blue 4-petal, jagged leaf, round weed, spiky weed, stones x0.25 | Tabantha Bridge Stable -2797,148 |
| 53 | Rock_RockSnow | snow over blue rock (not on the map) | `#81898E` | 10 | 0 | - | - | turf 20 cm x0.13 patchy #E6E6E6, dead grass, snow lumps x0.1 | - |
| 54 | Rock_RockSnow B | dark blue-grey rock with little snow | `#5B686F` | 10 | 0.1 | 5-34-67 | 55 19 8 | turf 20 cm x0.13 patchy #E6E6E6, dead grass | Flight Range -4085,-2320 |
| **55** | Rock_LargeCliff C | near-black cliff for snow country | `#3B3C3D` | 20 | 2.8 | 27-47-63 | 8 77 49 | - | Hebra Great Skeleton -3804,-3783 |
| 56 | Rock_BeigeRock | beige cracked cliff | `#847D6C` | 20 | <0.1 | 17-29-52 | 0 78 28 | turf 10 cm x0.55 patchy #7D755A | Horwell Bridge 540,652 |
| 57 | Sand_RedPebbly | pink pebbly sand | `#8F7969` | 20 | <0.1 | 4-11-20 | 6 0 78 | reddish pebbles x0.18 | Kara Kara Bazaar -3236,2552 |
| **58** | Plant_GreenGrassField B | deep green lawn (Zora land) | `#32532C` | 10 | 1.1 | 7-15-32 | 51 0 3 | turf 10 cm x0.6 #4D5E42, blue 6-petal, dandelion, round leaf, green ryegrass, blue 4-petal, horsetail | Akkala Parade Ground Ruins 3179,-845 |
| **59** | Sand_SandWindPattern | beige sand with wind ripples | `#867462` | 12.5 | 4.2 | 3-6-12 | 6 | - | Gerudo Great Skeleton -4746,3255 |
| 60 | Rock_CliffCheese | rock full of holes, sponge-like | `#4D4E45` | 25 | 0.3 | 27-51-71 | 41 16 61 | - | Korok Forest 253,-2630 |
| 61 | Rock_ColorfulRock | granite: grey, black, rust speckles | `#535242` | 10 | 0.1 | 3-10-29 | 62 7 46 | yellow stones x0.4 | Spring of Wisdom 4225,712 |
| **62** | Rock_HardBrownStone | light yellow-beige hard rock | `#978D6A` | 20 | 2.7 | 11-29-59 | 0 28 77 | turf 10 cm x0.55 patchy #7D755A, yellow stones x0.4 | Tanagar Canyon Course -3250,-1279 |
| 63 | Sand_SandBeach | = 7 as river and lake bed | `#817C6D` | 20 | 0.9 | 0-4-11 | 0 77 46 | fine river pebbles x1 | Bridge of Hylia -287,2378 |
| 64 | Wall_TerraZoraWall | Zora wall ornament (for models) | `#35546A` | 10 | 0 | - | - | - | - |
| 65 | Snow_SnowAndStone | bluish frosty grit | `#595B5B` | 4 | 0 | 1-3-10 | 8 21 19 | - | Yiga Clan Hideout -3625,946 |
| 66 | Rock_MountainSheiker | upright brown bark-like rock of Kakariko | `#656054` | 25x20 | 0.1 | 42-58-75 | 67 0 81 | - | Kakariko Village 1743,1212 |
| 67 | Plant_MountainSheiker | dark green soft moss of Kakariko | `#2D3D23` | 12.5 | 0.4 | 16-26-43 | 66 84 41 | turf 8 cm x1 patchy #5A5D55, tall white dayflower, horsetail, round leaf | Kakariko Village 1788,1196 |
| 68 | Rock_TropicalCliff | brick-red jungle cliff | `#67403E` | 12.5 | 0.1 | 9-48-78 | 69 9 39 | - | Floria Bridge 1757,3216 |
| 69 | Plant_TropicalGrass | dark olive jungle moss | `#30351F` | 5 | 0.3 | 4-9-23 | 68 42 39 | turf 10 cm x1 #5D7444, jagged leaf, pink 5-petal, horsetail, round weed, bindweed leaves, big bindweed leaves | Faron Tower 1343,3212 |
| 70 | Rock_RedCubeCliff | red block cliff with flat strata | `#81554E` | 10 | 0.5 | 42-62-76 | 28 8 19 | - | Yiga Clan Hideout -3232,759 |
| **71** | Sand_PebblySoil B | yellow pebbly sand and earth | `#B09466` | 6.7 | 1.6 | 6-11-22 | 28 21 32 | yellow pebbles x0.25 | Gerudo Canyon Pass -1756,2226 |
| 72 | Rock_SeasideRock | pinkish coast rock with green tufts | `#726356` | 25 | <0.1 | 21-35-54 | 7 0 77 | - | Mounted Archery Camp -273,3794 |
| 73 | Rock_GravelStone C | grey shingle with shells | `#717A73` | 4 | <0.1 | 2-8-21 | 51 11 58 | turf 4 cm x0.4 patchy #77964A, white 6-petal, green ryegrass, horsetail, beach stones x0.45 | Flight Range -3849,-2287 |
| 74 | Rock_TropicalLumpRock | red cracked jungle rock with moss | `#6A4642` | 20 | 0.1 | 2-16-35 | 69 25 39 | - | Floria Bridge 1696,3386 |
| 75 | Wall_HyliaStoneRoad | Hylian stone paving, grass in the joints | `#62615D` | 6.7 | 0.2 | 0-1-3 | 11 0 45 | - | Central Square -252,-357 |
| 76 | Plant_GreenGrassField | = 0, unused | `#4C6437` | 20 | 0 | - | - | - | - |
| **77** | Plant_LakeHylia | fresh green shaggy grass (slopes, forests) | `#36451F` | 12.5 | 3.0 | 13-21-33 | 0 84 17 | turf 8 cm x1 #657C48, dandelion, horsetail, big ryegrass, jagged leaf, blue 4-petal | Docks -664,-1705 |
| 78 | Sand_CrackSoil B | dry grey-brown cracked ground | `#7B6F5E` | 10 | 0.4 | 5-12-27 | 20 0 71 | turf 10 cm x0.55 patchy #7D755A, whitish pebbles x0.32 | Carok Bridge -1355,-599 |
| 79 | Sand_SandBeachAndGrass | beach sand with patches of grass | `#5A6946` | 14.3 | 0.1 | 1-4-8 | 7 0 63 | turf 10 cm x1 patchy #47672B, white dayflower, violet dayflower, bog leaf, white foxtail, lotus leaf, round weed, low clover flower, fine river pebbles x1 | East Akkala Stable 4634,-2209 |
| 80 | Plant_BlackGrassField | blackish soiled grass (castle) | `#2E312D` | 20 | 0.5 | 3-8-15 | 12 11 3 | turf 13 cm x0.1 patchy #4A2731, small red aster | Hyrule Castle Town Ruins -248,-330 |
| 81 | Sand_WhiteSoilAndStone | grey-white gravel with larger stones | `#75736A` | 4.3 | 0.5 | 7-19-34 | 0 17 16 | stones x0.25 | Foothill Stable 2798,-791 |
| 82 | Sand_DebriWood | dark soil with splinters of wood | `#46403A` | 6.3 | <0.1 | 3-8-18 | 28 11 0 | dark rough stones x0.6 | Military Training Camp 851,-1326 |
| 83 | Sand_DebriStone | sand with slabs of broken stone | `#605C4C` | 6.3 | 0.1 | 2-8-19 | 75 28 0 | dark rough stones x0.6 | Central Tower -816,421 |
| 84 | Rock_RoughRockMoss | green mossy steep rock | `#3D4A2A` | 25 | 0.9 | 17-29-40 | 77 41 7 | - | Bridge of Hylia -666,2730 |
| 85 | Plant_FallenLeafAndGrass D | orange maple leaves | `#625530` | 10 | 0.3 | 3-7-12 | 14 0 34 | turf 6 cm x0.45 patchy #858D5D, yellow aster, violet aster, dandelion clock, big ryegrass, horsetail, maple leaves x0.6 | Tarrey Town 3659,-1781 |
| 86 | Plant_FallenLeafCherry | pink petals | `#9D7B78` | 20 | 0 | 8-19-32 | 85 62 11 | cherry petals x0.5 | Jeddo Bridge -2279,337 |
| 87 | Rock_RockBeachCoral | black barnacle rock of the shore | `#211F1C` | 10 | 0.4 | 7-19-36 | 46 55 77 | barnacle rocks x1 | Spring of Wisdom 4194,767 |

## Sets that belong together
| Landscape | Flat | Middle | Steep | Paths, bare spots | Near water |
|---|---|---|---|---|---|
| Meadow, hills (centre, Necluda) | 0 | 16, 11 | 17 (18 very pale) | 11, 37, 9 | 63, 46, 9 |
| Western hills, Tabantha | 0, 28 | 62, 45 | 62 | 28, 45, 9 | 63 |
| Forest | 0, 77 | 77, 84, 41 | 17, 3, 60 | 11, 45, 9 | 63 |
| Lost Woods | 41, 39 | 41 | 60 | 41 | 63 |
| Autumn (Akkala) | 85, 14, 0 | 0, 11 | 17, 19 | 11, 37 | 7, 63 |
| Kakariko | 0, 67 | 67 | 66 | 37, 11 | 63 |
| Jungle | 39, 42, 69 | 69, 42 | 68, 74, 17 | 9, 25 | 63, 9 |
| Zora land | 58, 0 | 58, 3 | 51 | 73, 9 | 73 |
| Beach | 7 | 7, 79, 46 | 17, 72, 87 at the foot | 46, 79 | 7, 46, 87 |
| Desert | 6, 59 | 6, 28 | 21 | 38, 57 | 7, 79 |
| Canyon, mesas | 71, 28 | 28, 20, 78 | 21, 62, 70 | 71, 43 | - |
| Snow | 8 | 8, 36, 49 | 55, 54, 49 | 9, 34 | - |
| Volcano | 34, 50 | 34, 35, 32 | 34, 27, 50 | 35, 50 | - |
| Castle, town | 80, 11 | 80 | 12 | 75, 9, 83, 82 | 63 |

## Check list
Only two materials in each cell, changes hidden at 0 and 255? Borders 3 to 10 m wide and frayed? Not more than 6 materials in 125 m? Rock where it is steep? No 2, 29, 30, 31, 76 (reserved or unused) and no 44, 64 (Zora ornament for models)? Coarser levels made again by averaging?
