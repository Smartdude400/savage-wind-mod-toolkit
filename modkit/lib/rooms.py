"""Whole rooms in the game's own way, as in its shrines: one collision file for the building (Physics/StaticCompound/...shksc, Havok) made of solid shapes taken from the game's own files, moved, turned and stretched.
S=shape('Dungeon063','DgnObj_hrl_Box4x4x4_01')   one solid shape by the name of the thing it belongs to in that shrine
write([(S,(x,y,z),R,(sx,sy,sz)), ...])           bytes of a new .hksc; R = 3 x 3 turn. BOX: the 4 x 4 x 4 m block (middle of its foot = 0), box(lo,hi) stretches it"""
import struct,re,functools,numpy as np; import files; from nx import byml
class HK:
    """one Havok file inside d, starting at o"""
    def __init__(s,d,o=0):
        s.d,s.o=d,o; q=o+0x40+(0 if d[o+0x40:o+0x4b]==b'__classname' else 0x10); s.head=d[o:q]; sec=[]
        for i in range(3): sec.append(struct.unpack_from('<7I',d,q+20)); q+=0x40
        s.sections=d[o+len(s.head):q]; c=o+sec[0][0]; e=o+sec[1][0]; s.names=d[c:e]; s.N={}; k=c
        while k<e and d[k+4]==9: z=d.index(b'\0',k+5); s.N[k+5-c]=d[k+5:z].decode(); k=z+1
        a,l,g,v,x,_,en=sec[2]; s.b=b=o+a; s.size=l; s.start=a; s.end=b+en; f=lambda a_,b_,n:[struct.unpack_from('<%di'%n,d,k) for k in range(b+a_,b+b_-n*4+1,n*4)]
        s.loc={a:c for a,c in f(l,g,2) if a>=0}; s.glo={a:c for a,_,c in f(g,v,3) if a>=0}; s.obj={a:c for a,_,c in f(v,x,3) if a>=0}
    def u(s,f,a): r=struct.unpack_from('<'+f,s.d,s.b+a); return r[0] if len(r)==1 else r
    def pack(s,data,loc,glo,obj):
        """the same kind of file with other contents"""
        data=data+bytes(-len(data)%16); pad=lambda x:x+b'\xff'*(-len(x)%16); L=pad(b''.join(struct.pack('<2i',*k) for k in sorted(loc.items()))); G=pad(b''.join(struct.pack('<3i',a,2,b) for a,b in sorted(glo.items()))); V=pad(b''.join(struct.pack('<3i',a,0,b) for a,b in sorted(obj.items())))
        q=[s.start,len(data),len(data)+len(L),len(data)+len(L)+len(G)]; e=q[3]+len(V); sec=bytearray(s.sections); struct.pack_into('<7I',sec,0x80+20,*q,e,e,e); return s.head+bytes(sec)+s.names+data+L+G+V
def two(d): return [HK(d,m.start()) for m in re.finditer(b'\x57\xe0\xe0\x57\x10\xc0\xc0\x10',d)]
num=lambda v:v[1] if isinstance(v,tuple) else v&0xffffffff
@functools.lru_cache(None)
def _file(d):
    A,B=two(files.get(f'Pack/{d}.pack//Physics/StaticCompound/CDungeon/{d}.shksc')); ids={}
    for t in('Static','Dynamic'):
        for o in byml(files.get(f'Pack/{d}.pack//Map/CDungeon/{d}/{d}_{t}.smubin'))['Objs']: ids[num(o['HashId'])]=o['UnitConfigName']
    act=[A.u('2I2i',A.loc[8]+16*i) for i in range(A.u('I',0x10))]; inf=[A.u('3i',A.loc[0x18]+12*i) for i in range(A.u('I',0x20))]; cs=[k for k,v in sorted(B.obj.items()) if 'StaticCompound' in B.N[v]]; return A,B,ids,act,inf,cs
def shape(d,name):
    """the solid shape of a thing in this shrine: (bytes, pointers inside, low corner, high corner)"""
    A,B,ids,act,inf,cs=_file(d); a=next(x for x in act if ids.get(x[0])==name); off=sorted(B.obj)+[B.size]; q=[]
    k=next(k for x in inf[a[2]:a[3]+1] for c in cs if x[1]<B.u('I',c+0x38) for e in [B.loc[c+0x30]+0x50*x[1]] if B.u('I',e+0x40)==inf.index(x) for k in [B.glo[e+0x30]])
    return _cut(B,k,off)
def _cut(B,k,off): e=off[off.index(k)+1]; assert not [g for g in B.glo if k<=g<e]; return B.d[B.b+k:B.b+e],tuple((a-k,b-k) for a,b in B.loc.items() if k<=a<e),B.u('3f',k+0x70),B.u('3f',k+0x80),B.N[B.obj[k]]
def box(lo,hi): lo,hi=np.array(lo,float),np.array(hi,float); s=(hi-lo)/4; return BOX(),((lo[0]+hi[0])/2,lo[1],(lo[2]+hi[2])/2),np.eye(3),tuple(s)
@functools.lru_cache(None)
def BOX():
    """stone you cannot climb. Not the usual Stone_DgnLight: on that the game never lets a vehicle appear"""
    S=shape('Dungeon063','DgnObj_hrl_Box4x4x4_01'); d=S[0].replace(b'Stone_DgnLight',b'Stone_DgnHeavy'); assert d[0x110:0x118]==struct.pack('<2I',0x8102,0x8142); return (d[:0x110]+struct.pack('<2I',0x8142,0x8142)+d[0x118:],*S[1:])          # the numbers count (bits 6 to 9 = which stone), the words are only labels
def quat(R):
    R=np.asarray(R,float); K=np.array([[R[0,0]-R[1,1]-R[2,2],R[0,1]+R[1,0],R[0,2]+R[2,0],R[2,1]-R[1,2]],[0,R[1,1]-R[0,0]-R[2,2],R[1,2]+R[2,1],R[0,2]-R[2,0]],[0,0,R[2,2]-R[0,0]-R[1,1],R[1,0]-R[0,1]],[0,0,0,R[0,0]+R[1,1]+R[2,2]]]); K=np.triu(K)+np.triu(K,1).T; w,v=np.linalg.eigh(K); return v[:,-1]
def bounds(S,t,R,s): c=np.array([[x,y,z] for x in(S[2][0],S[3][0]) for y in(S[2][1],S[3][1]) for z in(S[2][2],S[3][2])])*s@np.asarray(R).T+t; return c.min(0)-.03,c.max(0)+.03
def tree(lo,hi):
    """the search tree over all boxes, six bytes a knot"""
    n=len(lo); out=[]; D0,D1=lo.min(0),hi.max(0)
    def go(ids,a,b):
        mn,mx=lo[ids].min(0),hi[ids].max(0); sp=np.maximum(b-a,1e-9); h=np.floor(np.sqrt(np.maximum(mn-a,0)*226/sp)-1e-4).clip(0,15).astype(int); l=np.floor(np.sqrt(np.maximum(b-mx,0)*226/sp)-1e-4).clip(0,15).astype(int); a2,b2=a+h*h*sp/226,b-l*l*sp/226; i=len(out); out.append(None); x=bytes((h<<4|l).tolist())
        if len(ids)==1: v=int(ids[0]); out[i]=x+struct.pack('<BH',v>>16,v&0xffff); return
        c=(lo[ids]+hi[ids])/2; k=int(np.ptp(c,axis=0).argmax()); o=ids[np.argsort(c[:,k],kind='stable')]; m=len(o)//2; go(o[:m],a2,b2); r=len(out)-i; v=r//2; assert r%2==0; out[i]=x+struct.pack('<BH',0x80|v>>16,v&0xffff); go(o[m:],a2,b2)
    go(np.arange(n),D0,D1); return b''.join(out),D0,D1
def write(L,owner=None,like='Dungeon063'):
    """owner: (HashId, SRTHash) of the object in the shrine's map that all this belongs to, for example the hall; it must stand in the map with the same two numbers"""
    A,B,*_,cs=_file(like); c=cs[0]; assert len(cs)==1; off=sorted(B.obj)+[B.size]; bits=max(B.u('I',c+0x28),max(_file(d)[1].u('I',_file(d)[-1][0]+0x28) for d in(like,'Dungeon029'))); kinds=[]; where={}
    for x in L:
        if id(x[0]) not in where: where[id(x[0])]=len(kinds); kinds.append(x[0])
    bb=[bounds(*x) for x in L]; T,D0,D1=tree(np.array([b[0] for b in bb]),np.array([b[1] for b in bb])); n=len(L)
    inst=bytearray(); head=bytearray(B.d[B.b+c:B.b+c+0x90]); struct.pack_into('<I',head,0x28,bits); struct.pack_into('<2I',head,0x38,n,n|0x80000000); struct.pack_into('<2I',head,0x68,len(T)//6,len(T)//6|0x80000000); struct.pack_into('<3f',head,0x70,*D0); struct.pack_into('<3f',head,0x80,*D1)
    for i,(S,t,R,s) in enumerate(L):
        flag=0 if np.allclose(R,np.eye(3)) and np.allclose(t,0) and np.allclose(s,1) else 2|(0 if np.allclose(s,1) else 4); inst+=struct.pack('<3fI4f3fIQ2I2Q',*map(float,t),0x3f000000|flag,*map(float,quat(R)),*map(float,s),0x3f000000,0,0,0xffffffff,i,0)[:0x50]
    chunks=[]                                                    # (old place, bytes, inner pointers as (from, to) in the chunk)
    for k in off[:-1]:
        if 'Mesh' in B.N[B.obj[k]]: continue
        e=off[off.index(k)+1]
        if k==c: body=bytes(head)+bytes(inst); body+=bytes(-len(body)%16); q=len(body); body+=T; chunks.append((k,body+bytes(-len(body)%16),[(0x30,0x90),(0x60,q)])); continue
        chunks.append((k,B.d[B.b+k:B.b+e],None))
    new={}; data=b''; loc={}; glo={}; obj={}; hashn={v:k for k,v in B.N.items()}
    for k,b,inner in chunks: new[k]=len(data); data+=b
    at=[]
    for S in kinds: at.append(len(data)); obj[len(data)]=hashn[S[4]]; [loc.__setitem__(at[-1]+a,at[-1]+z) for a,z in S[1]]; data+=S[0]+bytes(-len(S[0])%16)
    def mv(o): k=max(k for k in new if k<=o); return new[k]+o-k
    for k,b,inner in chunks:
        obj[new[k]]=B.obj[k]; e=off[off.index(k)+1]
        if inner: [loc.__setitem__(new[k]+a,new[k]+z) for a,z in inner]; continue
        for a,z in B.loc.items():
            if k<=a<e: loc[mv(a)]=mv(z)
        for a,z in B.glo.items():
            if k<=a<e: glo[mv(a)]=mv(z)
    for i,x in enumerate(L): glo[new[c]+0x90+0x50*i+0x30]=at[where[id(x[0])]]
    second=B.pack(data,loc,glo,obj)
    d=bytearray(0x30); fix={}
    if owner: fix[8]=len(d); d+=struct.pack('<2I2i',owner[0]&0xffffffff,owner[1]&0xffffffff,0,n-1)
    fix[0x18]=len(d); d+=b''.join(struct.pack('<3i',0 if owner else -1,i,0) for i in range(n)); k=1 if owner else 0; struct.pack_into('<2I',d,0x10,k,k|0x80000000); struct.pack_into('<2I',d,0x20,n,n|0x80000000); first=A.pack(bytes(d),fix,{},{0:next(iter(A.obj.values()))}); first=bytearray(first); struct.pack_into('<I',first,A.start,len(first)); return bytes(first)+second
def check(d):
    """reads a file back: every solid must be inside its place in the search tree"""
    A,B=two(d); c=next(k for k,v in B.obj.items() if 'StaticCompound' in B.N[v]); q,n=B.loc[c+0x60],B.u('I',c+0x68); m=B.u('I',c+0x38); seen={}
    def go(i,lo,hi):
        x=np.array(B.u('3B',q+6*i)); h,l=B.u('B',q+6*i+3),B.u('H',q+6*i+4); sp=hi-lo; a,b=lo+(x>>4)**2*sp/226,hi-(x&15)**2*sp/226; v=(h&127)<<16|l
        if h&128: go(i+1,a,b); go(i+2*v,a,b)
        else: seen[v]=(a,b)
    go(0,np.array(B.u('3f',c+0x70)),np.array(B.u('3f',c+0x80))); assert sorted(seen)==list(range(m)) and n==2*m-1
    for i in range(m):
        e=B.loc[c+0x30]+0x50*i; k=B.glo[e+0x30]; assert 'Mesh' in B.N[B.obj[k]]; x,y,z,w=B.u('4f',e+16); R=np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]]); lo,hi=bounds((0,0,B.u('3f',k+0x70),B.u('3f',k+0x80)),B.u('3f',e),R,B.u('3f',e+32)); assert (seen[i][0]<=lo+.05).all() and (seen[i][1]>=hi-.05).all(),(i,seen[i],lo,hi)
    assert A.u('I',0)==B.o; return m
