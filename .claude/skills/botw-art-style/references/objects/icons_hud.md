# Menu icons and screen symbols
> Part "Menus and screens": before you build, read all 2 files of it in full, not only this one. Rule and list: `SKILL.md`.

Measured on the weapon, armour, item and food icons (about 1,300) in `UI/StockItem` and the 927 textures of `__Combined.bntx`. To see one: `kit.py pic UI/StockItem/Weapon_Sword_001.sbitemico * <out>`.

## Item icons
**File**: one picture, 144 x 144, RGBA uncompressed, no smaller copies, see-through background.

**The picture is the 3D model, in the game's own light**, not a drawing. Compared to the colour texture everything is much brighter and more saturated: middle brightness 0.5 to 0.65, bright tenth 0.85 to 0.95 (armour a bit darker: 0.4 / 0.75).
- **Light** from the upper left front, slightly warm. Two clear steps: lit side, shadow side with a hard border (a blade is half light, half dark along its ridge; cloth folds become sharp dark shapes). A few small hard highlights. Steel in shadow goes blue-black, white things in shadow go lilac grey.
- **Edge**: a thin pale warm line about one pixel wide, half transparent, runs round the outside (roughly 25 % lighter than what lies next to it). No black outline, no drop shadow, no glow.

| Kind | How it lies | Fills (width x height of the square) |
|---|---|---|
| Swords, spears, clubs, axes | diagonal, handle lower left, tip upper right, turned a little so that face and edge show | 0.08 to 0.92 both ways, covers 14 to 18 % |
| Bows | same diagonal, string towards lower right, corner to corner | 0.07 to 0.94 |
| Arrows | the other way: head upper left, feathers lower right | |
| Shields | upright, turned about 30 degrees and tilted, front | 0.13 to 0.89, 38 % |
| Upper body armour | on an invisible figure from hips to neck, slightly turned to the left, arms hanging | 0.16 to 0.85 wide, 0.03 to 0.97 high |
| Headwear | head and shoulders of a dark brown figure, turned right, cut off at the bottom edge | 0.11 to 0.88 wide, 0.08 to 1 |
| Legs | front, standing | 0.24 to 0.72 wide |
| Fruit, ore, monster parts | three-quarter view, slightly from above, resting | 0.14 to 0.86 |
| Cooked meals | on a white plate, leaf or in a wooden bowl, seen from about 35 degrees above | 0.05 to 0.94 wide, 0.19 to 0.9 high |
| Fish | diagonal, head up left | |
Thin things are drawn as they are, not thickened; long ones simply use the diagonal.

**Making one**: render the finished model with an orthographic or long lens, sun from the upper left, shadow side at 35 to 45 % of the lit side with a hard step (toon ramp), exposure up until light parts reach 0.9; at 4 times the size, shrink to 144, add the pale edge from the alpha. Put it beside four real icons on a dark grey ground.

## Screen symbols (menus, map, status)
- **Pure white shapes on nothing**, coloured by the screen itself. Sizes 32, 48, 64, 80; a glow version of the same symbol, blurred, lies beside it (names ending in Sh, Glow, Blur).
- Style: solid silhouettes with 2 to 4 inner cuts of the same width (about 1/12 of the size), slightly rounded corners, no thin lines, no perspective. A sword is diagonal, a shield straight, a shirt from the front.
- Map marks sit in a frame: a diamond with open corners (shrine, tower), a rounded square with black symbol on white (shops, inn, stable), a circle.
- Sheikah parts: the eye with lashes and tear, rings with dots and thin lines like a constellation, spiral letters, square pins.
- Arrows 0.14 sheared; cream `FFFCC6`, glow blue `0096FF`, dark see-through pills behind text (see the kit's GUIDE).
- Only a few are in colour: rupee, Korok seed, key, Mon coin. They are small paintings with two shade steps and a dark outline of 2 pixels.
- Hearts are flat shapes without shine. Weather, heat, noise: one simple sign each.

## Do and don't
Do test at real size (an icon is about 70 to 100 pixels on the screen). Do keep the diagonal. Don't draw outlines, backgrounds, text or sparkles into item icons; don't use the dark neutral picture from Blender as it is. Don't mix a coloured picture into the white symbols.

## Check
Same angle, same fill and same brightness as four neighbours of its kind? Pale edge, no dark halo? Still clear at 48 pixels?
