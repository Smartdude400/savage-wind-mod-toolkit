# Modding kit for Breath of the Wild in Savage Wind
Tools and notes that let an AI helper make mods with you: items, objects, screens, programs, bigger projects. It contains no game files: you use your own copy of the game.

## What you need
- Windows, and Savage Wind with your own game (version 1.9.0) unpacked by it
- Python 3.12 or newer, then in a terminal: `python -m pip install numpy scipy pillow capstone`
- An AI helper that can run commands on your computer, for example Claude Code
- For your own 3D models, animations and scenes: Blender. For building Mod Studio as a program of its own: Rust (without it, it opens in the browser)

## Start
1. Put these files into a folder of your choice, for example `C:\botw-mods`. The game may be anywhere.
2. In that folder: `python modkit/kit.py setup "C:\path\to\Savage Wind"`. It checks everything and says what is missing.
3. Open the folder with your AI helper and say what you want to make. Add: "Read modkit/GUIDE.md first."
4. `Mod Studio.cmd` opens a window where you switch your mods on and off, start the game (Play), look at your mods and change them.

## What is what
- `modkit/GUIDE.md`: how everything works, for the AI. General, can be shared.
- `modkit/MY_NOTES.md`: your wishes and your mods. Private.
- `modkit/kit.py`: the tool (`python modkit/kit.py help`)
- `modkit/examples`: three small mods made from plain shapes
- `.claude/skills/botw-art-style`: how things in the game look, so new things fit in

## Good to know
- Finished mods and the folders `modkit/cache`, `modkit/bench` and `modkit/backups` hold data from your game and your saves: don't share them. To pass the kit on, use `python modkit/kit.py share "C:\new folder"`.
- To remove the hidden test copy use `python modkit/kit.py test clean`, never the Explorer.
- A fan project, not connected to Nintendo.
