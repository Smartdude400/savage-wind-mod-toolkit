# Colours of the painted textures
> Part "Basics": before you build, read all 3 files of it in full, not only this one. Rule and list: `SKILL.md`.

Read from the colour textures themselves (sRGB, before the game's light), most common first. Aim near them, mix between them, don't copy one flat value over a whole object. The game's sun makes all of it much brighter and warmer.

## Whole objects, per theme (everything in the theme together)
| Theme | Typical colours |
|---|---|
| Kakariko | `#48413A` `#3A342E` `#312A24` `#685F4D` `#1B1412` `#B0A99D` `#292B3B` `#8E7669` `#694229` |
| Hateno, stables | `#4B3F32` `#3D342B` `#574D40` `#735E4B` `#7D7262` `#908777` `#B7AC9C` `#54656A` |
| Gerudo | `#9D8561` `#AC9A7F` `#504134` `#70563F` `#816750` `#CBBCA3` `#577590` |
| Goron | `#484743` `#565752` `#824B44` `#5F382F` `#42251C` `#263A4A` `#9C917E` `#937B00` |
| Zora | `#7395A6` `#4B778F` `#3E657E` `#AEBCC2` `#345167` `#468AA9` `#1E678B` |
| Rito | `#46382E` `#3A2E23` `#898268` `#524335` `#A69E87` `#6A5E45` |
| Korok | `#3A5026` `#2E2B0F` `#484013` `#61482E` `#756F48` `#3E8B8B` |
| Lurelin | `#44382D` `#534432` `#756A5B` `#674F39` `#4B4E4A` `#B0A18C` `#304B1C` |
| Ancient | `#312F29` `#857255` `#695B48` `#4F473B` `#737270` |
| Castle, ruins | `#465C33` `#676763` `#556C3C` `#332820` `#443F36` `#545552` `#787B79` |
| Monster camps | `#453F2D` `#5A4E3B` `#857B63` `#716148` `#5C5D5A` `#B6A68F` `#B74634` (tiny) |
| Field props | `#554130` `#39322A` `#6A513D` `#6D6455` `#454547` `#C8C5BD` |
| Plants | `#394C29` `#4C5F3A` `#1D3617` `#6B6E5F` `#8A4232` `#BE8F44` |
| Cooked food | `#523C23` `#3C2715` `#24170C` `#705135` `#8F6D58` |
| Weapons | `#1D1A1B` `#402A1C` `#282827` `#363B39` `#4F5353` `#716E69` `#9B926E` |

## Per material
| Theme | Wood | Stone, wall | Cloth | Metal, other |
|---|---|---|---|---|
| Kakariko | `#3D3631` `#312722` `#4C423C`, painted part `#683A33` | plaster `#949190`, base `#7D5C5A`, rock `#9A8972` | rust red `#5C2E25` `#76473A`, linen `#9D968E`, indigo `#323546`, red-stained strips `#A05E55` `#9A5A50` | brass `#B78B4D` `#735C48`; thatch `#535048` `#3F3F35` `#6C6A5F` |
| Hateno | `#43372C` `#624D3D` `#776E5C`, blue-grey `#435252` | plaster `#B5A898` `#958D81`, fieldstone `#545046` `#6F6953` | `#736458` `#878376` `#CBC4B5` | iron `#686864` `#504F4D`; roof tiles `#80665A` `#584D46` |
| Stables | `#5B4D3E` `#49392C` `#83745E` | | wine `#3C2223`, teal grey `#405252`, leather `#7D6C58` `#604C41`, straw `#9F8F77` | iron `#3D3D39` |
| Gerudo | `#6A5846` `#4F3E30` `#8B7354` | `#A3937B` `#C3AD99` `#645752`, tiles `#6280A9` `#799BCA` `#A6CDB0` | red brown `#5E3A2E` `#8F5E48`, sand `#A09073`, blue `#4C5D6B` | gold `#B18D48` `#906832` `#DDC157`, ruby `#7E1A15` |
| Goron | (rare) `#624C35` | `#643A30` `#2B2522` `#7F5F5B`, blue pot `#35434B` | | iron `#54544F` `#44433F` `#75726D`, rust `#491D12`; paint `#A79F8F` `#6B1711` |
| Zora | crate `#8C786A` | `#3C627B` `#5B8298` `#6FA4BD` `#15455C`, `#3E81A0` `#75B7C4` | | silver `#9AABB5` `#BEC4C9` |
| Rito | `#3A2A21` `#4E3F36` `#261E17` `#705243` | `#6A6668` | `#776046` `#948978` `#267178` `#364D52` | iron `#403E3C` |
| Korok | `#3F4620` `#50572D` `#937F60` | | leaves `#547438` `#42562D` `#2B3918` | berry `#9B8081`, turquoise `#3B846B` |
| Lurelin | `#4C4033` `#3D3329` `#7A7063` | `#555655` | `#97704D` `#5C6B6F` `#B5AB95` | palm `#366226` |
| Castle | `#403326` `#625952` `#504439` | `#676865` `#4A4643` `#51504E` `#6B6D6C` | `#5D2F23` `#AA9F8D` `#887230` | |
| Monsters | `#493E30` `#67553E`, cut edge `#A2957F` | `#626464` | `#753524` `#5C2A1A` `#7E7466` | bone `#B6A68F` |
| Ancient | | dark `#383531` `#2E2C26`, ribbon `#816E52` `#6C593B` `#927F63` | | silver-white parts `#C8C8C8` |

Pale worn edges on wood: take the wood and go 15 to 25 % lighter and a little yellower (crates: `#62503C` with edges near `#A08A62`). Gaps: near `#231C14`, never black.

## Glow (tint in the material times a grey `_Emm`)
Kakariko lantern 1, 0.5, 0.2 · Hateno lamp 1, 0.65, 0.35 · Rito 1, 0.78, 0.4 · Gerudo 1, 0.55, 0.15 · stable lamp 0.93, 0.82, 0.2 · ancient orange 1, 0.2 to 0.35, 0 · ancient blue 0.01 to 0.03, 0.2 to 0.4, 1 · inside shrines letters, eyes and lamps are blue, constellations orange, and the haze and main light are blue-green (`regions/shrines_building.md`). (Linear numbers.)
