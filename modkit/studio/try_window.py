"""Tries the window (app/) by itself, off the screen, on throwaway mods: opens every kind of thing, clicks, changes, saves, undoes. Your own mods and drafts are not touched.
try_window.py <folder for the throwaway mods and pictures> [list.txt]   (an empty or new one. Without a list: fresh mods, its own commands, and it says what passed. With a list: the mods stay as the last run left them)"""
import sys,os,shutil,subprocess,json; from pathlib import Path; H=Path(__file__).resolve().parent; F=Path(sys.argv[1]).resolve(); exe=H/'Mod Studio.exe'
if (F/'KITTEST').exists() and len(sys.argv)<3: shutil.rmtree(F)          # its own list needs fresh mods
if not (F/'KITTEST').exists():
    s=(H/'test_studio.py').read_text(encoding='utf-8').split('\n'); a=next(k for k,l in enumerate(s) if l.startswith('for d,n in((')); q=next(l for l in s if l.startswith("M=items.fresh(F/'work'/quest")); q=q[:q.index('s.fresh(); z=')].strip().strip(';')
    exec(compile('\n'.join(s[:a])+'\n'+s[a].split('; c=s.contents')[0]+'\n'+q,str(H/'test_studio.py'),'exec'),{'__file__':str(H/'test_studio.py'),'__name__':'x'})
out=F/'pictures'; mine=sys.argv[2:]
LIST='''shot 1 home
open Example Sword
state
shot 2 item
show models 0
shot 3 model
show pictures Alb
shot 4 picture
show texts 0
shot 5 text
open Example Table
show places 0
shot 6 map
open Example Panel
show screens 0
shot 7 screen
show files 0
shot 8 file
open Example Quest
show quests 0
shot 9 quest
open Example Sword
expect parts 18
expect waiting 0
click 1209 403
key ctrl+A
type 31
key Enter
shot e1 attack
expect "value":31
save
expect waiting 1
expect unsaved false
show models 0
click 1210 187
key ctrl+A
type 150
key Enter
shot e2 bigger
save
expect waiting 2
show pictures Alb
drag 420 200 560 420
shot e3 painted
expect "do":"pic"
save
expect waiting 3
show pictures Alb
shot e4 kept
undo
expect waiting 2
show texts Name
click 600 103
key End
type  of Testing
expect of Testing
save
expect waiting 3
open Example Table
show places 0
click 1184 132
key ctrl+A
type 1000
key Enter
save
expect waiting 1
shot e5 moved
open Example Panel
show screens 0
drag 340 505 540 315
expect "do":"pane"
shot e6 dragged
save
expect waiting 1
open Example Quest
show quests 0
click 400 118
key End
type !!
save
expect waiting 1
show files 0
shot e7 file
open Example Panel
show pictures 0
drag 400 540 700 560
expect unsaved false
drag 400 300 700 340
expect unsaved true
click 158 18
wait 1
shot e9 leave
expect mod "Example Panel"
key Escape
open @game
click 200 643
type lynel
key Enter
wait 1
shot e8 game
expect found'''
l=Path(mine[0]) if mine else F/'list.txt'
if not mine: l.write_text(LIST,encoding='utf-8')
e=dict(os.environ,MOD_STUDIO_TEST=str(F)); r=subprocess.run([str(exe),'--check',str(out),str(l)],env=e,timeout=280); t=(out/'check.txt').read_text(encoding='utf-8'); print(t); sys.exit(r.returncode or 'FAIL' in t or 'finished' not in t)
