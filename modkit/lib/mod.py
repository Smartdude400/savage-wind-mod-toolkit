"""Starting, building, checking and installing mods."""
import json,re,shutil,struct,subprocess,os,time; from pathlib import Path; from paths import *
CODE='romfs/savagewind-code/1.9.0'
# places for C programs, so that several mods can run at once: number -> (free space in the program for the stepping stones, its end, table, module number)
SLOTS={5:(0x15a1c68,0x15a1c80,0x1e97c00,6),                                   # 5: room for two short hooks; used by the test world
       3:(0x15a1e80,0x15a1f00,0x1e97b00,5),                                   # 3: the second half of what was slot 1's room, short ones as in 5, for up to ten hooks
       1:(0x15a1e00,0x15a1e80,0x1e97e00,8),2:(0x15a1f00,0x15a2000,0x1e97d00,7),9:(0x15a1c80,0x15a1de8,0x1e97f00,9),
       4:(0x15a1de8,0x15a1e00,0x1e97a00,4)}                                    # 4: room for one or two short hooks (what slot 9 did not use); use 'many' for more places
def new(M,code=False):
    assert not M.exists(),f'{M} exists already'; shutil.copytree(KIT/'template',M); (M/'romfs').mkdir(exist_ok=True); p=M/'info.json'; p.write_text(p.read_text().replace('NAME',M.name))
    if not code: shutil.rmtree(M/'source')
    print('started',M,'\nnext: edit source/main.c and source/hooks.txt, then  build, check, test start' if code else "\nnext: put changed files under romfs/ with the same paths as in the game ('kit.py put'), then check, test start")
def hooks(M):
    import code_ as C; H=[]; W=[]; slot=1
    for l in (M/'source/hooks.txt').read_text().splitlines():
        l=l.split('#')[0].split()
        if not l: continue
        if l[0]=='slot': slot=int(l[1]); continue
        if l[0]=='word':                                       # word <address> <old> <new>: one instruction changed, for checks that no call can catch
            a,old,new=C.addr(l[1]),int(l[2],16),int(l[3],16); assert C.word(a)==old,f'word {a:x}: the game has {C.word(a):08x} there, not {old:08x}'; W.append((a,[new])); continue
        if l[0]=='many':                                       # many <name> <routine>@<place,place> ... [x5=x30]: one function for calls of different routines; x30 (where it was called from) tells which
            q=[x.split('@') for x in l[2:] if '@' in x]; H.append((l[1],[C.addr(f) for f,a in q for _ in a.split(',')],[C.addr(x) for f,a in q for x in a.split(',')],[x for x in l[2:] if '@' not in x])); continue
        f=C.addr(l[1]); at=[C.addr(x) for x in l[2].split(',')] if l[2]!='all' else [a for a in C.calls(f) if C.word(a)>>26==0x25]; H.append((l[0],f,at,l[3:]))
    return slot,H,W
def build(M):
    import code_ as C; from nsomake import make; slot,H,W=hooks(M); cave,end,box,sub=SLOTS[slot]; assert len(H)<=24; B=CACHE/'build'/M.name; B.mkdir(parents=True,exist_ok=True); bl=lambda a,t:0x94000000|((t-a)//4&0x3ffffff)
    s=(LIB/'head.S').read_text()+'.text\n'; h=f'#define BOX_AT {box:#x}ull\n'; t='#include "botw.h"\n'
    for n,f,at,ex in H:
        t+=f'extern void k_{n}();\n'; s+=f'.hidden {n}\n.global k_{n}\n.hidden k_{n}\n.type k_{n},%function\nk_{n}:\n'+''.join(' mov {},{}\n'.format(*x.split('=')) for x in ex)+f' b {n}\n'
    t+='__attribute__((constructor,used)) static void start(void){ '+' '.join(f'BOX[{i}]=(u64)k_{n};' for i,(n,*_) in enumerate(H))+' }\n'
    (B/'head.S').write_text(s,newline='\n'); (B/'table.c').write_text(t,newline='\n'); (B/'place.h').write_text(h); Z=ZIG; e=dict(os.environ,ZIG_GLOBAL_CACHE_DIR=str(CACHE/'zig'),ZIG_LOCAL_CACHE_DIR=str(CACHE/'zig'))
    r=subprocess.run([str(Z),*'cc -target aarch64-linux-musl -mcpu=cortex_a57 -O2 -fPIC -shared -nostdlib -ffreestanding -fno-stack-protector -fno-sanitize=all -fno-exceptions -fno-asynchronous-unwind-tables -fvisibility=hidden -Wall -Wno-unused-function -Wl,--hash-style=both'.split(),'-Wl,-T,'+(LIB/'link.ld').as_posix(),'-include',str(B/'place.h'),'-I',str(LIB),'-o',str(B/'m.elf'),str(B/'head.S'),str(B/'table.c'),*map(str,sorted((M/'source').glob('*.c')))],cwd=B,env=e,capture_output=True,text=True)
    if r.returncode: raise SystemExit('does not compile:\n'+r.stderr[-3000:])
    if r.stderr.strip(): print(r.stderr[-1500:])
    out=list(W); body=[]; a=cave; short=slot in(3,4,5) or 20*len(H)>end-cave          # short stepping stones do not look whether the program is there; only where the room is small
    for i,(n,f,at,ex) in enumerate(H):
        assert at,f'{n}: nobody calls {f:x}'
        for x,f in zip(at,f if isinstance(f,list) else [f]*len(at)): assert C.word(x)==bl(x,f),f'{n}: at {x:x} there is no call of {f:x} (kit.py dis {x:x} 1)'; out.append((x,[bl(x,a)]))
        o=box+8*i; g=(o>>12)-(a>>12); w=[0x90000010|(g&3)<<29|(g>>2&0x7ffff)<<5,0xf9400210|(o&0xfff)//8<<10,0xb4000050,0xd61f0200,0x14000000|((f-a-16)//4&0x3ffffff)]; w=[w[0],w[1],w[3]] if short else w; body+=w; a+=4*len(w)      # load the function from the table; if the module is missing, go to the game's own routine
    assert a<=end,f'too many hooks for slot {slot}: {len(H)}, at most {(end-cave)//12}'; assert not any(C.I[cave:end]); out.append((cave,body)); D=M/CODE; shutil.rmtree(D,ignore_errors=True); D.mkdir(parents=True)
    (D/f'subsdk{sub}').write_bytes(make((B/'m.elf').read_bytes())); (D/'patches.txt').write_text(''.join(f'{C.BUILD} {x:x} {b"".join(struct.pack("<I",w) for w in ws).hex()}\n' for x,ws in out),newline='\n'); print(f'built: {len(H)} hooks, {sum(len(x[2]) for x in H)} places, slot {slot} (subsdk{sub})')
def others(M):
    import combine
    for n in combine.on():
        if n!=M.name: yield MODS/n
def check(M):
    from fast import dec; bad=[]; note=[]; R=M/'romfs'
    if not (M/'info.json').exists(): bad.append('info.json is missing')
    else:
        try: json.loads((M/'info.json').read_text(encoding='utf-8'))
        except ValueError as e: bad.append(f'info.json cannot be read: {e}')
    F=[f for f in R.rglob('*') if f.is_file()]; rel=lambda f,b=R:f.relative_to(b).as_posix()
    if not F: bad.append('romfs/ is empty')
    for f in F:
        n=rel(f); o=ROMFS/n; b=f.read_bytes()
        if n.startswith('savagewind-code'): continue
        if not o.exists(): note.append(f'new file: {n}')
        elif len(b)>2.2*o.stat().st_size and len(b)-o.stat().st_size>8e6: bad.append(f'{n} is {len(b)/1e6:.0f} MB, the game has {o.stat().st_size/1e6:.0f} MB: a file inside is probably stored without packing; the game can run out of memory at start (use fast.enc or kit.py put)')
        if (n.split('/')[-1].split('.')[-1][:1]=='s' and o.exists() and o.read_bytes()[:4]==b'Yaz0' and b[:4]!=b'Yaz0'): bad.append(f'{n} must be packed (Yaz0) like the original')
        if b[:4]==b'Yaz0':
            try: dec(b)
            except Exception: bad.append(f'{n}: damaged packing')
    pt=lambda m:{l.split()[1] for p in (m/CODE,) if (p/'patches.txt').exists() for l in (p/'patches.txt').read_text().splitlines() if l.strip()}
    for m in others(M):
        same=sorted({rel(f) for f in F if not rel(f).startswith('savagewind-code')}&{rel(f,m/'romfs') for f in (m/'romfs').rglob('*') if f.is_file()})
        if same: note.append(f'also changed by "{m.name}" (will be put together): '+', '.join(same[:12]))
        q=pt(M)&pt(m)
        if q: bad.append(f'"{m.name}" changes the same code places: '+', '.join(sorted(q)))
        a,b_=[{x.name for x in (y/CODE).glob('subsdk*')} for y in(M,m)]
        if a&b_: bad.append(f'"{m.name}" uses the same code slot {a&b_}: choose another slot in hooks.txt')
    print('\n'.join(['PROBLEM  '+x for x in bad]+['note     '+x for x in note]) or 'nothing found'); return not bad
def doctor():
    """can the switched-on mods run together, and is what they share put together for exactly this set?"""
    import combine as c; L=c.on(); print('switched on:',', '.join(L) or 'none'); ok=True
    for n in L:
        for x in c.about(n).get('needs',[]):
            if x not in L: ok=False; print(f'PROBLEM  "{n}" needs "{x}", which is off or not installed')
    try: c.code_clash([MODS/n for n in L])
    except SystemExit as e: ok=False; print('PROBLEM ',e)
    if L and not c.ready(): ok=False; print('PROBLEM  the mods were changed outside of Mod Studio: press Play there once, or run  kit.py mods together')
    print('no problem found' if ok else ''); return ok
def install(M):
    import bench
    if bench.running(): raise SystemExit('Savage Wind is open. Nothing was installed; close it first.')
    if not check(M): raise SystemExit('not installed: fix the problems above')
    T=MODS/M.name; assert T.resolve()!=M.resolve(),'this is the installed folder itself'; s=time.strftime('%Y%m%d-%H%M%S'); b=KIT/'backups'; b.mkdir(exist_ok=True)
    if T.exists(): shutil.copytree(T,b/f'{M.name} {s}',dirs_exist_ok=True); print('old version kept in',b/f'{M.name} {s}')
    sv=b/f'save {s}'; shutil.copytree(GAME/'save',sv,dirs_exist_ok=True); print('save copied to',sv)
    if T.exists(): shutil.rmtree(T)
    shutil.copytree(M,T,ignore=shutil.ignore_patterns('source')); p=GAME/'mods.txt'; L=p.read_text(encoding='utf-8').splitlines()
    if not any(l[2:].strip()==M.name for l in L if l[:2] in('0 ','1 ')): i=next((k for k,l in enumerate(L) if l[:2] in('0 ','1 ')),len(L)); L.insert(i,'1 '+M.name); p.write_text('\n'.join(L)+'\n',encoding='utf-8')
    import studio; n=studio.after_install(M.name); n and print(f'{n} changes made in Mod Studio were put in again')
    import combine; combine.together(); print('installed',T)
