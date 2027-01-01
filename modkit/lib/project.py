"""A big project (a story, an area, a boss ...) that many chats work on. Only a shared memory: it does not say what can be made or how."""
from pathlib import Path; from paths import *
def new(P):
    assert not P.exists(),f'{P} exists already'; (P/'parts').mkdir(parents=True); (P/'pictures').mkdir(); n=P.name
    (P/'PLAN.md').write_text(f'''# {n}: the plan
Written together with the user. Nothing here is built before the user has agreed to it; what they direct in detail goes in word for word.

## Idea

## Story, in order

## Characters, places, enemies, items

## What of the original game changes
(only what the user asked for)

## Agreed with the user
''',encoding='utf-8')
    (P/'STATE.md').write_text(f'''# {n}: where it stands
Every chat reads this first and updates it before it ends.

| Part | State (idea, planned, being built, tested hidden, installed) | Who is on it | Files | Not tested |
|---|---|---|---|---|

## Next

## Questions for the user

## Decisions and why

## Names and numbers in use
(actor names, flags, event names, map object ids, code slots; so two parts never clash)
''',encoding='utf-8')
    (P/'README.md').write_text(f'''# {n}
- Start of every chat: read `modkit/GUIDE.md`, `PLAN.md`, `STATE.md`.
- Each part is its own mod folder under `parts/`, so several chats can work at the same time: one chat, one part. Before starting, put your part and yourself in the table in STATE.md. Files that several parts need (item list, texts, quests, flags, a map square, shared packs) are changed by one chat at a time: note it in STATE.md, build on the version with `--on`.
- Not sure, or it looks impossible in the game: ask the user right away, with the options.
- Progress for the user: pictures (put them in `pictures/`) and when a part is really done. No videos unless they ask.
- When the tools can't do something: add it to the kit, and a line in the guide.
''',encoding='utf-8')
    print('project started:',P)
