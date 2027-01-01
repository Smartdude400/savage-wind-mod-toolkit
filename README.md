![Breath of the Wild Modkit](docs/images/banner.png)

Tools for making *Breath of the Wild* mods with an AI helper. For game version 1.9.0 in **Savage Wind**, a PC recompilation.

There are no game files in here. You need your own copy of the game.

## What's inside

- **The kit** (`modkit`): finds and changes game files, makes new items, models, screens and programs, tests them in a hidden copy of the game and installs them.
- **The guide** (`modkit/GUIDE.md`): how the game's files work. Your AI helper reads this first.
- **The look skill** (`.claude/skills/botw-art-style`): how things in the game look, measured, so that new things fit in.
- **Mod Studio**: a window to switch mods on and off and change them.

![Mod Studio with the example sword](docs/images/studio_item.png)

## Start

You need Windows, [Python](https://www.python.org) 3.12 or newer, and Savage Wind with your own game unpacked by it. For 3D models also [Blender](https://www.blender.org) 5.2.

1. Download this repository.
2. Open a terminal in its folder:
   ```
   python -m pip install numpy scipy pillow capstone
   python modkit/kit.py setup "C:\path\to\Savage Wind"
   ```
3. Open the folder with an AI helper that can run commands, for example Claude Code. Say what you want to make, and add: "Read modkit/GUIDE.md first."

`python modkit/kit.py help` lists all commands. `Mod Studio.cmd` opens the window. It runs in the browser, unless you build it as a program with Rust (`modkit/studio/app/build.cmd`).

Made with it: [Fastback](https://github.com/Smartdude400/botw-fastback-mods), a car and a shrine.

## Before you share a mod

Finished mods hold data from your game, so don't upload them. Share the scripts that make them. `python modkit/kit.py check-upload` looks for game files and your name.

---

A fan project, not connected to Nintendo. *The Legend of Zelda* and *Breath of the Wild* belong to Nintendo. Banner font: The Wild Breath of Zelda by Chequered Ink.
