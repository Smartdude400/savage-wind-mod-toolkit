"""Shortcuts for new items and for building a mod with one script. Everything they write is ordinary game data: change it afterwards with open/apply or your own code."""
import json,re,shutil,numpy as np; from pathlib import Path; from paths import *; import files,text,bntx,objects as O,mesh; from nx import byml,sarc; from fast import enc
def installed(without=()):
    """the mods that are turned on, highest first: build a new mod on these, because only the highest copy of a file counts"""
    import combine; return [MODS/n for n in combine.on() if n not in without]
def fresh(folder,name,about):
    """an empty mod folder with its description"""
    import live; name=='Test World' or live.say(f'Building {name}',name,state='start'); M=Path(folder); shutil.rmtree(M,ignore_errors=True); (M/'romfs').mkdir(parents=True); (M/'info.json').write_text(json.dumps(dict(name=name,version='1.0',author='',description=about),ensure_ascii=False),encoding='utf-8'); return M
def flat(V,F,UV=None,colour=(1,1,1,1)):
    """a mesh with flat sides from points and faces (3 or more corners, seen from outside against the clock). UV: per face a list of (u,v), v down"""
    p=[];n=[];t=[];uv=[];ix=[]; V=np.asarray(V,float)
    for k,f in enumerate(F):
        q=V[list(f)]; w=np.array(UV[k] if UV else [(0,0),(1,0),(1,1),(0,1)][:len(f)]+[(.5,.5)]*max(0,len(f)-4),float); a=np.cross(q[1]-q[0],q[2]-q[0]); a/=np.linalg.norm(a)+1e-12; e1,e2=q[1]-q[0],q[2]-q[0]; d1,d2=w[1]-w[0],w[2]-w[0]; r=d1[0]*d2[1]-d2[0]*d1[1]; T=(e1*d2[1]-e2*d1[1])/(r if abs(r)>1e-12 else 1e-12); T-=a*T.dot(a); T=T/np.linalg.norm(T) if np.linalg.norm(T)>1e-9 else np.array([1.,0,0]); b=len(p)
        for x,y in zip(q,w): p.append(x); n.append(a); t.append(T); uv.append(y)
        ix+=[(b,b+j,b+j+1) for j in range(1,len(f)-1)]
    return dict(p=np.array(p),n=np.array(n),t=np.array(t),s=-np.ones(len(p)),uv=np.array(uv),c=np.tile(np.array(colour,float),(len(p),1)),i=np.array(ix))
def join(L): k=0; out=[]; [out.append({**m,'i':m['i']+k}) or (k:=k+len(m['p'])) for m in L]; return {q:np.concatenate([m[q] for m in out]) for q in('p','n','t','s','uv','c','i')}
def box(at,size,rect=(0,0,1,1),top=1.):
    """a block; rect: the part of the picture for every side (0..1, v down); top: how wide the upper end (+z) is"""
    x,y,z=np.array(size)/2; V=[(a*x*(top if c>0 else 1),b*y*(top if c>0 else 1),c*z) for c in(-1,1) for a,b in((-1,-1),(1,-1),(1,1),(-1,1))]; u0,v0,u1,v1=rect; r=[(u0,v1),(u1,v1),(u1,v0),(u0,v0)]; return flat(np.array(V)+at,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],[r]*6)
def change(j,todo):
    """sets values in a parameter file (JSON text form). todo: {'Attack.Power': 20, 'MaterialName': ...}; a name without a dot is looked for everywhere. Every one must exist"""
    left=set(todo)
    def go(l):
        for on,o in l.get('objects',{}).items():
            for k in o:
                a=k.split(':')[0]
                for w in(a,f'{on}.{a}'):
                    if w in todo: o[k]=todo[w]; left.discard(w)
        for y in l.get('lists',{}).values(): go(y)
    go(j); assert not left,f'not in this file: {left}'; return j
def label(mod,file,texts,on=()):
    """adds or changes texts: file for example 'ActorType/WeaponSmallSword.msbt', texts {label: text}"""
    from wr import sarc_w; out=[]
    for L in('USen','EUen'):
        f=f'Pack/Bootup_{L}.pack'
        if not (ROMFS/f).exists(): continue
        k=f'Message/Msg_{L}.product.ssarc'; B=sarc(files.get(f,[mod]+list(on))); m=sarc(B[k]); m[file]=text.from_json({'format':'msbt','texts':texts},m.get(file)); b=sarc_w(m,0x80); B[k]=enc(b); O.write(mod,f,sarc_w(B,0x2000)); out.append((f'Message/Msg_{L}.product.sarc',len(b))); files._c.clear()
    return out
def icon(mod,actor,like,im):
    """the menu picture (PIL, see-through background)"""
    from PIL import Image; d=files.get(f'UI/StockItem/{like}.sbitemico'); im=im.convert('RGBA'); im=im.crop(im.getchannel('A').getbbox()); im.thumbnail((138,138),Image.LANCZOS); c=Image.new('RGBA',(144,144)); c.paste(im,((144-im.width)//2,(144-im.height)//2)); q=bntx.replace(d,next(iter(bntx.read(d,d.index(b'BNTX')))),np.asarray(c)); O.write(mod,f'UI/StockItem/{actor}.sbitemico',enc(q)); return [(f'UI/StockItem/{actor}.bitemico',len(q))]
def hull(P,n):
    """n outermost points of a mesh: a solid shape for things that lie around"""
    k=np.arange(n)+.5; a=np.arccos(1-2*k/n); b=np.pi*(1+5**.5)*k; D=np.stack([np.cos(b)*np.sin(a),np.sin(b)*np.sin(a),np.cos(a)],1); return P[(P@D.T).argmax(0)]
def weapon(mod,like,name,shapes,pics,title,about,numbers=None,row=None,picture=None,on=()):
    """a new weapon, shield or bow made from an existing one ('like': its actor name, also a source for how it is held and how it sounds). name: new actor name, as long as the old one, with an odd last character.
    shapes: per shape of the old model a list of meshes (near, far) or None. pics: {'Alb': picture, 'Nrm': ..., 'Spm': ...}. numbers: {'Attack.Power': 20, 'General.Life': 30, ...}; row: changes in the item list. Returns the list for objects.sizes"""
    A={a['name']:a for a in byml(files.get('Actor/ActorInfo.product.sbyml',on))['Actors']}; old=A[like]; assert name not in A,f'{name} exists already'; base=old['bfres']; new=name if len(name)==len(base) else None; assert new and len(name)==len(like),'the new name must be as long as the old one'
    T=bntx.read(d:=files.get(f'Model/{base}.Tex.sbfres'),d.index(b'BNTX')); P={}
    for n,t in T.items():
        for e,im in pics.items():
            if n.endswith('_'+e): P[n]=np.asarray(im)[...,:{0x1a:3,0x1d:1,0x1e:2}[t['fmt']>>8]]
    Z=O.model(mod,base,new,shapes,P); pts=np.concatenate([s[0]['p'] for s in shapes if s]); lo,hi=pts.min(0),pts.max(0); numbers=dict(numbers or {}); pk={}
    for k,v in sarc(files.get(f'Actor/Pack/{like}.sbactorpack')).items():
        if like not in k: pk[k]=v; continue
        j=text.to_json(v); n=k.replace(like,name)
        if k.endswith('.bxml'):
            for q,x in j['objects']['LinkTarget'].items():
                if q.split(':')[0] in('GParamUser','ModelUser','PhysicsUser') and x==like: j['objects']['LinkTarget'][q]=name
                if q.split(':')[0]=='ActorNameJpn': j['objects']['LinkTarget'][q]=title
        elif k.endswith('.bmodellist'): j=json.loads(json.dumps(j).replace(base,new))
        elif k.endswith('.bgparamlist'): change(j,numbers)
        elif k.endswith('.bphysics'):
            def solid(l):
                for o in l.get('objects',{}).values():
                    c=[q for q in o if re.match(r'vertex_\d+:',q)]
                    if c: [o.__setitem__(q,[float(x) for x in h]) for q,h in zip(c,hull(pts,len(c)))]
                for y in l.get('lists',{}).values(): solid(y)
            solid(j)
        pk[n]=j
    xyz=lambda v:{k:float(x) for k,x in zip('XYZ',v)}; r={**old,'bfres':new,'mainModel':new,'aabbMin':xyz(lo),'aabbMax':xyz(hi)}
    for a,b in(('Attack.Power','attackPower'),('General.Life','generalLife'),('WeaponCommon.GuardPower','weaponCommonGuardPower')):
        if a in numbers and b in r: r[b]=numbers[a]
    used={a.get('sortKey') for a in A.values()}; k=old.get('sortKey',0)
    while k in used: k+=1
    r['sortKey']=k; r.update(row or {}); Z+=O.actor(mod,name,pk,r,on)
    msg=next(f for f,b in sarc(files.get('Pack/Bootup_USen.pack//Message/Msg_USen.product.ssarc')).items() if f.startswith('ActorType/') and (like+'_Name').encode() in b); Z+=label(mod,msg,{name+'_Name':title,name+'_Desc':about},on)
    if picture is not None: Z+=icon(mod,name,like,picture)
    return Z
FOUND={'AddParam':0,'AddSpecialFlag':0,'DropTable':'Normal','EnemyOwnItem':False,'IsCreateSharpWeapon':False,'IsEmitLandNoise':False,'IsFixedPlace':True,'IsPlayerPut':False,'IsWeaponCreateByRawLife':False,'LevelSensorMode':0,'Life':-1,'SharpWeaponJudgeType':0}     # settings of a weapon that lies on the map: more={'!Parameters':items.FOUND}
def thing(mod,name,shapes,pics,solid,title='',base='Obj_BoxWood_A',new=None,material=('Wood','Wood_Heavy'),on=()):
    """a new solid object that stands still. shapes: per shape of the base model a list of meshes or None; pics: {texture name of the base: picture}; solid: boxes for objects.solid; new: name of the new model, as long as the base's"""
    new=new or 'Obj_'+name.replace('_','')[-(len(base)-4):].rjust(len(base)-4,'X'); assert len(new)==len(base); Z=O.model(mod,base,new,shapes,pics); S=sarc(files.get('Actor/Pack/Obj_BoxIron_A_M_01.sbactorpack')); J=lambda n:text.to_json(S[n]); L=J('Actor/ActorLink/Obj_BoxIron_A_M_01.bxml'); t=L['objects']['LinkTarget']
    for a in t:
        b=a.split(':')[0]; t[a]=dict(ModelUser=name,PhysicsUser=name,ProfileUser='MapDynamicPassive',ActorNameJpn=title or name,ChemicalUser='Dummy',DamageParamUser='Dummy').get(b,t[a])
    L['objects'].pop('Tags',None); m=json.loads(json.dumps(J('Actor/ModelList/Obj_BoxIron_A_M_01.bmodellist')).replace('Obj_BoxIron_A_M_01',new).replace('Obj_BoxIron_A',new)); P=np.concatenate([s[0]['p'] for s in shapes if s]); lo,hi=P.min(0),P.max(0); xyz=lambda v:{k:float(x) for k,x in zip('XYZ',v)}
    row=dict(aabbMin=xyz(lo),aabbMax=xyz(hi),bfres=new,mainModel=new,boundingForTraverse=float(np.linalg.norm(hi-lo)),bugMask=0,cursorOffsetY=.5,instSize=145368,profile='MapDynamicPassive',sortKey=0,yLimitAlgorithm='NoLimit')
    return Z+O.actor(mod,name,{f'Actor/ActorLink/{name}.bxml':L,f'Actor/ModelList/{name}.bmodellist':m,f'Actor/Physics/{name}.bphysics':O.solid(solid,J('Actor/Physics/BoxIron_Field.bphysics'),material=material)},row,on)
