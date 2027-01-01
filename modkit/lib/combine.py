"""Puts the switched-on mods together, so that their order does not matter and none has to be rebuilt for another.
Only the highest mod's copy of a file counts in the game. Where several mods change the same file, this makes one file with the changes of all of them, in a mod of its own on top (NAME). The mods themselves stay as they are.
What a mod really changed is found by comparing its file with the version it was built on: the game's own, or one of another mod (also older ones, kept in combine/seen). Files inside packs are handled one by one.
python combine.py            puts the switched-on mods together      python combine.py look     says who changes what"""
import sys,json,struct,hashlib,pickle,shutil,time,collections,copy; from pathlib import Path; import files,text; from paths import *; from fast import dec,enc; from nx import sarc,byml; from wr import byml_w,sarc_w
NAME='All mods together'; SEEN=KIT/'combine'; RS='System/Resource/ResourceSizeTable.product.srsizetable'; TXT=GAME/'mods.txt'
h=lambda b:hashlib.md5(b).hexdigest()
def lines(): return [(l[2:].strip(),l[0]=='1') for l in (TXT.read_text(encoding='utf-8') if TXT.exists() else '').splitlines() if l[:2] in('0 ','1 ') and l[2:].strip()!=NAME and (MODS/l[2:].strip()).exists()]
def on(): return [n for n,o in lines() if o]
# ---------- every file inside every pack ----------
def leaves(b,p,o,game):
    """what differs from the game: {path: unpacked bytes}. game: the game's bytes at the same place, or None"""
    b=dec(b); g=dec(game) if game is not None else None
    if b==g: return o
    if b[:4]==b'SARC':
        A=sarc(g) if g is not None and g[:4]==b'SARC' else {}
        for k,v in sarc(b).items():
            if A.get(k)!=v: leaves(v,p+'//'+k,o,A.get(k))
    else: o[p]=b
    return o
def tops(m): R=m/'romfs'; return [f.relative_to(R).as_posix() for f in R.rglob('*') if f.is_file() and 'savagewind-code' not in f.parts]
def game(p):
    try: return files.get(p)
    except SystemExit: return None
def own_files(m,f): q=ROMFS/f; return leaves((m/'romfs'/f).read_bytes(),f,{},q.read_bytes() if q.exists() else None)
# ---------- comparing and merging ----------
class Clash(Exception): pass
KEYS=('HashId','name','DataName','PosName','MessageID','Name:str64')
def plain(v): return json.dumps(v,sort_keys=True,default=str)
def key(L):
    """how the entries of a list are told apart, or None"""
    if not L or not all(isinstance(x,dict) for x in L): return None
    for k in KEYS:
        if all(k in x for x in L) and len({plain(x[k]) for x in L})==len(L): return k
def merge(cur,base,mine,at='',warn=None):
    """cur with the changes that lead from base to mine"""
    if base==mine: return cur
    if cur==base: return copy.deepcopy(mine)
    if isinstance(mine,dict) and isinstance(cur,dict) and isinstance(base,dict):
        o=dict(cur)
        for k in mine:
            if k not in base: o[k]=copy.deepcopy(mine[k]) if k not in cur or not isinstance(cur[k],(dict,list)) else merge(cur[k],type(mine[k])(),mine[k],f'{at}/{k}',warn)
            elif base[k]!=mine[k]: o[k]=merge(cur[k],base[k],mine[k],f'{at}/{k}',warn) if k in cur else copy.deepcopy(mine[k])
        for k in base:
            if k not in mine: o.pop(k,None)
        return o
    if isinstance(mine,list) and isinstance(cur,list) and isinstance(base,list):
        k=key(mine+[]) if mine else None
        if k and key(cur)==k and (not base or key(base)==k):
            B,M,C=({plain(x[k]):x for x in L} for L in(base,mine,cur)); o=[]
            for q,x in C.items():
                if q in B and q not in M: continue
                o.append(merge(x,B[q],M[q],f'{at}/{q}',warn) if q in B and q in M else x)
            return o+[copy.deepcopy(M[q]) for q in M if q not in B and q not in C]
        B,M=[plain(x) for x in base],[plain(x) for x in mine]; gone=collections.Counter(B)-collections.Counter(M); new=collections.Counter(M)-collections.Counter(B); o=[]
        for x in cur:
            if gone[plain(x)]>0: gone[plain(x)]-=1
            else: o.append(x)
        have=collections.Counter(map(plain,cur)); return o+[copy.deepcopy(x) for x in mine if new[plain(x)]>0 and not new.subtract([plain(x)]) and not have[plain(x)]]
    if cur!=mine and warn is not None: warn.append(at)
    return copy.deepcopy(mine)
def crc(s): import zlib; return zlib.crc32(s.encode())&0xffffffff
def m_byml(cur,base,mine,p,warn):
    C,B,M=(byml(x) for x in(cur,base,mine)); info=p.endswith('ActorInfo.product.sbyml')
    if info: [x.pop('Hashes',None) for x in(C,B,M)]
    o=merge(C,B,M,p,warn); num=lambda v:v[1] if isinstance(v,tuple) else v&0xffffffff
    if info: o['Actors'].sort(key=lambda a:crc(a['name'])); H=[crc(a['name']) for a in o['Actors']]; assert len(set(H))==len(H); o['Hashes']=[x if x<2**31 else ('u32',x) for x in H]
    if isinstance(o,dict) and isinstance(o.get('Objs'),list) and o['Objs'] and 'HashId' in o['Objs'][0]: o['Objs'].sort(key=lambda x:num(x['HashId']))
    return byml_w(o)
def m_text(cur,base,mine,p,warn): C,B,M=(text.to_json(x) for x in(cur,base,mine)); return text.from_json(merge(C,B,M,p,warn),cur)
def m_baslist(cur,base,mine,p,warn):
    """Link's list of motions: numbered entries, but the numbers mean nothing: entries are added by what they say"""
    C,B,M=(text.to_json(x) for x in(cur,base,mine)); V=lambda j,l:list(j['lists'][l]['objects'].values())
    for l,n,srt in(('AddReses','AddRes_',0),('ASDefines','ASDefine_',1)):
        o=merge(V(C,l),V(B,l),V(M,l),p+'/'+l,warn); o=sorted(o,key=lambda v:v['Name:str64']) if srt else o; C['lists'][l]['objects']={f'{n}{i}':v for i,v in enumerate(o)}
        for j in(B,M): j['lists'][l]['objects']={}
    keep={l:C['lists'][l]['objects'] for l in('AddReses','ASDefines')}; [C['lists'][l].__setitem__('objects',{}) for l in keep]; o=merge(C,B,M,p,warn); [o['lists'][l].__setitem__('objects',v) for l,v in keep.items()]; return text.from_json(o)
def m_bas(cur,base,mine,p,warn):
    """a choice of motions. Mods put a question of their own in front (element 0) and hang the old beginning below it: done again on top of what is there"""
    C,B,M=(text.to_json(x) for x in(cur,base,mine)); E=lambda j:j['lists']['Elements']['lists']; c,b,m=E(C),E(B),E(M); n,k=len(b),len(c)
    if len(m)==n and len(c)==n: return text.from_json(merge(C,B,M,p,warn))
    if len(m)>n and m.get(f'Element{n}')==b['Element0'] and all(m[f'Element{i}']==b[f'Element{i}'] for i in range(1,n)):
        def move(e): e=copy.deepcopy(e); q=e['objects'].get('Children'); q and e['objects'].__setitem__('Children',{a:v+k-n if v>=n else v for a,v in q.items()}); return e
        c[f'Element{k}']=c['Element0']; c['Element0']=move(m['Element0'])
        for i in range(n+1,len(m)): c[f'Element{i-n+k}']=move(m[f'Element{i}'])
        assert len(c)<=512,'too many motions in one file'; return text.from_json(C)
    raise Clash('both change the same choice of motions')
def m_same(cur,base,mine,p,warn):
    """pictures of the screens: every picture has its fixed place"""
    import numpy as np
    if not len(cur)==len(base)==len(mine): raise Clash('sizes differ')
    a,b,c=(np.frombuffer(x,np.uint8) for x in(cur,base,mine)); d=b!=c
    if ((a!=b)&d&(a!=c)).any() and warn is not None: warn.append(p)
    return np.where(d,c,a).tobytes()
def m_screen(cur,base,mine,p,warn):
    """a screen: whole new panels with their pictures and materials, found by name"""
    import ui
    def read(d): S=ui.secs(d); g=lambda t:next((b for a,b in S if a==t),None); return dict(S=S,T=ui.names(g(b'txl1')) if g(b'txl1') else [],F=ui.names(g(b'fnl1')) if g(b'fnl1') else [],M=ui.mats(g(b'mat1')))
    nm=lambda b:b[4:28].split(b'\0')[0].decode(); C,B,M=read(cur),read(base),read(mine); body=lambda q:[x for x in q['S'] if x[0] not in(b'txl1',b'fnl1',b'mat1')]; kinds=(b'pan1',b'pic1',b'txt1',b'wnd1',b'bnd1',b'prt1'); have={nm(b) for a,b in B['S'] if a in kinds}; new=[]; rest=[]; S=body(M); i=0; par=[]
    while i<len(S):
        a,b=S[i]
        if a in kinds and nm(b) not in have:
            j=i+1; dep=0
            while j<len(S):
                if S[j][0]==b'pas1': dep+=1
                elif S[j][0]==b'pae1': dep-=1
                j+=1
                if dep==0: break
            if S[i+1][0]!=b'pas1': j=i+1
            new.append((par[-1] if par else None,S[i:j])); i=j; continue
        rest.append([a,b]); 
        if a==b'pas1': par.append(last)
        elif a==b'pae1': par.pop()
        elif a in kinds: last=nm(b)
        i+=1
    if [list(x) for x in rest]!=[list(x) for x in body(B)]: raise Clash('both change what is already on this screen')
    mat=lambda b:b[:28].split(b'\0')[0].decode(); names=[mat(x) for x in C['M']]; low={}
    def material(i):
        if i in low: return low[i]
        x=bytearray(M['M'][i]); n=mat(x)
        if i<len(B['M']): low[i]=names.index(n); return low[i]
        for q in range(struct.unpack_from('<I',x,28)[0]&3 if False else (1 if n in PICS else 0)):
            t=M['T'][struct.unpack_from('<H',x,44)[0]]
            if t not in C['T']: C['T'].append(t)
            struct.pack_into('<H',x,44,C['T'].index(t))
        if n in names: raise Clash(f'both have a material called {n}')
        C['M'].append(bytes(x)); names.append(n); low[i]=len(names)-1; return low[i]
    PICS={mat(M['M'][struct.unpack_from('<H',b,92-0)[0]]) for _,L in new for a,b in L if a==b'pic1'}
    out=C['S']
    for into,L in new:
        Q=[]
        for a,b in L:
            b=bytearray(b)
            if a==b'pic1': struct.pack_into('<H',b,92,material(struct.unpack_from('<H',b,92)[0]))
            if a==b'txt1': struct.pack_into('<H',b,80,material(struct.unpack_from('<H',b,80)[0])); f=M['F'][struct.unpack_from('<H',b,82)[0]]; f in C['F'] or C['F'].append(f); struct.pack_into('<H',b,82,C['F'].index(f))
            Q.append([a,bytes(b)])
        j=next(j for j,(a,b) in enumerate(out) if a in kinds and nm(b)==into); dep=0
        for e in range(j+1,len(out)):
            dep+=(out[e][0]==b'pas1')-(out[e][0]==b'pae1')
            if dep==0: break
        out[e:e]=Q
    out=[x for x in out if x[0] not in(b'txl1',b'fnl1')]; i=next(j for j,(a,b) in enumerate(out) if a==b'mat1'); out[i]=[b'mat1',ui.matsec(C['M'])]; out[i:i]=[[b'txl1',ui.strlist(C['T'])],[b'fnl1',ui.strlist(C['F'])]]
    o=b''.join(a+struct.pack('<I',len(b)+8)+b for a,b in out); hs=struct.unpack_from('<H',cur,6)[0]; H=bytearray(cur[:hs]); struct.pack_into('<I',H,12,hs+len(o)); struct.pack_into('<H',H,16,len(out)); return bytes(H)+o
def m_sounds(cur,base,mine,p,warn):
    """who makes which sounds: new users that only borrow an old one's sounds are added again; users with events of their own come with the file that has them"""
    from xlink import X; import sound; C,B,M=X(cur),X(base),X(mine)
    def borrowed(a,b):
        """users of a that b lacks: {user: the user b also has with the same data}, or None"""
        first={}; hb=set(b.H); [first.setdefault(o,q) for q,o in zip(a.H,a.O) if q in hb]; new=[(q,o) for q,o in zip(a.H,a.O) if q not in hb]; return {q:first[o] for q,o in new} if all(o in first for _,o in new) else None
    al=borrowed(M,C)
    if al is not None: return sound.add_hashes(cur,al) if al else cur
    al=borrowed(C,M)
    if al is None: raise Clash('both bring sound events of their own')
    return sound.add_hashes(mine,al) if al else mine
KIND={'__Combined.bntx':m_same,'MainScreen_00.bflyt':m_screen,'SLink2DB.sbslnk':m_sounds,'ELink2DB.sbelnk':m_sounds}
def how(p,b):
    n=p.split('/')[-1]
    if n in KIND: return KIND[n]
    if n.endswith('.bflyt'): return m_screen
    if n.endswith('.baslist'): return m_baslist
    if n.endswith('.bas'): return m_bas
    return {'byml':m_byml,'aamp':m_text,'msbt':m_text}.get(text.kind(b))
def size(p,a,b):
    """how much differs, roughly: to find out which version a file was built on"""
    if a==b: return 0
    k=text.kind(b)
    if k in('byml','aamp','msbt') and text.kind(a)==k:
        def n(x,y):
            if x==y: return 0
            if isinstance(x,dict) and isinstance(y,dict): return sum(n(x.get(q),y.get(q)) for q in x.keys()|y.keys())
            if isinstance(x,list) and isinstance(y,list):
                q=key(x) if x else None
                if q and key(y)==q: X,Y=({plain(e[q]):e for e in L} for L in(x,y)); return sum(n(X.get(w),Y.get(w)) for w in X.keys()|Y.keys())
                A,B=(collections.Counter(map(plain,L)) for L in(x,y)); return sum(((A-B)+(B-A)).values())
            return len(plain(x if y is None else y))//20+1
        r=(byml if k=='byml' else text.to_json); x,y=r(a),r(b)
        if p.endswith('.baslist'):
            for j in(x,y):
                for l in filter(lambda l:'objects' in l,j['lists'].values()): l['objects']=sorted(map(plain,l['objects'].values()))
        return n(x,y)
    import numpy as np
    if len(a)==len(b): return int((np.frombuffer(a,np.uint8)!=np.frombuffer(b,np.uint8)).sum())
    A,B=(collections.Counter(x[i:i+32] for i in range(0,len(x),32)) for x in(a,b)) if False else (set(x[i:i+16] for i in range(0,len(x)-16,4)) for x in(a,b)); return len(A^B)
# ---------- memory: every version of a shared file, who made it and what it was built on ----------
V={}
def book():
    f=SEEN/'versions.json'
    if not V and f.exists(): V.update(json.loads(f.read_text(encoding='utf-8')))
    return V
def keep(): SEEN.mkdir(exist_ok=True); (SEEN/'versions.json').write_text(json.dumps(book(),indent=0),encoding='utf-8')
def store(p,i): return SEEN/'seen'/h(p.encode())[:12]/i
def data(p,i): return game(p) if i=='game' else dec(store(p,i).read_bytes()) if store(p,i).exists() else None
def learn(m,name):
    """notes every version of a game file that this mod brings: new ones are its own, and what each was built on is the nearest version known before"""
    B=book(); n=0
    for f in tops(m):
        if f==RS or not (ROMFS/f).exists(): continue
        for p,b in own_files(m,f).items():
            i=h(b)[:16]; L=B.setdefault(p,{})
            if i in L: continue
            def mine(j): return j in L and (L[j]['by']==name or mine(L[j]['on']))
            C={j:data(p,j) for j in ['game',*L] if not mine(j)}; C={j:x for j,x in C.items() if x is not None}; on=min(C,key=lambda j:size(p,C[j],b)) if len(C)>1 else next(iter(C),'none')
            L[i]=dict(by=name,on=on); q=store(p,i); q.parent.mkdir(parents=True,exist_ok=True); q.write_bytes(enc(b)); n+=1
    return n
def changes(L):
    """({path: [(mod, base, mine)]}, shared files) for the files that several of the mods L (folders) bring; what a mod only took over from another one is left out"""
    n=collections.Counter(f for m in L for f in tops(m)); out=collections.defaultdict(list); B=book(); new=0
    for m in reversed(L): new+=learn(m,m.name)
    if new: keep()
    def carries(m,f): return any(v and (v['by']!=m.name or v['on'] not in('game','none')) for v in (B.get(p,{}).get(h(b)[:16]) for p,b in own_files(m,f).items()))          # things it took over from a mod that may be off
    two=[f for f,c in n.items() if f!=RS and (c>1 or (ROMFS/f).exists() and any(carries(m,f) for m in L if (m/'romfs'/f).exists()))]
    for m in reversed(L):
        for f in two:
            if not (m/'romfs'/f).exists(): continue
            for p,b in own_files(m,f).items():
                v=B.get(p,{}).get(h(b)[:16])
                if v is None: out[p].append((m,None,b))          # a file the game doesn't have
                elif v['by']==m.name: out[p].append((m,data(p,v['on']) if v['on']!='none' else None,b))
    return out,two
# ---------- putting together ----------
def join(p,L,warn):
    cur=game(p)
    for m,base,mine in L:
        if cur is None: cur=mine; continue
        if base is None: warn.append(p); cur=mine; continue
        f=how(p,mine)
        if cur==base: cur=mine
        elif cur==mine: pass
        elif f is None: warn.append(p); cur=mine
        else: cur=f(cur,base,mine,p,warn)
    return cur
def assemble(f,new):
    """the game's file f with the new files inside. new: {path: bytes}"""
    from sound import sarc_like
    if f in new: b=new[f]; g=(ROMFS/f).read_bytes()[:16] if (ROMFS/f).exists() else b''; return enc(b,struct.unpack_from('>I',g,8)[0]) if g[:4]==b'Yaz0' or not g and f.split('.')[-1][0]=='s' else b
    def go(raw,p):
        kids={k[len(p)+2:].split('//')[0] for k in new if k.startswith(p+'//')}
        if not kids: return raw
        u=dec(raw); d=sarc(u)
        for k in kids:
            q=p+'//'+k; old=d.get(k)
            if q in new: d[k]=enc(new[q],struct.unpack_from('>I',old,8)[0]) if old is not None and old[:4]==b'Yaz0' else new[q] if old is not None or not k.split('.')[-1].startswith('s') or k.endswith('sarc') else enc(new[q])
            else: d[k]=go(old,q)
        n=sarc_like(u,d); return enc(n,struct.unpack_from('>I',raw,8)[0]) if raw[:4]==b'Yaz0' else n
    return go((ROMFS/f).read_bytes(),f)
def room(L,new,M):
    """one table of sizes for all: the largest number any mod asks for, and enough for the files made here"""
    import work; T,rest,n2=work.rstb(dec((ROMFS/RS).read_bytes())); T0=dict(T); C=work.C if hasattr(work,'C') else crc
    for m in L:
        if (m/'romfs'/RS).exists():
            for k,v in work.rstb(dec((m/'romfs'/RS).read_bytes()))[0].items():
                if v>T.get(k,0): T[k]=v
    def note(p,b):
        n=p.split('//')[-1]; e=n.rsplit('.',1); n=f'{e[0]}.{e[1][1:]}' if len(e)==2 and e[1][:1]=='s' and e[1] not in('sarc',) else n; need=work.estimate(n,len(b),T0)+(len(b)+4096 if n.endswith('.bas') else 0); k=crc(n); T[k]=max(T.get(k,0),need) if k in T or not n.endswith('.pack') else T.get(k,0)
    for p,b in new.items(): note(p,b)
    seen=set()
    for p in new:          # the packs around them grow too
        q=p.split('//')
        for i in range(1,len(q)):
            k='//'.join(q[:i])
            if k in seen or i==1 and q[0].endswith('.pack'): continue
            seen.add(k); note(k,files.get(k,[M]))
    f=M/'romfs'/RS; f.parent.mkdir(parents=True,exist_ok=True); f.write_bytes(enc(b'RSTB'+struct.pack('<II',len(T),n2)+b''.join(struct.pack('<II',a,T[a]) for a in sorted(T))+rest))
def code_clash(L):
    seen={}
    for m in L:
        f=m/'romfs/savagewind-code/1.9.0/patches.txt'
        for l in f.read_text().splitlines() if f.exists() else []:
            if l.strip():
                a=l.split()[1]
                if a in seen: raise SystemExit(f'{seen[a]} and {m.name} cannot be on together: both change the same place in the program')
                seen[a]=m.name
def build(L,out,say=print):
    """L: mod folders. Writes the mod 'out' with everything they share put together; returns what could not be decided (the later mod won there)"""
    t=time.time(); warn=[]; code_clash(L); files._c.clear(); shutil.rmtree(out,ignore_errors=True); (out/'romfs').mkdir(parents=True); (out/'info.json').write_text(json.dumps(dict(name=NAME,version='1.0',author='',description='Made by Mod Studio: the shared files of all switched-on mods in one. Leave it at the top.')),encoding='utf-8'); C,two=changes(L); new={}
    for p,l in C.items():
        try: b=join(p,l,warn)
        except Clash as e: raise SystemExit(f'{" and ".join(m.name for m,_,_ in l)} cannot be on together: {e} ({p.split("/")[-1]})')
        if b!=game(p): new[p]=b
    for f in two: (out/'romfs'/f).parent.mkdir(parents=True,exist_ok=True); (out/'romfs'/f).write_bytes(assemble(f,{p:b for p,b in new.items() if p==f or p.startswith(f+'//')}))
    files._c.clear()
    if sum((m/'romfs'/RS).exists() for m in L)>1 or new: room(L,new,out)
    say(f'{len(L)} mods put together in {time.time()-t:.1f} s: {len(new)} files from {len(two)} shared ones'+(f'; decided by order: {sorted(set(warn))[:6]}' if warn else '')); return warn
# ---------- the mods in the game's folder ----------
def about(n):
    try: return json.loads((MODS/n/'info.json').read_text(encoding='utf-8'))
    except (OSError,ValueError): return {}
def needs(n): return [x for x in about(n).get('needs',[]) if (MODS/x).exists()]
def stamp():
    """changes whenever the set of mods or anything in them changes"""
    q=[]
    for n in on():
        for f in sorted((MODS/n).rglob('*')):
            if f.is_file(): s=f.stat(); q.append((n,f.name,s.st_size,int(s.st_mtime)))
    return h(repr((1,q)).encode())
def ready(): f=SEEN/'last.txt'; return f.exists() and f.read_text()==stamp() and (not on() or f'1 {NAME}' in TXT.read_text(encoding='utf-8').splitlines()[:6] or (SEEN/'none.txt').exists())
def write(L,top):
    old=[l for l in TXT.read_text(encoding='utf-8').splitlines() if l[:2] not in('0 ','1 ')]; TXT.write_text('\n'.join(old+([f'1 {NAME}'] if top else [])+[f'{int(o)} {n}' for n,o in L])+'\n',encoding='utf-8')
def together(say=print,force=False):
    """makes the combined mod for what is switched on now, if anything changed since the last time"""
    if not force and ready(): return False
    L=on(); tmp=SEEN/'new'; T=MODS/NAME; (SEEN/'none.txt').unlink(missing_ok=True); SEEN.mkdir(exist_ok=True)
    if L: build([MODS/n for n in L],tmp,say)
    use=bool(L) and any((tmp/'romfs').rglob('*.*'))
    shutil.rmtree(T,ignore_errors=True)
    if use: shutil.move(str(tmp),str(T))
    else: shutil.rmtree(tmp,ignore_errors=True); (SEEN/'none.txt').write_text('')
    write(lines(),use); (SEEN/'last.txt').write_text(stamp()); return True
def switch(name,yes,say=print):
    """turns a mod on or off, with the mods it needs or that need it. Returns what was switched. If the new set cannot work, nothing changes"""
    import bench
    if bench.running(): raise SystemExit('Close the game first.')
    L=dict(lines()); assert name in L,f'{name} is not installed'; done=[]
    def go(n):
        if L[n]==yes: return
        L[n]=yes; done.append(n); [go(x) for x in (needs(n) if yes else [m for m in L if n in needs(m)])]
    go(name)
    if not done: return []
    was=TXT.read_text(encoding='utf-8'); write(list(L.items()),False)
    try: together(say)
    except BaseException: TXT.write_text(was,encoding='utf-8'); (SEEN/'last.txt').unlink(missing_ok=True); raise
    return done
def play():
    import bench,subprocess
    if bench.running(): raise SystemExit('The game is open already.')
    together(); subprocess.Popen([str(GAME/'savagewind.exe')],cwd=GAME,creationflags=0x00000208)
if __name__=='__main__':
    a=sys.argv[1:] or ['together']
    if a[0]=='together': print('done' if together(force='force' in a) else 'nothing changed')
    elif a[0]=='list': [print('ON ' if o else 'off',n,('   needs '+', '.join(needs(n))) if needs(n) else '') for n,o in lines()]
    elif a[0] in('on','off'): print('switched:',', '.join(switch(a[1],a[0]=='on')) or 'nothing')
    elif a[0]=='play': play()
