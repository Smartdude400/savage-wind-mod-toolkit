"""BotW modding kit for Savage Wind (game 1.9.0). Read GUIDE.md first.   python kit.py <command> ...

FILES      find <word> [word ...]          files with all these words in their path, also inside packs
           show <file>                     any file as readable text (params, layouts, messages, sounds, pictures, packs)
           grep <file> <word>              lines of 'show' that contain the word
           get <file> <out>                copies a file out, unpacked
           put <mod folder> <file> <in>    puts a changed file into a mod (repacks the pack it belongs to)
           set <mod folder> <file> <Object.Param=value> ...     changes values in a parameter file (see 'show')
           itemset <mod folder> <actor> <key=value> ...         changes an actor's row in ActorInfo (see 'actor')
           label <mod folder> <message file> <label> <text>     changes or adds an English text (see 'text')
           (put, set, itemset and label take  --on <mod>  to build on an installed mod's version of the file)
           pic <file> <name|*> <out folder>     pictures as PNG
           sound <file> <name|*> <out folder>   sounds as WAV
           text <words>                    searches all English game text; gives file and label
           actor <name|word>               an item's or creature's row in ActorInfo
OPEN-ENDED (nothing in the game is off limits)
           open <mod> <file> [--on M]      puts any file into <mod>/edit as text you can change (JSON), or as the plain file if it has no text form
           apply <mod> [--on M]            puts everything in <mod>/edit into the mod: changed files, new files, new packs; also fills the size table
           usage <word> [file word]        which files anywhere mention this name or text (maps, events, AI, quests ...)
           near <x> <z> [radius] [word]    what stands at a place in Hyrule      heights are in the results; Link's own place: test do "pos"
           map <mod folder> [x0 z0 x1 z1]  redraws the Sheikah Slate's map where the mod changed the land, water, roads, houses or trees (by itself, or only there)   --on <mod>: built on an installed mod   --whole: everything there anew
           project <folder>                starts a big project: plan, state and decisions that many chats can share
LINK       link motions <word>                 Link's own motions with this word in their name
           link new <x.blend> [--motions A,B] [--clothes Armor_001_Upper,Armor_001_Lower|none] [--hold Weapon_Sword_001] [--on M]     Link in Blender: real skeleton, clothes, motions, things in his hand
           link export <x.blend> <out.sbfres> [action ...]     your animations from that file as a motion file for the game
           link check [motion ...]         proves the way to Blender and back with the game's own motions
CODE       site <word>                     named places in the game's program (functions and variables)
           dis <address|name> [lines]      the machine code there
           calls <address|name>            who calls it          refs <address>   who uses this address
           str <text>                      finds a text in the program and who uses it
           mem <address> <count> [type]    reads memory of the running test copy
START      setup [Savage Wind folder]      first start on a computer: finds the game, checks what is missing
           share <new folder>              a clean copy of the kit for others: no game data, nothing personal
           check-upload                    before 'git push': is anything from the game or about you in it?
MOD        new <mod folder> [--code]       starts a mod (with --code: a C program that runs inside the game)
           build <mod folder>              compiles the C program and writes the hooks
           check <mod folder>              looks for the usual mistakes
           now "what you do" [--mod NAME]   tells the user in Mod Studio what you are working on, in plain words
           mods [on|off <name>]            lists the installed mods, or switches one; what they share is put together by itself (mods together, mods play)
           free                            may heavy work run now, or is the user playing? Ask before EVERY Blender run, render, build or test
           doctor                          checks the installed mods (first thing to try when a save won't load)
           install <mod folder>            backs up the old one, installs it and turns it on (the game must be closed)
           studio                          opens Mod Studio, the window to look at mods and change them
TEST       test start [mod folder ...] [--only] [--fps N] [--size WxH] [--save DIR] [--keep]     hidden copy with the user's mods plus these
           test world [mod folder ...]     the same, but Link starts in the test world: stations, targets, slopes, stands, an arena
           test try <actor> [...] [--gear weapon,bow,shield]     tries an item, enemy, animal or object completely and makes one picture sheet of it
           test do "press zr 3; wait 1; snap name; pouch"        test log <word>        test stop        test clean
A file inside a pack is written with //, for example  Pack/Bootup.pack//Layout/Common.sblarc//blyt/MainScreen_00.bflyt"""
import sys,os; from pathlib import Path; K=Path(__file__).resolve().parent; sys.path.insert(0,str(K/'lib')); sys.stdout.reconfigure(encoding='utf-8',errors='replace')
import paths,json
def opt(a,n,d=None):
    if n in a: i=a.index(n); v=a[i+1]; del a[i:i+2]; return v
    return d
def flag(a,n): return bool(n in a and (a.remove(n) or True))
def main(a):
    if not a or a[0] in('help','-h','--help'): print(__doc__); return
    c,*a=a
    if c=='find': import files; r=[f for f in files.index() if all(w.lower() in f.lower() for w in a)]; print('\n'.join(r[:200])); print(f'{len(r)} files' if len(r)<=200 else f'{len(r)} files, the first 200 shown: add a word')
    elif c=='show': import files,show; print(show.show(a[0],files.get(a[0])))
    elif c=='grep': import files,show; print('\n'.join(l for l in show.show(a[0],files.get(a[0])).splitlines() if a[1].lower() in l.lower()))
    elif c=='get': import files; b=files.get(a[0]); Path(a[1]).write_bytes(b); print(len(b),'bytes')
    elif c in('put','set','itemset','label'): import edit; o=opt(a,'--on'); edit.run(c,a,o)
    elif c=='open': import work; o=opt(a,'--on'); print('text to edit:' if (f:=work.open_(a[0],a[1],[paths.MODS/o] if o else [])).suffix=='.json' else 'file to edit:',f)
    elif c=='apply':
        import work; o=opt(a,'--on'); r=work.apply(a[0],[paths.MODS/o] if o else []); print('\n'.join(f'{k:8} {n}' for n,k in r) or 'nothing changed')
    elif c=='usage':
        import search; R=[x for x in search.usage(a[0]) if len(a)<2 or a[1].lower() in x[0].lower()]; [print(f,' | ',', '.join(h[:5])) for f,h in R[:80]]; print(len(R),'files')
    elif c=='near':
        import world; R=world.near(float(a[0]),float(a[1]),float(a[2]) if len(a)>2 else 20,(),a[3] if len(a)>3 else ''); print(world.unit(float(a[0]),float(a[1])))
        for d,k,q,o in R[:120]: p=o.get('!Parameters') or {}; print(f"{d:6.1f} m  {k[:3]}  {o['UnitConfigName']:40} at {world.f3(o['Translate'])} turn {world.f3(o['Rotate']) if isinstance(o.get('Rotate'),list) else round(float(o.get('Rotate',0)),2)} {'events/links ' if o.get('LinksToObj') else ''}{json.dumps({x:y for x,y in p.items() if x in('EventFlowName','EventFlowEntryName','DropActor','EquipItem1','IconName','LocationName','DungeonName')},ensure_ascii=False) if p else ''}")
        print(len(R),'objects')
    elif c=='map': import mapdraw; o=opt(a,'--on'); w=flag(a,'--whole'); mapdraw.run(a[0],tuple(map(float,a[1:5])) if len(a)>4 else None,[paths.MODS/o] if o else [],w)
    elif c=='link': import player; sys.exit(0 if player.run(a,opt) else 1)
    elif c=='project': import project; project.new(Path(a[0]).resolve())
    elif c=='pic':
        import files,bntx,numpy as np; from PIL import Image; d=files.get(a[0]); T=bntx.read(d,d.index(b'BNTX')); O=Path(a[2]); O.mkdir(parents=True,exist_ok=True); n=0
        for k,t in T.items():
            if a[1] in('*',k) or a[1].lower() in k.lower():
                try: im=bntx.picture(d,t)
                except ValueError as e: print('format not supported:',k,e); continue
                Image.fromarray(im).save(O/(k.replace('^','_').replace('+','_')+'.png')); n+=1
        print(n,'pictures in',O)
    elif c=='sound':
        import files,wave; from sound import bars_read; from wavdec import fwav_read; O=Path(a[2]); O.mkdir(parents=True,exist_ok=True); n=0
        for k,(_,w) in bars_read(files.get(a[0])).items():
            if w is not None and (a[1]=='*' or a[1].lower() in k.lower()):
                try: x,r=fwav_read(w)
                except Exception as e: print('not readable:',k); continue
                f=wave.open(str(O/(k+'.wav')),'wb'); f.setparams((1,2,r,0,'NONE','')); f.writeframes((x.clip(-1,1)*32767).astype('<i2').tobytes()); f.close(); n+=1
        print(n,'sounds in',O)
    elif c=='text':
        import files,show; from nx import sarc; w=' '.join(a).lower(); n=0
        for f,b in sarc(files.get('Pack/Bootup_USen.pack//Message/Msg_USen.product.ssarc')).items():
            if b[:8]==b'MsgStdBn':
                for k,v in show.msbt(b).items():
                    if w in v.lower() or w in k.lower(): n+=1; n<80 and print(f'{f}  {k} = {v[:160]!r}')
        print(n,'found, in Pack/Bootup_USen.pack//Message/Msg_USen.product.ssarc')
    elif c=='actor':
        import files; from nx import byml; A=byml(files.get('Actor/ActorInfo.product.sbyml'))['Actors']; r=[x for x in A if x['name']==a[0]]
        if r: print(json.dumps(r[0],indent=1,ensure_ascii=False,default=str))
        else: L=[x['name'] for x in A if a[0].lower() in x['name'].lower()]; print(len(L),'actors:',' '.join(L[:300]))
    elif c in('site','dis','calls','refs','str'):
        import code_ as C
        if c=='site': [print(f'{v:x}  {k}') for k,v in sorted(C.SITES.items()) if a[0].lower() in k.lower()]; [print(f'{v[0]}  {k}   {v[1]}') for k,v in C.EXTRA.items() if a[0].lower() in (k+v[1]).lower()]
        elif c=='dis': print('\n'.join(C.dis(C.addr(a[0]),int(a[1]) if len(a)>1 else 40)))
        elif c=='str':
            for s,t in list(C.strings(' '.join(a)))[:40]: print(f'{s:x} {t!r}  used at',[f'{r:x} (function {C.start(r) or 0:x})' for r in C.refs(s)][:6])
        else: f=C.calls if c=='calls' else C.refs; print('\n'.join(f'{r:x}  in function {C.start(r) or 0:x} {C.NAME.get(C.start(r),"")}' for r in f(C.addr(a[0]))) or 'nothing found (it may be called through a table)')
    elif c=='mem': import bench,code_ as C; v=bench.mem(C.addr(a[0]) if a[0] in C.SITES or a[0] in C.EXTRA else int(a[0],16),int(a[1]),a[2] if len(a)>2 else 'u64'); print(' '.join(hex(x) if isinstance(x,int) and x>9 else str(x) for x in v))
    elif c=='free':
        import bench; L=[x for x in bench.running() if not bench.mine()]
        if L: print('THE USER IS PLAYING. Do not run Blender, renders, builds or tests now: their game drops to 3 fps. Write code and wait until this says free.'); sys.exit(1)
        print('free: the game is closed')
    elif c=='doctor': import mod; mod.doctor()
    elif c=='mods':
        import combine as K; s=a[0] if a else 'list'
        if s in('on','off'): print('switched:',', '.join(K.switch(' '.join(a[1:]),s=='on')) or 'nothing')
        elif s=='together': print('done' if K.together(force=flag(a,'--force')) else 'nothing changed')
        elif s=='play': K.play()
        else: [print('ON ' if o else 'off',n,('   needs '+', '.join(K.needs(n))) if K.needs(n) else '') for n,o in K.lines()]
    elif c=='now': import live; m=opt(a,'--mod',''); live.say(' '.join(a),m)
    elif c=='setup': import setup; sys.exit(0 if setup.run(a) else 1)
    elif c=='share': import share; share.run(Path(a[0]).resolve())
    elif c=='check-upload': import share; sys.exit(0 if share.upload() else 1)
    elif c=='studio': import subprocess; w=K/'studio/Mod Studio.exe'; subprocess.Popen([str(w)] if w.exists() and 'old' not in sys.argv else [sys.executable.replace('python.exe','pythonw.exe'),str(K/'studio/server.py')])
    elif c in('new','build','check','install'):
        import mod; f={'new':mod.new,'build':mod.build,'check':mod.check,'install':mod.install}[c]; f(Path(a[0]).resolve(),**({'code':True} if flag(a,'--code') else {}))
    elif c=='test':
        import bench; s,*a=a
        if s in('start','world'): k=dict(place='world' if s=='world' or flag(a,'--world') else None,fps=int(opt(a,'--fps',str(paths.FPS))),size=opt(a,'--size','1280x720'),save=opt(a,'--save'),only=flag(a,'--only'),keep=flag(a,'--keep')); bench.start(a,**k)
        elif s=='do': bench.do(a[0])
        elif s=='try':
            import testworld; g=opt(a,'--gear',''); ok=[testworld.attempt(x,g.split(',') if g else ()) for x in a]; sys.exit(0 if all(ok) else 1)
        elif s=='stop': bench.stop()
        elif s=='clean': bench.clean()
        elif s=='log': print('\n'.join(l[:300] for l in bench.LOG.read_text(errors='replace').splitlines() if not a or a[0].lower() in l.lower()) [-6000:])
        else: print(__doc__)
    else: print(__doc__); sys.exit(1)
def told(a):
    """runs the command and tells Mod Studio about it"""
    import live; w=live.words(a[0],a[1:]) if a else ''; m=live.named(a[1:]) if w else ''; ok=False
    if w: live.say(w,m,state='start')
    try: main(a); ok=True
    except SystemExit as e: ok=not e.code; raise
    finally:
        if w and a[0] in('build','check','install','apply','test'): live.say(w,m,state='done' if ok else 'failed')
if __name__=='__main__': told(sys.argv[1:])
