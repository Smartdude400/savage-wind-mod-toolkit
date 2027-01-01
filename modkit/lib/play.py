"""The test world for the user to play in: the game as they know it (own window, picture settings, sound and controls), with their switched-on mods and a copy of their save. Nothing goes back into the real save.   python play.py [--hidden: only for checks]
It is not marked as a test copy, so 'kit.py test' never closes it."""
import sys,os,shutil,subprocess,time; from pathlib import Path; import bench,testworld; from paths import *
def say(t): print(t,flush=True)
def start(hidden=False):
    if bench.running(): raise SystemExit('Savage Wind is already open. Close it first, then start this again.')
    bench.setup(); L=[MODS/n for n in bench.enabled() if (MODS/n).exists()]; say('Your mods: '+(', '.join(m.name for m in L) or 'none')); say('Putting them together and building the test world ...'); import combine; t=CACHE/'together'/combine.NAME; L and combine.build(L,t); L=[t]*bool(L)+L; L=[testworld.build(L)]+L; d=bench.D; shutil.rmtree(d/'mods',ignore_errors=True); (d/'mods').mkdir()
    for m in L: shutil.copytree(m,d/'mods'/m.name)
    (d/'mods.txt').write_text('# test world\n'+''.join(f'1 {m.name}\n' for m in L),encoding='utf-8'); sv=bench.BENCH/'play_save'; shutil.rmtree(sv,ignore_errors=True); shutil.copytree(GAME/'save',sv); testworld.save(sv); ini=bench.BENCH/'play_settings.ini'; shutil.copy(GAME/'savagewind.ini',ini)
    e=dict(os.environ,SAVAGEWIND_NO_LAUNCHER='1',SAVAGEWIND_SAVE_DIR=str(sv),SAVAGEWIND_SETTINGS=str(ini),SAVAGEWIND_CONTROL=str(bench.PORT),SAVAGEWIND_DATA_ROOT=str(d))
    if hidden: e.update(SAVAGEWIND_HIDDEN='1',SAVAGEWIND_NO_AUDIO='1',SAVAGEWIND_NO_USER_INPUT='1')
    log=bench.BENCH/'play.log'; p=subprocess.Popen([str(GAME/'savagewind.exe'),'run','--no-launch-flags'],cwd=GAME,env=e,stdout=open(log,'wb'),stderr=subprocess.STDOUT,stdin=subprocess.DEVNULL,creationflags=0x00000200|(0x08000000 if hidden else 0)); say('Starting the game. Please press nothing until you stand in the test world (about half a minute) ...'); t0=time.time(); up=False
    while time.time()-t0<150:
        if p.poll() is not None: raise SystemExit(f'The game stopped while starting. Log: {log}')
        try:
            if not up: bench.cmd('ping'); up=True
            if bench.cmd('state')['data'].get('frame',0)>200:
                if bench.cmd('pos').get('ok'): break
                bench.cmd('press a 6')
        except (OSError,ValueError,KeyError): pass
        time.sleep(.5)
    else: say('No save was loaded by itself. Please choose it in the game.'); return p
    for c in('time set 12','weather clear'): bench.cmd(c)
    say(f'You are in the test world ({time.time()-t0:.0f} s). Nothing you do here changes your real save.'); return p
if __name__=='__main__': start('--hidden' in sys.argv)
