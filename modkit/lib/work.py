"""open / apply: a mod's 'edit' folder mirrors the game. Structured files are JSON text there (<name>.json), everything else is the plain file.
A folder called '@' means 'inside this pack'. Anything new put there is added to the pack, or becomes a new file or a new pack: there is no fixed list of what can be made."""
import json,struct,hashlib; from pathlib import Path; from paths import *; import files,text; from fast import dec,enc; from nx import sarc
def place(mod,path): return Path(mod)/'edit'/path.replace('//','/@/').replace('/@//','/@/~/')
def path_of(mod,f): p=f.relative_to(Path(mod)/'edit').as_posix(); return p.replace('/@/~/','///').replace('/@/','//')
def open_(mod,path,on=()):
    d=files.get(path,[mod]+list(on)); j=text.to_json(d); f=place(mod,path); f=f.with_name(f.name+'.json') if j else f; f.parent.mkdir(parents=True,exist_ok=True)
    if j: b=text.from_json(j,d); assert text.to_json(b)==j,'this file does not survive the way to text and back: use kit.py get/put'
    f.write_bytes(text.dumps(j).encode() if j else d); return f
def packed_name(n): return n.rsplit('.',1)[-1][:1]=='s' and n.rsplit('.',1)[-1] not in('sarc',)
def apply(mod,on=()):
    """writes everything in edit/ into romfs/. Files that did not change are left alone"""
    from sound import sarc_like; from wr import sarc_w; M=Path(mod); E=M/'edit'; src=[M]+list(on); tree={}; new=[]; sizes={}
    for f in sorted(x for x in E.rglob('*') if x.is_file()):
        p=path_of(M,f); j=p.endswith('.json'); p=p[:-5] if j else p; q=p.split('//'); t=tree
        for a in q[:-1]: t=t.setdefault(a,{})
        assert not isinstance(t.get(q[-1]),dict),p; t[q[-1]]=(f,j)
    def leaf(f,j,old):
        if not j: return f.read_bytes()
        try: J=json.loads(f.read_text(encoding='utf-8'))
        except ValueError as e: raise SystemExit(f'{f}: not valid JSON: {e}')
        if old is not None and text.kind(old) and text.to_json(old)==J: return old          # only opened, not changed
        try: return text.from_json(J,old)
        except (KeyError,AssertionError,ValueError,struct.error,StopIteration) as e: raise SystemExit(f'{f}: cannot be built: {type(e).__name__} {e}')
    def go(t,old,name,top):
        """old: stored bytes or None"""
        o=dec(old) if old else None
        if isinstance(t,dict):
            s=sarc(o) if o else {}; ch=False
            for n,x in t.items(): b=go(x,s.get(n),n,False); ch|=s.get(n)!=b; s[n]=b
            if o and not ch: return old
            r=sarc_like(o,s) if o else sarc_w(s,0x80); assert sarc(r)==s
        else:
            r=leaf(*t,o)
            if o==r: return old
        if name.rsplit('.',1)[-1] not in('pack',): sizes[name]=(r,o is None)
        return enc(r,struct.unpack_from('>I',old,8)[0] if old and old[:4]==b'Yaz0' else 0) if (old[:4]==b'Yaz0' if old else packed_name(name)) else r
    done=[]
    for n,t in tree.items():
        try: old=files.raw(n,src)
        except SystemExit: old=None
        b=go(t,old,n,True)
        if b!=old or (old is not None and not (M/'romfs'/n).exists() and on): f=M/'romfs'/n; f.parent.mkdir(parents=True,exist_ok=True); f.write_bytes(b); done.append((n,'new' if old is None else 'changed'))
    if done: size_table(M,[p for p in paths_of(tree)],src)
    return done
def paths_of(t,pre=''):
    for n,x in t.items():
        if isinstance(x,dict): yield n,True; yield from paths_of(x)
        else: yield n,False
# --- the size table: how much memory the game sets aside for each file
RS='System/Resource/ResourceSizeTable.product.srsizetable'
def res_name(n):
    """name in the size table: without the 's' of packed files"""
    a,e=n.rsplit('.',1); return f'{a}.{e[1:]}' if e[:1]=='s' and e not in('sarc','sesetlist','stats') else n
def rstb(d): n=struct.unpack_from('<I',d,4)[0]; return dict(struct.iter_unpack('<II',d[12:12+n*8])),d[12+n*8:],struct.unpack_from('<I',d,8)[0]
_ex={}
def estimate(name,size,T):
    """room for a file, judged from the game's own files of the same kind and similar size"""
    from wr import C; e=name.rsplit('.',1)[-1]
    keep=CACHE/'sizes.json'                                   # measured once, then kept
    if not _ex and keep.exists(): _ex.update(json.loads(keep.read_text()))
    if e not in _ex:
        L=[]; seen=set()
        for p in files.index():
            q=p.split('//')[-1].lstrip('/')
            if res_name(q).rsplit('.',1)[-1]==e and q not in seen and C(res_name(q)) in T:
                seen.add(q)
                if len(L)<400:
                    try: L.append((len(files.get(p)),T[C(res_name(q))]))
                    except (SystemExit,Exception): pass
                if len(files._c)>60: files._c.clear()
        _ex[e]=L; keep.write_text(json.dumps(_ex))
    L=sorted(_ex[e],key=lambda x:abs(x[0]-size))[:60]
    return int(max([size*2+0x2000]+[max(v-s+size,v*size//max(s,1)) for s,v in L])*1.1)+0x400&~3
def size_table(M,names,src):
    from wr import C; d=files.get(RS,src); T,rest,n2=rstb(d); T0=rstb(files.get(RS))[0]; add={}
    R=[M/'romfs']
    for p,_ in names:
        n=res_name(p.lstrip('/')); f=next((x for x in place_all(M,p)),None)
        if f is None: continue
        s=len(f); k=C(n); need=estimate(n,s,T0)
        if T.get(k,0)<need: add[k]=need
    if not add: return
    T.update(add); b=b'RSTB'+struct.pack('<II',len(T),n2)+b''.join(struct.pack('<II',a,T[a]) for a in sorted(T))+rest; o=M/'romfs'/RS; o.parent.mkdir(parents=True,exist_ok=True); o.write_bytes(enc(b))
def place_all(M,p):
    """the finished file as it is now in the mod"""
    for f in (Path(M)/'edit').rglob('*'):
        if f.is_file():
            q=path_of(M,f); q=q[:-5] if q.endswith('.json') else q; a=q.split('//')
            for i,x in enumerate(a):
                if x==p: yield files_get_fresh(M,'//'.join(a[:i+1])); return
def files_get_fresh(M,q): files._c.clear(); return files.get(q,[M])
