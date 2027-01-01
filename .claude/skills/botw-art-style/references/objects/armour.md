# Armour, clothing, headwear
> Part "Items and weapons": before you build, read all 7 files of it in full, not only this one. Rule and list: `SKILL.md`.

Studied on 26 whole sets and 53 headpieces. Look: `refs.py <out> Armor_020_Head+Armor_020_Upper+Armor_020_Lower --views face,side,flat --bright 0.6`. Hair, skin and dyeable parts come out white or grey in those pictures.

## What makes one recognisable
Three pieces that work alone and together: head, upper body, legs. Each set has one idea for the head (plume, cone, feather, hood, bandanna, fish, skull), one line across the chest (strap, seam, painted sign) and heavy boots. Link stays slim; volume is added at shoulders, forearms, hips and shins, never at waist, elbows and knees.

## Proportions (metres on Link, 1.75 tall)
- Arms stretched 1.84 wide; body only 0.34 to 0.38 deep even in full armour, cape 0.6.
- Shoulder pieces stand off 3 to 6 cm; the widest go 8 cm above the shoulder. Bracers from wrist to elbow, about 1.4 times the arm's thickness.
- Skirt or tunic ends at mid thigh (0.85 above ground), belts sit at 1.0. Boots reach just under the knee, soles 2 to 3 cm, toes a little long.
- Helmets are 0.33 wide and 0.55 to 0.65 high with crest; masks 0.45 to 0.75 wide. Face stays free unless it is a mask.
- Every set has at least three layers: skin-tight under layer, cloth or mail, then leather or plate. You always see where one ends.

## How it is put together
Leather straps with one big buckle, chest strap running from the right shoulder to the left hip (it holds the sheath), belt with a second loose belt and one or two pouches at the back, cords through eyelets, rolled or fur edges 3 to 5 cm thick, plates overlapping downward like roof tiles and riveted onto leather. Capes, cloths, braids and plumes have their own bones.

## Mesh and textures
| Piece | Triangles (low / typical / high) | Notes |
|---|---|---|
| Head | 2,400 / 3,400 / 4,100 | about half is hair |
| Upper | 5,600 / 8,200 / 10,600 | hands take about a quarter |
| Lower | 1,300 / 2,300 / 4,000 | |
- Each piece has one 512 colour sheet, 256 normal, 256 shine; belts and hair have small extra sheets. 330 to 550 pixels per metre.
- **Colour**: quite dark (value 0.14 / 0.21 / 0.34), plain fields with sharp borders. Decorative bands, crests and hems are drawn; folds, stitches, plate edges, mail are not. Mail is a fine rib in the normal map.
- **Shine**: cloth gets soft bright strokes on the fold tops (red only), black in the valleys; plates are bright cyan (red and green high) with white edges. This map makes the cloth look like cloth; take the time for it.
- **Dye**: the dyeable part of the colour sheet exists once per dye colour (`_Alb.0`, `_Alb.1` ...). Keep the dyeable cloth in one or two large fields.

## Cultures and sets
- **Hylian**: wool tunic in dull red `#4E2728` and green `#1E312E`, leather shoulder piece, folk-pattern hem, dark hooded cape. **Soldier's**: grey plates `#444546` over mail, white and blue tabard with the crest, red plume. **Royal guard**: beret, navy and wine coat with gold cords, white tights: ceremony.
- **Champion's tunic**: sky blue `#025073` with one white embroidered line. The cleanest thing in the game; keep that for heroes.
- **Sheikah stealth**: tight indigo `#1F2431`, white eye with red tear on the chest, bandaged arms, brass shin plates, scarf, hair pinned up.
- **Rito snow gear**: thick quilted cream and brown, down collar, feathers at shoulders, zigzag borders, ruby. **Climbing**: ropes, metal hooks, short trousers, bandanna. **Zora**: scale mail, silver fins at shoulder, elbow and shin, shark hood. **Gerudo men's**: one gold shoulder shell, bare chest, wide red trousers, pointed gold shoes. **Gerudo women's**: veil, short top, wide trousers with curls. **Flamebreaker (Goron)**: stone and iron diving suit, bellows arms in red, yellow warning straps, claws. **Rubber**: black with cream piping, fish helmet with whiskers. **Barbarian**: skull with ram horns, dyed fur, painted skin, nearly no cloth. **Radiant**: black leotard with bones that glow.
- **Ancient**: dark stone shells with gold-brown ribbon relief, a tall cone hat with constellations, blue lights.
- **Monster masks**: stitched from felt and leather, button eyes, crooked teeth, visible seams; toys, not monsters.
- **Jewellery**: fine circlets and earrings, one big cut stone, wire that curls; drawn at very high pixel density (over 2,000 per metre) because it is tiny.
- **Everyday (villagers)**: see `villagers.md`.

## Rank and story
Old Shirt: two plain colours, frayed, too short. Soldier: repeated plates, one emblem. Champion or king: fewer parts, one noble colour, embroidery. Cursed or ancient: dark ground plus glow. A piece for a climate shows its trick: fur, wet scales, bellows, holes.

## Look at these
Armor_001 the balance of layers · Armor_020 plates and tabard · Armor_012 tight body with one sign · Armor_009 fur, straps, folk pattern · Armor_006 fins as armour · Armor_030 bulk without losing the pose · Armor_021 ancient ornament on a body · Armor_116_Upper one line of white.

## Do and don't
Do choose three colours and one metal; let the head have the loudest shape; break the symmetry with a strap, a single shoulder or a hanging cloth. Don't cover the joints, use thin spikes, zips, camouflage, text or many tiny pockets. Don't paint folds into the colour. Don't make women's armour a different logic from men's; cultures decide, not gender.

## Check
Recognisable by the head alone? Three layers visible? Shoulders and shins widened, waist free? Colour picture almost flat, shine picture rich? Chest strap and belt there?
