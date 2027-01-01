"""Hidden test copy of the game: no window, no sound, no input from the user, own copies of saves, settings and mods. Never touches a game the user is playing."""
import sys,os,subprocess,shutil,socket,json,time,re,struct; from pathlib import Path; from paths import *
LIMIT=int(os.environ.get("KIT_WAIT","75")); PORT=int(os.environ.get('KIT_PORT','7790')); D=BENCH/'data'; LOG=BENCH/'game.log'; PID=BENCH/'pid.txt'; SHOTS=BENCH/'shots'; WAV=BENCH/'sound.wav'; MAIN=0x7000000000
def running():
    """process numbers of every open copy of the game. Asks Windows directly: starting 'tasklist' flashes a black window when Mod Studio does it"""
    import ctypes as c; from ctypes import wintypes as w
    class E(c.Structure): _fields_=[('size',w.DWORD),('use',w.DWORD),('pid',w.DWORD),('heap',c.c_size_t),('module',w.DWORD),('threads',w.DWORD),('parent',w.DWORD),('pri',c.c_long),('flags',w.DWORD),('exe',c.c_wchar*260)]
    k=c.WinDLL('kernel32',use_last_error=True); k.CreateToolhelp32Snapshot.restype=w.HANDLE; k.CreateToolhelp32Snapshot.argtypes=[w.DWORD,w.DWORD]; k.CloseHandle.argtypes=[w.HANDLE]
    for f in(k.Process32FirstW,k.Process32NextW): f.argtypes=[w.HANDLE,c.POINTER(E)]; f.restype=w.BOOL
    h=k.CreateToolhelp32Snapshot(2,0); L=[]
    if h==w.HANDLE(-1).value: raise c.WinError(c.get_last_error())          # never answer 'closed' without knowing
    try:
        e=E(); e.size=c.sizeof(E); ok=k.Process32FirstW(h,c.byref(e))
        if not ok: raise c.WinError(c.get_last_error())
        while ok:
            if e.exe.lower()=='savagewind.exe': L.append(e.pid)
            ok=k.Process32NextW(h,c.byref(e))
    finally: k.CloseHandle(h)
    return L
def mine():
    return PID.exists() and int(PID.read_text()) in running()
def cmd(line,t=8):
    """one command to the test copy; the answer as a dictionary"""
    with socket.create_connection(('127.0.0.1',PORT),t) as c:
        c.settimeout(t); c.sendall((line+'\n').encode()); b=b''
        while b'\n' not in b:
            x=c.recv(65536)
            if not x: break
            b+=x
    return json.loads(b)
def setup():
    if (D/'cache').exists() and (D/'extracted/romfs').exists(): return
    print('setting up the hidden test copy (once; needs about 1.8 GB) ...'); X=D/'extracted'; X.mkdir(parents=True,exist_ok=True)
    for n in('romfs','exefs'):          # links to the real game files: read only. To delete the test copy, use 'kit.py test clean', which removes only the links
        if not (X/n).exists(): subprocess.run(['cmd','/c','mklink','/J',str(X/n),str(GAME/'extracted'/n)],check=True,capture_output=True,creationflags=0x08000000)
    for n in('swgame.dll','swgame.dll.id'): shutil.copy2(GAME/'extracted'/n,X/n)
    shutil.copytree(GAME/'cache',D/'cache',dirs_exist_ok=True)
def clean():
    if mine(): stop()
    for n in('romfs','exefs'):
        if (D/'extracted'/n).exists(): os.rmdir(D/'extracted'/n)            # removes the link, not the files behind it
    if any((D/'extracted'/n).exists() for n in('romfs','exefs')): raise SystemExit('the links could not be removed: nothing deleted')
    shutil.rmtree(BENCH,ignore_errors=True); print('test copy removed')
def enabled(): import combine; return combine.on()
def start(mods=(),only=False,fps=FPS,size='1280x720',save=None,keep=False,god=True,place=None):
    """mods: folders to test, highest priority first; the user's own mods are added below them unless only=True"""
    if running():
        if not mine(): raise SystemExit('Savage Wind is open and it is not the test copy: the user may be playing. Not starting a test.')
        stop()
    setup(); mods=[Path(m).resolve() for m in mods]; names=[m.name for m in mods]; shutil.rmtree(D/'mods',ignore_errors=True); (D/'mods').mkdir()
    L=mods+([] if only else [MODS/n for n in enabled() if n not in names and (MODS/n).exists()])
    if L: import combine; t=CACHE/'together'/combine.NAME; combine.build(L,t); L=[t]+L          # like in the user's game: what they share is put together
    if place: import testworld; L=[testworld.build(L)]+L
    for m in L: shutil.copytree(m,D/'mods'/m.name)
    (D/'mods.txt').write_text('# test\n'+''.join(f'1 {m.name}\n' for m in L),encoding='utf-8'); sv=BENCH/'save'
    if not (keep and sv.exists()): shutil.rmtree(sv,ignore_errors=True); shutil.copytree(save or GAME/'save',sv)
    if place: testworld.save(sv)
    t=(GAME/'savagewind.ini').read_text(encoding='utf-8')
    for k,v in dict(window_size=size,frame_rate=fps,volume='0.00',frame_generation=0,perf_overlay='off',fullscreen=0,upscaler='off',god_mode=int(god)).items(): t=re.sub(rf'(?m)^{k} = .*$',f'{k} = {v}',t)
    ini=BENCH/'settings.ini'; ini.write_text(t,encoding='utf-8')
    e=dict(os.environ,SAVAGEWIND_NO_LAUNCHER='1',SAVAGEWIND_HIDDEN='1',SAVAGEWIND_NO_AUDIO='1',SAVAGEWIND_NO_USER_INPUT='1',SAVAGEWIND_SAVE_DIR=str(sv),SAVAGEWIND_SETTINGS=str(ini),SAVAGEWIND_CONTROL=str(PORT),SAVAGEWIND_AUDIO_WAV=str(WAV),SAVAGEWIND_DATA_ROOT=str(D))
    p=subprocess.Popen([str(GAME/'savagewind.exe'),'run','--no-launch-flags'],cwd=GAME,env=e,stdout=open(LOG,'wb'),stderr=subprocess.STDOUT,stdin=subprocess.DEVNULL,creationflags=0x08000000|0x00000200); PID.write_text(str(p.pid)); t0=time.time(); up=False
    while time.time()-t0<LIMIT:
        if p.poll() is not None: print(problems()); raise SystemExit(f'the game stopped while starting. Log: {LOG}')
        try:
            if not up: cmd('ping'); up=True
            if cmd('state')['data'].get('frame',0)>200:
                if cmd('pos').get('ok'): break
                cmd('press a 6')
        except (OSError,ValueError,KeyError): pass
        time.sleep(.5)
    else: raise SystemExit(f'the game started but no save was loaded within {LIMIT} s. Log: {LOG}')
    for c in('time set 12','time freeze','weather clear'): cmd(c)
    time.sleep(1.5); print(f'in the world after {time.time()-t0:.0f} s, mods: '+', '.join(m.name for m in L)); print(problems() or 'no problems in the log')
def problems():
    t=LOG.read_text(errors='replace') if LOG.exists() else ''; L=[l[:220] for l in t.splitlines() if re.search(r'\*\*\* exception|FATAL|\[codemods\].*(left out|not applied|isn.t)|DAMAGED|guest frames|^\[mods\].*problem',l)]; return '\n'.join(L)
def stop():
    if not mine(): print('no test copy is running'); return
    try: cmd('exit')
    except (OSError,ValueError): pass
    for _ in range(20):
        if not mine(): break
        time.sleep(.3)
    else: subprocess.run(['taskkill','/f','/pid',PID.read_text()],capture_output=True,creationflags=0x08000000)
    PID.unlink(missing_ok=True); print('test copy closed')
def snap(name,box=None):
    from PIL import Image; f=D/'kitshot.png'; f.unlink(missing_ok=True); r=cmd('shot kitshot.png'); t=time.time(); im=None
    while time.time()-t<8:
        time.sleep(.12)
        try: im=Image.open(f); im.load(); break
        except Exception: im=None
    if im is None: print('no picture:',r); return
    im=im.convert('RGB'); im=im.crop(box) if box else im; SHOTS.mkdir(parents=True,exist_ok=True); o=SHOTS/(name+'.png'); im.save(o); f.unlink(missing_ok=True); print('picture',o,im.size); import live; live.say('Took a picture',pic=o.name)
def do(s):
    """commands separated by ';'. Extra ones: wait <s> | snap <name> [x0 y0 x1 y1] | pouch | box; the rest goes to the game ('help' lists them)"""
    if not mine(): raise SystemExit("no test copy is running: use 'kit.py test start'")
    for c in filter(None,map(str.strip,s.split(';'))):
        w=c.split()
        if w[0]=='wait': time.sleep(float(w[1]))
        elif w[0]=='snap': snap(w[1],tuple(map(int,w[2:6])) if len(w)>5 else None)
        elif w[0]=='pouch': pouch()
        elif w[0] in('at','item','equip','gear','spawn','show','clear','sheet','photo'): import testworld; testworld.word(w)
        elif w[0]=='help':
            import testworld; print("in the test world (kit.py test world):\n"+testworld.WORDS+"\nthe game's own:")
            for x in cmd('help')['data']['commands']: print(f"{x['name']} {x['args']} - {x['help']}")
        else:
            r=cmd(c); 
            if not r.get('ok') or w[0] not in('press','hold','release','stick','look'): print(c,'->',json.dumps(r.get('data') if r.get('ok') else r,ensure_ascii=False)[:1500])
    if not mine(): print('THE GAME CRASHED\n'+problems())
def mem(a,n,t='u64'):
    """reads game memory; a below 0x70000000 counts from the start of the game's program"""
    a+=MAIN if a<0x70000000 else 0; z=dict(u64=8,s64=8,f64=8,u32=4,s32=4,f32=4,u16=2,u8=1)[t]; out=[]
    while n>0: k=min(n,256//z); d=cmd(f'mem read {a:#x} {k*z} {t}')['data']; out+=[(float if t[0]=='f' else int)(d[f'value.{i}']) for i in range(k)]; a+=k*z; n-=k
    return out
def text(p,n=48): return bytes(mem(p,n,'u8')).split(b'\0')[0].decode('latin1')
def pouch():
    m=mem(mem(0x1d67af0,1)[0],1)[0]; x=mem(m+0x70,1)[0]; T={0:'weapon',1:'bow',2:'arrow',3:'shield',4:'head',5:'upper',6:'lower',7:'material',8:'food',9:'key'}
    while x!=m+0x68: i=x-8; t,_,v=mem(i+0x18,3,'s32'); print(f"{T.get(t,t):9}{text(mem(i+0x30,1)[0]):34} value {v}{'  equipped' if mem(i+0x24,1,'u8')[0] else ''}"); x=mem(x+8,1)[0]
