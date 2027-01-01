"""Link in Blender and back.  kit.py link motions <word> | new <x.blend> ... | export <x.blend> <out.sbfres> ... | check [motion ...]
'new' unpacks Link, clothes, motions and things to hold from the user's own game files; 'export' turns Blender actions into a motion file for the game. The Blender half is player_blender.py."""
import json,re,subprocess,tempfile,numpy as np; from pathlib import Path; from PIL import Image
import files,bntx,animfile; from paths import *; from linkread import M,ev; from nx import byml
LINK='Pack/TitleBG.pack//Model/Link'; HAIR='Pack/TitleBG.pack//Model/Armor_Default'; ANIM='Model/Player_Animation.sbfres'; BODY='Lsword_Attack_S1'; CLOTHES='Armor_043_Upper,Armor_043_Lower'
KX={4:('s',0),8:('s',1),12:('s',2),16:('t',0),20:('t',1),24:('t',2),32:('r',0),36:('r',1),40:('r',2),44:('r',3)}
def E(r): x,y,z=r[:3]; cx,sx,cy,sy,cz,sz=np.cos(x),np.sin(x),np.cos(y),np.sin(y),np.cos(z),np.sin(z); return np.array([[cy*cz,sx*sy*cz-cx*sz,cx*sy*cz+sx*sz],[cy*sz,sx*sy*sz+cx*cz,cx*sy*sz-sx*cz],[-sy,sx*cy,cx*cy]])
def Q(q): x,y,z,w=q; return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
def mat(s,r,t,euler=True): m=np.eye(4); m[:3,:3]=(E(r) if euler else Q(r))*np.array(s); m[:3,3]=t; return m
def world(B):
    W=[]; [W.append((W[b['parent']] if b['parent']>=0 else np.eye(4))@mat(b['srt'][:3],b['srt'][3:7],b['srt'][7:10])) for b in B]; return W
def split(m): s=np.linalg.norm(m[:3,:3],axis=0); R=m[:3,:3]/s; return s,np.array([np.arctan2(R[2,1],R[2,2]),-np.arcsin(np.clip(R[2,0],-1,1)),np.arctan2(R[1,0],R[0,0])]),m[:3,3]
def unwrap(A):
    """the same turns, written so that nothing spins round between two frames"""
    A=A.copy()
    for i in range(1,len(A)):
        a=A[i]; b=np.array([a[0]+np.pi,np.pi-a[1],a[2]+np.pi]); f=lambda q:q-2*np.pi*np.round((q-A[i-1])/(2*np.pi)); a,b=f(a),f(b); A[i]=a if abs(a-A[i-1]).sum()<=abs(b-A[i-1]).sum() else b
    return A
def motion_file(src=ANIM,on=()):
    p=Path(src); from fast import dec; return M(dec(p.read_bytes()) if p.is_file() else files.get(src,on))
def motions(word='',src=ANIM,on=()): a=motion_file(src,on); return [(n,a.u('i',o+0x4c),bool(a.u('I',o+0x48)&4)) for n,o in a.clips().items() if word.lower() in n.lower()]
def row(name,on=()):
    r=next((x for x in byml(files.get('Actor/ActorInfo.product.sbyml',on))['Actors'] if x['name']==name),None)
    if not r or not r.get('bfres'): raise SystemExit(f'no actor with a model of its own: {name}   (try: kit.py actor {name.rsplit("_",1)[0]})')
    return r
def model(name,on=()):
    """(file, model) of an actor, for example a piece of clothing or a weapon"""
    r=row(name,on); f=f"Model/{r['bfres']}"; a=M(files.get(f+'.sbfres',on)); ms=[a.model(i) for i in range(a.u('H',0xbc))]; return f,next((m for m in ms if m['name']==r.get('mainModel',r['bfres'])),ms[0])
def grip(name,on=()):
    """how the weapon's own numbers move it in the hand"""
    import show; t=show.show('x.bgparamlist',files.get(f'Actor/Pack/{name}.sbactorpack//Actor/GeneralParamList/{name}.bgparamlist',on))
    def v(k): m=re.search(r'(?<!\w)'+k+r'=\[([^\]]*)\]',t); return [float(x) for x in m[1].split(',')] if m else [0.,0.,0.]
    return v('PlayerEquipTransOffset'),v('PlayerEquipRotOffset')
class Dump:
    def __init__(s): s.out={}; s.meta=dict(bones=[],meshes=[],clips=[],hold=[]); s.tex=[]; s.bones=[]; s.ix={}
    def join(s,m):
        """hair and clothes bring bones of their own"""
        for b in m['bones']:
            if b['name'] not in s.ix: s.ix[b['name']]=len(s.bones); s.bones.append(dict(b,parent=s.ix[m['bones'][b['parent']]['name']] if b['parent']>=0 else -1))
    def mesh(s,m,skip=(),tag='',own=False):
        w=np.array(world(m['bones']))
        for h in m['shapes']:
            if h['name'].startswith(tuple(skip)) if skip else False: continue
            A=h['at']; P,N=A['_p0'][:,:3],A['_n0'][:,:3]; n=len(P); k=h['skin']
            if k==0: bi=np.full((n,1),h['bone']); Wt=np.ones((n,1))
            else: bi=np.array(m['mb'])[A['_i0'][:,:k]]; Wt=A['_w0'][:,:k] if k>1 else np.ones((n,1))
            if k<=1: G=w[bi[:,0]]; P=np.einsum('nij,nj->ni',G[:,:3,:3],P)+G[:,:3,3]; N=np.einsum('nij,nj->ni',G[:,:3,:3],N)
            g=np.zeros_like(bi) if own else np.array([s.ix[b['name']] for b in m['bones']])[bi]; nm=f"{tag}{m['name']}|{h['name']}"; al=next((x for _,x in h['tex'] if '_Alb' in x),None)
            (s.meta['hold'][-1]['meshes'] if own else s.meta['meshes']).append(dict(name=nm,alb=al))
            for q,v in(('p',P),('n',N),('uv',A.get('_u0',np.zeros((n,2)))[:,:2]),('g',g),('w',Wt),('i',h['ix'])): s.out[f'{nm}/{q}']=v
    def pictures(s,O):
        need={m['alb'] for m in s.meta['meshes']+[x for h in s.meta['hold'] for x in h['meshes']]}-{None}; O.mkdir(parents=True,exist_ok=True)
        for f,on in s.tex:
            try: d=files.get(f+'.Tex.sbfres',on)
            except SystemExit: continue
            for n,t in bntx.read(d,d.index(b'BNTX')).items():
                if n in need: Image.fromarray(bntx.picture(d,t)).save(O/f'{n}.png'); need.discard(n)
        if need: print('no picture found for',', '.join(sorted(need)))
    def clip(s,a,o,name):
        c=a.clip(o); F=max(c['frames'],1); eu=bool(c['flags']&0x1000); L=np.repeat(np.array([mat(b['srt'][:3],b['srt'][3:7],b['srt'][7:10]) for b in s.bones])[None],F+1,0)
        for nm,fl,bs,cv in c['bones']:
            if nm not in s.ix or not(bs or cv): continue
            j=s.ix[nm]; r=s.bones[j]['srt']; V0=dict(s=list(bs.get('s',r[:3])),r=list(bs.get('r',r[3:7])),t=list(bs.get('t',r[7:10])))
            for f in range(F+1):
                v={k:x[:] for k,x in V0.items()}
                for q in cv: k,i=KX[q['target']]; v[k][i]=ev(q,f)
                L[f,j]=mat(v['s'],v['r'],v['t'],eu)
        s.out['clip/'+name]=L.astype(np.float32); s.meta['clips'].append((name,F,bool(c['flags']&4)))
def blend(script_args,file=None):
    b=blender()
    if not b: raise SystemExit('Blender was not found: install it or set "blender" in modkit/settings.json')
    r=subprocess.run([str(b),'-b','--factory-startup',*([str(file)] if file else []),'--python-exit-code','1','-P',str(LIB/'player_blender.py'),'--',*map(str,script_args)],capture_output=True,text=True,encoding='utf-8',errors='replace',creationflags=0x08000000)
    for l in r.stdout.splitlines():
        if l.startswith('> '): print(l[2:])
    if r.returncode: raise SystemExit('Blender stopped:\n'+(r.stderr or r.stdout)[-2500:])
def new(out,names,clothes=CLOTHES,hold='',src=ANIM,on=()):
    """makes a .blend with Link: his real skeleton, clothes, chosen motions as actions, and things in his hand"""
    out=Path(out).resolve()
    if out.suffix!='.blend': raise SystemExit('the file name must end in .blend')
    if out.exists(): raise SystemExit(f'{out.name} is already there and may have been changed by hand: choose another name')
    a=motion_file(src,on); C=a.clips(); names=names or ['A_Pose_SwordNoShield_Wait']; bad=[n for n in names if n not in C]
    if bad: raise SystemExit('no such motion: '+', '.join(bad)+'   (look with: kit.py link motions <word>)')
    D=Dump(); lk=M(files.get(LINK+'.sbfres')); body=lk.model(); W=world(body['bones']); k=lk.u('Q',lk.u('Q',0x28)+0x20); import struct
    inv=np.array(struct.unpack_from(f"<{12*body['ns']}f",lk.d,lk.u('Q',k+0x28))).reshape(-1,3,4); assert max(abs((np.vstack([inv[j],[0,0,0,1]])@W[body['mb'][j]])-np.eye(4)).max() for j in range(body['ns']))<1e-3,'the skeleton was read wrongly'
    D.join(body); D.tex=[(LINK,()),(HAIR,())]; wear=[]
    for n in [x for x in clothes.split(',') if x and x!='none']: f,m=model(n,on); wear.append((n,m)); D.tex.append((f,on))
    has=lambda part:any(part in n for n,_ in wear)
    if not has('_Head'): h=M(files.get(HAIR+'.sbfres')); wear.append(('hair',next(m for m in (h.model(i) for i in range(h.u('H',0xbc))) if m['name']=='Armor_Default_Head')))
    skip=['Belt_A']+(['Skin__Mt_Upper'] if has('_Upper') else [])+(['Skin__Mt_Lower','Skin__Mt_Underwear'] if has('_Lower') else [])+(['Belt_C'] if any(x['name'].startswith('Belt_C') for _,m in wear for x in m['shapes']) else [])
    for _,m in wear: D.join(m)
    D.mesh(body,skip); [D.mesh(m) for _,m in wear]; D.out['rest']=np.array(world(D.bones)); D.meta['bones']=[(b['name'],b['parent']) for b in D.bones]
    for n in [x for x in hold.split(',') if x]:
        f,m=model(n,on); off,turn=grip(n,on)
        if any(turn): print(f'{n} is also turned in the hand by {turn} degrees: set that yourself on "HOLD {n}"')
        D.meta['hold'].append(dict(name=n,bone='Weapon_L' if ('_Bow_' in n or '_Shield_' in n) else 'Weapon_R',offset=off,meshes=[])); D.tex.append((f,on)); D.mesh(m,tag=n+':',own=True)
    for n in names: D.clip(a,C[n],n)
    with tempfile.TemporaryDirectory(dir=CACHE) as t:
        t=Path(t); D.pictures(t/'tex'); np.savez(t/'link.npz',**D.out); (t/'link.json').write_text(json.dumps(D.meta)); out.parent.mkdir(parents=True,exist_ok=True); blend(['new',t,out])
    print(f'made {out}\n{len(D.bones)} bones, {len(D.meta["meshes"])} meshes, {len(names)} motions'); return D
def export(file,out,actions=(),game_names=False):
    """Blender actions -> one new motion file. Without names: every action that is not an untouched name of the game's"""
    file=Path(file).resolve(); a=motion_file(); C=a.clips(); lk=M(files.get(LINK+'.sbfres')).model()['bones']; ix={b['name']:i for i,b in enumerate(lk)}; names=[b['name'] for b in lk]
    with tempfile.TemporaryDirectory(dir=CACHE) as t:
        t=Path(t); (t/'ask.json').write_text(json.dumps(dict(bones=names,actions=list(actions),game=[] if actions else list(C)))); blend(['export',t/'ask.json',t/'m.npz'],file); Z=np.load(t/'m.npz'); info=json.loads(str(Z['info'])); Z={k:Z[k] for k in info}
    if not info: raise SystemExit('nothing to export: copy an action or make a new one and give it a name of your own, and turn on its fake user (the shield button), or Blender throws it away when saving')
    same=[n for n in info if n in C]
    if same and not game_names: raise SystemExit('these names belong to the game, rename your action: '+', '.join(same))
    rest=[mat(b['srt'][:3],b['srt'][3:7],b['srt'][7:10]) for b in lk]; clips=[]
    for n,q in info.items():
        W=Z[n]; like=q['like'] if q['like'] in C else BODY; c=a.clip(C[like]); src={b[0]:(b[2],b[3]) for b in c['bones']}; F=len(W)-1; bones=[]; extra=[]; ends=0
        assert F>0,f'{n} has only one frame: give it at least two'
        for bn in list(src)+[x for x in names if x not in src]:
            if bn not in ix: bones.append((bn,False,{})); continue
            i=ix[bn]; p=lk[i]['parent']; L=np.array([(np.linalg.inv(w[p]) if p>=0 else np.eye(4))@w[i] for w in W]); bs,cv=src.get(bn,({},[])); moves=abs(L-rest[i]).max()>2e-4
            if not(bs or cv or moves): 
                if bn in src: bones.append((bn,False,{}))
                continue
            if not(bs or cv): extra.append(bn)
            X=[split(m) for m in L]; S=np.array([x[0] for x in X]); S=np.ones_like(S) if abs(S-1).max()<1e-4 else S; T=dict(s=S,r=np.c_[unwrap(np.array([x[1] for x in X])),np.ones(F+1)]); t=np.array([x[2] for x in X])
            if 't' in bs or any(KX[k['target']][0]=='t' for k in cv) or abs(t-rest[i][:3,3]).max()>2e-4: T['t']=t
            bones.append((bn,True,T)); ends=max(ends,abs(L[0]-L[-1]).max() if bn!='Root' else 0)
        clips.append((n,(0x1204 if q['loop'] else 0x1200),F,bones)); print(f"{n}: {F} frames, {'loop' if q['loop'] else 'plays once'}, bones like {like}"+(f", also {', '.join(extra[:12])}" if extra else ''))
        if q['loop'] and ends>.01: print(f'  note: the first and last frame of {n} differ, the loop will jump')
    out=Path(out); d=animfile.write(out.name.split('.')[0],clips); R=M(d).clips(); assert set(R)==set(info),'the new file could not be read back'
    from fast import enc; out.parent.mkdir(parents=True,exist_ok=True); out.write_bytes(enc(d,0x2000) if out.suffix=='.sbfres' else d); print(f'made {out}, {out.stat().st_size} bytes. Next: name it in the player\'s list, GUIDE.md "Animations" step 7'); return clips
def joints(a,name,B):
    D=Dump(); D.join(dict(bones=B)); D.clip(a,a.clips()[name],name); L=D.out['clip/'+name].astype(float); W=np.zeros_like(L)
    for i,b in enumerate(B): W[:,i]=W[:,b['parent']]@L[:,i] if b['parent']>=0 else L[:,i]
    return W
def check(names=()):
    """sends the game's own motions to Blender and back and measures the difference"""
    names=list(names) or ['Lsword_Attack_S1','A_Pose_SwordNoShield_Wait','Spear_Attack_S1','Bow_Move_Run_Upper']; ok=True
    with tempfile.TemporaryDirectory(dir=CACHE) as t:
        t=Path(t); new(t/'x.blend',names); export(t/'x.blend',t/'x.sbfres',names,True); a,b=motion_file(),motion_file(t/'x.sbfres'); B=M(files.get(LINK+'.sbfres')).model()['bones']
        for n in names:
            p,q=joints(a,n,B),joints(b,n,B); ca,cb=a.clip(a.clips()[n]),b.clip(b.clips()[n])
            if len(p)!=len(q): print(n,'LENGTH differs',len(p),len(q)); ok=False; continue
            d=abs(p[:,:,:3,3]-q[:,:,:3,3]).max()*1000; r=abs(p[:,:,:3,:3]-q[:,:,:3,:3]).max(); same={x[0] for x in ca['bones'] if x[2] or x[3]}=={x[0] for x in cb['bones'] if x[2] or x[3]}; good=d<10 and r<.03 and same and ca['flags']&4==cb['flags']&4; ok&=good
            print(f"{'OK ' if good else 'BAD'} {n}: joints at most {d:.2f} mm off, turns {r:.4f}, same moving bones {same}")
    return ok
def run(a,opt):
    c=a.pop(0) if a else ''; m=opt(a,'--on'); on=[MODS/m] if m else []; src=opt(a,'--from',ANIM)
    if c=='motions': R=motions(' '.join(a),src,on); [print(f"{n}  {f/30:.1f} s{'  loop' if l else ''}") for n,f,l in R]; print(len(R),'motions')
    elif c=='new' and a: w=opt(a,'--clothes',CLOTHES); h=opt(a,'--hold',''); n=opt(a,'--motions',''); new(a[0],[x for x in n.split(',') if x],w,h,src,on)
    elif c=='export' and len(a)>1: export(a[0],a[1],a[2:])
    elif c=='check': return check(a)
    else: print(__doc__); return False
    return True
