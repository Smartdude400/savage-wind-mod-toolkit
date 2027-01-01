"""A clean copy of the kit for other people: only what is needed, and nothing from the game or about the user."""
import re,shutil,getpass,json; from pathlib import Path; from paths import *
TAKE=['GUIDE.md','README.md','addresses.json','kit.py','refs.py','blender_export.py','lib','studio','template','examples','testworld']; LEAVE={'__pycache__','drafts','studio.log','mod','target','Mod Studio.exe'}; EXT={'.rs','.toml','.lock','.ld','.md','.json','.py','.c','.h','.S','.ld','.dll','.js','.html','.txt','.cmd'}
MAGIC=[b'Yaz0',b'SARC',b'BNTX',b'FRES',b'AAMP',b'MsgStdBn',b'YB\2\0',b'BARS',b'FWAV',b'FLYT',b'NSO0',b'RSTB',b'BFEVFL']
def words():
    """what must not be in it: the user's name and folders, the names of their mods"""
    W={getpass.getuser(),Path.home().name,str(ROOT),ROOT.as_posix(),str(Path.home()),Path.home().as_posix(),PROJECTS.name if PROJECTS.name!='mods' else ''}; W|={p.name for p in MODS.glob('*') if p.is_dir()} if MODS.exists() else set()
    if PROJECTS.exists(): W|={q.name for q in PROJECTS.glob('*/mod/*') if q.is_dir()}|{q.parents[1].name for q in PROJECTS.glob('*/mod/*') if q.is_dir()}
    W-=PUBLIC; W|=set(CONF.get('share_never',[])); return sorted(w for w in W if len(w)>3 and not w.startswith('Example '))
OK=('mods/car/speed_strip.png','mods/car/strip_shapes.png','mods/mob_spawner/spawner_ui.png','mods/car/download/2022_shotgun_67_mustang_fastback_weaver_customs.glb','.gitignore')          # own artwork, and the car model with its free licence
def look(D,L=None):
    bad=[]; W=words()
    for f in sorted(L if L is not None else (x for x in D.rglob('*') if x.is_file())):
        b=f.read_bytes(); n=f.relative_to(D).as_posix()
        ok=n in OK or n.startswith('docs/images/') and f.suffix in('.png','.jpg')
        if not ok and f.suffix not in EXT: bad.append(f'{n}: an unexpected kind of file')
        if not ok and (any(b.startswith(m) for m in MAGIC) or len(b)>400_000): bad.append(f'{n}: looks like game data')
        t=b.decode('utf-8','replace').lower()
        if f.suffix in('.png','.jpg') and re.search(r'[a-z]:\\[\w .-]{3,}\\[\w .-]{2,}',t): bad.append(f'{n}: has a folder path of your computer in it (open it and save it again without extra data)')
        for w in W:
            if re.search(r'(?<![a-z0-9])'+re.escape(w.lower())+r'(?![a-z0-9])',t) or w.lower() in n.lower(): bad.append(f'{n}: contains "{w}"'+(f' (line {t[:t.find(w.lower())].count(chr(10))+1})' if w.lower() in t else ''))
    return bad
def run(D):
    assert not D.exists() or not any(D.iterdir()),f'{D} is not empty: give a new folder'; assert ROOT not in D.parents or D.parent==ROOT,'choose a folder outside the kit'
    ign=lambda d,n:[x for x in n if x in LEAVE or x.endswith(('.pyc','.log'))]
    for n in TAKE:
        s=KIT/n; o=D/'modkit'/n; o.parent.mkdir(parents=True,exist_ok=True); shutil.copytree(s,o,ignore=ign) if s.is_dir() else shutil.copy2(s,o)
    for n in('template/romfs','template/source'): (D/'modkit'/n).mkdir(exist_ok=True)
    k=ROOT/'.claude/skills/botw-art-style'
    if k.exists(): shutil.copytree(k,D/'.claude/skills/botw-art-style',ignore=ign)
    if (ROOT/'Mod Studio.cmd').exists(): shutil.copy2(ROOT/'Mod Studio.cmd',D)
    shutil.copy2(KIT/'README.md',D/'README.md'); b=look(D)
    if b: shutil.rmtree(D); raise SystemExit('NOT made: this must be cleaned first (put private things into MY_NOTES.md):\n  '+'\n  '.join(b[:40]))
    F=[f for f in D.rglob('*') if f.is_file()]; print(f'made {D}\n{len(F)} files, {sum(f.stat().st_size for f in F)/1024:.0f} KB. Checked: no game data, no names of yours or your mods.')
PUBLIC={'Fastback Car','Fastback Shrine','Mob Spawner','All mods together','car','car_shrine','mob_spawner'}          # mods that belong to this repository
def upload():
    """looks through everything git would upload"""
    import subprocess; r=subprocess.run(['git','ls-files','-co','--exclude-standard','-z'],cwd=ROOT,capture_output=True)
    if r.returncode: raise SystemExit('this folder is not a git repository yet (git init)')
    L=[p for p in(ROOT/x for x in r.stdout.decode('utf-8').split('\0') if x) if p.is_file()]; b=look(ROOT,L); print('\n'.join('PROBLEM  '+x for x in b) or f'{len(L)} files, {sum(p.stat().st_size for p in L)/1e6:.1f} MB: no game files and none of your names found'); return not b
