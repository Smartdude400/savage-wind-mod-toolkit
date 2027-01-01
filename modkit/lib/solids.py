"""What is solid of the buildings, rocks and trees that stand in Hyrule's map. The game keeps that in files of its own (Physics/StaticCompound/MainField/<square>-<quarter>.shksc, Havok), tied to the objects by HashId and SRTHash.
quarter(x,z)                         'J-7-3': which file a place belongs to
Square('G-6-2').take(hash)           the solid parts of one object
build(name, adds, drop=())           the square's file with more objects in it. adds: list of (take(...), its old place and turn, new place, new turn, new HashId, new SRTHash); returns (file, bytes)
An object copied to another place without this looks right but Link walks through it."""
import struct,functools,math,numpy as np; from paths import *; import rooms; from fast import dec
S=ROMFS/'Physics/StaticCompound/MainField'; SHAPES=('hkpBvCompressedMeshShape','hkpConvexVerticesShape','hkpCylinderShape','hkpCapsuleShape','hkpBoxShape','hkpSphereShape')
def quarter(x,z): import world; return f'{world.unit(x,z)}-{int((x+5000)%1000>=500)+2*int((z+4000)%1000>=500)}'
def turn(y,x=0.,z=0.):
    """a map object's Rotate (one angle, or x y z) as a 3 x 3 matrix"""
    c,s=math.cos,math.sin; X=np.array([[1,0,0],[0,c(x),-s(x)],[0,s(x),c(x)]]); Y=np.array([[c(y),0,s(y)],[0,1,0],[-s(y),0,c(y)]]); Z=np.array([[c(z),-s(z),0],[s(z),c(z),0],[0,0,1]]); return Z@Y@X
def of(o): r=o.get('Rotate',0.); return turn(r) if not isinstance(r,(list,tuple)) else turn(r[1],r[0],r[2])
def mat(q): x,y,z,w=q; return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
class Square:
    def __init__(s,name):
        s.name=name; s.A,s.B=A,B=rooms.two(dec((S/f'{name}.shksc').read_bytes())); s.inf=[A.u('3i',A.loc[0x18]+12*i) for i in range(A.u('I',0x20))]; s.act={a[0]:a for a in (A.u('2I2i',A.loc[8]+16*i) for i in range(A.u('I',0x10)))}
        y=next(k for k,v in B.obj.items() if B.N[v]=='hkpPhysicsSystem'); b=B.loc[y+0x10]; s.bodies=[B.glo[b+8*i] for i in range(B.u('I',y+0x18))]; s.layers=sorted({x[2] for x in s.inf}); s.off=sorted(B.obj)+[B.size]; assert len(s.layers)==len(s.bodies),name; s.comp=dict(zip(s.layers,[B.glo[k+0x20] for k in s.bodies]))
    @functools.lru_cache(None)
    def boxes(s,layer):
        B,c=s.B,s.comp[layer]; q=B.loc[c+0x60]; out={}
        def go(i,lo,hi):
            x=np.array(B.u('3B',q+6*i)); h,l=B.u('B',q+6*i+3),B.u('H',q+6*i+4); sp=hi-lo; a,b=lo+(x>>4)**2*sp/226,hi-(x&15)**2*sp/226; v=(h&127)<<16|l
            if h&128: go(i+1,a,b); go(i+2*v,a,b)
            else: out[v]=(a,b)
        go(0,np.array(B.u('3f',c+0x70)),np.array(B.u('3f',c+0x80))); return out
    def shape(s,k): e=s.off[s.off.index(k)+1]; B=s.B; assert not [g for g in B.glo if k<=g<e]; return B.d[B.b+k:B.b+e],tuple((a-k,b-k) for a,b in B.loc.items() if k<=a<e),B.N[B.obj[k]]
    def take(s,h):
        """[(layer, the 80 bytes of the part, its shape as (square, place), low and high corner)]"""
        if h not in s.act: return []
        out=[]; B=s.B
        for i in range(s.act[h][2],s.act[h][3]+1): _,n,l=s.inf[i]; c=s.comp[l]; e=B.loc[c+0x30]+0x50*n; out.append((l,B.d[B.b+e:B.b+e+0x50],(s.name,B.glo[e+0x30]),*s.boxes(l)[n]))
        return out
@functools.lru_cache(60)
def square(n): return Square(n)
@functools.lru_cache(None)
def _layers():
    """which file of the game has exactly which kinds of bodies: one of them is the frame for a new file"""
    import json; p=CACHE/'solid_frames.json'
    if p.exists(): return {k:(tuple(v),set(c)) for k,(v,c) in json.loads(p.read_text()).items()}
    o={}
    for f in sorted(S.glob('*.shksc'),key=lambda f:f.stat().st_size):
        A,B=rooms.two(dec(f.read_bytes())); o[f.stem]=(tuple(sorted({A.u('3i',A.loc[0x18]+12*i)[2] for i in range(A.u('I',0x20))})) if A.u('I',0x20) else (),sorted({B.N[v] for v in B.obj.values()}))
    p.write_text(json.dumps(o)); return {k:(v,set(c)) for k,(v,c) in o.items()}
def moved(p,old,R0,new,R1,number):
    """one part at a new place"""
    l,b,sh,lo,hi=p; b=bytearray(b); D=R1@R0.T; t=D@(np.array(struct.unpack_from('<3f',b,0))-old)+new; same=np.allclose(D,np.eye(3),atol=1e-6)
    if not same: struct.pack_into('<4f',b,16,*map(float,rooms.quat(D@mat(struct.unpack_from('<4f',b,16)))))
    struct.pack_into('<3f',b,0,*map(float,t)); b[12]|=2; c=np.array([[x,y,z] for x in(lo[0],hi[0]) for y in(lo[1],hi[1]) for z in(lo[2],hi[2])]); c=(c-old)@D.T+new; return l,bytes(b),sh,c.min(0),c.max(0)
def build(name,adds,drop=()):
    Q=square(name); T={h:(a[1],[(l,b,sh,lo,hi) for l,b,sh,lo,hi in Q.take(h)]) for h,a in Q.act.items() if h not in drop}
    for parts,(old,R0),new,R1,h,srt in adds: assert parts and h not in T,(name,h); T[h]=(srt&0xffffffff,[moved(p,np.array(old,float),R0,np.array(new,float),R1,0) for p in parts])
    need=tuple(sorted({p[0] for _,P in T.values() for p in P})); kinds={square(p[2][0]).B.N[square(p[2][0]).B.obj[p[2][1]]] for _,P in T.values() for p in P}; fr=_layers(); cand=[k for k,(v,c) in fr.items() if v==need]; assert cand,f'no file of the game has the bodies {need}'; F=square(name) if name in cand else square(cand[0]); A,B=F.A,F.B; kinds|=fr[F.name][1]; W=F if kinds<=fr[F.name][1] else square(next(k for k,(v,c) in fr.items() if kinds<=c))          # W: whose list of class names is used
    L={l:[] for l in need}; inf=[]; act=[]
    for n,h in enumerate(sorted(T)):
        a=len(inf)
        for l,b,sh,lo,hi in T[h][1]: b=bytearray(b); struct.pack_into('<4I',b,0x40,len(inf),0,0,0); inf.append((n,len(L[l]),l)); L[l].append((bytes(b),sh,lo,hi))
        act.append((h,T[h][0],a,len(inf)-1))
    data=b''; new={}; loc={}; glo={}; obj={}; hashn={v:k for k,v in W.B.N.items()}; comp={c:l for l,c in F.comp.items()}; where={}; todo=[]; bits=lambda sh:square(sh[0]).B
    for k,e in zip(F.off,F.off[1:]):
        cls=B.N[B.obj[k]]
        if cls in SHAPES: continue
        new[k]=len(data); obj[len(data)]=hashn[cls]
        if k not in comp: data+=B.d[B.b+k:B.b+e]; data+=bytes(-len(data)%16); continue
        P=L[comp[k]]; lo,hi=np.array([p[2] for p in P]),np.array([p[3] for p in P]); tr,D0,D1=rooms.tree(lo-.01,hi+.01); n=len(P); head=bytearray(B.d[B.b+k:B.b+k+0x90]); most=max(square(x).B.u('I',c+0x28) for x in {p[1][0] for p in P} for c in square(x).comp.values()); struct.pack_into('<I',head,0x28,most); struct.pack_into('<2I',head,0x38,n,n|0x80000000); struct.pack_into('<2I',head,0x68,len(tr)//6,len(tr)//6|0x80000000); struct.pack_into('<3f',head,0x70,*D0); struct.pack_into('<3f',head,0x80,*D1)
        o=len(data); loc[o+0x30]=o+0x90; data+=bytes(head)+b''.join(p[0] for p in P); data+=bytes(-len(data)%16); loc[o+0x60]=len(data); data+=tr; data+=bytes(-len(data)%16); todo+=[(o+0x90+0x50*i+0x30,p[1]) for i,p in enumerate(P)]; rad=float(np.linalg.norm(np.maximum(abs(D0),abs(D1)))); where['r',k]=rad
    buf=[data]; at=len(data)
    for g,sh in todo:
        if sh not in where:
            b,inner,cls=square(sh[0]).shape(sh[1]); assert cls in hashn,(cls,F.name); where[sh]=at; obj[at]=hashn[cls]; [loc.__setitem__(at+a,at+z) for a,z in inner]; b+=bytes(-len(b)%16); buf.append(b); at+=len(b)
        glo[g]=where[sh]
    data=bytearray(b''.join(buf)); keys=sorted(new)
    import bisect; home=lambda o:keys[bisect.bisect_right(keys,o)-1]
    ends=dict(zip(F.off,F.off[1:])); inside=lambda a:(lambda k:k in new and k not in comp and a<ends[k])(F.off[bisect.bisect_right(F.off,a)-1])
    mv=lambda o:new[home(o)]+o-home(o)
    for a,z in B.loc.items():
        if inside(a): loc[mv(a)]=mv(z)
    for a,z in B.glo.items():
        if inside(a): glo[mv(a)]=mv(z)
    for b,l in zip(F.bodies,F.layers): struct.pack_into('<f',data,new[b]+0x210,where['r',F.comp[l]])
    second=W.B.pack(bytes(data),loc,glo,obj); d=bytearray(0x30); fix={8:len(d)}; d+=b''.join(struct.pack('<2I2i',*a) for a in act); d+=bytes(-len(d)%16); fix[0x18]=len(d); d+=b''.join(struct.pack('<3i',*x) for x in inf); struct.pack_into('<2I',d,0x10,len(act),len(act)|0x80000000); struct.pack_into('<2I',d,0x20,len(inf),len(inf)|0x80000000)
    first=bytearray(A.pack(bytes(d),fix,{},{0:next(iter(A.obj.values()))})); struct.pack_into('<I',first,A.start,len(first)); return f'Physics/StaticCompound/MainField/{name}.shksc',bytes(first)+second
