"""What Mod Studio shows and changes. Changes are a list of steps per mod (studio/drafts/<mod>/steps.json); they are tried on a draft copy, and 'put in the game' does the same steps on the installed mod.
A step: {do:'json',file,path:[...],value|delete} | {do:'label',msg,label,text} | {do:'pic',file,name,png} | {do:'pane',file,pane,set:{...}} | {do:'shape',file,scale,turn:[x,y,z],move:[x,y,z]}
In a path, {"name":"X"} picks the entry of a list whose 'name' is X. Texts of files are the JSON of lib/text.py."""
import json,struct,shutil,time,base64,io,math,re; from pathlib import Path; import numpy as np; from paths import *
import files,text,bntx,show; from nx import byml,sarc; from fast import dec
S=KIT/'studio'; DR=S/'drafts'; GAMEID='@game'; AI='Actor/ActorInfo.product.sbyml'; RS='System/Resource/ResourceSizeTable.product.srsizetable'; MSG='Pack/Bootup_{0}.pack//Message/Msg_{0}.product.ssarc//'; COMMON='Pack/Bootup.pack//Layout/Common.sblarc//'; QUEST='Pack/TitleBG.pack//Quest/QuestProduct.sbquestpack'
def order(): return [(l[2:].strip(),l[0]=='1') for l in (GAME/'mods.txt').read_text(encoding='utf-8').splitlines() if l[:2] in('0 ','1 ') and l[2:].strip()!='All mods together' and (MODS/l[2:].strip()).exists()]
def project(name):
    name=name[4:] if name.startswith('wip:') else name
    """the work folder a mod is built from, if there is one"""
    if name.startswith('new:'): return next((p for p in unbuilt() if p.name==name[4:]),None)
    x=CONF.get('folders',{}).get(name)
    if x: return ROOT/x['folder']
    for p in PROJECTS.glob(f'*/mod/{name}'): return p.parent.parent
def unbuilt():
    """work folders with a .blend file and work from the last day, but no mod in them yet ('new:<folder>' in the window)"""
    F=[p for p in PROJECTS.glob('*') if p.is_dir() and p.name!='cache'] if PROJECTS.exists() else []
    return [p for p in F if not any(p.glob('mod/*/info.json')) and any(time.time()-b.stat().st_mtime<86400 for b in p.glob('*.blend'))]
def draft(m): return DR/m
def working(name): return next(iter(PROJECTS.glob(f'*/mod/{name}')),None) if PROJECTS.exists() else None
def plain(m): return m[4:] if m.startswith('wip:') else m
def home(m):
    """the folder a mod is read from: the installed one, or, while it is being made, the one in its work folder ('wip:' = the newer version of an installed mod)"""
    if not m.startswith('wip:') and (MODS/m).exists(): return MODS/m
    return working(plain(m)) or MODS/m
def stamp(d):
    """changes when any file in it changes"""
    n=k=0
    try:
        for f in Path(d).rglob('*'):
            if f.is_file(): s=f.stat(); n=max(n,s.st_mtime_ns); k+=s.st_size+1
    except OSError: pass
    return n//1000000,k
def steps(m,which='steps'): p=draft(m)/f'{which}.json'; return json.loads(p.read_text(encoding='utf-8')) if p.exists() else []
def lower(m): L=[n for n,_ in order()]; return [MODS/n for n in L[L.index(m)+1:]] if m in L else [MODS/n for n,on in order() if on and n!=plain(m)]
def higher(m): L=[n for n,_ in order()]; return [MODS/n for n in L[:L.index(m)]] if m in L else []
def src(m): return [] if m==GAMEID else [draft(m),home(m)]
def get(m,f): return files.get(f,src(m)+(lower(m) if m!=GAMEID else []))
def was(m,f):
    """the same file as it was without this mod, or None"""
    try: return files.get(f,lower(m))
    except SystemExit: return None
def fresh(): files._c.clear(); _seen.clear()
_seen={}
def tops(m): R=home(m)/'romfs'; return sorted(f.relative_to(R).as_posix() for f in R.rglob('*') if f.is_file())
def cover(n):
    """a picture for the home page: pictures/cover.png or another picture of the work folder, else a menu picture, else a 3D model"""
    p=project(n); x=CONF.get('folders',{}).get(n)
    if p and not x:
        L=[q for q in(p/'pictures/cover.png',*sorted((p/'pictures').glob('*.png') if n.startswith('new:') else [],key=lambda x:-x.stat().st_mtime),*sorted((p/'pictures').glob('*.png')),*sorted(p.glob('*.png'))) if q.exists()]
        if L: return dict(own=L[0].relative_to(p).as_posix())
    if not home(n).exists(): return {}
    T=tops(n); i=next((f for f in T if f.startswith('UI/StockItem/')),None); m=next((f for f in T if f.startswith('Model/') and not f.endswith('.Tex.sbfres') and '_Animation' not in f),None); return dict(icon=i) if i else dict(model=m) if m else {}
_new={}
def newer(n):
    """is there a finished build in the work folder that is newer than, and different from, the installed mod?"""
    a,b=working(n),MODS/n
    if not a or not (a/'romfs').exists(): return False
    k=stamp(a/'romfs'),stamp(b/'romfs')
    if _new.get(n,(0,))[0]!=k:
        q=False
        if k[0][0]>k[1][0]+2000: F=lambda d:{f.relative_to(d).as_posix():f for f in (d/'romfs').rglob('*') if f.is_file()}; x,y=F(a),F(b); q=set(x)!=set(y) or any(x[f].stat().st_size!=y[f].stat().st_size or x[f].read_bytes()!=y[f].read_bytes() for f in x)
        _new[n]=(k,q)
    return _new[n][1]
def live(since,m):
    """for the window: what happened since then, and whether what it shows has changed"""
    import live as V,bench; L=V.read(since); s={}
    for d in [p for p in PROJECTS.glob('*') if p.is_dir()] if PROJECTS.exists() else []:            # files an AI works on without the kit: scripts, pictures, .blend files
        for q in d.glob('mod/*'): s[q.name]=d
    for d in unbuilt(): s['new:'+d.name]=d
    H=[]; now=time.time()
    for n,d in s.items():
        f=max((x for x in [*d.glob('*'),*d.glob('*/*')] if x.is_file() and 'mod' not in x.relative_to(d).parts[:1] and x.suffix in('.py','.blend','.png','.txt','.c','.md','.wav','.json') and not x.name.endswith('1')),key=lambda x:x.stat().st_mtime,default=None)
        if f and now-f.stat().st_mtime<600: H.append(dict(mod=n,file=f.name,t=f.stat().st_mtime))
    fresh_=[h['mod'] for h in H]; guess=fresh_[0] if len(fresh_)==1 else ''                         # tests don't say which mod they are for: clear when only one is being worked on
    built=next((q.parent.name for q in (PROJECTS/m[4:]).glob('mod/*/info.json')),'') if m.startswith('new:') else ''
    return dict(now=now,built=built,events=[{**e,'mod':e['mod'] or guess} for e in L],files=H,stamp=[] if not m or m==GAMEID else [*stamp(p)] if m.startswith('new:') and (p:=project(m)) else [*stamp(home(m)/'romfs'),*stamp(draft(m))],mods=[[n,on] for n,on in order()],test=bench.mine())
def mods():
    r=[]
    def add(n,on,d,ready):
        i={}
        try: i=json.loads((d/'info.json').read_text(encoding='utf-8'))
        except Exception: pass
        p=project(n); r.append(dict(id=n,on=on,ready=ready,about=i.get('description',''),version=i.get('version',''),changes=len({s.get('go') for s in steps(n)}),needs=i.get('needs',[]),folder=str(p.relative_to(ROOT)) if p and ROOT in p.parents else str(p or ''),cover=cover(n)))
    for n,on in order(): add(n,on,MODS/n,True)
    have={x['id'] for x in r}
    for d in sorted(PROJECTS.glob('*/mod/*')) if PROJECTS.exists() else []:
        if not d.is_dir() or not (d/'info.json').exists(): continue
        if d.name not in have: add(d.name,False,d,False)                                        # made, but not in the game yet
        elif newer(d.name): add('wip:'+d.name,False,d,False)
    for d in unbuilt(): add('new:'+d.name,False,d/'mod',False)                                     # no build yet: its pictures, notes and Blender files
    return r
# ---------- looking ----------
STAT=[('attackPower','Attack','Attack.Power'),('generalLife','Durability','General.Life'),('weaponCommonGuardPower','Shield strength','WeaponCommon.GuardPower'),('itemSellingPrice','Sells for','Item.SellingPrice'),('itemBuyingPrice','Costs','Item.BuyingPrice'),('sortKey','Place in the inventory',None)]
MORE={'General.IsLifeInfinite':'Never breaks','Attack.Range':'Reach (m)','Attack.GuardBreakPower':'Force against shields','WeaponThrow.ThrowDist':'Throwing distance (m)','Bow.ArrowFirstSpeed':'Shot speed','Bow.ArrowGravity':'Shot drop','Bow.ArrowReloadRate':'Reload speed','Bow.IsRapidFire':'Rapid fire','Bow.RapidFireNum':'Shots per burst','Enemy.Rank':'Rank',**{f'{k}.PlayerHold{a}Offset':f'In the hand: {n}' for k in('SmallSword','LargeSword','Spear','Bow') for a,n in(('Trans','place'),('Rot','turn'))}}
def texts(m): return sarc(get(m,'Pack/Bootup_USen.pack//Message/Msg_USen.product.ssarc'))
def label(m,name):
    """(message file, name, description) of an actor"""
    k=('L',m)
    if k not in _seen:
        T={}
        for f,b in texts(m).items():
            if f.startswith('ActorType/'):
                for l,t in show.msbt(b).items():
                    if l.endswith(('_Name','_Desc')): T[l]=(f,t)
        _seen[k]=T
    T=_seen[k]; a,b=T.get(name+'_Name'),T.get(name+'_Desc'); return (a or b or ('',''))[0],a and a[1],b and b[1]
def actors(m): k=('A',m); _seen[k]=_seen.get(k) or {a['name']:a for a in byml(get(m,AI))['Actors']}; return _seen[k]
def params(m,name):
    f=f'Actor/Pack/{name}.sbactorpack'
    try: P=sarc(get(m,f))
    except SystemExit: return None,None
    g=next((n for n in P if n.endswith('.bgparamlist')),None); return (f'{f}//{g}',text.to_json(P[g])) if g else (None,None)
def item(m,name):
    a=actors(m).get(name); assert a,f'{name} is not in the item list'; f,j=params(m,name); O=j['objects'] if j else {}; L=[]; seen=set()
    def param(p):
        o,k=p.split('.'); return next(((f'{q}',v) for q,v in O.get(o,{}).items() if q.split(':')[0]==k),(None,None))
    def add(title,row,p):
        w=[]; v=None
        if p and f:
            q,v=param(p)
            if q: w.append([f,['objects',p.split('.')[0],q]])
        if row and row in a: v=a[row]; w.append([AI,['data','Actors',{'name':name},row]])
        if w and p not in seen: seen.add(p); L.append(dict(title=title,value=v,at=w))
    gear=a.get('profile','').startswith(('Weapon','Bow','Shield'))
    for r,t,p in STAT: gear or (t:={'Durability':'Health','Place in the inventory':'Place in lists'}.get(t,t)); add(t,r,p)
    for p,n in MORE.items(): add(n,None,p)
    mf,n,d=label(m,name); ic=f'UI/StockItem/{name}.sbitemico'
    try: get(m,ic)
    except SystemExit: ic=''
    return dict(id=name,name=n or '',desc=d or '',msg=mf,kind=a.get('profile',''),model=a.get('bfres') or a.get('mainModel') or '',stats=L,icon=ic,params=j,file=f)
def pics(d): return bntx.read(d,d.index(b'BNTX')) if b'BNTX\0' in d else {}
def piclist(m,f,d=None,old=None):
    d=d if d is not None else get(m,f); T=pics(d); O=pics(old) if old else {}; dat=lambda b,t:b[t['off'][0]:t['off'][0]+t['size']]
    return [dict(file=f,name=n,w=t['w'],h=t['h'],can=(t['fmt']>>8) in(0x1a,0x1d,0x1e,0x0b)) for n,t in T.items() if n not in O or dat(old,O[n])!=dat(d,t)]
def layout(m,f):
    """all panes of a screen, with absolute places; new: not there without this mod"""
    import ui; d=get(m,f); O=was(m,f) if m!=GAMEID else None; nm=lambda b:b[4:28].split(b'\0')[0].decode('latin1'); old={nm(b) for a,b in ui.secs(O) if len(b)>=76} if O else None; X=ui.secs(d); T=[]; Mt=[]; R=[]; st=[]; last=None
    for a,b in X:
        if a==b'txl1': T=ui.names(b)
        elif a==b'mat1': Mt=ui.mats(b)
        elif a==b'pas1': st.append(last)
        elif a==b'pae1': st.pop()
        elif a in(b'pan1',b'pic1',b'txt1',b'wnd1',b'bnd1',b'prt1'):
            x,y=struct.unpack_from('<2f',b,36); sx,sy,w,h=struct.unpack_from('<4f',b,60); p=dict(name=nm(b),kind=a.decode()[:3],on=bool(b[0]&1),org=b[1],alpha=b[2],x=x,y=y,w=w,h=h,sx=sx,sy=sy,parent=st[-1] if st else None,new=old is not None and nm(b) not in old)
            if a==b'pic1':
                mi,n=struct.unpack_from('<HB',b,92); q=Mt[mi] if mi<len(Mt) else b''; cn=q[29] if len(q)>30 else 0; ti=struct.unpack_from('<H',q,44)[0] if len(q)>=46 else 999; p['tex']=T[ti] if ti<len(T) else ''; p['uv']=list(struct.unpack_from('<8f',b,96)) if n else [0,0,1,0,0,1,1,1]
            if a==b'txt1':
                n,buf,mi=struct.unpack_from('<3H',b,76); fs=struct.unpack_from('<2f',b,104); to=struct.unpack_from('<I',b,88+0)[0]; p.update(text=b[0xa0:0xa0+n].decode('utf-16le','replace').split('\0')[0],room=buf//2-1,size=fs[1],col=list(Mt[mi][40:43]) if mi<len(Mt) else [255,255,255])
            last=len(R); R.append(p)
    return dict(file=f,panes=R,combined=COMMON+'timg/__Combined.bntx' if f.startswith(COMMON) else '')
def objs(b): h=lambda o:o['HashId'][1] if isinstance(o['HashId'],tuple) else o['HashId']; return {h(o):o for o in byml(b)['Objs']}
def quests(m,only=True):
    try: Q=byml(get(m,QUEST))
    except SystemExit: return []
    old=was(m,QUEST) if only else None; O={q['Name']:q for q in byml(old)} if old else {}; T=texts(m); r=[]; TO=sarc(files.get('Pack/Bootup_USen.pack//Message/Msg_USen.product.ssarc',lower(m))) if only else {}
    for i,q in enumerate(Q):
        f=next((x for x in(f"QuestMsg/QL_{q['Name']}.msbt",f"QuestMsg/{q['Name']}.msbt") if x in T),''); same=O.get(q['Name'])==q and T.get(f)==TO.get(f)
        if only and same: continue
        t=show.msbt(T[f]) if f in T else {}; pre=f[9:-5]+'_'; g=lambda k:t.get(pre+k,t.get(k,'')); r.append(dict(name=q['Name'],index=i,title=g('Name') or q['Name'],where=q.get('Location',''),who=q.get('Orderer',''),file=QUEST,msg=f if f in T else '',steps=[dict(name=s.get('Name',''),flag=s.get('NextFlag',''),label=next((k for k in(pre+s.get('MessageName',''),s.get('MessageName','')) if k in t),''),text=g(s.get('MessageName','')),marks=[dict(name=x.get('Name',''),x=x.get('Location',{}).get('X'),z=x.get('Location',{}).get('Z')) for x in s.get('IndicatorActors',[])]) for s in q.get('Steps',[])],titlelabel=next((k for k in(pre+'Name','Name') if k in t),''),new=q['Name'] not in O if only else False))
    return r
def contents(m):
    k=('C',m)
    if k in _seen: return _seen[k]
    C=dict(models=[],pictures=[],items=[],texts=[],screens=[],places=[],quests=[],sounds=[],files=[],code=0)
    for f in tops(m):
        n=f.rsplit('/',1)[-1]; C['files'].append(dict(file=f,size=(home(m)/'romfs'/f).stat().st_size))
        try:
            if f.startswith('Model/') and n.endswith('.Tex.sbfres'): d=get(m,f); C['pictures']+=piclist(m,f,d,was(m,f))
            elif f.startswith('Model/'):
                try: from linkread import M; q=M(get(m,f)).model(); C['models'].append(dict(file=f,name=n[:-7],tris=sum(len(s['ix']) for s in q['shapes'])))
                except Exception: pass
            elif f.startswith('UI/') and n.endswith('.sbitemico'): C['pictures']+=piclist(m,f)
            elif f==AI:
                b=was(m,f); O={a['name']:a for a in byml(b)['Actors']} if b else {}; A=actors(m)
                for a,r in A.items():
                    if O.get(a)!=r: C['items'].append(dict(id=a,name=label(m,a)[1] or a,kind=r.get('profile',''),new=a not in O,icon=f'UI/StockItem/{a}.sbitemico' if (home(m)/f'romfs/UI/StockItem/{a}.sbitemico').exists() else ''))
            elif f.startswith('Map/') and n.endswith('mubin'):
                b=was(m,f); O=objs(b) if b else {}; N=objs(get(m,f))
                for h,o in N.items():
                    if O.get(h)!=o and 'Translate' in o: r=o.get('Rotate',0.); C['places'].append(dict(file=f,hash=h,name=o['UnitConfigName'],at=o['Translate'],turn=r,new=h not in O))
            elif n=='Bootup_USen.pack':
                N=texts(m); O=sarc(files.get(f+'//Message/Msg_USen.product.ssarc',lower(m)))
                for q,b in N.items():
                    if O.get(q)!=b and b[:8]==b'MsgStdBn':
                        o=show.msbt(O[q]) if q in O else {}
                        C['texts']+=[dict(msg=q,label=l,text=t,new=l not in o) for l,t in show.msbt(b).items() if o.get(l)!=t]
            elif n=='Bootup.pack':
                N=sarc(get(m,f+'//Layout/Common.sblarc')); O=sarc(files.get(f+'//Layout/Common.sblarc',lower(m)))
                for q,b in N.items():
                    if O.get(q)==b: continue
                    if q.endswith('.bntx'): C['pictures']+=[{**x,'ui':1} for x in piclist(m,COMMON+q,b,O.get(q))]
                    if q.endswith('.bflyt'): C['screens'].append(dict(file=COMMON+q,name=q.split('/')[-1][:-6]))
            elif n=='TitleBG.pack': C['quests']=quests(m)
            elif n.endswith('.bars'):
                from sound import bars_read; C['sounds']+=[dict(file=f,name=x) for x,(_,w) in bars_read(get(m,f)).items() if w is not None]
            elif n=='patches.txt': C['code']=len([l for l in (home(m)/'romfs'/f).read_text().splitlines() if l.strip()])
        except (SystemExit,Exception) as e: C.setdefault('trouble',[]).append(f'{f}: {type(e).__name__} {e}')
    p=project(m); C['notes']=[]
    x=CONF.get('folders',{}).get(m)
    if p and not x:
        C['notes']=[x.name for x in sorted(p.glob('*')) if x.suffix in('.txt','.md')]; C['blends']=[x.name for x in p.glob('*.blend')]; C['go']=(p/'go.cmd').exists(); C['own']=[str(x.relative_to(p)).replace('\\','/') for x in sorted(p.rglob('*.png'),key=(lambda x:-x.stat().st_mtime) if m.startswith('new:') else None) if 'mod' not in x.relative_to(p).parts[:1]]
    elif p: C['blends']=[b for b in x.get('blends',[]) if (p/b).exists()]
    C['folder']=str(p) if p else ''; _seen[k]=C; return C
def world(B):
    W=[]
    for b in B:
        s=b['srt']; sc,r,t=s[:3],s[3:7],s[7:]
        if b['flags']>>12&7==1: cx,cy,cz=np.cos(r[:3]); sx,sy,sz=np.sin(r[:3]); R=np.array([[cz*cy,cz*sy*sx-sz*cx,cz*sy*cx+sz*sx],[sz*cy,sz*sy*sx+cz*cx,sz*sy*cx-cz*sx],[-sy,cy*sx,cy*cx]])
        else: x,y,z,w=r; R=np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
        A=np.eye(4); A[:3,:3]=R*np.array(sc); A[:3,3]=t; W.append(W[b['parent']]@A if b['parent']>=0 else A)
    return W
def model(m,f):
    from linkread import M; q=M(get(m,f)).model(); W=world(q['bones']); b64=lambda a:base64.b64encode(a.tobytes()).decode(); out=[]; tf=f.replace('.sbfres','.Tex.sbfres'); names={}
    try: names={n:(t['w'],t['h']) for n,t in pics(get(m,tf)).items()}
    except SystemExit: tf=''
    lo,hi=np.full(3,9e9),np.full(3,-9e9)
    for s in q['shapes']:
        p=s['at']['_p0'][:,:3].astype(float); n=s['at'].get('_n0'); n=np.zeros_like(p)+[0,1,0] if n is None else n[:,:3].astype(float)
        if s['skin']==0: A=W[s['bone']]; p=p@A[:3,:3].T+A[:3,3]; n=n@A[:3,:3].T
        elif s['skin']==1 and '_i0' in s['at']: B=np.stack([W[k] for k in q['mb']]); i=s['at']['_i0'][:,0].astype(int); p=np.einsum('nij,nj->ni',B[i][:,:3,:3],p)+B[i][:,:3,3]; n=np.einsum('nij,nj->ni',B[i][:,:3,:3],n)
        uv=s['at'].get('_u0'); uv=np.zeros((len(p),2)) if uv is None else uv[:,:2]; tx=dict(s['tex'])
        if not len(s['ix']) or np.ptp(p[s['ix'].ravel()],0).max()<.001: continue
        lo=np.minimum(lo,p.min(0)); hi=np.maximum(hi,p.max(0)); T={k:v for k,v in(('alb',tx.get('_a0')),('nrm',tx.get('_n0')),('spm',tx.get('_s0')),('emm',tx.get('_e0'))) if v in names}
        out.append(dict(name=s['name'],mat=s['mat'],tex=T,p=b64(p.astype('<f4')),n=b64(n.astype('<f4')),uv=b64(uv.astype('<f4')),i=b64(s['ix'].astype('<u4')),tris=len(s['ix'])))
    return dict(file=f,name=q['name'],texfile=tf,shapes=out,lo=lo.tolist(),hi=hi.tolist(),bones=len(q['bones']),pictures=list(names))
def png(m,f,name):
    from PIL import Image; d=get(m,f); T=pics(d); a=bntx.picture(d,T[name]).copy(); a[...,3]=255 if T[name]['fmt']>>8 in(0x1d,0x1e) else a[...,3]; im=Image.fromarray(a); o=io.BytesIO(); im.save(o,'PNG'); return o.getvalue()
def wav(m,f,name):
    import wave; from sound import bars_read; from wavdec import fwav_read; x,r=fwav_read(bars_read(get(m,f))[name][1]); o=io.BytesIO(); w=wave.open(o,'wb'); w.setparams((1,2,r,0,'NONE','')); w.writeframes((x.clip(-1,1)*32767).astype('<i2').tobytes()); w.close(); return o.getvalue()
def find(q):
    """the game's own things: {items, models, quests} with these words"""
    w=q.lower().split(); A=actors(GAMEID); hit=lambda *s:all(any(x in str(y).lower() for y in s) for x in w); I=[]
    for a,r in A.items():
        n=label(GAMEID,a)[1]
        if hit(a,n or ''): I.append(dict(id=a,name=n or a,kind=r.get('profile',''),icon=f'UI/StockItem/{a}.sbitemico' if (ROMFS/f'UI/StockItem/{a}.sbitemico').exists() else ''))
    I.sort(key=lambda x:(x['name']==x['id'],x['name'])); R=[dict(file=f'Model/{p.name}',name=p.name[:-7]) for p in sorted((ROMFS/'Model').glob('*.sbfres')) if not p.name.endswith('.Tex.sbfres') and '_Animation' not in p.name and hit(p.name)]
    return dict(items=I[:150],models=R[:150],quests=[x for x in quests(GAMEID,False) if hit(x['name'],x['title'],x['where'])][:170],more=[len(I),len(R)])
def readable(m,f):
    d=get(m,f); j=text.to_json(d) if len(d)<3_000_000 else None
    return dict(file=f,json=text.dumps(j) if j else None,text=None if j else show.show(f,d)[:200000],inside=sorted(sarc(d)) if d[:4]==b'SARC' else None)
# ---------- changing ----------
def walk(j,path):
    for p in path:
        if isinstance(p,dict): k,v=next(iter(p.items())); j=next((x for x in j if (x.get(k)[ '!u32'] if isinstance(x.get(k),dict) else x.get(k))==v),None); assert j is not None,f'{v} is not in this file'
        else: j=j[p]
    return j
def like(old,v):
    """keeps the kind of number the game has there"""
    if isinstance(old,bool): return bool(v)
    if isinstance(old,int) and not isinstance(v,bool): return int(round(float(v)))
    if isinstance(old,float): return float(np.float32(v))
    if isinstance(old,list) and old and all(isinstance(x,(int,float)) for x in old): assert len(v)==len(old); return [like(a,b) for a,b in zip(old,v)]
    if isinstance(old,str): return str(v)
    return v
def shape(d,scale,turn,move):
    """turns, moves and scales a whole model in place (all detail levels)"""
    import mesh; from linkread import M; b=bytearray(d); u=lambda c,o:(lambda r:r[0] if len(r)==1 else r)(struct.unpack_from('<'+c,b,o)); f=M(d); q=f.model(); mm=u('Q',0x28); B=u('Q',u('Q',0x90)+8); vt,sh=u('Q',mm+0x28),u('Q',mm+0x30); a,c,e=(math.radians(x) for x in turn); cx,cy,cz,sx,sy,sz=math.cos(a),math.cos(c),math.cos(e),math.sin(a),math.sin(c),math.sin(e); R=np.array([[cz*cy,cz*sy*sx-sz*cx,cz*sy*cx+sz*sx],[sz*cy,sz*sy*sx+cz*cx,sz*sy*cx-cz*sx],[-sy,cy*sx,cy*cx]]); W=world(q['bones']); mv=np.array(move,float); assert .01<scale<100
    assert all(s['skin']==0 for s in q['shapes']),'this model bends with a skeleton: change it in Blender'
    for j,s in enumerate(q['shapes']):
        o=sh+112*j; v=vt+96*u('H',o+0x62); n=u('I',v+0x58); p=B+u('I',v+0x50); bs=[]
        A=W[s['bone']]; I=np.linalg.inv(A); F=I[:3,:3]@R@A[:3,:3]; mo=lambda x:((x@A[:3,:3].T+A[:3,3])@R.T*scale+mv)@I[:3,:3].T+I[:3,3]
        for k in range(u('B',v+0x55)): z=u('I',u('Q',v+0x38)+16*k); p=(p+7)&~7; bs.append((p,z,u('I',u('Q',v+0x40)+16*k))); p+=z
        for k in range(u('B',v+0x54)):
            t=u('Q',v+0x10)+16*k; nm=f.st(u('Q',t)); fm=u('H',t+8); of,bi=u('2H',t+12); st,z,sd=bs[bi]; raw=np.frombuffer(b,np.uint8,z,st).reshape(n,sd)
            if nm=='_p0': ty={0x1505:'<f2',0x1805:'<f4'}[fm]; w=3*np.dtype(ty).itemsize; x=raw[:,of:of+w].copy().view(ty).astype(float); raw[:,of:of+w]=mo(x).astype(ty).copy().view(np.uint8).reshape(n,w)
            elif nm=='_n0' and fm==0xe02: x=raw[:,of:of+4].copy().view('<u4')[:,0].astype(np.int64); y=np.stack([(((x>>h)&1023)^512)-512 for h in(0,10,20)],1)@F.T; y=np.rint(y/np.linalg.norm(y,axis=1,keepdims=True).clip(1e-9)*511).astype(np.int64)&1023; raw[:,of:of+4]=((x&~0x3fffffff)|y[:,0]|y[:,1]<<10|y[:,2]<<20).astype('<u4')[:,None].copy().view(np.uint8).reshape(n,4)
            elif nm in('_t0','_b0') and fm==0xb02: x=raw[:,of:of+3].copy().view('i1').astype(float)@F.T; raw[:,of:of+3]=np.rint(x.clip(-127,127)).astype('i1').view(np.uint8)
        bx,rd=u('Q',o+0x40),u('Q',o+0x48)
        for l in range(len([1 for h in range(8) if mesh.L0_ok(b,u,o,h)])):
            for k in range(2): g=bx+(l*2+k)*24; c6=np.array(u('6f',g)); cs=np.array([c6[:3]+c6[3:]*[x,y,z] for x in(-1,1) for y in(-1,1) for z in(-1,1)]); cs=mo(cs); struct.pack_into('<6f',b,g,*((cs.min(0)+cs.max(0))/2),*((cs.max(0)-cs.min(0))/2))
            struct.pack_into('<f',b,rd+4*l,u('f',rd+4*l)*scale+float(np.linalg.norm(mv)))
    return bytes(b)
def newpic(d,name,im):
    """an RGBA picture (PIL) over a texture; keeps the size the game has"""
    import mesh; T=pics(d); t=T[name]; from PIL import Image; k=t['fmt']>>8; a=np.asarray(im.convert('RGBA').resize((t['w'],t['h']),Image.LANCZOS))
    if k==0x0b: return bntx.replace(d,name,a)
    cp=[t['comp']>>8*i&255 for i in range(4)]; ch=np.zeros((*a.shape[:2],4),np.uint8)                 # undo the way the game reads the channels
    for i in range(3,-1,-1):
        if cp[i]>=2: ch[...,cp[i]-2]=a[...,i]
    n={0x1a:3,0x1d:1,0x1e:2}[k]; X=ch[...,:n].astype(float); d=bytearray(d); B=d.index(b'BNTX')
    assert k!=0x1a or bntx.picture(bytes(d),t)[...,3].min()>250,'this texture has see-through parts; change it in the project instead'
    def half(x): h,w=x.shape[:2]; x=x[:h//2*2 or 1,:w//2*2 or 1]; x=x if h<2 else (x[::2]+x[1::2])/2; return x if w<2 else (x[:,::2]+x[:,1::2])/2
    buf=np.frombuffer(bytes(d[t['off'][0]:t['off'][0]+t['size']]),np.uint8).copy()
    for i,(bw,bh,bb) in enumerate(bntx.mips(t)):
        if i>=len(t['off']): break
        s=t['off'][i]-t['off'][0]; e=t['off'][i+1]-t['off'][0] if i+1<len(t['off']) else t['size']; q=buf[s:e].copy(); bntx.sw(bntx.encode(X,t['fmt']),t,i,q); buf[s:e]=q; X=half(X)
    d[t['off'][0]:t['off'][0]+t['size']]=buf.tobytes(); return bytes(d)
def pane(d,name,st):
    import ui; h=struct.unpack_from('<H',d,6)[0]; X=ui.secs(d); hit=0
    for s in X:
        if s[0] in(b'pan1',b'pic1',b'txt1',b'wnd1',b'bnd1',b'prt1') and s[1][4:28].split(b'\0')[0].decode('latin1')==name:
            b=bytearray(s[1]); hit=1
            for k,v in st.items():
                if k in('x','y','w','h'): struct.pack_into('<f',b,dict(x=36,y=40,w=68,h=72)[k],float(v))
                elif k=='on': b[0]=b[0]&~1|bool(v)
                elif k=='size': w0,h0=struct.unpack_from('<2f',b,104); struct.pack_into('<2f',b,104,w0/h0*float(v),float(v))
                elif k=='text':
                    n,buf=struct.unpack_from('<2H',b,76); e=(v+'\0').encode('utf-16le'); assert len(e)<=buf,f'too long: at most {buf//2-1} letters'; b[0xa0:0xa0+max(n,len(e))]=e.ljust(max(n,len(e)),b'\0')[:max(n,len(e))]; assert max(n,len(e))==n,'too long for this place'
            s[1]=bytes(b); break
    assert hit,f'{name} is not on this screen'; o=b''.join(a+struct.pack('<I',len(b)+8)+b for a,b in X); return d[:h]+o
def files_of(s):
    if s['do']=='label': return [MSG.format(L)+s['msg'] for L in('USen','EUen') if (ROMFS/f'Pack/Bootup_{L}.pack').exists()]
    return [s['file']]
def run(st,out,base,own=True,where=None):
    """does steps on the mod folder 'out', reading from it and then from 'base'. Not own: only steps for files this mod has too"""
    from PIL import Image; import objects; todo={}; notes=[]; grew=[]
    for s in st:
        for f in files_of(s): todo.setdefault(f,[]).append(s)
    for f,L in todo.items():
        t=f.split('//')[0]
        if not own and (not (Path(out)/'romfs'/t).exists() or L[0]['do']=='shape'): continue
        files._c.clear(); d0=d=files.get(f,[out]+base); J=None
        for s in L:
            try:
                if s['do']=='json':
                    J=J or text.to_json(d); p=walk(J,s['path'][:-1]) if s['path'] else None
                    if not s['path']: J=s['value']
                    elif s.get('delete'): x=walk(p,[s['path'][-1]]); p.remove(x) if isinstance(p,list) else p.pop(s['path'][-1])
                    else: k=s['path'][-1]; p[k]=like(p[k],s['value']) if (isinstance(p,list) or k in p) else s['value']
                    continue
                if J is not None: d=text.from_json(J,d); J=None
                if s['do']=='label': d=text.from_json({'format':'msbt','texts':{s['label']:s['text']}},d)
                elif s['do']=='pic': d=newpic(d,s['name'],Image.open(where/s['png']))
                elif s['do']=='pane': d=pane(d,s['pane'],s['set'])
                elif s['do']=='shape': d=shape(d,s['scale'],s['turn'],s['move'])
            except AssertionError as e:
                if own: raise
                notes.append(f'{Path(out).name}: {e}')
        if J is not None: d=text.from_json(J,d)
        if d!=d0:
            files.put(out,f,d,base)
            if len(d)>len(d0): import work; q=f.split('//'); grew+=[(work.res_name(q[-1]),len(d))]+([(work.res_name(q[-2]),len(files.get('//'.join(q[:-1]),[out]+base)))] if len(q)>1 and not q[-2].endswith('.pack') else [])
            files._c.clear()
    return grew,notes
def key(s): return json.dumps([s['do'],s.get('file'),s.get('path'),s.get('msg'),s.get('label'),s.get('name'),s.get('pane'),sorted(s.get('set',{}))])
def write(m,st,which='steps'): p=draft(m); p.mkdir(parents=True,exist_ok=True); (p/f'{which}.json').write_text(json.dumps(st,ensure_ascii=False,indent=1),encoding='utf-8')
def change(m,new):
    """adds steps to the draft"""
    assert m in [n for n,_ in order()],m; D=draft(m); go=time.time_ns()//1000
    for s in new: s['go']=go                                    # one press of 'Save change' is undone as one
    for s in new:
        if 'data' in s: (D/'pics').mkdir(parents=True,exist_ok=True); n=f'pics/{int(time.time()*1000)}.png'; from PIL import Image; Image.open(io.BytesIO(base64.b64decode(s.pop('data')))).convert('RGBA').save(D/n); s['png']=n
    try: run(new,D,[MODS/m]+lower(m),where=D)
    except BaseException: rebuild(m); raise
    L=steps(m); gone={key(s) for s in new if s['do']!='shape'}; write(m,[s for s in L if s['do']=='shape' or key(s) not in gone]+new); fresh()
def rebuild(m):
    D=draft(m); shutil.rmtree(D/'romfs',ignore_errors=True); files._c.clear(); L=steps(m)
    if L: run(L,D,[MODS/m]+lower(m),where=D)
    fresh()
def undo(m,all_=False): L=steps(m); write(m,[] if all_ or not L else [s for s in L if s.get('go')!=L[-1].get('go')]); rebuild(m)
def into_game(m):
    """does the draft's steps on the installed mod, and on mods above it that carry a copy of the same files"""
    import bench,objects
    if bench.running(): raise ValueError('The game is open. Close it first, then press the button again.')
    L=steps(m); assert L,'nothing has been changed'; T=time.strftime('%Y%m%d-%H%M%S'); top={f.split('//')[0] for s in L for f in files_of(s)}; tgt=[MODS/m]+[h for h in higher(m) if any((h/'romfs'/t).exists() for t in top)]
    for t in tgt: shutil.copytree(t,KIT/'backups'/f'{t.name} {T}')
    try:
        g,notes=run(L,MODS/m,lower(m),where=draft(m))
        for h in tgt[1:]: i=[MODS/n for n,_ in order()]; g2,n2=run(L,h,i[i.index(h)+1:],own=False,where=draft(m)); g+=g2; notes+=n2
        if g:
            i=[MODS/n for n,on in order() if on or n==m]; r=next((x for x in i if (x/'romfs'/RS).exists()),MODS/m); files._c.clear(); objects.sizes(r,g,i[i.index(r)+1:])
    except BaseException:
        for t in tgt: shutil.rmtree(t); shutil.copytree(KIT/'backups'/f'{t.name} {T}',t)
        fresh(); raise
    write(m,steps(m,'done')+L,'done'); write(m,[]); shutil.rmtree(draft(m)/'romfs',ignore_errors=True); fresh(); import combine; combine.together(lambda t:None); return dict(mods=[t.name for t in tgt],notes=notes)
def after_install(m):
    """called by 'kit.py install': a freshly built mod gets the changes made in Mod Studio again"""
    n=0
    for x in [m]+[p.name for p in lower(m)]:
        L=steps(x,'done')
        if L: files._c.clear(); i=[MODS/q for q,_ in order()]; run(L,MODS/m,i[i.index(MODS/m)+1:],own=x==m,where=draft(x)); n+=len(L) if x==m else 0
    fresh(); return n
