"""New ground for Hyrule: writes height, ground paint, grass, water, the list of tiles (MainField.tscb) and what Link stands on (TeraMeshRigidBody, Havok).
body(i,j,H,mat)      the solid ground of one 250 m square; i,j from the north-west corner (-5000,-4000); H 257 x 257 heights in metres, mat 256 x 256 ground paint numbers
Tiles(mods)          .put(level,i,j,hght=,mate=,grass=,water=)  .write(mod) -> what the size table must know
read(bytes)          takes a solid ground file apart (corners, faces, kinds)"""
import struct,functools,numpy as np; from paths import *; from fast import dec,enc; from nx import sarc; from wr import sarc_w; import rooms,terrain
# what each ground paint number feels and sounds like (most common pairing in 67 of the game's own squares)
KIND={0:6,3:2,5:0x81,6:0xd,7:3,8:0x16,9:0x42,10:0x81,11:0xc6,14:0x106,15:2,16:0x46,17:2,18:2,19:2,20:0x42,21:2,23:0x81,24:0x41,25:1,26:6,27:2,28:0x81,29:2,32:6,33:2,34:2,35:1,36:0x16,37:0x81,38:0x81,39:0x106,40:0x106,41:0x46,42:0x46,43:0x81,45:1,46:0x42,49:0x49,50:2,51:2,52:6,54:0x49,55:2,56:2,58:0x46,59:0xd,60:2,61:0x42,62:0x82,63:3,65:0x49,66:2,67:0x46,68:2,69:0x46,70:2,71:3,72:2,73:0x42,74:2,75:0xc2,77:0x46,78:0x82,79:3,80:6,81:3,82:7,83:0x82,84:2,85:0x106,87:2}
B=ROMFS/'Physics/TeraMeshRigidBody/MainField'; M=0x330
def rtin(H,err=.04,edge=True):
    """triangles over a square grid of 2^n+1 points, few where it is smooth; no gaps. edge: the border keeps every point, so neighbours fit"""
    n=len(H)-1; E=np.zeros((n+1,n+1)); tri=2*n*n-2; last=tri-n*n
    def corners(i):
        k=i+2; ax=ay=bx=by=cx=cy=0
        if k&1: bx=by=cx=n
        else: ax=ay=cy=n
        k>>=1
        while k>1:
            mx,my=ax+bx>>1,ay+by>>1
            if k&1: bx,by,ax,ay=ax,ay,cx,cy
            else: ax,ay,bx,by=bx,by,cx,cy
            cx,cy=mx,my; k>>=1
        return ax,ay,bx,by,cx,cy
    K=np.array([corners(i) for i in range(tri)]) if n not in _K else _K[n]; _K[n]=K
    # all triangles of one size at once, small ones first
    sizes=[]; a=tri
    while a>0: b=(a+2)//2-2; sizes.append((b,a)); a=b
    Hh=H.astype(float)
    for lo,hi in sizes:
        ax,ay,bx,by,cx,cy=K[lo:hi].T; mx,my=ax+bx>>1,ay+by>>1; e=abs((Hh[ay,ax]+Hh[by,bx])/2-Hh[my,mx])
        if edge: e=np.where(((mx==0)|(mx==n)|(my==0)|(my==n)),1e9,e)
        if lo<last: l1,l2=(ax+cx>>1,ay+cy>>1),(bx+cx>>1,by+cy>>1); e=np.maximum(e,np.maximum(E[l1[1],l1[0]],E[l2[1],l2[0]]))
        np.maximum.at(E,(my,mx),e)
    out=[]; st=[(0,0,n,n,n,0),(n,n,0,0,0,n)]
    while st:
        ax,ay,bx,by,cx,cy=st.pop(); mx,my=ax+bx>>1,ay+by>>1
        if abs(ax-cx)+abs(ay-cy)>1 and E[my,mx]>err: st+=[(cx,cy,ax,ay,mx,my),(bx,by,cx,cy,mx,my)]
        else: out.append((ay*(n+1)+ax,by*(n+1)+bx,cy*(n+1)+cx))
    return np.array(out)
_K={}
def _pack(mn,mx,a,b):
    """a box inside another, half a byte for each side; gives the bytes and the box the game will read"""
    sp=np.maximum(b-a,1e-9); h=np.floor(np.sqrt(np.maximum(mn-a,0)*226/sp)-1e-4).clip(0,15).astype(int); l=np.floor(np.sqrt(np.maximum(b-mx,0)*226/sp)-1e-4).clip(0,15).astype(int); return bytes((h<<4|l).tolist()),a+h*h*sp/226,b-l*l*sp/226
def _tree(lo,hi,D0,D1,leaf,node):
    """search tree, the left branch follows its knot. leaf(number), node(how far to the right branch); returns bytes and where each leaf sits"""
    out=[]; at={}
    def go(ids,a,b):
        x,a2,b2=_pack(lo[ids].min(0),hi[ids].max(0),a,b); i=len(out); out.append(None)
        if len(ids)==1: out[i]=x+leaf(int(ids[0])); at[int(ids[0])]=i; return
        c=(lo[ids]+hi[ids])/2; k=int(np.ptp(c,axis=0).argmax()); o=ids[np.argsort(c[:,k],kind='stable')]; m=len(o)//2; go(o[:m],a2,b2); out[i]=x+node(len(out)-i); go(o[m:],a2,b2)
    go(np.arange(len(lo)),D0,D1); return b''.join(out),at
def mesh(V,F,kind,like):
    """a Havok file like the game's own one 'like' (bytes of a .hktmrb) with these corners (local metres), faces and a kind number per face"""
    H=rooms.two(like)[0]; V=np.asarray(V,float); n=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); F=np.where(n[:,1:2]<0,F[:,[0,2,1]],F); D0,D1=V.min(0),V.max(0); D1=np.maximum(D1,D0+.01); C=V[F].mean(1); G=[]
    def cut(ids):
        if len(ids)<=110 and len(np.unique(F[ids]))<=250: G.append(ids); return
        k=int(np.ptp(C[ids][:,[0,2]],axis=0).argmax())*2; o=ids[np.argsort(C[ids,k],kind='stable')]; m=len(o)//2; cut(o[:m]); cut(o[m:])
    cut(np.arange(len(F))); pal=sorted(set(int(k) for k in kind)); assert len(V)<65536 and len(pal)<256 and len(G)<32768
    q=(V-D0)/(D1-D0); sv=[int(round(x*0x1fffff))|int(round(y*0x1fffff))<<21|int(round(z*0x3fffff))<<42 for x,y,z in q]
    prims=[]; idx=[]; runs=[]; sec=[]; nodes=[]; lo=[]; hi=[]
    for g in G:
        g=g[np.argsort(kind[g],kind='stable')]; u,inv=np.unique(F[g],return_inverse=True); inv=inv.reshape(-1,3); p=V[F[g]]; a,b=p.min(1)-.01,p.max(1)+.01; d0,d1=a.min(0),b.max(0); t,_=_tree(a,b,d0,d1,lambda i:bytes([i<<1]),lambda r:bytes([r|1])); r0=len(runs); s=0
        for i in range(1,len(g)+1):
            if i==len(g) or kind[g[i]]!=kind[g[s]]: runs.append(struct.pack('<I2BH',0x3DEF0000|pal.index(int(kind[g[s]]))<<8,s,i-s,0)); s=i
        sec.append((d0,d1,len(idx),len(u),len(prims),len(g),r0,len(runs)-r0)); nodes.append(t); lo.append(d0); hi.append(d1); idx+=u.tolist(); prims+=[bytes((x,y,z,z)) for x,y,z in inv.tolist()]
    lo,hi=np.array(lo),np.array(hi); T0,T1=lo.min(0),hi.max(0); top,at=_tree(lo,hi,T0,T1,lambda i:bytes([i>>8,i&255]),lambda r:bytes([0x80|(r//2)>>8,(r//2)&255]))
    # shared corners are measured in the box of the whole mesh: use the wider box for both
    q=(V-T0)/(T1-T0); sv=b''.join(struct.pack('<Q',int(round(x*0x1fffff))|int(round(y*0x1fffff))<<21|int(round(z*0x3fffff))<<42) for x,y,z in q)
    data=bytearray(H.d[H.b:H.b+0x430]); loc={a:b for a,b in H.loc.items() if a<0x330}; name=H.loc[0x100]; assert name==0x320
    def arr(o,b,count,size=None):
        while len(data)%16: data.append(0)
        k=len(data); data.extend(b); struct.pack_into('<2I',data,M+o+8,count,count|0x80000000)
        if count: loc[M+o]=k
        return k
    f0=struct.pack('<I',H.u('I',H.loc[M+0x30])); arr(0x30,f0,1); arr(0x40,b''.join(struct.pack('<I',0x80000000|p) for p in pal),len(pal)); arr(0x60,top,len(top)//5); S=arr(0xa0,bytes(0x60*len(sec)),len(sec))
    for i,(x,t) in enumerate(zip(sec,nodes)):
        while len(data)%16: data.append(0)
        d0,d1,i0,ni,p0,np_,r0,nr=x; o=S+0x60*i; loc[o]=len(data); data.extend(t); e=(d1-d0)/np.array([2047,2047,1023]); struct.pack_into('<Q2I8f6f4I2BH4B',data,o,0,len(t)//4,len(t)//4|0x80000000,*d0,0,*d1,0,*d0,*e,0,i0<<8,p0<<8|np_,r0<<8|nr,0,ni,at[i],0,0,0,0)
    arr(0xb0,b''.join(prims),len(prims)); arr(0xc0,struct.pack(f'<{len(idx)}H',*idx),len(idx)); arr(0xd0,b'',0); arr(0xe0,sv,len(V)); arr(0xf0,b''.join(runs),len(runs))
    struct.pack_into('<8f',data,M+0x70,*T0,0,*T1,0); last=(len(sec)-1)<<8|(sec[-1][5]-1)<<1; top_=max((i<<8|(s[5]-1)<<1) for i,s in enumerate(sec)); struct.pack_into('<3I',data,M+0x90,len(prims),int(top_).bit_length(),top_); struct.pack_into('<f',data,0x260,float(np.linalg.norm(np.maximum(abs(T0),abs(T1)))))
    glo=dict(H.glo); w=H.pack(bytes(data),loc,glo,H.obj); return _fix(w,len(like)-H.start-0)
def _fix(w,_): return w
def body(i,j,H,mat,err=.04):
    """the solid ground of a 250 m square; returns (file name, bytes)"""
    H=np.asarray(H,float); assert H.shape==(257,257); F=rtin(H,err); u,inv=np.unique(F,return_inverse=True); F=inv.reshape(-1,3); y,x=u//257,u%257; V=np.stack([x*250/256,H[y,x],y*250/256],-1); c=V[F].mean(1); m=np.asarray(mat); k=np.array([KIND.get(int(v),2) for v in m[(c[:,2]*len(m)/250).astype(int).clip(0,len(m)-1),(c[:,0]*len(m)/250).astype(int).clip(0,len(m)-1)]])
    return f'Physics/TeraMeshRigidBody/MainField/{i}-{j}.shktmrb',mesh(V,F,k,dec((B/f'{i}-{j}.shktmrb').read_bytes()))
def read(d):
    H=rooms.two(d)[0]; n=lambda o:H.u('I',M+o); arr=lambda o:H.loc.get(M+o); dom=(np.array(H.u('3f',M+0x70)),np.array(H.u('3f',M+0x80)))
    sh=np.array([H.u('Q',arr(0xe0)+8*i) for i in range(n(0xe8))],dtype=np.uint64) if n(0xe8) else np.zeros(0,np.uint64); shv=np.stack([(sh&np.uint64(0x1fffff)).astype(float)/0x1fffff,(sh>>np.uint64(21)&np.uint64(0x1fffff)).astype(float)/0x1fffff,(sh>>np.uint64(42)).astype(float)/0x3fffff],-1)*(dom[1]-dom[0])+dom[0]
    idx=[H.u('H',arr(0xc0)+2*i) for i in range(n(0xc8))]; pk=[H.u('I',arr(0xd0)+4*i) for i in range(n(0xd8))]; pr=[H.u('4B',arr(0xb0)+4*i) for i in range(n(0xb8))]; dr=[H.u('I2BH',arr(0xf0)+8*i) for i in range(n(0xf8))]; pal=[H.u('I',arr(0x40)+4*i) for i in range(n(0x48))]; S=[]
    for s in range(n(0xa8)):
        o=arr(0xa0)+0x60*s; f=H.u('6f',o+48); a=H.u('4I',o+72); b=H.u('2BH4B',o+88); nn=H.u('I',o+8); nodes=[H.u('4B',H.loc[o]+4*i) for i in range(nn)]; v=[]
        for i in range(b[0]): p=pk[a[0]+i]; v.append([f[0]+(p&2047)*f[3],f[1]+(p>>11&2047)*f[4],f[2]+(p>>22)*f[5]])
        for i in range(b[1]): v.append(shv[idx[(a[1]>>8)+i]])
        S.append(dict(lo=np.array(H.u('3f',o+16)),hi=np.array(H.u('3f',o+32)),prims=pr[a[2]>>8:(a[2]>>8)+(a[2]&255)],runs=dr[a[3]>>8:(a[3]>>8)+(a[3]&255)],leaf=b[2],nodes=nodes,v=np.array(v)))
    return dict(H=H,lo=dom[0],hi=dom[1],pal=pal,S=S,tree=[H.u('5B',H.loc[M+0x60]+5*i) for i in range(n(0x68))],pos=H.u('3f',0x1f0),keys=H.u('3I',M+0x90))
def check(d):
    """walks the search trees like the game does; every face must lie in its box. Returns faces, highest and lowest point"""
    r=read(d); un=lambda x,a,b:(a+(np.array(x[:3])>>4)**2*(b-a)/226,b-(np.array(x[:3])&15)**2*(b-a)/226); seen={}; faces=0
    def top(i,a,b):
        x=r['tree'][i]; a,b=un(x,a,b)
        if x[3]&128: top(i+1,a,b); top(i+2*((x[3]&127)<<8|x[4]),a,b)
        else: seen[x[3]<<8|x[4]]=(i,a,b)
    top(0,r['lo'],r['hi']); assert sorted(seen)==list(range(len(r['S'])))
    for n,s in enumerate(r['S']):
        i,a,b=seen[n]; assert s['leaf']==i; assert (a<=s['lo']+2e-2).all() and (b>=s['hi']-2e-2).all(); got={}
        def sub(i,a,b):
            x=s['nodes'][i]; a,b=un(x,a,b)
            if x[3]&1: sub(i+1,a,b); sub(i+(x[3]&254),a,b)
            else: got[x[3]>>1]=(a,b)
        sub(0,s['lo'],s['hi']); assert sorted(got)==list(range(len(s['prims']))),(n,len(got),len(s['prims']))
        for q,p in enumerate(s['prims']):
            if max(p)>=len(s['v']): continue
            v=s['v'][list(p)]; a,b=got[q]; assert (a<=v.min(0)+2e-2).all() and (b>=v.max(0)-2e-2).all(),(n,q,a,b,v); faces+=1
    return faces,float(r['lo'][1]),float(r['hi'][1]),len(r['S'])
# ---------- the picture side: tiles and their list
KINDS={'hght':'hght','mate':'mate','grass':'grass.extm','water':'water.extm'}
class Tiles:
    """the game's terrain tiles with changes on top"""
    def __init__(s):
        d=(ROMFS/'Terrain/A/MainField.tscb').read_bytes(); U=lambda o:struct.unpack_from('>I',d,o)[0]; n=U(0x1c); t0=0x30+U(0x30); s.head=d[:t0]; s.L={}; s.old=d; s.new={}; s.first=t0+4*n
        for i in range(n): o=t0+4*i+U(t0+4*i); p=o+32+U(o+32); k=d[p:p+10].decode(); c=U(o+28); e=[U(o+52+16*q+4) if c==1 else U(o+56+16*q+4) for q in range(c)]; s.L[k]=(struct.unpack_from('>7f',d,o),tuple(e))
    def name(s,l,i,j): return f'5{l}{terrain._code(i,j):08X}'
    def get(s,l,i,j,kind):
        k=(s.name(l,i,j),kind); return s.new[k] if k in s.new else terrain.tile(i,j,KINDS[kind],l)
    def put(s,l,i,j,**K):
        K={a:b for a,b in K.items() if b is not None}
        for a,b in K.items(): assert len(b)=={'hght':131072,'mate':262144,'grass':16384,'water':32768}[a],(a,len(b)); s.new[s.name(l,i,j),a]=bytes(b)
        n=s.name(l,i,j); w=32/2**l; f,e=s.L.get(n,((-16+(i+.5)*w,-16+(j+.5)*w,w,0,0,1.,0.),())); e=tuple(sorted(set(e)|({0} if 'grass' in K else set())|({1} if 'water' in K else set()))) if 'grass' in K or 'water' in K else e; h=s.get(l,i,j,'hght'); h=np.frombuffer(h,'<u2')/65535; z=(f[5],f[6])
        if 'water' in K: q=np.frombuffer(K['water'],'<u2').reshape(-1,4)[:,0]/65535; z=(float(q.min()),float(q.max()))
        s.L[n]=((*f[:3],float(h.min()),float(h.max()),*z),e)
    def tscb(s):
        K=sorted(s.L); n=len(K); head=bytearray(s.head); struct.pack_into('>I',head,0x1c,n); body=b''; at=[]; names=b''; start=len(head)+4*n; fixes=[]
        for k in K:
            f,e=s.L[k]; at.append(start+len(body)); fixes.append((len(body)+32,len(names))); names+=k.encode()+b'\0\0'; x=struct.pack('>7f5I',*f,len(e),0,0,0,4 if e else 0)
            if len(e)==1: x+=struct.pack('>5I',4,3,e[0],1,0)
            if len(e)==2: x+=struct.pack('>10I',8,20,3,e[0],1,0,3,e[1],1,0)
            body+=x
        body=bytearray(body); end=start+len(body)
        for o,q in fixes: struct.pack_into('>I',body,o,end+q-(start+o))
        struct.pack_into('>I',head,0xc,end-0x10); return bytes(head)+b''.join(struct.pack('>I',a-(len(head)+4*i)) for i,a in enumerate(at))+bytes(body)+names
    def write(s,mod):
        """only the tile files that changed; four tiles share a file"""
        O=Path(mod)/'romfs/Terrain/A/MainField'; O.mkdir(parents=True,exist_ok=True); Z=[]; files={}
        for (n,kind),b in s.new.items(): files.setdefault((n[:2]+f'{int(n[2:],16)&~3:08X}',KINDS[kind]),{})[n]=b
        for (g,kind),T in files.items():
            f=terrain.T/f'{g}.{kind}.sstera'; P=sarc(dec(f.read_bytes())) if f.exists() else {}
            for n,b in T.items(): P[f'{n}.{kind}']=b
            w=sarc_w(P,0x80); (O/f.name).write_bytes(enc(w)); Z.append((f'Terrain/A/MainField/{g}.{kind}.stera',len(w)))
        t=s.tscb(); (O.parent/'MainField.tscb').write_bytes(t); Z.append(('Terrain/A/MainField.tscb',len(t))); return Z
# ---------- region maps (Pack/Bootup.pack//Ecosystem/*.sbeco): which number belongs to a place. Rows from north to south, in each row (number, metres) from west to east
class Eco:
    """Eco(bytes of a .beco); .row(z) -> numbers for every metre; .paint(inside, number): inside(x, z) for a whole row at once"""
    def __init__(s,d):
        s.magic,s.rows,s.div,s.r=struct.unpack_from('<4I',d,0); o=struct.unpack_from(f'<{s.rows}I',d,16); b=16+4*s.rows; e=[*o[1:],(len(d)-b)//2]; seen={}; s.R=[seen.setdefault((p,q),[struct.unpack_from('<2h',d,b+2*k) for k in range(p,q,2)]) for p,q in zip(o,e)]; s.step=8000/s.rows
    def row(s,z): L=s.R[min(s.rows-1,max(0,int((z+4000)/s.step)))]; u=10 if s.div==10 else 1; return np.repeat([v for v,l in L],[l*u for v,l in L])
    def paint(s,inside,number,z0=-4000,z1=4000):
        u=10 if s.div==10 else 1; x=(np.arange(10000//u)+.5)*u-5000; n=0
        for i in range(max(0,int((z0+4000)/s.step)),min(s.rows,int((z1+4000)/s.step)+1)):
            m=inside(x,(i+.5)*s.step-4000)
            if not m.any(): continue
            a=np.repeat([v for v,l in s.R[i]],[l for v,l in s.R[i]]); assert len(a)==len(x); a=np.where(m,number,a); k=np.flatnonzero(np.diff(a,prepend=a[0]-1)); s.R[i]=[(int(a[p]),int(q-p)) for p,q in zip(k,[*k[1:],len(a)])]; n+=1
        return n
    def bytes(s):
        o=[]; b=[]; at=0; seen={}
        for L in s.R:
            w=b''.join(struct.pack('<2h',*q) for q in L)
            o.append(at); b.append(w); at+=len(w)//2
        return struct.pack('<4I',s.magic,s.rows,s.div,s.r)+struct.pack(f'<{s.rows}I',*o)+b''.join(b)
