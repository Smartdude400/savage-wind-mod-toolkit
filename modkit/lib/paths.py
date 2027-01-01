"""Where things are. The kit finds itself; the rest can be set in modkit/settings.json (written by 'kit.py setup'):
{"game": "folder of Savage Wind", "projects": "folder for your own mods", "blender": "...blender.exe", "fps": 60, "folders": {"Mod name": {"folder": "...", "blends": ["x.blend"]}}, "share_never": ["words that must not be in a shared copy"]}"""
import sys,os,json; from pathlib import Path
LIB=Path(__file__).resolve().parent; KIT=LIB.parent; ROOT=KIT.parent; SETTINGS=KIT/'settings.json'
CONF=json.loads(SETTINGS.read_text(encoding='utf-8')) if SETTINGS.exists() else {}
def _p(v): p=Path(v); return p if p.is_absolute() else ROOT/p
GAME=_p(os.environ.get('BOTW_GAME') or CONF.get('game') or 'SavageWind/Savage Wind')      # Savage Wind's folder
PROJECTS=_p(CONF.get('projects') or 'mods'); FPS=int(CONF.get('fps',60))
def blender():
    v=os.environ.get('BLENDER') or CONF.get('blender')
    if v: return Path(v)
    L=sorted(Path(os.environ.get('ProgramFiles','C:/Program Files')).glob('Blender Foundation/*/blender.exe')); return L[-1] if L else None
ZIG=GAME/'zig/zig.exe'; ROMFS=GAME/'extracted/romfs'; EXEFS=GAME/'extracted/exefs'; MODS=GAME/'mods'; CACHE=KIT/'cache'; BENCH=KIT/'bench'; CACHE.mkdir(exist_ok=True)
