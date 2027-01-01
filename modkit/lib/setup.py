"""First start on a computer: finds or takes the game folder, checks everything, writes settings.json and MY_NOTES.md."""
import json,sys,importlib.util; from pathlib import Path; import paths as P
GAMEID='cd57b23fa4bbad65803d9788c01821ee'                       # the program of version 1.9.0
def candidates():
    seen=[P.GAME]+[d for b in(P.ROOT,P.ROOT.parent,Path.home()/'Downloads',Path.home()/'Desktop',Path.home()/'Games') if b.exists() for d in [*b.glob('*/'),*b.glob('*/*/')]]
    return [d for d in seen if (d/'savagewind.exe').exists()]
def notes():
    f=P.KIT/'MY_NOTES.md'
    if not f.exists(): f.write_text((P.KIT/'template/MY_NOTES.md').read_text(encoding='utf-8'),encoding='utf-8')
    return f
def run(a):
    bad=0; say=lambda ok,t,h='':(print(('ok      ' if ok else 'MISSING ')+t+('' if ok else '\n        '+h)),ok)[1]
    for m,n in(('numpy','numpy'),('scipy','scipy'),('PIL','pillow'),('capstone','capstone')): bad+=not say(importlib.util.find_spec(m) is not None,f'Python package {n}',f'python -m pip install {n}')
    g=Path(a[0]).resolve() if a else next(iter(candidates()),None); g=g if g and (g/'savagewind.exe').exists() else (g/'Savage Wind' if g and (g/'Savage Wind/savagewind.exe').exists() else None)
    if not say(g is not None,f'Savage Wind{": "+str(g) if g else ""}','give its folder: python kit.py setup "C:/path/to/Savage Wind"'): return False
    r,x=g/'extracted/romfs',g/'extracted/exefs/main'; bad+=not say((r/'Actor/ActorInfo.product.sbyml').exists(),'your unpacked game files (extracted/romfs)','start Savage Wind once and let it unpack your own copy of the game')
    if say(x.exists(),'the game\'s program (extracted/exefs/main)','the same: Savage Wind unpacks it from your own copy'):
        with x.open('rb') as f: v=f.read(0x60)[0x40:0x60].hex()
        bad+=not say(v.startswith(GAMEID),'game version 1.9.0','another version: models, textures, texts and numbers can still be changed, but code mods and addresses are only for 1.9.0')
    else: bad+=1
    bad+=not say((r/'Pack/Bootup_USen.pack').exists(),'English (US) texts','the text tools use Pack/Bootup_USen.pack; other languages need small changes in lib/')
    b=P.blender(); say(b is not None and b.exists(),f'Blender{": "+str(b) if b else ""}   (only for own 3D models)','https://www.blender.org, or set "blender" in modkit/settings.json')
    c=dict(P.CONF); c['game']=str(g).replace('\\','/'); c.setdefault('projects','mods'); c.setdefault('fps',60); P.SETTINGS.write_text(json.dumps(c,indent=1),encoding='utf-8'); q=P._p(c['projects']); q.mkdir(exist_ok=True); n=notes()
    print(f'\nsettings: {P.SETTINGS}\nyour mods go into: {q}\nyour own notes: {n}\n'+('Ready. Try:  python kit.py find Weapon_Sword_001' if not bad else 'Some things above are missing.')); return not bad
