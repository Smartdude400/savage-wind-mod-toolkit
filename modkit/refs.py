r"""Look at real Breath of the Wild models: exports them from the game files and renders them in Blender, in the background.

  python refs.py <out folder> <name> [name ...] [options]     sheet.png: one row per object (lit front, lit back, flat colour, wireframe)
  python refs.py find <word> [word ...]                       names of models and actors that contain all the words
  python refs.py paint <picture.png[:x0,y0,x1,y1] or name> ... how the colour is painted: mean colour and how strong the fine, middle and broad strokes are
  python refs.py stats <name> [name ...]                      numbers only, no pictures (triangles, metres, texel density, palette ...)

<name> is a model name (TwnObj_Village_HatenoWell_A_01), an actor name (Item_Fruit_A) or a file of your own:
  A+B+C puts several models together, for example Armor_009_Upper+Armor_009_Lower+Armor_009_Head
  C:/x/my_prop.blend  or  C:/x/my_prop.blend:ObjectName       so your prop stands beside the real ones under the same light
Options:
  --lineup        also lineup.png: everything side by side at true scale, next to a 1.7 m figure (as tall as Link)
  --textures      also textures.png: every texture the objects use (colour, normal, specular ... ), with size
  --views a,b     which pictures per object: front,back,side,top,flat,wire,clay      (default front,back,flat,wire)
                  face,under,edge = straight on (weapons: longest side across the picture)
  --wide 3        pictures three times as wide as high (long weapons)        --bright 1   one step brighter (dark steel)
  --size 360      pixels per picture        --cols 2   objects per line         --name sheet   file name of the sheet
  --keep          keep the exported geometry (<out>/work_<name>/data/*.npz) and textures (.../tex/*.png)
The pictures are Nintendo's data: for private use, keep them in modkit/cache/refs and don't share them.
The light in these pictures is neutral. The game itself adds its own cartoon light (two or three steps), rim light, fog and brushy highlights."""
import sys,os,re,json,struct,subprocess,shutil,ctypes; from pathlib import Path
IN_BLENDER='bpy' in sys.modules
KIT=Path(__file__).resolve().parent; sys.path.insert(0,str(KIT/'lib')); import paths; ROMFS=paths.ROMFS; MODEL=ROMFS/'Model'
CACHE=KIT/'cache/refs'; INDEX=CACHE/'index.json'; BLENDER=str(paths.blender() or 'blender')
import numpy as np

# ---------------------------------------------------------------- reading the game's files
_dll=None
def unpack(d):
    """Yaz0; uses the kit's small dll when it is there, plain Python (slow) when not"""
    global _dll
    if d[:4]!=b'Yaz0': return d
    size=struct.unpack_from('>I',d,4)[0]; p=KIT/'lib/yzd.dll'
    if _dll is None: _dll=ctypes.CDLL(str(p)) if p.exists() else False
    if _dll:
        _dll.yz.restype=ctypes.c_uint64; _dll.yz.argtypes=[ctypes.c_char_p,ctypes.c_uint64,ctypes.c_void_p,ctypes.c_uint64]
        b=ctypes.create_string_buffer(size+1); _dll.yz(d,len(d),b,size); return b.raw[:size]
    o=bytearray(); i=16
    while len(o)<size:
        c=d[i]; i+=1
        for b in range(8):
            if len(o)>=size: break
            if c&0x80>>b: o.append(d[i]); i+=1; continue
            k=((d[i]&15)<<8|d[i+1])+1; n=d[i]>>4; i+=2
            if n: n+=2
            else: n=d[i]+18; i+=1
            for _ in range(n): o.append(o[-k])
    return bytes(o[:size])
FORMATS={0x1505:('<f2',4,0),0x1805:('<f4',3,0),0x1201:('<u2',2,65535),0x1202:('<i2',2,32767),0x1205:('<f2',2,0),0x901:('u1',2,255),0x902:('i1',2,127),0x903:('u1',2,-1),0xb01:('u1',4,255),
         0xb02:('i1',4,127),0xb03:('u1',4,-1),0x203:('u1',1,-1),0x201:('u1',1,255),0x1705:('<f4',2,0),0x1f05:('<f4',4,0)}
class Bfres:
    def __init__(s,d): s.d=d
    def u(s,f,o): r=struct.unpack_from('<'+f,s.d,o); return r[0] if len(r)==1 else r
    def st(s,o): return s.d[o+2:o+2+s.u('H',o)].decode('utf-8','replace') if o else ''
    def count(s): return s.u('H',0xbc)
    def names(s): return [s.st(s.u('Q',s.u('Q',0x28)+0x78*i+0x10)) for i in range(s.count())]
    def dic(s,p): return [s.st(s.u('Q',p+8+16*(i+1)+8)) for i in range(s.u('I',p+4))] if p else []
    def model(s,i=0):
        u=s.u; m=u('Q',0x28)+0x78*i; k=u('Q',m+0x20); nb=u('H',k+0x3c); bp=u('Q',k+0x18); ns,nr=u('2H',k+0x3e); skf=u('I',k+0x38)
        W=[]                                                                                         # bone places in the model
        for j in range(nb):
            q=bp+0x50*j; v=u('10f',q+0x28); par=u('h',q+0x1a); L=np.eye(4); x,y,z,w=v[3:7]
            if u('I',q+0x24)&0x1000:
                a,b,c=(np.array([[1,0,0],[0,np.cos(x),-np.sin(x)],[0,np.sin(x),np.cos(x)]]),np.array([[np.cos(y),0,np.sin(y)],[0,1,0],[-np.sin(y),0,np.cos(y)]]),np.array([[np.cos(z),-np.sin(z),0],[np.sin(z),np.cos(z),0],[0,0,1]])); R=c@b@a
            else: R=np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
            L[:3,:3]=R*np.array(v[:3]); L[:3,3]=v[7:10]; W.append(W[par]@L if 0<=par<j else L)
        mb=struct.unpack_from(f'<{ns+nr}H',s.d,u('Q',k+0x20)) if ns+nr else ()
        info=u('Q',0x90); G=u('Q',info+8) if info else 0; vt,sh,mt=u('Q',m+0x28),u('Q',m+0x30),u('Q',m+0x40); mats=[]; S=[]
        for j in range(u('H',m+0x6c)):
            o=mt+184*j; nt,nsm=u('B',o+0xa9),u('B',o+0xa8); t=[s.st(u('Q',u('Q',o+0x38)+8*q)) for q in range(nt)] if nt else []; sm=s.dic(u('Q',o+0x50))[:nsm]
            par={}; names=s.dic(u('Q',o+0x60)); pa,data=u('Q',o+0x58),u('Q',o+0x68)
            for q,n in enumerate(names):
                if n.startswith(('const_color','tex_srt','const_value')): of=u('H',pa+32*q+18); par[n]=[round(x,4) for x in struct.unpack_from(f"<{4 if 'color' in n else 6 if 'srt' in n else 1}f",s.d,data+of)]
            state={}; ri=u('Q',o+0x18)
            for q,n in enumerate(s.dic(u('Q',o+0x20))):
                e=ri+24*q; c,ty=u('HB',e+16)
                if ty==2 and c and n in ('gsys_render_state_mode','gsys_render_state_display_face'): state[n[18:]]=s.st(u('Q',u('Q',e+8)))
            sa=u('Q',o+0x28); vs=u('Q',sa+0x30); opt={n:s.st(u('Q',vs+8*q)) for q,n in enumerate(s.dic(u('Q',sa+0x38)))} if vs else {}
            mats.append(dict(name=s.st(u('Q',o+0x10)),tex=dict(zip(sm,t)),par=par,mode=state.get('mode','opaque'),both=state.get('display_face')=='both',tint=opt.get('uking_enable_calc_color0')=='1' and opt.get('uking_color0_calc_type')=='6',glow=opt.get('uking_emission_color')=='202'))
        for j in range(u('H',m+0x6a)):
            o=sh+112*j; v=vt+96*u('H',o+0x62); n=u('I',v+0x58); q=G+u('I',v+0x50); bufs=[]; At={}
            for b in range(u('B',v+0x55)): z=u('I',u('Q',v+0x38)+16*b); q=(q+7)&~7; bufs.append((q,z,u('I',u('Q',v+0x40)+16*b))); q+=z
            for a in range(u('B',v+0x54)):
                p=u('Q',v+0x10)+16*a; f=u('H',p+8); of,b=u('2H',p+12); st,z,sd=bufs[b]; raw=np.frombuffer(s.d,np.uint8,z,st).reshape(n,sd)[:,of:]; nm=s.st(u('Q',p))
                if f==0xe02: x=raw[:,:4].copy().view('<u4')[:,0].astype(np.int64); At[nm]=np.stack([(((x>>h)&1023)^512)-512 for h in (0,10,20)],1)/511; continue
                if f in FORMATS: t,c,dv=FORMATS[f]; x=raw[:,:np.dtype(t).itemsize*c].copy().view(t).reshape(n,c); At[nm]=x.astype(int) if dv==-1 else x.astype(float)/(dv or 1)
            l=u('Q',o+0x20); ni,fv,fm=u('I',l+0x2c),u('I',l+0x30),u('I',l+0x28); ix=np.frombuffer(s.d,{0:'u1',1:'<u2',2:'<u4'}[fm],ni,G+u('I',l+0x20)).reshape(-1,3).astype(int)+fv
            P=At['_p0'][:,:3]; N=At['_n0'][:,:3] if '_n0' in At else None; skin=u('B',o+0x66) if '_i0' in At or not u('B',o+0x66) else 2
            if skin<2 and W:                                                                          # rigid parts are stored in their bone's space
                B=np.array(W)[At['_i0'][:,0]%len(W) if skin==1 and not mb else np.array(mb)[At['_i0'][:,0]] if skin==1 else np.full(n,u('H',o+0x60))]
                P=np.einsum('nij,nj->ni',B[:,:3,:3],P)+B[:,:3,3]; N=None if N is None else np.einsum('nij,nj->ni',B[:,:3,:3],N)
            S.append(dict(name=s.st(u('Q',o+0x10)),mat=mats[u('H',o+0x5e)],p=P,n=N,uv=At.get('_u0'),c=At.get('_c0'),ix=ix,attrs=sorted(At)))
        return dict(name=s.st(u('Q',m+0x10)),bones=nb,shapes=S)
BLOCK={0x1a:8,0x1b:16,0x1c:16,0x1d:8,0x1e:16,0x20:16}; PLAIN={0x0b:4,0x02:1,0x07:2,0x09:2}
def tex_list(d):
    if b'BNTX' not in d: return {}
    B=d.index(b'BNTX'); u=lambda f,o:struct.unpack_from('<'+f,d,B+o); out={}
    for i in range(u('I',0x24)[0]):
        h=u('Q',u('Q',0x28)[0]+8*i)[0]+16; v=u('BBHHHIIIiiiiii',h); q=u('8Q',h+0x50); n=u('H',q[0])[0]
        out[d[B+q[0]+2:B+q[0]+2+n].decode()]=dict(w=v[8],h=v[9],mips=v[4],fmt=v[6],bh=v[12],comp=u('I',h+0x48)[0],off=B+u('Q',q[2])[0])
    return out
def tex_image(d,t):
    """first size of a texture as RGBA uint8, channels placed as the game reads them"""
    k=t['fmt']>>8; w,h=t['w'],t['h']; block=k in BLOCK; bpb=BLOCK[k] if block else PLAIN[k]; bw,bh=((w+3)//4,(h+3)//4) if block else (w,h); H=t['bh']
    y,x=np.mgrid[0:bh,0:bw]; x=x*bpb; wg=(bw*bpb+63)//64; g=1<<H; xx=x%64; yy=y%8
    off=(y//(8*g))*512*g*wg+(x//64)*512*g+((y%(8*g))//8)*512+(xx//32)*256+(yy//2)*64+((xx%32)//16)*32+(yy%2)*16+xx%16
    b=np.frombuffer(d,np.uint8)[(t['off']+off)[...,None]+np.arange(bpb)]
    join=lambda p:p.transpose(0,2,1,3,4).reshape(bh*4,bw*4,-1)[:h,:w]
    def colour(b,bc1):
        c=b[...,:4].copy().view('<u2').astype(int); f=lambda v:np.stack([(v>>11)*255/31,((v>>5)&63)*255/63,(v&31)*255/31,np.full(v.shape,255.)],-1); a,e=f(c[...,0]),f(c[...,1]); four=((c[...,0]>c[...,1])|(not bc1))[...,None]
        pal=np.stack([a,e,np.where(four,(2*a+e)/3,(a+e)/2),np.where(four,(a+2*e)/3,0)],-2); ix=(b[...,4:8].copy().view('<u4')[...,0][...,None]>>(2*np.arange(16,dtype=np.uint32)))&3
        return np.take_along_axis(pal,ix[...,None].astype(int),-2).reshape(bh,bw,4,4,4)
    def single(b):
        a,e=b[...,0].astype(float),b[...,1].astype(float); g=a>e; pal=np.stack([a,e]+[np.where(g,((7-i)*a+i*e)/7,((5-i)*a+i*e)/5 if i<5 else (0 if i==5 else 255)) for i in range(1,7)],-1)
        v=sum(b[...,2+i].astype(np.uint64)<<np.uint64(8*i) for i in range(6)); ix=(v[...,None]>>(np.uint64(3)*np.arange(16,dtype=np.uint64)))&np.uint64(7); return np.take_along_axis(pal,ix.astype(int),-1).reshape(bh,bw,4,4,1)
    if not block: p=b[...,:].astype(int); p=np.dstack([(q:=p[...,0]|p[...,1]<<8)&31,q>>5&63,q>>11])*np.array([255/31,255/63,255/31]) if k==0x07 else p
    elif k==0x1a: p=join(colour(b,True))
    elif k==0x1b: a=np.unpackbits(b[...,:8],axis=-1,bitorder='little').reshape(bh,bw,16,4)@np.array([1,2,4,8])*17; c=colour(b[...,8:],False); c[...,3]=a.reshape(bh,bw,4,4); p=join(c)
    elif k==0x1c: c=colour(b[...,8:],False); c[...,3]=single(b[...,:8])[...,0]; p=join(c)
    elif k==0x1d: p=join(single(b))
    elif k==0x1e: p=join(np.concatenate([single(b[...,:8]),single(b[...,8:])],-1))
    else: raise ValueError(f'texture format {k:#x}')
    c=[np.zeros((h,w)),np.full((h,w),255.)]+[p[...,i] if i<p.shape[-1] else np.full((h,w),255.) for i in range(4)]
    return np.dstack([c[min(t['comp']>>8*i&255,5)] for i in range(4)]).clip(0,255).astype(np.uint8)
def byml(d):
    """just enough of the format for the actor list"""
    E='<' if d[:2]==b'YB' else '>'; u=lambda f,o:struct.unpack_from(E+f,d,o)[0]; u3=lambda o:int.from_bytes(d[o:o+3],'little' if E=='<' else 'big')
    def table(o): return [d[o+u('I',o+4+4*i):d.index(b'\0',o+u('I',o+4+4*i))].decode() for i in range(u3(o+1))] if o else []
    K,S=table(u('I',4)),table(u('I',8))
    def node(t,o,depth):
        v=u('I',o)
        if t==0xa0: return S[v]
        if t==0xc0: n=u3(v+1); b=v+4+(n+3&~3); return [node(d[v+4+i],b+4*i,depth+1) for i in range(n)]
        if t==0xc1: return {K[u3(v+4+8*i)]:node(d[v+7+8*i],v+8+8*i,depth+1) for i in range(u3(v+1)) if depth!=1 or K[u3(v+4+8*i)] in('name','bfres','mainModel')}
        return v
    r=u('I',12); return {K[u3(r+4+8*i)]:node(d[r+7+8*i],r+8+8*i,0) for i in range(u3(r+1)) if K[u3(r+4+8*i)]=='Actors'}
def _names(f):
    try: d=unpack((MODEL/f).read_bytes()); return f[:-7],Bfres(d).names() if d[:4]==b'FRES' else []
    except Exception: return f[:-7],[]
def index():
    """model name -> file, actor name -> (file, model). Made once (about a minute)"""
    if not INDEX.exists():
        from multiprocessing import Pool
        print('making the model index (once) ...',file=sys.stderr); F=[f for f in sorted(os.listdir(MODEL)) if f.endswith('.sbfres') and '.Tex' not in f and 'Animation' not in f]; M={}
        with Pool(min(8,os.cpu_count() or 1)) as p:
            for f,n in p.imap_unordered(_names,F,16):
                for x in n: M.setdefault(x,f) if x!=f else M.__setitem__(x,f)
        A={a['name']:[a['bfres'],a.get('mainModel','')] for a in byml(unpack((ROMFS/'Actor/ActorInfo.product.sbyml').read_bytes()))['Actors'] if a.get('bfres') and 'name' in a}
        CACHE.mkdir(parents=True,exist_ok=True); INDEX.write_text(json.dumps(dict(models=M,actors=A)))
    return json.loads(INDEX.read_text())
def load(name):
    """a real model by model, actor or file name; A+B+C puts several together (an armour set)"""
    if '+' in name:
        L=[load(n) for n in name.split('+')]; m=dict(L[0],asked=name,name=name,shapes=[h for x in L for h in x['shapes']],bones=max(x['bones'] for x in L)); m['tex']={k:v for x in L for k,v in x['tex'].items()}; return m
    I=index(); M,A=I['models'],I['actors']; want=name; f=None
    if name in M: f=M[name]
    elif name in A: b,want=A[name]; f=M.get(want) or b
    elif (MODEL/(name+'.sbfres')).exists(): f=name; want=''
    if f is None or not (MODEL/(f+'.sbfres')).exists(): raise SystemExit(f'no model or actor called {name}   (try: python refs.py find {name.split("_")[-1]})')
    r=Bfres(unpack((MODEL/(f+'.sbfres')).read_bytes())); n=r.names(); i=n.index(want) if want in n else next((i for i,x in enumerate(n) if '_Brk' not in x and 'Fxmdl' not in x),0); m=r.model(i)
    m['shapes']=[h for h in m['shapes'] if not re.search(r'^(Mt_)?(Kage|Shadow)|_Shadow',h['mat']['name'])] or m['shapes']; m['shapes']=[h for h in m['shapes'] if '_a0' in h['mat']['tex']] or m['shapes']; m['file']=f; m['asked']=name; base=re.sub(r'-\d+$','',f); T={}
    for t in dict.fromkeys((base,f)):
        p=MODEL/(t+'.Tex.sbfres')
        if p.exists(): d=unpack(p.read_bytes()); T.update({k:(d,v) for k,v in tex_list(d).items()})
    m['tex']={t:T[t] for h in m['shapes'] for t in h['mat']['tex'].values() if t in T}; return m

# ---------------------------------------------------------------- numbers
def hexc(c): return '#%02X%02X%02X'%tuple(int(round(x)) for x in c[:3])
def palette(px,n=5,seed=0):
    """main colours of an N x 3 list, biggest first: [(hex, share)]"""
    r=np.random.default_rng(seed); px=px[r.choice(len(px),min(len(px),4000),replace=False)].astype(float); C=px[r.choice(len(px),n,replace=False)] if len(px)>n else px
    for _ in range(12): a=((px[:,None]-C[None])**2).sum(-1).argmin(1); C=np.array([px[a==i].mean(0) if (a==i).any() else C[i] for i in range(len(C))])
    s=np.bincount(a,minlength=len(C))/len(px); return [(hexc(C[i]),round(float(s[i]),2)) for i in s.argsort()[::-1] if s[i]>0]
def sample(im,uv): h,w=im.shape[:2]; return im[(np.floor(uv[:,1]*h).astype(int))%h,(np.floor(uv[:,0]*w).astype(int))%w]
def stats(m):
    P=np.concatenate([h['p'] for h in m['shapes']]); lo,hi=P.min(0),P.max(0); tris=sum(len(h['ix']) for h in m['shapes']); E=[]; ang=[]; px=[]; dens=[]; area=0; ao=[]; cover=[]; r=np.random.default_rng(0); cache={}
    for h in m['shapes']:
        t=h['p'][h['ix']]; c=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]); A=np.linalg.norm(c,axis=1)/2; area+=A.sum(); E.append(np.linalg.norm(t-np.roll(t,1,1),axis=2).ravel())
        q=np.unique(np.round(h['p'],4),axis=0,return_inverse=True)[1].ravel()[h['ix']]; fn=c/np.maximum(np.linalg.norm(c,axis=1,keepdims=True),1e-12); ed={}
        for k in range(len(q)):
            for a,b in ((0,1),(1,2),(2,0)): ed.setdefault((min(q[k][a],q[k][b]),max(q[k][a],q[k][b])),[]).append(k)
        ang+=[np.degrees(np.arccos(np.clip(fn[v[0]]@fn[v[1]],-1,1))) for v in ed.values() if len(v)==2]
        if h['c'] is not None and h['c'].shape[1]>2: ao.append(h['c'])
        n=h['mat']['tex'].get('_a0')
        if n in m['tex'] and h['uv'] is not None and A.sum()>0:
            im=cache.setdefault(n,None)
            if im is None: im=cache[n]=tex_image(*m['tex'][n])
            uvt=h['uv'][h['ix']]; e,f=uvt[:,1]-uvt[:,0],uvt[:,2]-uvt[:,0]; ua=abs(e[:,0]*f[:,1]-e[:,1]*f[:,0])/2; dens.append((np.sqrt(ua.sum()*im.shape[0]*im.shape[1]/A.sum()),A.sum())); cover.append((ua.sum(),n))
            i=r.choice(len(A),3000,p=A/A.sum()); w=r.dirichlet((1,1,1),3000); s=sample(im,(uvt[i]*w[...,None]).sum(1)); px.append((s[s[:,3]>127,:3],A.sum()))
    allpx=np.concatenate([p[r.choice(len(p),max(1,int(6000*a/area)))] for p,a in px if len(p)]) if px and any(len(p) for p,_ in px) else np.zeros((1,3)); E=np.concatenate(E); ang=np.array(ang or [0]); mx=allpx.max(1)/255; mn=allpx.min(1)/255
    lum=allpx@[.2126,.7152,.0722]/255; ao=np.concatenate([a[:,:3] for a in ao]) if ao else None
    return dict(name=m['name'],file=m['file'],size=[round(float(x),2) for x in (hi-lo)[[0,2,1]]],tris=tris,parts=len(m['shapes']),bones=m['bones'],area=round(float(area),2),tri_per_m2=round(tris/max(area,1e-6)),edge_cm=[round(float(x)*100,1) for x in np.percentile(E,[10,50,90])],
        soft=round(float(((ang>20)&(ang<70)).mean()),2),sharp=round(float((ang>=70).mean()),2),px_per_m=round(float(sum(d*a for d,a in dens)/max(sum(a for _,a in dens),1e-9))),uv_area={n:round(float(sum(c for c,k in cover if k==n)),2) for _,n in cover},
        tex={k:f"{t['w']}x{t['h']}" for k,(_,t) in m['tex'].items()},value=[round(float(x),2) for x in np.percentile(mx,[10,50,90])],lum=round(float(lum.mean()),2),lum_sd=round(float(lum.std()),2),sat=round(float(np.median((mx-mn)/np.maximum(mx,1e-6))),2),palette=palette(allpx),
        vertex_colour=None if ao is None else [[round(float(x),2) for x in np.percentile(ao[:,i],[0,10,50,100])] for i in range(min(3,ao.shape[1]))])

# ---------------------------------------------------------------- export for Blender, sheets
def export(m,O,i):
    from PIL import Image
    (O/'data').mkdir(parents=True,exist_ok=True); (O/'tex').mkdir(exist_ok=True); files={}
    for n,(d,t) in m['tex'].items():
        f=O/'tex'/(re.sub(r'[^\w.-]','_',n)+'.png'); files[n]=str(f)
        try: im=tex_image(d,t)
        except ValueError as e: print(n,e); continue
        Image.fromarray(im).save(f)
        if '_Nrm' in n or n.endswith('Nml'):                                                          # the third axis is rebuilt from the first two
            x,y=im[...,0]/127.5-1,im[...,1]/127.5-1; Image.fromarray(np.dstack([im[...,0],im[...,1],(np.sqrt(np.maximum(0,1-x*x-y*y))*127.5+127.5)]).clip(0,255).astype(np.uint8)).save(f.with_suffix('.xyz.png'))
    D={}; parts=[]
    for j,h in enumerate(m['shapes']):
        D[f'p{j}']=h['p'].astype('f4'); D[f'i{j}']=h['ix'].astype('i4')
        for k in ('n','uv','c'):
            if h[k] is not None: D[f'{k}{j}']=h[k].astype('f4')
        t=h['mat']['tex']; g=lambda *s:next((files[t[x]] for x in s if t.get(x) in files),None); parts.append(dict(name=h['name'],mat=h['mat']['name'],alb=g('_a0'),nrm=g('_n0'),spm=g('_s0'),emm=g('_e0'),msk=g('_ms0'),glow=h['mat']['par'].get('const_color0'),alb2=g('_a1'),mode=h['mat']['mode'],both=h['mat']['both'],tint=[h['mat']['par'].get(f'const_color{k}',[1]*4) for k in (0,1)] if h['mat']['tint'] else None,simple=h['mat']['glow']))
    f=O/'data'/f'{i:02d}.npz'; np.savez(f,**D); return dict(npz=str(f),parts=parts,label=m['asked'])
def font(s):
    from PIL import ImageFont
    try: return ImageFont.truetype('segoeui.ttf',s)
    except OSError: return ImageFont.load_default()
def sheet(cells,labels,views,size,cols,out,wide=1):
    from PIL import Image,ImageDraw
    n=len(cells); rows=-(-n//cols); pw=int(size*wide); cw=pw*len(views); ch=size+34; S=Image.new('RGB',(cols*cw+(cols-1)*8,rows*ch),(38,38,40)); d=ImageDraw.Draw(S)
    for i,c in enumerate(cells):
        x,y=(i%cols)*(cw+8),(i//cols)*ch
        for j,p in enumerate(c): S.paste(Image.open(p).convert('RGB'),(x+j*pw,y+34))
        d.text((x+6,y+1),labels[i][0],(255,255,255),font=font(15)); d.text((x+6,y+17),labels[i][1],(190,200,210),font=font(12))
    S.save(out); return S.size
def texture_sheet(files,out,size=190):
    from PIL import Image,ImageDraw
    F=list(files.items()); cols=8; S=Image.new('RGB',(cols*size,-(-len(F)//cols)*(size+32)),(38,38,40)); d=ImageDraw.Draw(S)
    for i,(n,im) in enumerate(F):
        x,y=i%cols*size,i//cols*(size+32); t=Image.fromarray(im[...,:3]); w,h=t.size; k=(size-6)/max(w,h); S.paste(t.resize((max(1,int(w*k)),max(1,int(h*k)))),(x+3,y+31)); d.text((x+3,y),n[-34:],(255,255,255),font=font(10)); d.text((x+3,y+14),f'{w}x{h}'+('  alpha' if im[...,3].min()<250 else ''),(190,200,210),font=font(11))
    S.save(out)
def paint(im):
    """strength of the paint in three sizes (fine: up to 2 pixels, middle: up to 12, broad), in brightness steps of 255"""
    from scipy.ndimage import gaussian_filter as g
    c=im[...,:3].astype(float); ok=im[...,3]>127 if im.shape[2]>3 else np.ones(im.shape[:2],bool); l=c@[.2126,.7152,.0722]; a,b=g(l,1.5),g(l,12); w=c[...,0]-c[...,2]
    return f"mean {hexc(c[ok].mean(0))}  fine {(l-a)[ok].std():.1f}  middle {(a-b)[ok].std():.1f}  broad {b[ok].std():.1f}  warm-cold {w[ok].mean():.0f} +- {w[ok].std():.0f}  dark/mid/light {' / '.join(str(int(x)) for x in np.percentile(l[ok],[1,50,99]))}"
def main(a):
    def opt(n,d=None):
        if n in a: i=a.index(n); v=a[i+1]; del a[i:i+2]; return v
        return d
    def flag(n): return n in a and (a.remove(n) or True)
    if len(a)<2 or a[0] in('-h','--help','help'): print(__doc__); return
    if a[0]=='find':
        I=index(); W=[w.lower() for w in a[1:]]; r=sorted({n for n in [*I['models'],*I['actors']] if all(w in n.lower() for w in W) and not re.search('_Far|_Brk|Fxmdl',n)}); print('\n'.join(r[:250])); print(len(r),'names'); return
    if a[0]=='paint':
        from PIL import Image
        for n in a[1:]:
            p=re.match(r'(.+\.(?:png|jpg|tga))(?::(\d+),(\d+),(\d+),(\d+))?$',n,re.I)
            if p: im=Image.open(p[1]).convert('RGBA'); im=im.crop([int(x) for x in p.groups()[1:]]) if p[2] else im; print(f'{Path(p[1]).name:44}',paint(np.asarray(im))); continue
            for k,v in load(n)['tex'].items():
                if '_Alb' in k: print(f'{k:44}',paint(tex_image(*v)))
        return
    if a[0]=='stats': print('\n'.join(json.dumps(stats(load(n))) for n in a[1:])); return
    views=opt('--views','front,back,flat,wire').split(','); size=int(opt('--size','360')); cols=opt('--cols'); wide=float(opt('--wide','1')); bright=float(opt('--bright','0')); name=opt('--name','sheet'); lineup,textures,keep=flag('--lineup'),flag('--textures'),flag('--keep'); O=Path(a[0]).resolve(); W=O/f'work_{name}'; W.mkdir(parents=True,exist_ok=True); jobs=[]; tex={}; lab=[]
    for i,n in enumerate(a[1:]):
        if '.blend' in n.lower(): p=re.match(r'(.+?\.blend)(?::(.+))?$',n,re.I); jobs.append(dict(blend=str(Path(p[1]).resolve()),object=p[2],label=Path(p[1]).stem)); lab.append(None); continue
        m=load(n); jobs.append(export(m,W,i)); s=stats(m); tex.update({k:tex_image(*v) for k,v in m['tex'].items()} if textures else {}); lab.append((n,f"{s['size'][0]} x {s['size'][1]} x {s['size'][2]} m high   {s['tris']} triangles   {s['px_per_m']} px/m   {s['bones']} bones"))
    R=W/'render'; R.mkdir(exist_ok=True); J=W/'job.json'; J.write_text(json.dumps(dict(jobs=jobs,views=views,size=size,lineup=str(O/(name.replace('sheet','')+'lineup.png')) if lineup else None,out=str(R),tag=name,wide=wide,bright=bright)))
    r=subprocess.run([BLENDER,'-b','--factory-startup','-P',str(Path(__file__).resolve()),'--',str(J)],capture_output=True,text=True,errors='replace',creationflags=0x08000000|0x4000 if os.name=='nt' else 0)
    if 'REFS DONE' not in r.stdout: print(r.stdout[-3000:],r.stderr[-3000:]); raise SystemExit('Blender did not finish')
    done=json.loads(re.search(r'REFS DONE (.*)',r.stdout)[1])
    for i,l in enumerate(lab):
        if l is None: s=done[i]; lab[i]=('YOURS: '+jobs[i]['label'],f"{s['size'][0]} x {s['size'][1]} x {s['size'][2]} m high   {s['tris']} triangles")
    cells=[[R/f'{name}_{i}_{v}.png' for v in views] for i in range(len(jobs))]; print(O/f'{name}.png',sheet(cells,lab,views,size,int(cols) if cols else (2 if len(jobs)>3 else 1),O/f'{name}.png',wide))
    if lineup: print(O/(name.replace('sheet','')+'lineup.png'))
    if textures: f=O/(name.replace('sheet','')+'textures.png'); texture_sheet(tex,f); print(f)
    shutil.rmtree(R if keep else W,ignore_errors=True)

# ---------------------------------------------------------------- the part that runs inside Blender
def blender(job):
    import bpy,math; from mathutils import Vector,Matrix
    J=json.loads(Path(job).read_text()); bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; sc.render.engine='BLENDER_EEVEE'; sc.eevee.taa_render_samples=24; sc.view_settings.view_transform='Standard'; sc.view_settings.exposure=J.get('bright',0); sc.render.image_settings.file_format='PNG'; sc.render.film_transparent=False
    for k,v in dict(use_shadows=True,use_raytracing=False).items():
        if hasattr(sc.eevee,k): setattr(sc.eevee,k,v)
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; bg=w.node_tree.nodes['Background']; LIT,FLAT=((.36,.42,.5,1),.95),((.2,.2,.2,1),1)
    cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); cam.data.type='ORTHO'; cam.data.clip_end=5000; sc.collection.objects.link(cam); sc.camera=cam
    sun=bpy.data.objects.new('sun',bpy.data.lights.new('sun','SUN')); sun.data.energy=2.9; sun.data.color=(1,.95,.86); sun.data.angle=.05; sc.collection.objects.link(sun)
    def img(p,data=False):
        i=bpy.data.images.load(p,check_existing=True)
        if data: i.colorspace_settings.name='Non-Color'
        return i
    def material(q,vc,uv):
        m=bpy.data.materials.new(q['mat']); m.use_nodes=True; T=m.node_tree; N,L=T.nodes,T.links; b=N['Principled BSDF']; b.inputs['Roughness'].default_value=.85; b.inputs['Specular IOR Level'].default_value=.25; b.inputs['Base Color'].default_value=(.25,.24,.22,1)      # rocks take their paint from the shared terrain textures: grey here
        def tex(p,data=False): t=N.new('ShaderNodeTexImage'); t.image=img(p,data); return t
        if q['alb'] and uv:
            t=tex(q['alb']); col=t.outputs['Color']; m.use_backface_culling=not q['both']
            def mix(kind,f,a,c):
                x=N.new('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type=kind
                for k,v in ((0,f),(6,a),(7,c)): L.new(v,x.inputs[k]) if hasattr(v,'node') else setattr(x.inputs[k],'default_value',v)
                return x.outputs[2]
            if q['tint']: col=mix('ADD',1.0,mix('MULTIPLY',1.0,col,q['tint'][0]),mix('MIX',t.outputs['Alpha'],q['tint'][1],(0,0,0,1)))           # characters: the texture only says where which dye goes
            elif q['mode']=='opaque' and q['alb2'] and has_alpha(q['alb']): col=mix('MIX',t.outputs['Alpha'],tex(q['alb2']).outputs['Color'],col)      # moss over stone
            L.new(col,b.inputs['Base Color'])
            if vc:                                                                                     # vertex colour red = painted-in shade, only softens the light
                v=N.new('ShaderNodeVertexColor'); v.layer_name='c'; s=N.new('ShaderNodeSeparateColor'); L.new(v.outputs['Color'],s.inputs[0]); x=N.new('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type='MULTIPLY'; x.inputs['Factor'].default_value=.7; L.new(col,x.inputs[6]); L.new(s.outputs[0],x.inputs[7]); L.new(x.outputs[2],b.inputs['Base Color'])
            cut=tex(q['msk'],True) if q['msk'] else t
            if q['mode']=='mask': g=N.new('ShaderNodeMath'); g.operation='GREATER_THAN'; g.inputs[1].default_value=.5; L.new(cut.outputs['Color' if q['msk'] else 'Alpha'],g.inputs[0]); L.new(g.outputs[0],b.inputs['Alpha'])
            elif q['mode']=='translucent': L.new(cut.outputs['Color' if q['msk'] else 'Alpha'],b.inputs['Alpha']); m.surface_render_method='BLENDED'
        if q['nrm'] and uv and Path(q['nrm']).with_suffix('.xyz.png').exists(): t=tex(str(Path(q['nrm']).with_suffix('.xyz.png')),True); n=N.new('ShaderNodeNormalMap'); L.new(t.outputs['Color'],n.inputs['Color']); L.new(n.outputs[0],b.inputs['Normal'])
        if q['nrm'] and uv and not q['spm']: t=tex(q['nrm'],True); s=N.new('ShaderNodeSeparateColor'); L.new(t.outputs['Color'],s.inputs[0]); L.new(s.outputs[2],b.inputs['Specular IOR Level'])   # no _Spm: blue of the normal map is the shine
        if q['spm'] and uv: t=tex(q['spm'],True); s=N.new('ShaderNodeSeparateColor'); L.new(t.outputs['Color'],s.inputs[0]); L.new(s.outputs[0],b.inputs['Specular IOR Level'])
        if q['emm'] and uv:
            t=tex(q['emm']); g=q['glow'] or [1,1,1,1]; k=max(g[:3]) or 1; x=N.new('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type='MULTIPLY'; x.inputs['Factor'].default_value=1; x.inputs[7].default_value=[c/k for c in g[:3]]+[1]; L.new(t.outputs['Color'],x.inputs[6]); L.new(x.outputs[2],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=1.4 if q['simple'] else .12
        return m
    _al={}
    def has_alpha(p):
        if p not in _al: i=img(p); a=np.empty(len(i.pixels),'f4'); i.pixels.foreach_get(a); _al[p]=bool(a[3::4].min()<.9)
        return _al[p]
    objs=[]; info=[]
    for j in J['jobs']:
        root=[]
        if 'npz' in j:
            D=np.load(j['npz'])
            for k,q in enumerate(j['parts']):
                P,I=D[f'p{k}'],D[f'i{k}']; I=I[(I[:,0]!=I[:,1])&(I[:,1]!=I[:,2])&(I[:,0]!=I[:,2])]; me=bpy.data.meshes.new(q['name']); me.from_pydata(np.stack([P[:,0],-P[:,2],P[:,1]],1).tolist(),[],I.tolist()); uv=f'uv{k}' in D; c=f'c{k}' in D; vi=np.empty(len(me.loops),'i4'); me.loops.foreach_get('vertex_index',vi)
                if uv: u=D[f'uv{k}'][vi].copy(); u[:,1]=1-u[:,1]; me.uv_layers.new(name='uv').data.foreach_set('uv',u.ravel())
                if c: a=me.color_attributes.new('c','FLOAT_COLOR','POINT'); v=np.ones((len(P),4),'f4'); v[:,:D[f'c{k}'].shape[1]]=D[f'c{k}'][:,:4]; a.data.foreach_set('color',v.ravel())
                me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
                if f'n{k}' in D: n=D[f'n{k}']; n=np.stack([n[:,0],-n[:,2],n[:,1]],1); n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9); me.normals_split_custom_set_from_vertices(n.tolist())
                me.materials.append(material(q,c,uv)); o=bpy.data.objects.new(q['name'],me); sc.collection.objects.link(o); root.append(o)
        else:
            with bpy.data.libraries.load(j['blend']) as (src,dst): dst.objects=[n for n in src.objects if not j['object'] or n==j['object']]
            for o in dst.objects:
                if o and o.type in('MESH','CURVE'): sc.collection.objects.link(o); root.append(o)
            bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); new=[]
            for o in root:
                if o.hide_render: continue
                me=bpy.data.meshes.new_from_object(o.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg); me.transform(o.matrix_world); new.append(bpy.data.objects.new(o.name+'_x',me))
            [bpy.data.objects.remove(o) for o in list(root)]; [sc.collection.objects.link(o) for o in new]; root=new
        V=[]
        for o in root: v=np.empty(len(o.data.vertices)*3,'f4'); o.data.vertices.foreach_get('co',v); V.append(v.reshape(-1,3))
        V=np.concatenate(V); s=V.max(0)-V.min(0); objs.append((root,V)); info.append(dict(size=[round(float(x),2) for x in s],tris=sum(sum(len(p.vertices)-2 for p in o.data.polygons) for o in root)))
    flatm={}
    def flat(m):
        """same colours, no light"""
        if m is None: return None
        if m.name not in flatm:
            f=m.copy(); T=f.node_tree; b=next((n for n in T.nodes if n.type=='BSDF_PRINCIPLED'),None); flatm[m.name]=f
            if b:
                e=T.nodes.new('ShaderNodeEmission'); s=b.inputs['Base Color']; src=s.links[0].from_socket if s.is_linked else None
                if src and src.node.type=='MIX' and src.node.blend_type=='MULTIPLY' and any(l.from_node.type=='SEPARATE_COLOR' for l in src.node.inputs[7].links): src=src.node.inputs[6].links[0].from_socket
                T.links.new(src,e.inputs[0]) if src else e.inputs[0].__setattr__('default_value',s.default_value); tr=T.nodes.new('ShaderNodeBsdfTransparent'); mx=T.nodes.new('ShaderNodeMixShader'); a=b.inputs['Alpha']; mx.inputs[0].default_value=1
                if a.is_linked: T.links.new(a.links[0].from_socket,mx.inputs[0])
                T.links.new(tr.outputs[0],mx.inputs[1]); T.links.new(e.outputs[0],mx.inputs[2]); out=next(n for n in T.nodes if n.type=='OUTPUT_MATERIAL'); T.links.new(mx.outputs[0],out.inputs[0])
        return flatm[m.name]
    def plain(n,c,em=False):
        m=bpy.data.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=.9
        if em: b.inputs['Base Color'].default_value=(0,0,0,1); b.inputs['Emission Color'].default_value=(*c,1); b.inputs['Emission Strength'].default_value=1; b.inputs['Specular IOR Level'].default_value=0
        return m
    clay,line=plain('clay',(.5,.5,.5)),plain('line',(.01,.02,.05),True); DIR=dict(front=(-38,20),back=(142,24),side=(-90,3),top=(-38,62),flat=(-38,20),wire=(-38,20),clay=(-38,20))
    lying=False
    def aim(V,v):
        asp=J.get('wide',1)
        if v in('face','under','edge'):                                                             # straight on, longest side across the picture
            s=V.max(0)-V.min(0); o=[int(k) for k in np.argsort(s)]; e=np.eye(3); X,Z=(e[o[2]],e[o[1] if v=='edge' else o[0]]*(-1 if v=='under' else 1)) if lying else (e[0]*(1 if v!='edge' else 0)+e[1]*(1 if v=='edge' else 0),e[1]*(-1 if v!='edge' else 0)+e[0]*(1 if v=='edge' else 0))
            if v=='under': X=-X if lying else X
            R=Matrix([[float(c) for c in row] for row in np.stack([X,np.cross(Z,X),Z],1)]); q=V@np.array(R); lo,hi=q.min(0),q.max(0); c=R@Vector([float(x) for x in (lo+hi)/2]); far=float((hi-lo).max())*3+5; cam.matrix_world=Matrix.Translation(c+R@Vector((0,0,far)))@R.to_4x4()
            cam.data.ortho_scale=float(max(hi[0]-lo[0],(hi[1]-lo[1])*asp,1e-3))*1.05; sun.matrix_world=(R@Vector((-.5,.75,1))).to_track_quat('Z','Y').to_matrix().to_4x4(); return
        az,el=DIR[v]; s=V.max(0)-V.min(0)
        if (s[2]<.22*max(s[0],s[1]) or lying) and v not in('side','top','line'): el=-58 if v=='back' else 58; az=(-38 if v!='back' else 38)+(0 if s[0]>s[1] else -70)      # flat things: from above, back = from below
        az,el=math.radians(az),math.radians(el); d=Vector((math.sin(az)*math.cos(el),-math.cos(az)*math.cos(el),math.sin(el))); R=d.to_track_quat('Z','Y').to_matrix(); q=V@np.array(R); lo,hi=q.min(0),q.max(0); c=R@Vector([float(x) for x in (lo+hi)/2]); far=float((hi-lo).max())*3+5
        cam.matrix_world=Matrix.Translation(c+d*far)@R.to_4x4(); cam.data.ortho_scale=float(max(hi[0]-lo[0],(hi[1]-lo[1])*asp,1e-3))*1.06; s=Matrix.Rotation(az,3,'Z')@Vector((-.75,-.75,1.05 if el>0 else -1.05)); sun.matrix_world=s.to_track_quat('Z','Y').to_matrix().to_4x4()
    def shoot(p,w,h): sc.render.resolution_x,sc.render.resolution_y=w,h; sc.render.filepath=p; bpy.ops.render.render(write_still=True)
    allo=[o for r,_ in objs for o in r]
    for i,(root,V) in enumerate(objs):
        lying=J['jobs'][i]['label'].startswith('Weapon_')                                           # weapons are stored lying down
        for o in allo: o.hide_render=o not in root
        keep=[(o,list(o.data.materials)) for o in root]
        for v in J['views']:
            bg.inputs[0].default_value,bg.inputs[1].default_value=FLAT if v=='flat' else LIT; aim(V,v); extra=[]
            for o,ms in keep:
                if not ms: o.data.materials.append(clay); ms=[clay]
                for k,m in enumerate(ms): o.data.materials[k]=flat(m) if v=='flat' else clay if v in('wire','clay') else m
                if v=='wire': e=bpy.data.objects.new('wire',o.data.copy()); sc.collection.objects.link(e); [e.data.materials.__setitem__(k,line) for k in range(len(e.data.materials))]; z=e.modifiers.new('w','WIREFRAME'); z.thickness=cam.data.ortho_scale/J['size']*1.5; z.use_even_offset=False; z.offset=0; extra.append(e)
            shoot(f"{J['out']}/{J['tag']}_{i}_{v}.png",int(J['size']*J.get('wide',1)),J['size'])
            for e in extra: bpy.data.objects.remove(e)
        for o,ms in keep:
            for k,m in enumerate(ms): o.data.materials[k]=m
    if J['lineup']:
        import bmesh
        for o in allo: o.hide_render=False
        x=0; PTS=[]; me=bpy.data.meshes.new('man'); bm=bmesh.new()
        for r,z0,z1 in ((.12,1.46,1.7),(.19,.8,1.45),(.15,0,.82)): bmesh.ops.create_uvsphere(bm,u_segments=16,v_segments=10,radius=1,matrix=Matrix.Translation((0,0,(z0+z1)/2))@Matrix.Diagonal((r,r*.8,(z1-z0)/2,1)))
        bm.to_mesh(me); man=bpy.data.objects.new('man',me); me.materials.append(plain('man',(.25,.45,.8))); sc.collection.objects.link(man); rows=[([man],np.array([[-.2,-.2,0],[.2,.2,1.7]]))]+objs
        gap=max(.12,float(np.median([max(V.max(0)-V.min(0)) for _,V in rows]))*.12)
        for r,V in rows:
            lo,hi=V.min(0),V.max(0); t=Vector((x-float(lo[0]),-float((lo[1]+hi[1])/2),-float(lo[2])))
            for o in r: o.location=t
            PTS.append(V+np.array(t)); x+=float(hi[0]-lo[0])+gap
        bg.inputs[0].default_value,bg.inputs[1].default_value=LIT; P=np.concatenate(PTS); DIR['line']=(-14,8); aim(P,'line'); q=P@np.array(cam.matrix_world.to_3x3()); qw,qh=(float(q[:,k].max()-q[:,k].min()) for k in (0,1)); H=int(min(1300,max(300,1800*qh/qw*1.06))); cam.data.ortho_scale=max(qw,qh*1800/H)*1.04; shoot(J['lineup'],1800,H)
    print('REFS DONE',json.dumps(info),flush=True)
if __name__=='__main__':
    if IN_BLENDER: blender(sys.argv[sys.argv.index('--')+1])
    else: sys.stdout.reconfigure(encoding='utf-8',errors='replace'); main(sys.argv[1:])
