# One-handed swords, clubs, boomerangs, rods
> Part "Items and weapons": before you build, read all 7 files of it in full, not only this one. Rule and list: `SKILL.md`.

Measured on 55 models. Look: `refs.py <out> Weapon_Sword_001 ... --views face,edge --wide 3 --bright 0.9` (steel is too dark in the neutral pictures).

## What makes one recognisable
A calm, wide blade and all the character packed into 30 cm around the guard. From the side the whole thing is a thin line: blade 2 cm, guard 4 to 8 cm. The outline alone tells the maker: wings (Hyrule's crown), hook (Sheikah), crescent (Gerudo), fins (Zora), feather split (Rito), knots of wood (Korok), torn wood and bone (Bokoblin).

## Parts and proportions (metres; the hand is at 0, the blade points up)
| Part | Typical | Range |
|---|---|---|
| Whole length | 1.1 to 1.3 | 0.85 (Gerudo, boomerangs) to 1.43 (Master Sword) |
| End of pommel | -0.21 | -0.17 to -0.25 |
| Grip, visible wrap | 0.15 to 0.18 long, 4 to 5 cm wide, 3 to 4 cm deep | |
| Pommel | 6 to 11 cm wide | up to 15 with a ring |
| Guard | 22 to 33 cm wide, 4 to 8 cm deep, about 0.08 to 0.15 above the hand | plain ones 12 cm |
| Blade | 0.75 to 0.95 long, 7 to 10 cm wide, 2 cm thick | sabres widen to 15 cm; monster blades 20 to 75 cm, 4 to 6 thick |
Guard to blade width is about 3 to 1. Blade tip 8 to 15 cm, a clear corner where it starts, not a long needle. Clubs: grip like above, then swelling to 25 to 40 cm at the end.

**How parts join**: a collar or block hides every change of material (blade into guard, grip into pommel). Grips always have a wrap: a spiral of leather strips, a criss-cross with diamonds (Sheikah), bandage with gaps showing the wood (monsters). A guard is one bold shape with real thickness and single-cut edges, not a thin bar with knobs.

## Mesh and textures
- 350 to 450 triangles for a plain one, 600 to 1,100 for a noble one. The blade itself needs 40 to 100: a flattened hexagon section, one ridge or one flat fuller, wavy edge points where it is nicked. Most triangles sit in the guard.
- One sheet for the whole weapon: colour 512 (plain ones 256), normal 256, shine 128 or 256. 500 to 1,200 pixels per metre. Left and right usually share the same half of the sheet.
- **Colour**: blade one flat dark grey, a lighter border 1 to 2 cm wide along the edge (`#4E4E4F` with edge near `#6D6D70`), fuller slightly darker or tinted. No scratches in colour, no gradient.
- **Normal map**: 2 to 6 long nicks across the blade, wrap spiral, engraved ornament, soft dents.
- **Shine**: steel red 0.75 with nearly white edges, green 1; wraps red 0.2 to 0.6 in stripes, green 0.
- Glow: only elemental blades, ancient tools, the Master Sword.

## Who made it
| Maker | Shape | Colours |
|---|---|---|
| Traveler's | short broad blade, bent and chipped edge, ring instead of a guard | mossy steel `#2B332E` `#323934`, brown wrap |
| Soldier's | straight, thin cross bar with flared ends, round pommel | grey-green `#414A49`, blue-black wrap `#2A2F30` |
| Knight's | blade narrows then flares into two points at the guard, engraved chain of diamonds | `#5B5B5B`, red wrap `#3B1B22`, blue collar |
| Royal | gold wings, dark centre field with gold frame, purple grip | gold `#534420`, `#4E4E4F`, `#282040` |
| Royal Guard's | the same shape, all near black with dark red thread | `#0F1017` `#262629` `#1F0C16` |
| Sheikah (Eightfold) | single edge, wavy temper line, a hook at the root, oval guard with an eye | `#56565B`, wood `#483C33`, red diamonds |
| Yiga | sickles and spiked rings, red wrap, ring pommel with a torn red cloth | iron and `#3B1B22` |
| Zora | very slim, fins and crescents pierced at the guard, a leaf tip | silver `#6A676F`, teal grip `#374B4D` |
| Gerudo | short, curved, widest past the middle, engraved curls, chunky gold guard and pommel, a gem | gold `#4A3804`, steel `#5A5A5A` |
| Rito (Feathered) | blade split at the base like a tail feather, chevrons, striped grip of coloured threads | slate, brass |
| Forest | carved from one piece of wood, spiral ends, leaf edge | `#4F3D2D` `#392A1C` |
| Bokoblin | log with cut knots, then bones or teeth tied on with olive rope | wood `#472E1E`, bone, bandage |
| Lizalfos | boomerang blades, black iron core with a bright torn edge, bone collar, green leather | `#202123`, `#7A7D7C`, `#2F432B` |
| Lynel | huge cleaver, nearly black with a grey border, chain from guard to pommel; stronger ones add arms, then gold-brown plates | `#202220`, `#57595A` |
| Guardian, ancient | no blade when off: a folded handle of dark stone and gold-brown plates, one round eye; the edge is light | `#171516`, `#625445` |
| Elemental | black-violet blade with a lighter line pattern: flames (fire), hexagons (ice), forked lightning | `#212025` plus wine, blue or yellow accents |
| Rods | grey metal hand piece with claws at both ends, above it the element itself: molten thorns, snowflake crystals, zigzag bolts | element colours are the strongest in any weapon |

## Rank and story
More rank means: second metal, more complicated outline at the guard, engraving on the blade, a coloured grip; the size hardly changes. **Rusty**: the soldier's shape with a ragged edge, bites missing, red-brown and green-grey patches `#271D19` `#20241F`, wrap torn. **Reinforced** monster weapons keep the first shape and add material on top. Household things as weapons (ladle, torch, branch) stay plain and simple.

## Look at these
- Weapon_Sword_002: how plain a good sword may be, 444 triangles.
- Weapon_Sword_024: rank through one gold shape and a dark field.
- Weapon_Sword_041: asymmetry, hook and wavy line.
- Weapon_Sword_029: chunky short curve, gold blocks 7 cm deep.
- Weapon_Sword_027: pierced outline, still only 5 cm deep.
- Weapon_Sword_004: painted wood on a weapon, the one place where grain and rings are strong.
- Weapon_Sword_016: monster scale, chain as decoration.
- Weapon_Sword_023: ancient craft, moving parts.

## Do and don't
Do put the invention into guard, pommel and blade root; make the grip fat; keep one calm area as long as a forearm; give each side the same outline unless the maker likes hooks. Don't make blades thinner than 1.5 cm or narrower than 5 cm, add filigree under 1 cm, paint highlights along the edge, use mirror-like steel or pure white metal, or give a grip shorter than 15 cm.

## Check
Outline readable at 60 pixels? Hand at 0, pommel near -0.21? Blade one grey with a lighter edge? No more than three materials and one accent? Beside three real ones: same thickness from the side?
