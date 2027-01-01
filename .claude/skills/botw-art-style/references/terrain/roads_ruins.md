# Roads, paths, village ground, ruins
> Part "Terrain": before you build, read all 11 files of it in full, not only this one. Rule and list: `SKILL.md`.

Measured along all 522 road lines stored in the map (96 km; name `Route` in the `Rails` of the map squares) and round 300 ruin pieces.

## Roads
- **Width 8 m.** Every road point in the map carries exactly this width. Heights across it, measured from the middle:

| From the middle | Commonest paint | Height difference (typical) | Tall grass |
|---|---|---|---|
| 0 to 2 m | 37 24 %, 11 27 %, 45, 75, 78, 14 | 1 to 9 cm | 46 %, nearly all very short |
| 4 m | 11 35, 0 14, 37 11 | 22 cm | 58 % |
| 6 m | 11 34, 0 22 | 42 cm | 65 %, two thirds height |
| 8 m | 0 30, 11 26 | 66 cm | 68 % |
| 12 m | 0 38, 11 16 | 1.15 m | full |
| 20 m | 0 39 | 2.2 m | full |

  So: a **core of 3 to 4 m of bare earth 37, a worn fringe of 11 out to 6 or 8 m, then meadow**. The bed is a level bench of 6 m; the land bends up or down beside it, without kerb or ditch.
- **Gradient**: typical 3 degrees, a tenth over 15, top 1 % 24. On hills the road cuts a level shelf into the slope.
- **Line**: always bending, radius typically 170 m, tight bends 45 m, hairpins 27 m. 8 % longer than the straight line (18 to 45 % in hills). It goes round knolls, never over the top, along rivers, and forks as a soft Y.
- **Materials by region**: centre and south 37 and 11, old main roads 75 broken up by 11 and 45 · Akkala and maple woods 14 · Eldin 35, 50 · snow 8 with 9 or 34 · Tabantha 28, 11 · Gerudo canyon 78, 57, with 71 beside · jungle 9, 25.
- Side paths: 2 to 4 m wide, only 11 (or 45, 9), fading out after 50 to 150 m at a pond, camp or ruin.
- On it: wheel ruts `FldObj_RoadWadachiSoil_A_01`, `_02` (11 to 22 m long), old slabs `FldObj_HighwayHylia_A_01` to `_03`, pillars, signposts at forks, at most a stone every 50 m.

## Village ground
Nearly all 0 (60 to 76 %) with 11 (14 to 22 %) round doors, wells and fences: it is a meadow with worn places, not a paved square. Fields 24 in rectangles of 8 to 20 m with soft corners. Main street as the road, 37 and 11, 4 to 6 m. The ground is levelled only where a house stands; between them it keeps its slope, hence steps and stilts.

## Ruins and battle fields
- **Ground**: 63 % under 10 degrees. Ruins stand on a quiet swell, the ground under them varies 1 to 5 m in 20 m; walls follow it by being sunk unevenly.
- **Paint under walls and floors**: 11 (17 to 19 %), 0 (10 %, rising to 26 % at 24 m), 82 wood splinters under burnt timber (11 %), 83 broken slabs under stone (8 %), 75 paving where streets were (7 to 10 %), 28, 14. The rubble material reaches only **2 to 4 m** beyond the wall, in scraps. Grass covers 56 to 62 %, right up to the walls and inside the rooms.
- **Castle town** (-250, -400): blackish grass 80 (soiled) in the whole area, streets as clear bands 75 and 83 of 8 to 12 m on rings and spokes, 11 beside, 41 in cellars; towards the meadow 80 frays out over 50 to 150 m, first patches, then dots. Grass nearly black `#0E1507`.
- **Scorched or poisoned ground** (round malice, dead guardians): patches of 80, 5 to 25 m, 11 round them.
- **Temple of Time** terraces: 28, 83, 11 and 0 mixed, steps of 2 to 5 m between level platforms of 30 to 60 m.
- Trees in ruins: 6.3 per hectare, one inside or beside each building, apple trees, birches; burnt trunks only near castle and battlefields. Rocks only 1.3 per hectare: the walls take their place.
- Names: `FldObj_HyliaStoneRuinStraightWall_A_01` to `_04`, `HyliaStoneRuinRightAngleWall_A_01`, `HyliaStoneRuinDebris_A_01` (122), `HyliaWoodRuin_A_01`, `HyliaWoodRuinburn_A_02`, `_03`, `FldObj_RuinGuardian_A_01`, desert: `FldObj_DesertRuin_A_02`, `_08`, jungle (Zonai): `FldObj_RuinStoneWall_A_05`, `RuinStonePillar_A_01`.

## What makes a ruin or town area interesting
- **Castle town** (-500, -550) is the flattest "rich" place: 50 m range 5 m, 63 % calm land, one level. It works by **density**: 122 points of interest on 24 ha, one every 22 m, only 15 % of the spots are more than 50 m from one. Flat ground needs three to five times as many things as hilly ground.
- **Lost Woods** (50, -2500): 40 % calm, few things (gap 24 m only along the one right way), 31 trees per hectare and fog do the work.
- **Citadel** (3300, -1700): one cone with storeys at 323, 443, 491 and 518 m above a lake plain at 196 m, ruins in rings round it (38 points, 29 m apart): a single big form can carry a place if the way spirals up on it.
- **Ruin as a room**: 3 or 4 broken walls round 100 to 400 m², one way in, one window to the view, a tree inside, rubble in the corner, a chest or foe. Two or three such rooms at different heights, joined by a worn path, look older and better than one big complex (by eye).

## Places to study (x, z)
Crossroads with garrison -580, 580 · Y fork 250, 600 · river road 750, 1050 · shelf road 3050, 2250 · castle town -250, -350 · sacred ground -250, -80 · battlefield plain 2050, 1750 · village Hateno 3400, 2150 · farm fields of Kakariko 1850, 1000.

## Don't
Straight roads · roads as a sunken trench or with kerbs · one plain brown stripe with a sharp edge · full-height grass on the road · paved villages · rubble texture over a whole ruin · a levelled plate under every ruin.

## Check list
8 m bench, core 37 and fringe 11, frayed? Gradient under 15 degrees, bends all the way? Grass low on it? Village mostly meadow? Ruin paint only 2 to 4 m round the walls, grass inside?
