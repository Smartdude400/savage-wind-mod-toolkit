"""The test world: a flat beach in the north-east of Hyrule with stations for looking at and trying out new things. It only exists in the hidden test copy and is built fresh on top of whatever mods are being tested.
kit.py test world [mod ...]    kit.py test try <actor> [actor ...]    more commands for 'test do': see WORDS"""
import json,math,time,re,zlib,shutil,numpy as np; from pathlib import Path; from paths import *
import files,items,objects as O,world,terrain,savefile; from nx import byml
OX,OY,OZ=4787.,105.5,-2995.; NAME='Test World'; G=0.; TOP=OY+1.                       # middle of the field (x to the east, z to the south) and the height of the floor
def at(dx,dz,y=None): x,z=OX+dx,OZ+dz; return (x,(terrain.height(x,z) or OY) if y is None else y,z)
# name: (place, where to look: yaw 0 = south, 90 = east, 180 = north, 270 = west; pitch), what it is for)
ST={'start':((-2,3,TOP),(90,-8),'the west end of the floor'),
 'show':((7.5,-3.2,TOP),(180,-6),'in front of the stands'),
 'floor':((15,6,TOP),(180,-8),'middle of the floor, 1 m squares'),
 'arena':((-32,11,TOP),(180,-8),'ring of posts, 14 m wide, enemies and animals'),
 'range':((-3,-27,TOP),(270,-4),'targets at 10, 20, 40 and 55 m'),
 'ramps':((0,16,TOP),(0,-6),'slopes of 10, 20, 30 and 45 degrees'),
 'stairs':((12,16,TOP),(0,-6),'stairs up to 3 m'),
 'heights':((24,16,TOP),(0,-4),'platforms of 1, 2, 4 and 8 m: falls, jumps, gliding'),
 'walls':((47,16,TOP),(0,2),'left: a wall to climb, 10 m; right: one that cannot be climbed'),
 'things':((44,0,TOP),(90,-8),"the game's own things: pot on a fire, crate, barrel, bomb barrel, iron box, chest"),
 'shore':((72,0,None),(90,-8),'the edge of the sea'),
 'water':((100,0,106.),(270,-8),'deep water: swimming')}
FAR={'grass':(1735,117,1960,'a field of low grass by a stable'),'stable':(1745,117,1922,'a stable with people and horses'),'village':(1809,220,1021,'Kakariko'),'desert':(-2900,None,2900,'hot by day, cold at night'),'snow':(-2700,None,-2900,'cold'),'volcano':(2150,None,-2500,'burning heat')}
WORDS="""  at <place>                        goes to a station or a place far away (at ? lists them)
  item <actor> [amount]             puts an item into the inventory, new ones too
  equip <actor>                     Link takes it (weapon, bow, shield, clothes)
  gear                              basic equipment: sword, bow, shield, all arrows, glider
  spawn <actor> [how many] [metres] [weapon,bow,shield]     creates it in front of Link
  show <actor>                      puts it on two stands: front and back towards Link
  photo <picture> [right] [up] [zoom] [yaw]    a close-up of what was shown or created last, without Link: moved by metres (second stand: 10), looking north (180) or another way
  clear                             removes what was created (goes away and comes back)
  sheet <name> <picture> [...]      puts pictures together into one"""
GRID,SIGN,FLOOR,WALLS,RING='Obj_TestGrid_A_01','Obj_TestSign_A_01','Obj_TestFloor_A_01','Obj_TestWalls_A_01','Obj_TestRing_A_01'
# ---------- building ----------
def turned(ax): x,y,z=ax; cx,cy,cz,sx,sy,sz=math.cos(x),math.cos(y),math.cos(z),math.sin(x),math.sin(y),math.sin(z); return np.array([[cz*cy,cz*sy*sx-sz*cx,cz*sy*cx+sz*sx],[sz*cy,sz*sy*sx+cz*cx,sz*sy*cx-cz*sx],[-sy,cy*sx,cy*cx]])
def block(c,s,turn=(0,0,0),uv=None):
    """a box in world directions (y up); its pictures repeat every 4 m, or uv: (side, rectangle) for one side with a picture of its own"""
    h=np.array(s)/2; R=turned(turn); V=np.array([(a*h[0],b*h[1],d*h[2]) for a in(-1,1) for b in(-1,1) for d in(-1,1)]); F={'+x':(4,5,7,6),'-x':(0,1,3,2),'+y':(2,3,7,6),'-y':(0,1,5,4),'+z':(1,3,7,5),'-z':(0,2,6,4)}; out=[]
    for k,f in F.items():
        q=V[list(f)]; n=np.cross(q[1]-q[0],q[2]-q[0]); f=list(f)[::-1] if n@q.mean(0)<0 else list(f); ax='xyz'.index(k[1]); u,v=[(2,1),(0,2),(0,1)][ax]; P=V[f]; sg=1 if k in('-x','+z','+y','-y') else -1
        if uv and uv[0]==k: r=uv[1]; w=[(r[0]+(r[2]-r[0])*(p[u]*sg/h[u]+1)/2,r[3]-(r[3]-r[1])*(p[v]/h[v]+1)/2) for p in P]
        elif uv: w=[(uv[2][0]+.01*(p[u]>0),uv[2][1]+.01*(p[v]>0)) for p in P]
        else: w=[((P[i]+np.array(c)*(turn==(0,0,0)))[u]/4,-(P[i]+np.array(c)*(turn==(0,0,0)))[v]/4) for i in range(4)]
        out.append((V[f]@R.T+np.array(c),w))
    return out
def mesh_of(L):
    V=[];F=[];U=[]
    for p,w in L: F.append(range(len(V),len(V)+4)); V+=list(p); U.append(w)
    return items.flat(V,F,U)
def course():
    """everything that is solid: {actor: (model name, blocks, places)}. A block: (middle, size, turn, wall kind), measured from its place. Solid things only work up to about 30 m from the middle of their actor: so there are several"""
    B=[((3,2.1,-20.3),(34,4.2,.3))]+[((x,.3,-17),(1.4,.6,1.4)) for x in(-10,-5,0,5,10,15)]; z0=10.                      # middle: 10 east, 8 south
    for a,x,l in((10,-20,12),(20,-14,10),(30,-8,8),(45,-2,6)): a=math.radians(a); d=np.array((0,math.sin(a),math.cos(a))); n=np.array((0,math.cos(a),-math.sin(a))); c=np.array((x,0,z0))+d*l/2-n*.2; B.append((tuple(c),(4.6,.4,l),(-a,0,0)))
    B+=[((4.5,(.25*k+.25)/2,z0+.2+.4*k),(4,.25*k+.25,.4+(k==11)*3)) for k in range(12)]+[((x,h/2,16),(4,h,4)) for x,h in((10,1),(15,2),(20,4),(25,8))]
    return {GRID:('Obj_TestGrd_A',B,[(10,8)]),FLOOR:('Obj_TestFlo_A',[((0,-1.25,0),(20,2.5,20))],[(-58+20*i,-26+20*k) for i in range(7) for k in range(4)]),WALLS:('Obj_TestWal_A',[((-4.5,5,0),(6,10,2)),((4.5,5,0),(6,10,2),(0,0,0),'NoClimb')],[(47.5,26)]),RING:('Obj_TestRin_A',[((14*math.cos(a),.45,14*math.sin(a)),(.3,.9,.3)) for a in np.arange(12)*math.pi/6],[(-32,0)])}
CELL={}
def pictures():
    from PIL import Image,ImageDraw,ImageFont
    def font(n):
        for f in('seguisb.ttf','segoeui.ttf','arial.ttf'):
            try: return ImageFont.truetype(f,n)
            except OSError: pass
        return ImageFont.load_default(n)
    g=Image.new('RGB',(512,512),(74,76,78)); d=ImageDraw.Draw(g)
    for i in range(4):
        for j in range(4):
            if (i+j)%2: d.rectangle((i*128,j*128,i*128+127,j*128+127),fill=(84,86,88))
    for k in range(0,513,128): d.line((k,0,k,512),fill=(118,120,122),width=3 if k%512 else 7); d.line((0,k,512,k),fill=(118,120,122),width=3 if k%512 else 7)
    s=Image.new('RGB',(1024,1024),(52,54,58)); d=ImageDraw.Draw(s); T=['10°','20°','30°','45°','STAIRS','1 m','2 m','4 m','8 m','CLIMB','NO CLIMB','ARENA','10 m','20 m','40 m','55 m','SHOW','THINGS','RANGE','']
    for k,t in enumerate(T): x,y=k%4*256,k//4*128; d.rectangle((x+3,y+3,x+252,y+124),fill=(34,38,42),outline=(196,190,150),width=4); f=font(60 if len(t)<7 else 44); b=d.textbbox((0,0),t,font=f); d.text((x+128-(b[0]+b[2])/2,y+64-(b[1]+b[3])/2),t,font=f,fill=(214,208,172)); CELL[t]=(x/1024,y/1024,(x+256)/1024,(y+128)/1024)
    for r,c in((190,(196,190,178)),(150,(120,38,30)),(110,(196,190,178)),(70,(120,38,30)),(30,(196,190,178))): d.ellipse((200-r,824-r,200+r,824+r),fill=c)
    CELL['aim']=(10/1024,634/1024,390/1024,1014/1024); CELL['plain']=(600/1024,900/1024); return np.asarray(g),np.asarray(s)
def signs():
    S=[]; P=lambda t:CELL[t]; pl=CELL['plain']; board=lambda t,x,y,z,side='-z',w=1.6: S.extend(block((x,y+G,z),(w,w/2,.08) if side[1]=='z' else (.08,w/2,w),uv=(side,P(t),pl))+block((x,y+G-.9,z),(.1,1.2,.1),uv=('',(0,0,0,0),pl)))
    for t,x in(('10°',-10),('20°',-4),('30°',2),('45°',8)): board(t,x-1.6,1.4,17.2,w=1.1)
    board('STAIRS',13,1.4,17.2,w=1.1)
    for t,x in(('1 m',20),('2 m',25),('4 m',30),('8 m',35)): board(t,x-1.2,1.4,21.4,w=1.1)
    board('CLIMB',40.6,1.5,24.3,w=1.4); board('NO CLIMB',49.6,1.5,24.3,w=1.4); board('ARENA',-26,1.5,13.5,'+z',1.6); board('THINGS',37.5,1.5,-6,'-x',1.5); board('RANGE',-3,1.5,-30,'+x',1.5)
    for t,x in(('10 m',-13),('20 m',-23),('40 m',-43),('55 m',-58)): y=0; S.extend(block((x,G+y+1.5,-27),(.15,2,2),uv=('+x',P('aim'),pl))); board(t,x,y+3.1,-27,'+x',1.4)
    return S
def build(mods,out=None):
    """the mod folder of the test world, on top of the given mods (highest first)"""
    t0=time.time(); M=items.fresh(out or CACHE/NAME,NAME,'Only for the hidden test copy.'); on=[Path(m) for m in mods]; grid,sign=pictures(); n=np.dstack([np.full((64,64),128,np.uint8)]*2+[np.zeros((64,64),np.uint8)]); Z=[]
    pic=lambda p:{'Obj_BoxWood_A_01_Alb':p,'Obj_BoxWood_A_01_Nrm':n}; L=[]
    for a,(new,B,places) in course().items():
        solid=[dict(at=b[0],size=b[1],turn=b[2] if len(b)>2 else (0,0,0),**({'wall':b[3]} if len(b)>3 else {})) for b in B]; Z+=items.thing(M,a,[[mesh_of([q for b in B for q in block(*b[:3])])],None],pic(grid),solid,'Test world',new=new,material=('Stone','Stone'),on=on); L+=[dict(name=a,at=(OX+x,TOP,OZ+z),key=f'{a} {k}') for k,(x,z) in enumerate(places)]
    aims=[dict(at=(x,G+1.5,-27),size=(.15,2,2)) for x in(-13,-23,-43,-58)]; Z+=items.thing(M,SIGN,[[mesh_of(signs())],None],pic(sign),aims,'Test signs',new='Obj_TestSgn_A',on=on)
    P=lambda **k:{'!Parameters':{'DropTable':'Normal','SharpWeaponJudgeType':0,**k}}; gy=lambda dx,dz,h=0.:(OX+dx,TOP+h,OZ+dz)
    L+=[dict(name=SIGN,at=(OX,TOP,OZ),key='signs'),dict(name='Item_CookSet',at=gy(49,-5),key='pot',more=P(InitBurnState=True,InitMotionStatus=0)),dict(name='Kibako_Contain_01',at=gy(49,-1.5,.05),key='crate',more=P()),dict(name='Barrel',at=gy(49,1.5,.05),key='barrel',more=P(IsEnemyLiftable=True)),dict(name='BarrelBomb',at=gy(49,4.5,.05),key='bomb',more=P(IsEnemyLiftable=True,IsFixedPlace=False)),dict(name='Obj_BoxIron_A_M_01',at=gy(49,8.5,.05),key='iron'),dict(name='TBox_Field_Wood',at=gy(49,12),turn=-1.57,key='chest',more=P(DropActor='Item_Ore_F',EnableRevival=False,IsInGround=False))]
    for q in L: q['key']='testworld '+q['key']
    u=world.unit(OX,OZ); f=f'Map/MainField/{u}/{u}_Dynamic.smubin'; Z+=O.put_on_map(M,L,src=on); d=byml(files.get(f,[M]+on)); mine={L[k]['name'] for k in range(len(L))}      # what grows and crawls in the way is taken off
    away=lambda o:abs(o['Translate'][0]-OX)<170 and abs(o['Translate'][2]-OZ)<170 and (o['UnitConfigName'].startswith('Enemy_') or abs(o['Translate'][0]-OX)<66 and abs(o['Translate'][2]-OZ)<48 and o['UnitConfigName'].startswith(('Obj_Tree','Item_','Animal_','Obj_Plant','FldObj_Ruin')))
    if any(map(away,d['Objs'])): d['Objs']=[o for o in d['Objs'] if not away(o)]; O.write(M,f,O.enc(O.byml_w(d)))
    q=next(q for k,q,_ in world.units(u) if k=='Static'); d=byml(files.get(q,on))
    if any(map(away,d['Objs'])): d['Objs']=[o for o in d['Objs'] if not away(o)]; files.put(M,q,O.byml_w(d),on); files._c.clear()
    O.sizes(M,Z,on); import mod,contextlib,io; shutil.copytree(KIT/'testworld/source',M/'source')
    with contextlib.redirect_stdout(io.StringIO()): mod.build(M)
    print(f'test world built in {time.time()-t0:.1f} s'); return M
def save(folder):
    """a copy of a save, changed so that Link starts in the test world with full hearts and room for items"""
    SHOWN.unlink(missing_ok=True); x,y,z=ST['start'][0][0]+OX,TOP+.05,ST['start'][0][1]+OZ; miss=set()
    for f in Path(folder).glob('save_*/*/game_data.sav'): miss|=set(savefile.change(f,dict(PlayerSavePos=[x,y,z],PlayerSavePosAngleYDegree=90.,PlayerSavePosMapName=world.unit(x,z),PlayerSavePosMapType='MainField',MaxHartValue=120,CurrentHart=120,StaminaMax=3000.,StaminaCurrentMax=3000.,WeaponPorchStockNum=20,BowPorchStockNum=14,ShieldPorchStockNum=20,CurrentRupee=9999)))
    if miss: print('not in this save:',', '.join(sorted(miss)))
# ---------- orders to the running copy ----------
BOX=0x1e97c00
def _b(): import bench; return bench
def ready():
    b=_b(); a=b.mem(BOX+64,1)[0]
    if not a: raise SystemExit("this needs the test world: start with 'kit.py test world'")
    return a
def order(op,name,where=(0,0,0),turn=(0,0,0),n=1,still=0,gear=()):
    b=_b(); a=ready(); w=lambda o,t,v:b.cmd(f'mem write {a+o:#x} {t} {v}'); done=b.mem(a+4,1,'u32')[0]
    def txt(o,s,k): s=s.encode().ljust(k,b'\0')[:k-1]+b'\0'; [w(o+i,'u64',int.from_bytes(s[i:i+8],'little')) for i in range(0,min(k,(len(s.rstrip(b'\0'))//8+1)*8),8)]
    w(12,'u32',op); [w(16+4*i,'f32',repr(float(v))) for i,v in enumerate((*where,*turn))]; w(40,'s32',n); w(44,'u32',still); txt(48,name,64)
    for i in range(3): txt(112+48*i,gear[i] if i<len(gear) else '',48)
    w(0,'u32',1); t=time.time()
    while b.mem(a+4,1,'u32')[0]==done:
        if time.time()-t>6: b.cmd(f'mem write {a:#x} u32 0'); print(f'{name}: the game did not answer (menu open, or not in the world?)'); return False
        time.sleep(.05)
    r=b.mem(a+8,1,'u32')[0]; r or print({1:f'{name} could not be created: no such actor?',2:f'{name} did not get into the inventory',3:f'{name} is not in the inventory',4:'the inventory is empty'}[op]); return bool(r)
def carried(ty=None):
    """the inventory in order: (name, kind number, in use)"""
    b=_b(); order(4,''); n=b.mem(ready()+8,1,'u32')[0]; a=b.mem(BOX+88,1)[0]; d=b''
    while len(d)<n*48: d+=bytes.fromhex(b.cmd(f'mem read {a+len(d):#x} {min(4080,n*48-len(d))} hex')['data']['hex'])
    L=[(d[i:i+40].split(b'\0')[0].decode(),*(int.from_bytes(d[i+q:i+q+4],'little') for q in(40,44))) for i in range(0,n*48,48)]; return [x for x in L if ty is None or x[1]==ty]
def equip(name):
    """weapons, bows and shields through the quick menu, like a player (the game's own shortcut only works once per start); clothes directly"""
    b=_b(); ty=next((k for n,k,_ in carried() if n==name),None)
    if ty is None: print(f'{name} is not in the inventory'); return False
    if ty not in(0,1,3): return order(3,name)
    for k in range(4):
        L=carried(ty); on=next((i for i,q in enumerate(L) if q[2]),0); to=max(i for i,q in enumerate(L) if q[0]==name)
        if L[to][2]: return True
        b.do({0:'hold right; wait .55',3:'hold left; wait .55',1:f'hold zr; wait .8; hold {"left" if k%2 else "right"}; wait .55'}[ty])
        for _ in range(abs(to-on)): b.do(f'stick r {1 if to>on else -1} 0 5; wait .3')
        b.do('release all; wait 1.1'); 
        if ty==1: b.do('press b 4; wait .8')
    print(f'{name}: Link did not take it'); return False
def me():
    d=_b().cmd('pos')['data']; y=float(re.search(r'yaw=(-?[\d.]+)',d['place'])[1]); return d['x'],d['y'],d['z'],y
def goto(name):
    b=_b()
    if name=='?' or name not in ST and name not in FAR: print('\n'.join([f'  {k:8} {v[2]}' for k,v in ST.items()]+[f'  {k:8} {v[3]} (far away)' for k,v in FAR.items()])); return
    b.cmd('release all')
    if name in ST: (dx,dz,y),(yaw,pitch),_=ST[name]; x,y,z=at(dx,dz,y); wait=1.2
    else: x,y,z,_=FAR[name]; y=y or (terrain.height(x,z) or 200)+1; yaw,pitch=0,-6; wait=4
    p=me(); far=math.hypot(p[0]-x,p[2]-z)>250; b.cmd(f'goto {x} {y+.3} {z}'); time.sleep(5 if far else wait); b.cmd(f'look {yaw} {pitch}'); time.sleep(.6); b.cmd('stick l 0 1 4'); time.sleep(.5)
def ahead(m,side=0.):
    x,y,z,a=me(); a=math.radians(a); return x+math.sin(a)*m+math.cos(a)*side,y,z+math.cos(a)*m-math.sin(a)*side,a
def spawn(name,n=1,m=5.,gear=()):
    ok=True
    if not n: return ok
    x,y,z,a=ahead(m); r=row(name) or {}; h=float(r.get('aabbMax',{}).get('Y',1.6)); focus((x,y+max(.3,h/2),z),max(1.,h*1.2))
    for i in range(n): s=((i+1)//2)*(1 if i%2 else -1)*max(2.,m*.3); x,y,z,a=ahead(m,s); ok&=order(1,name,(x,y+.6,z),(0,a+math.pi,0),gear=gear); time.sleep(.15)
    return ok
FOCUS=CACHE/'focus.json'                                                      # what 'photo' looks at: the last thing that was created
def focus(p=None,size=1.):
    if p is not None: FOCUS.write_text(json.dumps([*map(float,p),float(size)]))
    return json.loads(FOCUS.read_text()) if FOCUS.exists() else [OX,TOP+1,OZ,2.]
STANDS=[(5,0.),(15,math.pi)]; SHOWN=CACHE/'shown.txt'
def show(name):
    """on two stands, front and back towards Link; standing upright when it is something he carries. Then: photo"""
    k=kind(name); r=row(name) or {}; lo,hi=[[r.get(a,{}).get(q,d) for q in 'XYZ'] for a,d in(('aabbMin',-.3),('aabbMax',.3))]; up=k in('weapon','bow','shield'); ok=True; z=OZ-9
    if SHOWN.exists(): clear(); goto('show')                       # something else still stands there
    SHOWN.write_text(name)
    for dx,t in STANDS:
        h=TOP+.603-(lo[2] if up else min(0,lo[1])); ok&=order(1,name,(OX+dx,h,z),(-math.pi/2 if up else 0,t+(0 if up else math.pi),0),still=1); time.sleep(.1)
    focus((OX+STANDS[0][0],h+((lo[2]+hi[2]) if up else (lo[1]+hi[1]))/2,z),max(.3,*(b-a for a,b in zip(lo,hi)))); return ok
def photo(name,dx=0.,dy=0.,zoom=1.,yaw=180.):
    """a close-up through the scope, without Link in it: of the thing in focus, or a bit beside or above it (metres); zoom 2 = half as much of it, twice as big; yaw: where the camera looks, 180 = north, 90 = east"""
    from PIL import Image; import contextlib,io; b=_b(); x,y,z,s=focus(); x+=dx; y+=dy; d=min(26.,max(1.3,s*9.4/zoom)); b.cmd('release all'); v=math.radians(yaw); b.cmd(f'goto {x-math.sin(v)*d} {TOP+.1} {z-math.cos(v)*d}'); time.sleep(1.1); up=math.degrees(math.atan2(y-TOP-1.5,d)); b.cmd(f'look {yaw} {up:.2f}'); time.sleep(.7); b.cmd('press rstick 4'); time.sleep(1.1)
    e=w=9.
    for _ in range(22):                                    # steer with the stick until the scope points at it
        c=b.cmd('camera')['data']; e=up-c['pitch']; w=(yaw-c['yaw']+180)%360-180
        if abs(e)<.15 and abs(w)<.15: break
        k=lambda v:0 if abs(v)<.1 else math.copysign(min(1.,.3+abs(v)*.16),v); b.cmd(f'stick r {-k(w):.2f} {k(e):.2f} {max(3,min(9,int(max(abs(e),abs(w))*3)))}'); time.sleep(.13)
    b.cmd('stick r 0 0 1'); time.sleep(.25)
    with contextlib.redirect_stdout(io.StringIO()): b.snap(name,(190,56,1090,664))
    b.cmd('press b 4'); time.sleep(.8); return round(e,2)
_rows={}
def row(name):
    """its row in the item list of the running copy"""
    f=BENCH/'data/mods'; L=[f/l[2:].strip() for l in (BENCH/'data/mods.txt').read_text(encoding='utf-8').splitlines() if l[:2]=='1 ']
    if not _rows: _rows.update({a['name']:a for a in byml(files.get('Actor/ActorInfo.product.sbyml',L))['Actors']})
    return _rows.get(name)
def kind(name):
    p=(row(name) or {}).get('profile',''); return 'bow' if p=='WeaponBow' else 'shield' if p=='WeaponShield' else 'weapon' if p.startswith('Weapon') else 'clothes' if p.startswith('Armor') else 'animal' if p in('Prey','Horse') else 'enemy' if p in('Enemy','GiantEnemy','GelEnemy','Guardian','SiteBoss','Sandworm','EnemySwarm','LastBoss','Dragon') else 'food' if p in('Item','CookResult','PlayerItem') and (row(name) or {}).get('sortKey') else 'thing'
def sheet(out,names,cols=3,box=None,width=640):
    from PIL import Image,ImageDraw; b=_b(); I=[]
    for n in names:
        f=b.SHOTS/f'{n}.png'
        if f.exists(): im=Image.open(f).convert('RGB'); im=im.crop(box) if box else im; im=im.resize((width,im.height*width//im.width),Image.LANCZOS); q=Image.new('RGB',(width,width*9//16)); im.thumbnail(q.size,Image.LANCZOS); q.paste(im,((q.width-im.width)//2,0)); im=q; ImageDraw.Draw(im).text((8,im.height-18),n.split('__')[-1].replace('_',' '),fill='white',stroke_width=2,stroke_fill='black'); I.append(im)
    if not I: print('no pictures'); return
    h=max(i.height for i in I); s=Image.new('RGB',(width*min(cols,len(I)),h*-(-len(I)//cols))); [s.paste(im,(width*(k%cols),h*(k//cols))) for k,im in enumerate(I)]; p=b.SHOTS/f'{out}.png'; s.save(p); print('picture',p,s.size); import live; live.say(f'Pictures of {out}',pic=p.name); return p
def clear(): SHOWN.unlink(missing_ok=True); goto('grass'); goto('start')
def gear():
    for n,k in(('Weapon_Sword_024',3000),('Weapon_Bow_001',3000),('Weapon_Shield_001',3000),('NormalArrow',99),('FireArrow',50),('IceArrow',50),('ElectricArrow',50),('BombArrow_A',50),('PlayerStole2',1)): order(2,n,n=k)
    for n in('Weapon_Sword_024','Weapon_Bow_001','Weapon_Shield_001'): equip(n)
def word(w):
    """one of the extra commands; False if it is not one"""
    c,*a=w
    if c=='at': goto(a[0] if a else '?')
    elif c=='item': r=row(a[0]) or {}; order(2,a[0],n=int(a[1]) if len(a)>1 else (int(r.get('generalLife',10))*100 if kind(a[0]) in('weapon','bow','shield') else 1))
    elif c=='equip': equip(a[0]); time.sleep(1.)
    elif c=='gear': gear()
    elif c=='spawn': spawn(a[0],int(a[1]) if len(a)>1 else 1,float(a[2]) if len(a)>2 else 5.,a[3].split(',') if len(a)>3 else ())
    elif c=='show': show(a[0]); time.sleep(1.2)
    elif c=='photo': photo(a[0],*map(float,a[1:5]))
    elif c=='clear': clear()
    elif c=='sheet': sheet(a[0],a[1:])
    else: return False
    return True
# ---------- trying one thing completely ----------
def attempt(name,gear=()):
    """goes through everything that makes sense for this kind of thing and puts the pictures on one sheet: <name>.png"""
    import contextlib,io; b=_b(); r=row(name); k=kind(name); assert r,f'{name} is not in the item list of the running copy (start it with your mod)'; S=[]; fails=[]; print(f'{name}: tried as {k}'); import live; live.say(f'Trying {name} ({k})',state='start')
    near=k in('weapon','bow','shield','clothes')
    def snap(t):
        n=f'{name}__{t}'
        with contextlib.redirect_stdout(io.StringIO()): b.snap(n,None if t=='menu' or not near else (320,276,960,636))                # Link fills the picture: look at his hands
        S.append(n)
    def shots():
        for q,dx,y in(('front',0,180.),('side',0,90.),('back',10,180.)): n=f'{name}__{q}'; photo(n,dx,yaw=y); S.append(n)
    c=lambda s:b.do(s)
    if k in('weapon','bow','shield'):
        lo,hi=r.get('aabbMin',{}),r.get('aabbMax',{}); long=hi.get('X',0)-lo.get('X',0)>1.3*(hi.get('Z',1)-lo.get('Z',0))
        if k=='weapon' or k=='shield' and long: goto('show'); show(name) or fails.append('create'); time.sleep(1.2); shots()      # others do not stay standing
        fails+=[] if order(2,name,n=int(r.get('generalLife',10))*100) else ['inventory']; fails+=[] if equip(name) else ['equip']; time.sleep(1.2); goto('floor'); time.sleep(.5); snap('on_his_back')
        go={'weapon':'press y 4; wait 1.6','bow':'hold zr; wait 1.4','shield':'wait .1'}[k]; c(go); [(c(f'look {y} -4; wait .9'),snap(t)) for y,t in((90,'from_the_left'),(0,'from_the_front'),(270,'from_the_right'))]
        if k=='weapon': c('look 180 -6; wait .6; press y 4; wait .16'); snap('swing'); c('wait .12'); snap('swing_2'); c('wait 1; press b 4; wait 1.2')
        if k=='shield': c('look 180 -6; wait .6; hold zl; wait 1.2'); snap('raised'); c('press a 4; wait .25'); snap('parry'); c('release all; wait .8')
        if k=='bow': c('look 180 0; wait .5; release zr; wait .12'); snap('shot'); c('wait 1; press b 4; wait 1')
        c('release all; wait .3; press plus 4; wait 1.8'); snap('menu'); c('press b 4; wait .8; press b 4; wait .5')
    elif k in('enemy','animal'):
        goto('arena'); d=16. if r.get('profile') in('GiantEnemy','Guardian','Sandworm','SiteBoss','LastBoss') or 'Lynel' in name else 9.; fails+=[] if spawn(name,1,d,gear) else ['create']
        for t,w in(('after_1_s',1.),('after_3_s',1.7),('after_6_s',2.6),('after_10_s',3.6)): time.sleep(w); snap(t)
        c('look 90 -6; wait .8'); snap('to_the_east'); c('look 270 -6; wait .8'); snap('to_the_west')
    elif k=='clothes':
        fails+=[] if order(2,name) else ['inventory']; goto('shore'); fails+=[] if equip(name) else ['equip']; time.sleep(2.); goto('floor'); time.sleep(1.5); [(c(f'look {y} -4; wait .9'),snap(t)) for y,t in((180,'back'),(90,'left'),(0,'front'),(270,'right'))]; c('stick l 0 1 60; wait .6'); snap('running'); c('wait 1; press plus 4; wait 1.8'); snap('menu'); c('press b 4; wait .8; press b 4; wait .5')
    elif k=='food':
        goto('show'); show(name) or fails.append('create'); time.sleep(1.); shots(); fails+=[] if order(2,name) else ['inventory']; c('press plus 4; wait 1.8'); snap('menu'); c('press b 4; wait .8; press b 4; wait .5')
    else:
        goto('floor'); w=max(3.,float(r.get('boundingForTraverse') or 2)*1.1+1.5); fails+=[] if spawn(name,1,w) else ['create']; time.sleep(1.5); snap('in_front'); x,y,z,a=ahead(w)
        for t,dx,dz,yaw in(('from_the_west',-w,0,90),('from_the_north',0,-w,0),('from_the_east',w,0,270)): b.cmd(f'goto {x+dx} {y+.4} {z+dz}'); time.sleep(1.2); b.cmd(f'look {yaw} -8'); time.sleep(.8); snap(t)
        c('stick l 0 0 1; look 270 -8; wait .3; stick l 0 1 120; wait 2.2'); p=me(); snap('walked_against_it'); d=math.hypot(p[0]-x,p[2]-z); print('walking against it:','he was stopped' if d>w-2.2*3.2 and p[0]>x else 'he got through or over it' if p[0]<x else 'see the picture')
    alive=b.mine(); q=b.problems(); live.say(f'{name}: '+('works' if alive and not fails else 'the game crashed' if not alive else 'failed at '+', '.join(fails)),state='done' if alive and not fails else 'failed'); f=sheet(name,S) if S else None; print('result:','THE GAME CRASHED\n'+q if not alive else 'FAILED at '+', '.join(fails) if fails else 'created and shown without errors; now look at the picture'); return alive and not fails
