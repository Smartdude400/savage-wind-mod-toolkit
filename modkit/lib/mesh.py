"""Own meshes and textures as game models. Takes an existing model file as a base (its materials and shaders stay) and puts new geometry, textures and names in.
mesh = dict(p=(n,3) positions, n=(n,3) normals, t=(n,3) tangents, s=(n,) sign, uv=(n,2) with v down (uv1, uv2 ...: own places for the second, third picture, if they differ), i=(m,3) triangles, c=(n,4) optional vertex colours 0..1). All per vertex; equal vertices are merged here."""
import struct,re,numpy as np; import bntx; from linkread import M; from rlt import ptrs
def _pack(m,fmts):
    """one block of bytes per vertex buffer; fmts: list per buffer of (name, format, offset), stride"""
    n=len(m['p']); q10=lambda v:np.rint(np.clip(v,-1,1)*511).astype(np.int64)&1023; s=np.sign(np.asarray(m['s']).reshape(-1,1)); s[s==0]=1; out=[]
    for attrs,stride in fmts:
        b=np.zeros((n,stride),np.uint8)
        for nm,f,o in attrs:
            if nm=='_p0': x=np.ones((n,4)); x[:,:3]=m['p']; y=x.astype('<f2') if f==0x1505 else x[:,:3].astype('<f4')
            elif nm=='_n0': a=q10(m['n']); y=(a[:,0]|a[:,1]<<10|a[:,2]<<20).astype('<u4')[:,None]
            elif nm in('_t0','_b0','_t1','_b1'): v=m['t'] if nm[1]=='t' else np.cross(m['n'],m['t'])*s; y=np.rint(np.clip(np.c_[v,s],-1,1)*127).astype('i1')
            elif nm.startswith('_u'): v=np.asarray(m.get('uv'+nm[2:],m['uv']),float); y=np.rint(v.clip(0,1)*255).astype('u1') if f==0x901 else v.astype('<f2') if f==0x1205 else v.astype('<f4') if f==0x1705 else np.rint(v.clip(0,1)*65535).astype('<u2') if f==0x1201 else np.rint(v.clip(-1,1)*32767).astype('<i2')
            elif nm.startswith('_i'): y=np.asarray(m.get('b',np.zeros(n))).astype('u1').reshape(n,1)          # which bone each vertex hangs on (place in the model's bone list; positions count from that bone)
            elif nm.startswith('_c'): y=np.rint(np.asarray(m.get('c',np.ones((n,4)))).clip(0,1)*255).astype('u1')
            elif nm=='_w0': y=np.zeros((n,2 if f in(0x901,0x902) else 4),np.uint8); y[:,0]=255          # shapes with blended bones: all weight on the first bone
            else: raise ValueError(f'vertex data {nm} is not supported: choose another base model')
            y=np.ascontiguousarray(y).view(np.uint8).reshape(n,-1); b[:,o:o+y.shape[1]]=y
        out.append(b)
    return np.concatenate(out,1)
def base_info(d):
    """what a base model offers"""
    k=M(d).model(); return [(h['name'],h['mat'],h['tex'],sorted(h['at'])) for h in k['shapes']]
def model(d,shapes,rename):
    """d: unpacked base .bfres; shapes: for every shape of the base a list of meshes, one per detail level (the last one is repeated if there are fewer), or None to hide it; rename: {old: new} of equal length"""
    d=bytearray(d); f=M(bytes(d)); u=lambda c,o:(lambda r:r[0] if len(r)==1 else r)(struct.unpack_from('<'+c,d,o)); w=lambda c,o,*v:struct.pack_into('<'+c,d,o,*v); m=u('Q',0x28); info=u('Q',0x90); B=u('Q',info+8); vt,sh=u('Q',m+0x28),u('Q',m+0x30); r=u('I',0x18); S0=[u('QIIII',r+16+24*i) for i in range(5)]; END=S0[3][1]; ns=u('H',m+0x6a); assert len(shapes)==ns,f'the base has {ns} shapes'
    assert S0[1][1]==B; speck=dict(p=np.float32([[0,0,0],[.0001,0,0],[0,.0001,0]]),n=np.float32([[0,0,1]]*3),t=np.float32([[1,0,0]]*3),s=np.ones(3),uv=np.zeros((3,2)),i=np.array([[0,1,2]])); idx=bytearray(); info_=[]; tot=0
    allp=np.concatenate([L[0]['p'] for L in shapes if L]); 
    for k,L in enumerate(shapes):
        o=sh+112*k; v=vt+96*u('H',o+0x62); nl=u('B',o+0x67); assert 0<nl<9 and L0_ok(d,u,o,nl-1); L=[L[min(j,len(L)-1)] for j in range(nl)] if L else [speck]*nl
        A=u('Q',v+0x10); fm=[[] for _ in range(u('B',v+0x55))]; [fm[u('H',A+16*a+14)].append((f.st(u('Q',A+16*a)),u('H',A+16*a+8),u('H',A+16*a+12))) for a in range(u('B',v+0x54))]; st=[u('I',u('Q',v+0x40)+16*b) for b in range(len(fm))]; Vs=[]; base=0
        for l,me in enumerate(L):
            q=_pack(me,list(zip(fm,st))); U,inv=np.unique(q,axis=0,return_inverse=True); tr=inv.reshape(-1)[np.asarray(me['i']).reshape(-1)]; first=np.full(len(U),len(tr)); np.minimum.at(first,tr,np.arange(len(tr))); od=np.argsort(first); rk=np.empty_like(od); rk[od]=np.arange(len(od)); U=U[od]; tr=rk[tr]; assert len(U)<65536,'more than 65535 vertices in one shape: split it'
            Vs.append(U); z=u('Q',o+0x20)+l*56; idx+=bytes(-len(idx)%8); assert u('I',z+0x28) in(1,2); w('I',z+0x28,1); w('I',z+0x20,len(idx)); w('I',z+0x2c,len(tr)); w('I',z+0x30,base); w('2I',u('Q',z),0,len(tr)); w('H',z+0x34,1);          # one piece instead of many (rooms are cut into pieces that can be left out one by one)
            w('I',u('Q',z+0x18),len(tr)*2); idx+=tr.astype('<u2').tobytes(); base+=len(U); P=np.asarray(me['p'],float); c,e=(P.min(0)+P.max(0))/2,(P.max(0)-P.min(0))/2
            for j in range(2): w('6f',u('Q',o+0x40)+(l*2+j)*24,*map(float,c),*map(float,e))
            w('f',u('Q',o+0x48)+l*4,float(np.linalg.norm(P-c,axis=1).max()))
        V=np.concatenate(Vs); info_.append((v,V,st)); tot+=len(V)
    idx+=bytes(-len(idx)%16); vb=bytearray()
    for v,V,st in info_:
        vb+=bytes(-len(vb)%8); w('i',v+0x50,len(idx)+len(vb)); w('I',v+0x58,len(V)); c=0
        for j,s in enumerate(st): vb+=bytes(-len(vb)%8); w('I',u('Q',v+0x38)+j*16,len(V)*s); vb+=V[:,c:c+s].tobytes(); c+=s
    w('I',m+0x70,tot); buf=bytes(idx)+bytes(vb); buf+=bytes(-len(buf)%0x1000); D=len(buf)-(END-B); w('I',info+4,len(buf))
    for s,p in ptrs(d,r):
        if u('Q',p)>=END: w('Q',p,u('Q',p)+D)
    w('II',r+16+24+8,B,len(idx)); w('II',r+16+48+8,B+len(idx),len(buf)-len(idx)); w('I',r+16+72+8,S0[3][1]+D); w('I',r+16+96+8,S0[4][1]+D)
    sb=bytes(d).index(b'_STR'); assert u('I',sb+8)==r-sb; w('I',sb+8,r+D-sb); w('I',r+4,r+D); w('I',0x18,r+D); w('I',0x1c,u('I',0x1c)+D); return renamed(bytes(d[:B])+buf+bytes(d[END:]),rename)
def bones(d,new,like=None):
    """moves or re-parents bones of a model file. new: {bone number: dict(parent=number, at=(x,y,z))}; their turn becomes zero. like: copy the flags of this bone (one that may turn), so that the bone can be turned while playing"""
    d=bytearray(d); u=lambda c,o:struct.unpack_from('<'+c,d,o)[0]; k=u('Q',u('Q',0x28)+0x20); bp=u('Q',k+0x18)
    for i,b in new.items():
        q=bp+0x50*i; assert b['parent']<i; struct.pack_into('<h',d,q+0x1a,b['parent']); struct.pack_into('<10f',d,q+0x28,1,1,1,0,0,0,1,*b['at'])
        if like is not None: struct.pack_into('<I',d,q+0x24,u('I',bp+0x50*like+0x24))
    return bytes(d)
def params(d,new):
    """changes values of a model's materials. new: {material: {value: [numbers]}}; for ancient things 'const_color0' is the colour of the glow (red, green, blue, 1; up to about 20). new={} returns all values"""
    d=bytearray(d); f=M(bytes(d)); u=f.u; mo=u('Q',0x28); R={}
    for j in range(u('H',mo+0x6c)):
        o=u('Q',mo+0x40)+184*j; mt=f.st(u('Q',o+0x10)); p,src=u('Q',o+0x58),u('Q',o+0x68); R[mt]={}
        for i in range(u('H',o+0xaa)):
            q=p+0x20*i; k=f.st(u('Q',q+8)); a=src+u('H',q+0x12); n=u('B',q+0x11)//4; R[mt][k]=list(struct.unpack_from(f'<{n}f',d,a))
            if k in new.get(mt,{}): v=new[mt][k]; assert len(v)==n,(k,n); struct.pack_into(f'<{n}f',d,a,*v)
        assert not set(new.get(mt,{}))-set(R[mt]),(new[mt],list(R[mt]))
    return bytes(d) if new else R
def L0_ok(d,u,o,h):
    """is there a detail level h? (index buffer pointers of a shape follow each other)"""
    z=u('Q',o+0x20)+h*56; return z+56<=len(d) and 0<u('Q',z)<len(d) and u('I',z+0x24)==3 and u('I',z+0x28) in(0,1,2) and 0<u('I',z+0x2c)<10**7 and u('H',z+0x34)<4096 and h<(u('B',o+0x64) or 1)+8
def renamed(b,rename):
    for a,c in rename.items(): assert len(a)==len(c),(a,c); b=b.replace(a.encode(),c.encode())
    dicts(b); return b
def dicts(b):
    """every name table in the file must still find its names"""
    p=-1; X=b.find(b'BNTX')
    while (p:=b.find(b'_DIC',p+1))>=0:
        z=X if 0<=X<p else 0                       # inside a picture block, places count from its start
        n=struct.unpack_from('<I',b,p+4)[0]; T=[struct.unpack_from('<iHHQ',b,p+8+16*i) for i in range(n+1)]
        for i in range(1,n+1):
            q=T[i][3]+z; q=q if q+2<len(b) else None
            if q is None: return
            L=struct.unpack_from('<H',b,q)[0]; s=b[q+2:q+2+L]; v=int.from_bytes(s,'big'); a=-1; x=T[0][1]
            while T[x][0]>a: a=T[x][0]; x=T[x][1+((v>>a)&1)]
            if x!=i: raise ValueError(f'after renaming, the game would not find {s.decode("latin1")!r}: try a name with another ending')
def textures(src,new,rename):
    """src: unpacked base .Tex.bfres; new: {texture name in the base: picture (h, w, channels) 0..255}; sizes are free, best powers of two"""
    B=src.index(b'BNTX'); T=bntx.read(src,B); b=bytearray(src[B:B+struct.unpack_from('<I',src,B+0x1c)[0]]); rl=struct.unpack_from('<I',b,0x18)[0]; rt=bytearray(b[rl:]); H=min(t['off'][0] for t in T.values())-B; hd=b[:H]; data=bytearray(); assert not set(new)-set(T),(set(new)-set(T),list(T))
    def half(a): h,wd=a.shape[:2]; a=a[:h//2*2 or 1,:wd//2*2 or 1]; a=a if h<2 else (a[::2]+a[1::2])/2; return a if wd<2 else (a[:,::2]+a[:,1::2])/2
    for n,t in T.items():
        data+=bytes(-len(data)%512); st=len(data); h=t['brti']-B+16
        if n in new:
            im=np.asarray(new[n],float); im=im[...,None] if im.ndim==2 else im; mm=max(1,min(t['mips'],int(np.log2(max(im.shape[:2])))+1)); t2={**t,'w':im.shape[1],'h':im.shape[0]}; rows=im.shape[0]//4; bh=0
            while bh<4 and rows>8<<bh: bh+=1
            t2['bh']=bh; offs=[]; cur=0; ch=[]; bp=bntx.BPB[t['fmt']>>8]
            for i,(bw,bhh,bb) in enumerate(bntx.mips(t2)):
                sz=((bw*bp+63)//64)*512*(1<<bb)*(-(-bhh//(8<<bb))); a=np.zeros(sz,np.uint8); e=im
                if 'Nrm' in n and im.shape[2]>=3: nn=im[...,:3]/127.5-1; e=(nn/np.linalg.norm(nn,axis=2,keepdims=True).clip(1e-6)+1)*127.5
                bntx.sw(bntx.encode(e,t['fmt']),t2,i,a); offs.append(cur); cur+=sz; ch.append(a.tobytes()); im=half(im)
            data+=b''.join(ch); struct.pack_into('<ii',hd,h+0x14,t2['w'],t2['h']); struct.pack_into('<i',hd,h+0x24,bh); struct.pack_into('<I',hd,h+0x40,cur)
        else: offs=[x-t['off'][0] for x in t['off']]; data+=src[t['off'][0]:t['off'][0]+t['size']]
        q=struct.unpack_from('<Q',hd,h+0x60)[0]; struct.pack_into(f'<{len(offs)}Q',hd,q,*[H+st+x for x in offs])
    data+=bytes(-len(data)%0x1000); struct.pack_into('<Q',hd,H-8,len(data)+16); nb=hd+data; nr=len(nb); struct.pack_into('<I',rt,4,nr); struct.pack_into('<II',rt,16+24+8,H-16,len(data)+16); nb+=rt; struct.pack_into('<II',nb,0x18,nr,len(nb))
    f=bytearray(src[:B]); r=struct.unpack_from('<I',src,0x18)[0]; tail=bytearray(src[r:]); f+=nb; f+=bytes(-len(f)%0x1000)
    for p in range(0,B-16,8):                                      # the length of the picture block, kept in the outer file
        if struct.unpack_from('<Q',f,p)[0]==B and struct.unpack_from('<Q',src,p+8)[0]==struct.unpack_from('<I',src,B+0x1c)[0]: struct.pack_into('<Q',f,p+8,len(nb))
    struct.pack_into('<I',tail,4,len(f)); struct.pack_into('<II',tail,16+4*24+8,B,len(f)-B); sb=bytes(f).index(b'_STR'); struct.pack_into('<I',f,sb+8,len(f)-sb); struct.pack_into('<I',f,0x18,len(f)); struct.pack_into('<I',f,0x1c,len(f)+len(tail)); return renamed(bytes(f+tail),rename)
