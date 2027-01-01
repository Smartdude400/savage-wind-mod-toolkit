"""Game files, also inside packs. A path goes into a pack with '//':  Pack/Bootup.pack//Layout/Common.sblarc//blyt/MainScreen_00.bflyt"""
import sys,json,time; from pathlib import Path; from paths import *; from fast import dec,enc; from nx import sarc
PACK=('pack','sbactorpack','sblarc','ssarc','sarc','sbeventpack','beventpack','sbmapunit','genvb','blarc','bactorpack')
_c={}
def base(mods=()):
    """where a top-level file is read from: the given mod folders first (highest priority first), then the game"""
    return [Path(m)/'romfs' if (Path(m)/'romfs').exists() else Path(m) for m in mods]+[ROMFS]
def raw(path,mods=()):
    """bytes exactly as stored"""
    top,*rest=path.replace('\\','/').split('//'); f=next((b/top for b in base(mods) if (b/top).exists()),None)
    if f is None: raise SystemExit(f'not in the game: {top}   (try: kit.py find {Path(top).name})')
    k=str(f)
    if rest:
        if k not in _c: _c[k]=sarc(dec(f.read_bytes()))
        d=_c[k]
        for i,r in enumerate(rest):
            if r not in d: raise SystemExit(f'not in {"//".join([top]+rest[:i])}: {r}')
            b=d[r]
            if i<len(rest)-1: k+='//'+r; d=_c.setdefault(k,None) or _c.__setitem__(k,sarc(dec(b))) or _c[k]
        return b
    return f.read_bytes()
def get(path,mods=()): return dec(raw(path,mods))
def index(fresh=False):
    """every file name, also inside packs. The first time takes about a minute; after that it is instant"""
    p=CACHE/'files.txt'
    if p.exists() and not fresh: return p.read_text(encoding='utf-8').splitlines()
    print('making the file list (once, about a minute) ...',file=sys.stderr); out=[]
    def go(d,pre):
        for n,b in d.items():
            out.append(pre+n)
            if n.rsplit('.',1)[-1] in PACK:
                try: go(sarc(dec(b)),pre+n+'//')
                except Exception: pass
    for f in sorted(ROMFS.rglob('*')):
        if f.is_file():
            n=f.relative_to(ROMFS).as_posix(); out.append(n)
            if n.rsplit('.',1)[-1] in PACK:
                try: go(sarc(dec(f.read_bytes())),n+'//')
                except Exception: pass
    p.write_text('\n'.join(out),encoding='utf-8'); return out
def put(mod,path,data,mods=()):
    """writes a file into a mod folder; for a file inside a pack, the whole pack is copied into the mod (from the given mods or the game) and repacked"""
    from sound import sarc_like; import struct
    parts=path.split('//'); M=Path(mod)/'romfs'
    def pack(old,new): 
        if old[:4]==b'Yaz0' and new[:4]!=b'Yaz0': return enc(new,struct.unpack_from('>I',old,8)[0])
        return new
    def go(oldb,rest):
        if not rest: return pack(oldb,data)
        o=dec(oldb); d=sarc(o); old=d.get(rest[0]); assert old is not None,rest[0]; d[rest[0]]=go(old,rest[1:]); n=sarc_like(o,d); assert sarc(n)==d; return pack(oldb,n)
    f=M/parts[0]; src=[mod]+list(mods); f.parent.mkdir(parents=True,exist_ok=True)
    try: old=raw(parts[0],src)
    except SystemExit:
        if len(parts)>1: raise
        old=b''
    f.write_bytes(go(old,parts[1:])); return f
