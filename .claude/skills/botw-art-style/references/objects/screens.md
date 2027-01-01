# On-screen display: gauges, plates, prompts, text
> Part "Menus and screens": before you build, read all 2 files of it in full, not only this one. Rule and list: `SKILL.md`.

Measured on all 331 layouts of `Common.sblarc` (3,525 picture panes, 728 text panes), their 1,291 animations, about 100 of the textures by eye, and the pictures in `modkit/bench/shots` (1280 x 720, so 1 unit = 1 pixel). (L) = from a layout or texture, (S) = measured in a screenshot, (I) = only inferred. Symbols themselves: `icons_hud.md`.

## Read this first: colours and opacity are mixed in linear light
The numbers in a layout are **not** what a paint program shows. Checked on five colours and on the plates (S): seen value = (layout value / 255)^(1/2.2) x 255.

| Layout says | On the screen, and to paint in a picture | Used for |
|---|---|---|
| `FFFCC6` | `FFFEE4` pale cream, hardly yellow | text, key caps, thin lines, prompts |
| `0096FF` | `00C8FF`; with the white copy on top `9DE6FF` to `A9FFFF` | everything lit in the slate display |
| `0048FF` | `0090FF` | its glow |
| `00E31A` / `FF0C0C` | `00F25A` / `FF3D3D` | stamina / hearts, boss bar |
| `FF4000` / `48EFFF` | `FF8900` / `90F8FF` | hot / cold |
| black, alpha 200 | darkens what is behind to 50 %, not to 22 % | normal plate |

Black plates, layout alpha to seen brightness of the background: 100 = 80 %, 150 = 67 %, 180 = 57 %, 200 = 50 %, 230 = 35 %. Own textures show the colour as painted, but their alpha is mixed the same way. Text and pane colours set in a layout or with `ui.text_material` need the left column.

## Two families, never mixed in one element
- **Slate display** (thermometer, noise, sensor, clock, weather, bike energy, rune gauge): cold blue light on a dark round plate, glowing. It shows *state*, and sits round the map.
- **Cream print** (prompts, names, windows, menus, rupees, timers): flat cream on a dark plate, soft dark shadow, no coloured glow. It shows *words and choices*.
- Outside both: hearts, stamina, boss bar, horse spurs: flat plain colour, no plate.

## Gauges
| Element | Shape | Size on screen | Thickness | Value shown by |
|---|---|---|---|---|
| Stamina | full rings, inside out | 35, 45, 53 across, drawn at 0.7 | 11, 3.5, 2.2; gaps about 1.5 | how much of the ring is left; starts at the top |
| Extra stamina | small full ring | 22 | 6.4 | same |
| Thermometer | block arc of 236 degrees, open below | disc 36, arc 34 | 7, 8 blocks, gaps 1 | needle 1.4 wide, 10 long, with a 5 dot |
| Bike energy | thin arc of 150 degrees | disc 36, arc 34 | 2, a few 3-pixel marks | tapered needle 2 to 4 wide, 21 long |
| Rune recharge | ring of 48 loose strokes | 65 (pane scale 0.4) | strokes 9 long, 1 wide | strokes light one by one, 7.5 degrees each |
| Noise | live wave in a disc | disc 36 | bars 1 to 2 | height of the wave |
| Boss life | straight bar | 393 x 5 | 5 | length, full colour, square ends |
| Horse spurs | row of symbols | 43 each, 64 apart | | one symbol = one charge |

- **Needles exist but are rare**: two, both in 36-pixel discs. There is no large dial anywhere in the sample.
- **No numbers on any scale**, no long and short marks, no outer rim round a scale. A number, where there is one, stands alone.
- **Unfilled part**: slate gauges show a ghost in the same shape, blue at alpha 16 added (seen `536676` on a plate of `55574D`); stamina and boss bar show black alpha 200.
- **Danger**: a coloured block of the same shape and width as the rest (hot orange, cold cyan). In real danger the whole gauge turns `FF2020` (seen `FF5F5F`) within 8 frames.
- A lost amount stays behind briefly in pale pink `FFC7C7`, then goes.

## Plates
- Black, alpha 200 (most common after solid: 123 of 495), 180 to 230 with much text, 100 behind the big top timer. Always see-through.
- **Edges hard, shapes round**: disc 36, pill 100 x 28 with fully round ends (weather; its right end fades), pill 32 high for rupees and pick-ups. Map: disc 160, seen as 25 % of the background.
- Prompt: disc 48 for the key plus a strip 27 high that fades out to the right. Short notices: strip 30 high fading out to both sides, alpha 150.
- Windows: corners 3 to 6 pixels. Menu buttons only: a second line inside the edge, 1 pixel, cream at alpha 8 (seen about 20 %).
- **Discs and pills on the main screen have no border at all.**

## Lines and ornament
- Two weights: 1 pixel (borders, dividers, quest ring; dividers cream at 20 to 30 %) and 2 to 3 pixels (circle of the camera, arcs). Thick parts are solid areas, not lines. No double lines.
- Ornament is small and rare, at the *ends* of something: a pointed leaf shape 21 x 9 on both sides of a timer or boss title; a folded corner about 18 to 26 in windows; a diamond between two thin spikes; three small rings on a thin line in the slate's menus. None at all on the small discs. Small dots and a 7 x 4 triangle mark positions.
- Sheikah letters (font `Ancient_00`) only inside the slate's menus, 8 to 14 units, as texture and not to be read.

## Glow and shadow
The slate look is five layers of the same shape (L):
1. ghost: `007FFF`, alpha 16, added
2. blurred copy, black, alpha 180
3. blurred copy, `0048FF`, alpha 200, added; this one pulses
4. sharp shape, `0096FF`, alpha 200, added
5. sharp shape, white, alpha 80 (text 100), added

Blur: gone after 4 to 5 pixels round small signs; alpha 0.5 at the edge, 0.3 at 2, 0.15 at 3, 0.05 at 4 to 5. Shadows under cream text are also blurred copies, straight behind, black at alpha 64 (place names) to 200 (prompts); a hard offset shadow is the exception. No outlines round text.

## Text
| Font | Panes | For |
|---|---|---|
| `NormalS_00` | 384 | nearly everything: numbers, prompts, clock |
| `Caption_00` | 119 | longer descriptions, 20 to 22 units |
| `External_00` | 90 | button and key symbols |
| `Normal_00` | 62 | window titles, big timer, 29 to 39 units |
| `Special_00` | 46 | place and boss names (serif), 55 to 110 |
| `Ancient_00` | 27 | decoration |

- Heights: clock 19.5 x 0.85, small numbers 18 to 21, prompts 27, timer 31. Width = 0.74 to 0.8 of the height.
- **Slant 0.18** on most text (422 of 728); 0 on place names, buttons and part of the menus. Letter spacing 0 (665 of 728), numbers sometimes 0.5.
- Number and unit: same colour and slant, a small gap, unit only a little smaller (31 to 28). The clock's "PM" is as big as its digits.
- No bold white text on the main screen: words are cream, the clock is light blue.

## Place and size
- Free margin (S): left 50 to 58, top 34, right 50, bottom 40 to 44. Weather pill and map end almost on one line (676 and 680).
- Small discs 36, 40 apart. Hearts 16 wide, 20 apart.
- The middle of the screen stays empty. **Bottom centre** (L): horse spurs at height 580; action prompt from x 696 to about 860 at height 580; key help in a row at height 678. Nothing there is always on, and nothing there is a big plate.

## Motion
Frames as in the files; probably 30 per second (I).
- Appear: 8 frames is the rule for the main screen (24 of 46), mostly fading only. Leave: 8 frames (17 of 22), or 4.
- Lists and windows also slide 8 to 16 units. Prompts and spurs pop: 1.25, 1.4, 0.95, 1.03, 1 in 13 frames, or 0.9, 1.25, 1 in 8.
- Idle: glow fades 100 % to 0 and back in 60 frames; in danger only down to 70 %. The sharp shape does not move or pulse.
- Alarm: added red blinks three times in 60 frames.
- Hot to cold and full to empty are plain turns or lengths, without overshoot in the files; how the program smooths them was not looked at.

## What the game never does (within the sample)
Metal, bevel, gloss or a picture of a real instrument; scales with numbers; rims round rims; more than three colours in one gauge (usually blue plus one or two for zones); solid plates; square plates with hard corners behind a gauge; pure grey; yellow cream; drop shadows with a hard edge.

## A new gauge
Take the slate family, one dark disc or pill, one lit shape, one number. Do keep it 28 to 90 high, end it at 676 to 680, let the number do the exact work and the shape the feeling. Do draw your own shape: no copies of the wheel, the block arc, the bike's arc with its needle, or the ring of strokes. Do keep clear of x 696 to 860 at height 556 to 604. Don't mix cream marks with a blue needle, don't add ornament, don't glow the plate.

## Check
Put it beside the thermometer and the clock in one enlarged screenshot. Same blue, same plate darkness, same blur? Without the number, can you still tell slow from fast? Is it quieter than the map? Readable over snow and at night? Does the ghost show the full range without catching the eye?
