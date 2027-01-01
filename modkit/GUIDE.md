# Modding Breath of the Wild in Savage Wind: guide for AI helpers

For the Switch files of game version 1.9.0, played in Savage Wind (a PC recompilation) on Windows. The kit contains no game data: everyone uses their own copy of the game. Everything goes through one command, run from the main folder (the one that holds `modkit`):

    python modkit/kit.py help

Use it instead of writing new parsers or unpacking folders. Everything here was found by really making mods.

**Read next, if it exists: `modkit/MY_NOTES.md`.** It holds what this user wants, their mods, and which slots and names are taken. This guide stays general: put findings that help everybody here, and anything about the user, their computer or their mods there. Where it says **worked example**, that is a finished mod: "shrine", "mod menu" and "vehicle" are `mods/car_shrine`, `mods/mob_spawner` and `mods/car` in [fastback](https://github.com/Smartdude400/fastback); "new land" is not public. Your own can be listed in `MY_NOTES.md`.

| You want to | Read |
|---|---|
| start, or know how to work with the user | First start · Working for the user |
| change or add something | The quick way through a mod · Building a mod with a script · Nothing is off limits |
| make models, motions, scenes | Blender |
| make an item or object | New objects, weapons and places · What is where |
| write a program in the game | Code mods |
| make a vehicle | Vehicles and mounts |
| make a shrine, room or moving platform | Shrines, rooms and moving blocks |
| make or change land, map or towers | New land, ground, map and towers |
| test | Hidden test copy · Test world |
| use or extend the user's window | Mod Studio |
| **always, before you build** | **Traps** |

## First start
1. The user needs: Savage Wind with their own game unpacked by it (the folder `extracted` appears), Python 3.12 or newer, and `python -m pip install numpy scipy pillow capstone`. For own 3D models, animations and scenes also Blender (made with 5.2; older versions are untested). Mod Studio is a program of its own (`modkit/studio/Mod Studio.exe`); if that file is missing, build it with Rust (`modkit/studio/app/build.cmd`) or use the older version, which needs Chrome or Edge.
2. `python modkit/kit.py setup "<folder of Savage Wind>"` checks all of this, says what is missing, and writes `modkit/settings.json` and `modkit/MY_NOTES.md`.
3. Ask the user what they want to make and how they like to be talked to, and write it into `MY_NOTES.md`.

`settings.json`: `game` (Savage Wind's folder), `projects` (where the user's mods are made, `mods` at first), `blender`, `fps` (the frame rate the user plays at), `folders` (mods whose work folder is somewhere else).
The first use of `find`, `site` or `usage` takes up to a minute or two, because lists are made from the user's files; after that it is instant.

## Working for the user
Unless `MY_NOTES.md` says otherwise:
- Assume they are not a programmer: plain words, short, results first. Say honestly what was not tested. You can't hear sounds: say so.
- **Test only in the hidden copy, never in their own game, and never while they are playing.** `test start` takes care of it: hidden window, no sound, copied save, and it refuses when their game is open. Then do the offline work and wait.
- **Inspect everything, but don't play the game through.** Look at every part yourself in the hidden copy: does it load, look right, stand where it should, react to its button; is it solid; does the log stay clean. Stop there: playing a quest, shrine or boss from beginning to end is the user's part. Say plainly which parts you inspected and what is left for them to play. A robot that drives or plays a whole course counts as playing too: check that there is ground, that things are solid and that switches react, then hand it over.
- **Nothing heavy while the user plays.** Run `python modkit/kit.py free` before EVERY Blender run, render, build, merge or test, also for small things in the work folders; if it says the user is playing, write code and wait. On 31 December 2026 another chat rendered a spear in Blender during the game: 1 to 6 fps and freezes of a second, four times in two minutes. When they report stutter, compare 'cpu busy' with 'this game' in `savagewind.log` at that moment, and the times of new files.
- Never change anything in Savage Wind's `extracted` folder. All changes go into mod folders.
- Leave their existing work files and other mods alone. Make a new file, keep old versions.
- Ask before downloading, naming file, source and size. Prefer CC0. Own models and textures only.
- Not sure, or it looks impossible: ask right away, with the options.
- Finished mods, `modkit/cache` and `modkit/bench` contain Nintendo data: for private use, not to be shared. `kit.py share <folder>` makes a clean copy of the kit that can be passed on.

## The quick way through a mod
1. **Find** the thing: `text "Traveler's Bow"`, `actor Bow`, `find Weapon_Bow_001`, `show <file>`.
2. **Start**: `new "mods/StrongBow"` (add `--code` only if files can't do it).
3. **Change**: `set`, `itemset`, `label`, `put`.
4. **Check and test**: `check <mod>`, `test start <mod>`, `test do "...; snap a"`, look at the picture, `test stop`.
5. **Install**: `install <mod>` (keeps the old version and a copy of the save, turns the mod on). Then tell the user what changed and what was not tested.

A complete example, a stronger Traveler's Bow:

    kit.py new "mods/StrongBow"
    kit.py set "mods/StrongBow" "Actor/Pack/Weapon_Bow_001.sbactorpack//Actor/GeneralParamList/Weapon_Bow_001.bgparamlist" Attack.Power=40
    kit.py itemset "mods/StrongBow" Weapon_Bow_001 attackPower=40
    kit.py check "mods/StrongBow"

The number in the menu comes from ActorInfo, the real damage from the actor's own file: change both.
**Several mods**: the game itself uses only the highest mod's copy of a file. The kit solves that: `lib/combine.py` puts what several mods share (item list, texts, screens, map pieces, sounds, size table) together into one more mod, "All mods together", always at the top. So **build each mod on the plain game**; order does not matter and nothing has to be built again when another mod is switched.
- It is made again by `kit.py install`, by the switches and Play in Mod Studio, and by `kit.py mods on|off "<name>"`; tests and the test world make their own. Never edit it or build on it. `kit.py mods` lists the mods, `kit.py mods together` makes it by hand.
- A mod that cannot work without another says so in its `info.json`: `"needs": ["Name of the other mod"]`. Both are then switched together.
- It compares each mod's files with the version they were built on (`modkit/combine`: game data, private, needed; don't delete). If two mods change the very same value, the higher one in `mods.txt` wins. Two mods that change the same place in the program can't be on together; that is refused with a message.

## Building a mod with a script
For anything bigger than a few numbers: a work folder `mods/<name>/` with the .blend, `textures/`, `build.py`, and the finished mod in `mod/<Mod name>/`. The script can always be run again, so nothing gets lost. Three short examples come with the kit and use only plain shapes; run one, read it, then throw its ideas away:

| Example | Shows |
|---|---|
| `modkit/examples/new_weapon/build.py` | a sword as an item of its own: model, three pictures, name, text, numbers, menu picture |
| `modkit/examples/new_object/build.py` | a solid table that stands on the map |
| `modkit/examples/panel/build.py` | a C program in the game with its own panel on the screen |

- `lib/items.py`: `weapon`, `thing`, `label`, `icon`, `change` (values in a parameter file), `installed`, simple meshes. `lib/objects.py`: `load` (what `blender_export.py` wrote), `model`, `solid`, `actor`, `put_on_map`, `sizes`. `lib/mesh.py`: any mesh into any model file. `lib/ui.py`: panels. They are shortcuts, not limits: they write ordinary files that `open` shows.
- From Blender: `blender -b x.blend -P modkit/blender_export.py -- data/x.npz body=<collection> collision=<collection>`. Weapons point along the game's +z with the hand at 0 and the sharp side towards -x, which is Blender's -y with the blade lying flat.
- End a script with `objects.sizes(M, list, on)`, or new files have no room in the size table.
- A `go.cmd` in the work folder that exports, builds and installs lets the user rebuild alone, also from Mod Studio. It must not wait for a key when `NOPAUSE` is set.

## Blender: models, animations, cutscenes, collision and clipping
**Rule: anything that has a shape or moves is made in Blender and exported to the game.** That means models, animations of people, creatures and objects, poses, cutscene staging and camera, and collision. Don't write poses or movement as numbers in a script: nobody can see, judge or correct them there. A script may set up the first keys, but the .blend is the original from then on, and the build reads from it, so the user can change a movement by hand and rebuild. Never overwrite a .blend the user may have changed. Only movement the game must work out while playing (physics, steering, following the ground, blending) belongs in code, on top of the exported motions.

Run it hidden (`blender -b file.blend --python-exit-code 1 -P script.py`; the path is in `settings.json` or `paths.blender()`), save a real .blend the user can open and change, and look at rendered pictures from several sides before anything goes into the game.
- **Models** (ready): build, paint and export with `blender_export.py`, see above. `refs.py` renders yours beside the game's own.
- **Animations** (this way works and has been used for a full set of Link's motions; for Link the kit does both directions: `kit.py link`):
  1. *Skeleton*: `kit.py link new my_moves.blend --motions Lsword_Lockon_Wait,Lsword_Attack_S1 --hold Weapon_Lsword_001` makes a .blend with Link: his real skeleton at 30 frames per second, hair, clothes (`--clothes Armor_001_Upper,Armor_001_Lower`, or `none`), the chosen motions as actions, and the weapon where the game puts it in his hand. `kit.py link motions <word>` lists the names. `--on <mod>` takes clothes and weapons from an installed mod, `--from <file>` motions from another motion file. It never overwrites a .blend. Add the vehicle or ground yourself. Other characters: `linkread.M(data)` gives `model()`, `clips()`, `clip()`, `ev()`; `lib/player.py` shows how to use them.
  2. *Handles*: helper bones for feet and hands (IK with knee and elbow targets), hips and the held object, so that a pose is made by moving a few things. The game's bones follow the helpers; helpers are not exported.
  3. *Animate*: one action per move with a clear name (`Skate_Push`), marked cyclic if it loops. Start from a game motion that is close. A loop's first and last frame must be the same, and moves that follow each other must meet in the same pose. **Give your actions names of their own and a fake user** (`action.use_fake_user = True`): without it Blender throws an unused action away when saving, without a word. A copy of a game motion remembers in `action['like']` which bones that motion moves, and the export goes by that; an action without it is treated as a whole-body motion.
  4. *Look*: render key frames from front, side and behind; check feet, hands and grip close up, and the fast moments frame by frame. Run the clipping test below.
  5. *Export*: `kit.py link export my_moves.blend data/Player_MyMod_Animation.sbfres [action ...]` reads every action with a name of your own frame by frame, including what IK and constraints do, and writes the game's file (cyclic actions loop). It says so when a loop would jump. Handles and other extra bones are left out.
  6. *What it does, for your own exporters*: each bone's matrix relative to its parent becomes size, turn (x, y, z angles, made continuous so that nothing spins round between frames) and place; a place is given only to bones that have one in the game's motion or that you moved. `animfile.write(name, clips)` makes the file: always a new one, never a changed original.
  7. *Hook it up*: add the file and new entries to the actor's list (`Actor/ASList/*.baslist`) and a selector (`Actor/AS/*.bas`) that names the motion, how fast it blends in, and events such as sounds and effects. Copy the selector of a similar move as a frame. Everything opens as text.
  8. *Prove it*: `kit.py link check` sends the game's own motions to Blender and back and measures the difference (normal: under 3 mm). Do the same with an exporter of your own before you trust the axes; then watch your motion in the hidden test copy.
- **Cutscenes** (staging works; the camera export is not written yet): stage them in Blender first: people, props, camera, cuts and timing at 30 frames per second, and show the user pictures of the shots before building. Then carry it over: people's motions as above; who does what and when in the event script and `Demo/<Demo>.bdemo` (both open as text). Camera moves are `Camera/<Demo>/*.bcamanim`; the kit has no reader or writer for them yet: write one when you need it and add it to `lib`.
- **Collision** (what Link bumps into): make simple boxes in their own collection and export it as `collision=`. Show them see-through over the model and check that nothing sticks out, that nothing has a gap Link could get stuck in, and that they reach the ground.
- **Clipping** (things poking through each other): test it, don't guess. In a script, for every important frame:

      import bpy; from mathutils.bvhtree import BVHTree
      def tree(o): g=bpy.context.evaluated_depsgraph_get(); e=o.evaluated_get(g); m=e.to_mesh(); r=BVHTree.FromPolygons([o.matrix_world@v.co for v in m.vertices],[list(p.vertices) for p in m.polygons]); e.to_mesh_clear(); return r
      for f in range(first,last+1): bpy.context.scene.frame_set(f); n=len(tree(a).overlap(tree(b))); n and print('frame',f,':',n,'places where they cross')

  It finds surfaces that cross. It misses a thing that lies completely inside another, and sides that lie exactly on each other (shift one by a millimetre). A hand on a grip crosses a little on purpose: judge those by picture. Useful for weapon and hand, weapon and back, feet and ground, clothes and body.
- Blender only shows how it should be. The game adds its own light, blending between motions and physics: always check the result in the hidden test copy too.
- Link, his motions and other game models in a .blend are Nintendo data: keep such files private.

## Nothing is off limits
There are no templates and no list of allowed things. Any game file can be opened, changed, added or replaced; the short commands are only shortcuts.

    kit.py open <mod> <file>     the file as text (JSON) in <mod>/edit, exactly complete; files without a text form come as they are
    kit.py apply <mod>           everything in <mod>/edit goes into the mod: changed, new files, new packs, and their room in the size table
    kit.py usage <word>          every file in the game that mentions a name or text
    kit.py near <x> <z> 20       what stands at a place in Hyrule

`edit/` mirrors the game; a folder `@` means "inside this pack". Example of something completely new: `edit/Event/MyScene.sbeventpack/@/EventFlow/MyScene.bfevfl.json`. The best way to learn how something is done is to `open` a place where the game does it, and to follow its names with `usage`.
If the kit can't do something, that is not the end: write the tool, add it to `lib` and one line here.

**Big projects** (a story, an area, a boss): `kit.py project "<folder>"` makes a shared memory (plan, state, decisions) so several chats can work at once. Plan it with the user and build only what was agreed.

## How the game does it (where to look, not a recipe)
- **Conversations, scenes, quest steps**: event scripts `Event/<name>.sbeventpack//EventFlow/<name>.bfevfl`. Opened as text: `entries` (where it starts), `actors` with what they can do, `events` (action, switch = a question with cases, fork/join = at the same time, flow = go to another script). Everything refers to names, so events can be added and rewired freely. `Pack/Bootup.pack//Event/EventInfo.product.sbyml` lists every script. Spoken text: `Pack/Bootup_USen.pack//Message/Msg_USen.product.ssarc//EventFlowMsg/<name>.msbt`.
- **Scene cameras and staging**: `Event/<Demo>.sbeventpack//Demo/<Demo>.bdemo` and camera motions (`.bcamanim`).
- **Quests**: `Pack/TitleBG.pack//Quest/QuestProduct.sbquestpack` (steps and the flags that move them), texts in `Msg_USen//QuestMsg/QL_<quest>.msbt`.
- **Memory of what happened (flags)**: `Pack/Bootup.pack//GameData/gamedata.ssarc` (what exists) and `savedataformat.ssarc` (what is saved). Both need a new flag.
- **Enemies, bosses, characters**: one pack each, `Actor/Pack/<name>.sbactorpack`: `AIProgram` (decisions and attacks), `AS` (motions), `GeneralParamList` (numbers), `DamageParam`, `LifeCondition`, `Physics`, `ModelList`. Motions can be written with `animfile`.
- **The map**: `Map/MainField/<square>/<square>_Static|_Dynamic.smubin`; objects refer to each other by `HashId` in `LinksToObj` (triggers, events, chests, enemies that open a door). Separate places: `Pack/Dungeon000.pack` and the like, with `Map/CDungeon/...`.
- **Shops**: `Actor/ShopData/*.bshop` in the shopkeeper's pack.

## New objects, weapons and places
- Base model for things with a colour and a bump picture: `Obj_BoxWood_A` (two materials). New model names have the same length as the base's. `mesh.base_info` shows what another base offers.
- An object ignores its own solid shape with the profile `MapConstPassive` (scenery; its solidity is baked into the map). `MapDynamicPassive` uses it. The shape is a list of boxes, capsules, polytopes: no Havok tools needed.
- Link climbs onto anything low. A box with `wall: 'NoClimb'` and at least 1.5 m high makes a counter he stops at.
- Good sizes: an object with 5,000 triangles, one 1024 colour picture and a 512 bump picture is fine; weapons 400 to 1,300 triangles. The exporter makes the version for far away itself.
- A weapon can lie or stick in the ground on the map: `put_on_map` with `more={'!Parameters': items.FOUND}`. Link picks it up like any other; "???" is what the game shows before he has it.
- Looking at a place in the test copy: `goto x y z`, wait 3 s, `look <yaw> <pitch>` (yaw 90 = towards +x, 0 = towards +z), `snap`. New villages may start a conversation first: press b until it is over (a would start it again), and step away.
- Ground height: stand there in the test copy and read `pos`. Enemy and villager paths (`NavMesh`) don't know new objects.
- How it should look: the skill `botw-art-style`; real objects to compare with: `python modkit/refs.py`.

## What is where
| Want | Place |
|---|---|
| Item list, menu numbers, order | `Actor/ActorInfo.product.sbyml` (`actor`, `itemset`) |
| Damage, durability, bow behaviour, how it is held | `Actor/Pack/<actor>.sbactorpack//Actor/GeneralParamList/...bgparamlist` |
| Weight, speed limit, collision | same pack, `Actor/Physics/....bphysics` |
| Which model, sound, effects | same pack, `Actor/ModelList`, `Actor/ActorLink` |
| Models and textures | `Model/<name>.sbfres`, `Model/<name>.Tex.sbfres` |
| Menu icons | `UI/StockItem/<actor>.sbitemico` |
| Link's motions and which one is chosen | `Pack/TitleBG.pack//Actor/Pack/GameROMPlayer.sbactorpack//Actor/AS/*.bas`, `Player.baslist`, `Model/Player_Animation.sbfres` |
| Arrows and other always-loaded actors | `Pack/TitleBG.pack//Actor/Pack/...` |
| English texts | `Pack/Bootup_USen.pack` and `Bootup_EUen.pack` (`text`, `label`) |
| Screens, HUD, UI pictures | `Pack/Bootup.pack//Layout/Common.sblarc//` : `blyt/*.bflyt`, `timg/__Combined.bntx` |
| Sounds | `Sound/Resource/<user>.bars`; which event plays what: `Pack/Bootup.pack//SLink2/SLink2DB.sbslnk` |

## Traps (all of them happened)
**Files**
- **A save hangs on the loading screen?** Run `kit.py doctor` first. The usual cause: the save has an item whose mod is off, or the mods were changed by hand and not put together again (`kit.py mods together`).
- Testing several mods: `test start <mod> <mod> ...`; what they share is put together for the test.
- `Bootup.pack`, `TitleBG.pack`, `ActorInfo` and the size table are needed by many mods: change only your own entries in them, so they can be put together.
- Big nested files must be really packed. `wr.yaz0` only wraps; that can double Bootup.pack and crash the start. `kit.py put` and `fast.enc` pack properly.
- Size table (`System/Resource/ResourceSizeTable.product.srsizetable`): Savage Wind raises entries for files that got bigger. New files need a new entry (`objects.sizes`, `apply`). Changed `.bas` files need (new - old) * 12 + 4096 extra.
- Link's `.bas` files: more than 512 elements in one file hangs loading. Share equal elements (`ptree.leaf_swap`).
- Event scripts: until 2027-01-01 `evfl.py` read and wrote the answers of a `switch` at the wrong distance (16 instead of 8 bytes), so every second answer was lost. Scripts with switches written before should be built again.

**Items and actors**
- New actors work: copy a similar actor's pack, rename inside, add to ActorInfo (`Actors` sorted by CRC32 of the name, `Hashes` in the same order); `objects.actor` does it. The `give` cheat refuses them; `give()` in `lib/botw.h` works. With the mod off, the game drops unknown items from a save and carries on.
- A model made from another one keeps an odd last character in its name, and needs its own texture names, or two weapons swap paint.
- **Model names must end in an odd letter or digit** (A, C, E ... 1, 3): with others the game doesn't find the model and stops while loading.
- A new weapon can be built on another kind than it looks like (a gun on a bow): the kind decides the buttons, the pose and the menu page.
- Rapid fire and spread shot are different features with similar parameters. Physics caps every arrow at 200 m/s (`max_linear_velocity` in `Arrow.bphysics`).
- **Shields**: the ride pose attaches the shield to Link's bone `Weapon_Root`; its x axis is up on the back. `PlayerEquip...Offset` also moves it while riding. `RideBreakRatio=0`: riding doesn't wear it down.
- Models with moving parts: base `Weapon_Shield_038` has 11 bones and a glow; `mesh.bones` moves them, `m['b']` says which bone a vertex hangs on, the program turns them (`vt[0x50]` of the model: set local matrix). `mesh.params` changes material values such as the colour of the glow (`const_color0`).
- New motions for Link: add your own names to `Player.baslist` (`ASDefines` must stay sorted) and play them by name; nothing of his own has to change.

**Code**
- Hook only `bl` calls, and let your function return. No jumps into the middle of a routine: the game was recompiled and doesn't know such places.
- Two mods can't hook the same place, and each needs its own `slot` (`SLOTS` in `lib/mod.py`; add more there). `check` finds both.
- Your function gets the routine's own arguments. For extra ones use registers the routine does not use, or it crashes later somewhere else.
- Test at 30 fps and at the user's frame rate. Game time is counted in 1/30 s: use `tick()`, not frame counts.
- A guess from reading code is not proof. Put a counter in `BOX`, read it with `kit.py mem`, see it move, then say it works.
- Routines that are only called through a table (AI states) need no hook: the tables can be written while running, for example in your constructor. Keep the old address and call it.
- Physics bodies can be steered by reading and setting their speed every frame. Things on the ground fall about 3 times as hard as in real life (29 m/s²), so slopes pull too hard if you leave it to the game.
- Tests: `teleport` and `goto` do nothing while Link surfs; let him step off first. The camera turns with `stick r` there, not with `look`.

**Screens**
- `set_text` needs the pane's text id `@<pane name>` (`ui.py` adds it); for panes without one use `textbox_set`. Only from the screen thread (the template's `c_frame`). After moving a pane, set bit 0x10 of its byte 0x58, or it stays where it was.
- New textures can't simply be added to `__Combined.bntx`; replace an unused one (`ui.texture`). Never shown in the PC game: `Nt_GamePadBG_01^r` and `Nt_GamePadBGJPja_01^r` (room for 512 x 256 pixels), `Nt_GamePadBG_00^r` and `Nt_GamePadBGJPja_00^r` (256 x 128 or 512 x 64).
- **Before drawing a panel or gauge read `.claude/skills/botw-art-style/references/objects/screens.md`** (measured rules). In short: glowing blue on dark see-through discs and pills shows *state*, flat cream shows *words and prompts*, never both in one thing; no dials with numbers, rims or square boxes; unlit parts are a faint ghost of the same shape; at most two extra zone colours; fade over 8 steps of 1/30 s. Colours in a layout are mixed in linear light and look brighter than their numbers (`58CBFF` is seen as `9DE6FF`); pictures show their colours as painted.
- A pane's see-through value (0 to 255, with everything in it) is byte 0x59 in memory: use it to fade a panel. For bars that light up, use one small picture pane per bar and show or hide them.
- **A pane that turns**: angle in degrees at +0x44 of the pane (minus = clockwise), then set bit 0x10 of byte 0x58.
- **Texts on buttons**: the prompt (Mount, Pick up ...) is looked up at `e0f8ec` by number (`LayoutMsg/DoCommand_00`, 0027 = Mount): swap it there for one case only. The hints at the bottom are the screen with the part `Pa_Guide_04`; hide its pane `N_Align_00`.
- The game's look: cream `FFFCC6`, glow blue `0096FF`, dark see-through plates, slant 0.18 (pass `slant=.18` to `ui.py`, whose default is .144), font `NormalS_00.bffnt`, 1280 x 720 units with the middle at 0,0. Make the artwork as an editable picture (Blender or a paint program) and import it.

**Sounds**
- A weapon's own `.bars` wins over shared ones. New sound users: `sound.add_users`, plus entries in `BarslistInfo` and `SoundInfo`. `wavdec.fwav_read` reads, `sound.fwav` writes. Pure sine clicks sound like toys: use real recordings plus game sounds.
- **Own sound events** (not only replaced sounds): `xlink.add_user(db, like, name, {event: sound name})` adds a user with everything an old one has plus your events; play them with `sound_event(actor, event)`. `python modkit/lib/xlink.py <user>` lists what a user can play. A sound that follows speed: short overlapping pieces, a new one every 0.3 s.
- The game has its own recordings for every ground (`M_Mt_Stone.bars`, `M_Mt_Grass.bars` ...: roll, drag, surf, land).

## Code mods
`source/hooks.txt` says where, `source/main.c` says what, `lib/botw.h` has helpers (pouch, give, buttons, screens, text, panes, time, `playing`, `link_place`, `spawn`). `build` compiles in seconds with Savage Wind's own compiler.
Finding places: `site <word>` (about 440 named places), `str <text>`, `refs`, `calls`, `dis`. Addresses are written without the start 0x7000000000. What you learn goes into `addresses.json`; it then shows up in every command.
- **Creating things while playing**: `spawn("Enemy_Bokoblin_Junior", xyz, gear)`. What monsters normally carry is in the map: `EquipItem1` to `5` in `!Parameters`.
- **Your hook must return what the routine returns.** The gun mod hooked `56c210` with a `void` function and lost its answer: Link could not be hurt at all, and nobody noticed. Look at what follows the call (`dis`): does it use x0, w0 or s0?
- **Changing the game's memories (flags) while it runs**: `put`, `get_yes`, `get_num` in `source/unlock.h` of the worked example "mod menu". Names are kept as CRC32; `113226c` finds the place, `1138814` sets yes/no, `1138e00` numbers. A dozen per frame, and only those that differ. Flags with `IsSave` false are gone after loading: look for the saved one. What unlocks what: `unlocks()` in `lists.py`.
- **Is there a wall?** `blocked` in `source/cheats.h` of the worked example "mod menu": the game's own line test between two points. The camera: eye at [Link+2b8]+5b0, the point it looks at right behind it. Link's own controls overrule a speed given to his body; set his place (`12d3d24`) instead.
- **Cheats, teleport, items, time and weather** are in `source/cheats.h` of the worked example "mod menu", all tried. Worth knowing: every hit goes through entry +0x78 of the actor's damage table (`b952b8`, Link `cc4c3c`); forget a hit with `b952a4`, for Link `b899c8` (on anything else it writes past the end and crashes later). Teleport: hold Link's body at the place and answer 0 at `c43cbc`, or the game pauses for ever. The blood moon is the event `Demo011_0` (`1425c5c`).
- Test fights with `bench.start(..., god=False)`: the test copy normally protects Link, which hides such faults.
- **Buttons**: `button` and `pressed` know Link's actions. To read every button, or to keep them from Link while a menu is open, hook the five calls of GetNpadStates at `eb1948`, `eb1af8`, `eb1b10`, `eb1b28`, `eb1b40` (they call `15a0b10` to `15a0b50`): the first argument is a list of 40-byte states, newest first: number, buttons (at 8: A 1, B 2, X 4, Y 8, left stick 16, right stick 32, L 64, R 128, ZL 256, ZR 512, plus 1024, minus 2048, left, up, right, down from 4096), left stick x and y (at 16), right stick (at 24); the return value says how many.
- `hooks.txt` knows `many <name> <routine>@<place,place> ... x5=x30`: one function for calls of several routines; slot 4 has room for just that.
- **What runs right now?** `python modkit/lib/sampler.py 3` lists the game's busiest routines per thread in the running test copy. `word <address> <old> <new>` in `hooks.txt` changes one instruction.

## Vehicles and mounts
- **Vehicles**: `GameROMMotorcycle` can be copied into an actor of its own and created anywhere. `horseUnitRiddenAnimalType` 2 (`DecoyHorse`) is used by no actor: give it to the copy and add a branch for it in Link's ride selectors (selector type 50). The bones named in `5c77d4` are moved by the game; `Loc_*` are free. `5cabbc` (called at `5c82ac`) runs every physics step with the vehicle; `+0xba4` is the stick, `+0xbb8` the body, `12d32a8` sets a body's spin, `12d3d24` its place.
- **The eighth rune** (Master Cycle) is complete in the game without the paid extra; only version checks hide it: words at `e7fde4`, `e800f0`, `b34d34`, `e7f9cc`. The memory `IsGet_Obj_Motorcycle` gives it, the manager at `1e0cec8` finds the place and creates the vehicle (call at `b36c78`, swap the name there), +0x38 is the fuel. Picture `UI/StockItem/Obj_Motorcycle`, texts in `AppTool_00` 0024/0025.
- **Aiming on a mount** uses the selectors `AimHorseLower...` for the lower body; the game lays its own bow arms on top.

## Shrines, rooms and moving blocks
- **Rooms and levels: look before you hand over.** Numbers alone missed loose shards, cracks at every joint and a wall flickering against another. Render at the player's height along the whole way, both directions, with back faces off (`walk.py` in the worked example "shrine"), and look at every picture.
- **A new shrine**: numbers 120 to 135 have their memories, names and places in the save, but no rooms (those come with the paid extra): use one. `shrine.py` in the worked example "shrine" makes a whole one: groups of the game's own objects (arrival, monk, rune terminal, entrance outside) moved to new places by `HashId`. Needed: `Pack/Dungeon1xx.pack`, a start place in `Map/CDungeon/Static`, a marker and two start places in `Map/MainField/Static`, the entrance in the square's `_Static` map. The pack must hold a `DgnMrgPrt_Dungeon1xx` model and actor even if it is never placed.
  - **Build rooms the game's way** (`lib/rooms.py`; worked example "shrine": `assemble.py`, `game_room.py`): one merged model `DgnMrgPrt_Dungeon1xx` (take the file of shrine 031, it has all building materials, and put new shapes in with `mesh.model`), a baked shade picture on the second texture place, and one collision file `.shksc` made of the game's own solid shapes (`rooms.box` for any block). All solids belong to one object of the map, for example the hall, with the same HashId and SRTHash in both. Don't make a room from one big loose object: what has no box is not solid.
  - Real blocks: `mods/car_shrine/blocks.py` (worked example "shrine") takes about 158 block types with paint out of the user's own shrine rooms and puts them into `modkit/cache/shrine_kit/kit.pkl` (game data, private). Everything on whole metres, right angles, never stretched.
  - Shrine floors are `Stone_DgnLight`; the game never lets a vehicle appear on it. `rooms.BOX` uses `Stone_DgnHeavy`, where it may.
  - **Moving blocks**: `DgnObj_BoxShutter_4x4x4` (16 m high, so let it into the floor: it rises as a wall or sinks as a hole) moves by `MoveDis` while its signal is on. `SwitchTimer` + `LinkTagAnd` / `LinkTagNAnd` = a beat by itself. Time limit: `ActorObserverTag` -> `LinkTagAnd` -> `SwitchTimeLimited` -> `LinkTagAnd`; the tag in between is needed, and the time starts when the observer goes off.
  - A rune stand hangs from a ceiling: blocks begin 7 m above its floor.
  - For loose own objects: profile `MapDynamicActive` (`Passive` lets a ridden vehicle fall through), `traverseDist` 1000.
  - An `Area` counts its size from the middle to the edge. `BottomTag` with an area puts whoever falls in back at the lift, also with a vehicle. `ActorObserverTag` + `Area` = 'this actor is here'. Times (`WaitTime`) are in 1/30 s. A terminal is closed by a `LinkTagNAnd` with `ForbidAttention`.
  - Rune scene: `Demo003_0`, one entry per rune; `ItemType` 5 is the eighth. Shrines don't run Hyrule's part of a frame (`c54220`) nor create the vehicle manager (`c4b838`).
- Moving blocks: `MoveSpeed` is metres per 1/30 s. For something to stand on use `DgnObj_BoxShutter_4x4x4_Slow` with .05 to .15; the quick one is a door and throws things off.
- Buildings in the open world have no solid shape of their own (it is in the map square's file). `DgnObj_DungeonEntranceSP` carries the shrine entrance's shape; `walls_` in `build.py` of the worked example "shrine" shows how to use it.

## New land, ground, map and towers
How ground should look and be painted: the part "Terrain" of the skill `botw-art-style`.
- **New land** works, also where there was only open sea (worked example "new land"). `lib/land.py`: `Tiles` writes heights, paint, grass and water tiles and the tile list (`MainField.tscb`, new fine tiles included); `body` writes the solid ground (`TeraMeshRigidBody`, one Havok file per 250 m); `Eco` changes the region maps (`MapTower.sbeco` which tower, `FieldMapArea.sbeco` climate, animals, plants that come by themselves). The border of Hyrule (x 5000, z 4000) is fixed: solid ground and map squares end there.
  - **Copied rocks and buildings are not solid by themselves**: `lib/solids.py` adds them to the square's `.shksc`, with the solid shape of the same object elsewhere on the map. Keep the size of the original. An original near the edge of a map quarter can have its shape in the neighbouring quarter's file: `collision.py` of the worked example lists what is not solid.
  - Cliff models are open at the back: they hang from the upper edge (front = +z downhill), and the land behind must come up to them.
  - **Borrow real land** instead of inventing cliffs: `borrow.py` of the worked example lifts a piece (heights, paint, grass, water, objects with their solid shapes), turns and blends it. Then run its `rocks.py` and `spikes.py` (open rims, things in the air, needles of ground). Ferns and flowers do not appear by themselves on new land.
  - Every object that remembers something (chest, terminal, enemy, ore) needs a flag `MainField_<object>_<HashId>` in gamedata and savedataformat (`memories` in `tower.py` of the worked example). The save lists are sorted by number over six files of 8192. Old saves load with new flags, and new saves load without the mod.
  - Link's place is only kept for saving where the walking map (NavMesh) is within 5 m: check at `cd4f40`.
- **Ground, heights, water, grass of the map**: file layout, all 88 ground materials and what grows on them by itself are in `.claude/skills/botw-art-style/references/terrain/materials.md`. The names come with the textures: `Model/Terrain.Tex.sbfres` in `TitleBG.pack` has lists (file, name, attribute, array_index) stored beside each picture set. Every road is a line called `Route` in the `Rails` of the map squares, 8 m wide.
- **Tall grass**: `Terrain/A/MainField/57*.grass.extm.sstera`, 64 x 64 cells of about 2 m, first byte = height; 0 mows it. Levels 5 and 6 are the view from afar.
- **The map of the Sheikah Slate** draws itself: after changing land, water, roads (`Route` lines), houses or trees run `python modkit/kit.py map <mod folder>` (from a script: `mapdraw.update(mod)`, entries for `objects.sizes`). It finds the changed places and repaints only those, in all tower mixes and sizes; `mapdraw.draw(x0,z0,x1,z1,[mod])` gives a picture to look at. What counts as tree, house or rock is in `lib/mapkinds.json`; a new actor is judged by its name and size, `kinds={'Actor': 'build'}` overrules it. Rules: top of `lib/mapdraw.py`.
- **A 16th tower**: the map keeps one bit per tower and has room for 16. What counts to 15 by hand: calls at `d83968`, `d842fc`, `d8723c`, `d880c4`, `df7e84`, `df7e90`, `dc0dd8`, numbers at `d7d348`, `dfbbd8`, `dfe98c`, `e7dd20`. It also needs an entry in the scenes `Demo004_0` (terminal) and `Demo005_1` (arriving), each with its actors, `UI/MapOpen/MapOpen_15`, and map pictures with 32768 in their number.

## Hidden test copy
`test do` commands: `press zr 3`, `hold zr`, `release all`, `stick l 0 1 60`, `look <yaw> <pitch>`, `give <item>`, `goto <place>`, `wait 1`, `snap name`, `pouch`; `test do help` lists the game's own. Buttons: a b x y l r zl zr plus minus up down left right lstick rstick; in the game zr bow, y attack, r throw, x jump, b run/back, a use, plus inventory; in menus the right stick turns pages.
Pictures land in `modkit/bench/shots`: always look at them. Sound is written to `modkit/bench/sound.wav` (32-bit float stereo, 48 kHz). After a crash: `test log exception`; the numbers after "guest frames" are code addresses for `dis`.
Only one test copy runs at a time: when another chat is using it, wait. The first start copies about 1.7 GB. `test clean` removes the copy safely. Never delete `modkit/bench` by hand: it holds links to the real game files.

## Test world: try anything quickly
`kit.py test world [mod ...]` starts the hidden copy with Link in a place made for tests (about 30 s): level floor with 1 m squares, stands, targets at 10 to 55 m, slopes of 10 to 45 degrees, stairs, platforms of 1 to 8 m, walls, an arena, the game's own pot, crate, barrels, iron box and chest, and the sea beside it. Full hearts, much room in the inventory. It never touches the user's game, and it is built on top of the mods you test.
- **One command for everything**: `kit.py test try <actor> [...]` finds out what it is (weapon, bow, shield, clothes, food, enemy, animal, object), goes through what makes sense (close-ups on a stand, on Link's back, in his hand, swing or shot, menu; an enemy for 10 seconds; an object from all sides and walking against it) and makes one picture sheet, `bench/shots/<actor>.png`. 20 to 40 s each. **Always look at it**; "no errors" does not mean it looks right. `--gear weapon,bow,shield` arms an enemy.
- For `test do`: `at <place>` (`at ?` lists them, also far places: snow, desert, volcano ...), `item`, `equip`, `gear`, `spawn <actor> [how many] [metres] [gear]`, `show <actor>`, `photo <picture> [right] [up] [zoom] [yaw]` (close-up through the scope, without Link), `clear`, `sheet`.
- Good to know: bows and round shields don't stay standing on the stand. Clothes can be changed once per start and body part; the game leaves a stiff copy at the place where Link changes. The floor is an object, so there is no walking map (NavMesh) for it: Bokoblins chase and fight there, but if an enemy behaves oddly, try it `at grass` too.
- Code: `lib/testworld.py`, `testworld/source` (code slot 5, so it runs beside every mod). `lib/terrain.py`: `height(x, z)` of any place without starting the game. `lib/savefile.py`: values in a copied save.
- **A world to play in**: `python modkit/lib/play.py` opens the test world visibly for the user, with a copy of the save.

## Mod Studio (the user's window)
**Home page**: a switch on every mod, Play at the top right (puts the mods together if needed, then starts the game), Update when a newer build waits in the work folder. All three need the game closed.
`Mod Studio.cmd` in the main folder, or `kit.py studio`. It opens with a home page, one card per mod; opening one shows only that mod: items and stats, 3D models, pictures, screens, map places, quests, texts, sounds, files; and lets the user change them. Two parts:
  - **The engine**, Python: `lib/studio.py` reads and changes game files; `studio/worker.py` answers the window's questions through a pipe (try one by hand: `python modkit/studio/worker.py item "mod=My Mod" id=Weapon_Sword_951`).
  - **The window**, Rust (egui, OpenGL): `studio/app/src`: `main.rs` (panels, home page, live feed), `views.rs` (what opens in the middle and on the right, what 'Save change' sends), `scene.rs` (3D), `data.rs` (kinds of content, values), `look.rs` (colours, small parts), `check.rs` (runs itself). After a change: close Mod Studio, run `studio/app/build.cmd` (tests, builds, puts `studio/Mod Studio.exe` in place; about half a minute).
  - Checks: `python modkit/studio/test_studio.py` (engine) and `python modkit/studio/try_window.py <temp folder>` (window: off the screen, clicks, types, paints, saves and undoes on throwaway mods, pictures in `<temp folder>/pictures`; look at them). For a view of your own give it a list of commands as second argument; the commands are at the top of `check.rs`. Click positions are in points, picture pixels divided by the screen scale.
  - The older window in the browser (`studio/server.py`, `app.js`, `index.html`) is kept as a way out: `"Mod Studio.cmd" old` or `kit.py studio old`. New views need not go there; `worker.py` uses functions from `server.py`, so don't delete it.
- **A mod shows up as soon as its work folder has a .blend file** (`<projects>/<folder>/x.blend`), before the first build: with the newest picture from `pictures/`, so save one there early. The 3D model needs a build, so build early too. When several mods are being worked on at once, test pictures can't be matched to one: say `kit.py now "..." --mod "My Mod"`.
- In code that Mod Studio runs, never start a console program without `creationflags=0x08000000`: it flashes a black window on the user's screen.
- **It is live.** While you work, the user sees at the bottom what you are doing, the newest test picture, and which mod you are on; the mod they have open reloads by itself after every build, also when it is not installed yet. The kit reports its own commands. Say what the bigger thing is, in the user's words, whenever you start on something new: `kit.py now "Giving the boss his second attack" --mod "My Boss"`. In your own scripts: `import live; live.say('...', 'My Boss')`.
- The user's changes are kept as steps in `studio/drafts/<mod>/done.json`. `kit.py install` puts them in again after a rebuild, so **they win over your build**. Read that file before you change the same thing, and tell the user.
- The card's picture is `pictures/cover.png` in the work folder (else another picture there, the menu picture or the 3D model). Put a good one from the game there, 16:9. A mod that is built but not installed is shown greyed.
- A mod is complete there when its work folder has the form described above; .blend files, .txt lists and `go.cmd` then get buttons.
- **You may change Mod Studio itself.** When you make something it can't show or edit well yet (enemies, cutscenes, conversations, motions, effects, new areas, anything), add a page or a better view for it as part of your work. Until then it is still readable under Files.
  - What a mod contains: `contents` in `lib/studio.py`. Data for one thing: a function there plus a line in `WORK` of `studio/worker.py`. The view: a line in `KINDS` and in `entries` of `data.rs` (name, icon, how it is listed), then in `views.rs` a line in `Page`, one in `open_entry` (ask the engine), one in `stage` (the middle), one in `details` (the right side, with `section`, `prop`, `Axes`) and one in `steps` (what 'Save change' sends).
  - A new kind of edit: a new `do` in `run` (and in `files_of` if it touches several files), so that drafts, undo, 'Put in the game' and rebuilds keep working. Never write to an installed mod directly.
  - The look is plain and professional like the Unity editor: flat greys, small letters, square edges, grey icons, one quiet blue only for what is chosen or matters. Toolbar, Contents, view in the middle, Details, everything inside, Log; new things go into these panels. Take colours from `look.rs` and its parts (`tabs`, `section`, `prop`, `Axes`, `button`), no own ones.
  - Keep it small and plain: no new libraries, simple words. The window must never wait for the engine: `ask` and `open_with` give the answer to a closure later. Restart it after changing Python files. Then run both checks and look at the pictures yourself.

## Library (`modkit/lib`, for your own scripts)
`files` get/put inside packs · `fast` dec/enc (Yaz0) · `nx` read packs and BYML · `wr` write packs, BYML, texts · `text` any file as JSON and back · `ptree` parameter files · `bntx` textures · `mesh`, `objects`, `items` new things · `ui` panels · `world` the map · `sound`, `wavdec` sounds · `fmaa`, `linkread` models, skeletons, motions · `player` Link in Blender and back · `animfile` write motions · `evfl` event scripts · `land`, `solids` new ground and what is solid on it · `mapdraw` the Slate's map · `rules` checks model files · `code_` the game's program · `bench` the test copy · `mod` build and install · `studio` Mod Studio
Also: `combine` several mods together · `edit`, `work` the commands set/label and open/apply · `show`, `search` any file as text, word search · `rooms` shrine rooms and their solid shapes · `terrain` height of any place · `testworld`, `play` the test world, hidden or for the user · `savefile` values in a copied save · `sampler` busiest routines · `xlink` sound and effect events · `live` what Mod Studio shows of your work · `project` big projects · `paths`, `setup`, `share` settings, first start, clean copy. Inner parts: `aamp`, `fres`, `flyt`, `rlt`, `nsomake`, `player_blender`.

Learned something new that helps everybody? Add it in one line **to the section it belongs to** (not at the end of the file), without names from the user's own mods.
