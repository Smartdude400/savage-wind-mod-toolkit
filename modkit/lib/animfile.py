"""Writes a motion file (skeletal animations only) from scratch."""
import struct,numpy as np
def res_dict(keys):
    """the file format's name lookup tree; returns [(refbit,left,right)] with the root first"""
    B=[k.encode() for k in keys]; val=[int.from_bytes(b,'big') for b in B]
    bit=lambda v,i:(v>>i)&1
    N=[dict(ref=-1,c=[0,0],v=0)]
    def low(x): return (x&-x).bit_length()-1
    for v in val:
        # walk to the closest existing entry
        p=0; n=N[0]['c'][0]; pr=-1
        while N[n]['ref']>pr: pr=N[n]['ref']; p,n=n,N[n]['c'][bit(v,pr)]
        w=N[n]['v'] if n else 0; d=low(v^w) if v!=w else None
        if d is None: raise ValueError('duplicate name')
        # insert at the place where its test bit belongs
        p=0; side=0; n=N[0]['c'][0]; pr=-1
        while N[n]['ref']>pr and N[n]['ref']<d: pr=N[n]['ref']; p=n; side=bit(v,pr); n=N[n]['c'][side]
        me=len(N); c=[0,0]; c[bit(v,d)]=me; c[1-bit(v,d)]=n; N.append(dict(ref=d,c=c,v=v)); N[p]['c'][side]=me
    return [(x['ref'],x['c'][0],x['c'][1]) for x in N]
def find(keys,tab,k):
    v=int.from_bytes(k.encode(),'big'); p=-1; n=tab[0][1]
    while tab[n][0]>p: p=tab[n][0]; n=tab[n][1+((v>>p)&1)]
    return n-1
def simplify(y,tol):
    """fewest keys so that straight lines stay within tol"""
    n=len(y); K=[0]; i=0
    while i<n-1:
        j=i+1
        while j+1<n and np.abs(np.interp(np.arange(i,j+2),[i,j+1],[y[i],y[j+1]])-y[i:j+2]).max()<=tol: j+=1
        K.append(j); i=j
    return K
def write(name,clips):
    """clips: [(name, flags, frames, [(bone, has_data, {s,r,t: arrays (frames+1, 3 or 4)})])]"""
    d=bytearray(0xd0); P=[]; S={}; fix=[]; pad=lambda a:d.extend(bytes(-len(d)%a))
    def ptr(o,t): struct.pack_into('<Q',d,o,t); P.append(o)
    def sptr(o,s): fix.append((o,s))
    d[:0x18]=bytes.fromhex('465245532020202003000500fffe0300')+struct.pack('<IHH',0,0,0xd0); sptr(0x20,name); arr=len(d); d+=bytes(0x60*len(clips)); ptr(0x38,arr)
    def rdict(keys):
        pad(8); o=len(d); T=res_dict(keys); d.extend(struct.pack('<II',0,len(keys)))
        for i,(r,a,b) in enumerate(T): q=len(d); d.extend(struct.pack('<iHHQ',r,a,b,0)); sptr(q+8,keys[i-1] if i else '')
        return o
    ptr(0x40,rdict([c[0] for c in clips])); struct.pack_into('<H',d,0xbe,len(clips))
    for ci,(cn,flags,F,bones) in enumerate(clips):
        o=arr+0x60*ci; struct.pack_into('<4sIQ',d,o,b'FSKA',0x60,0x60); sptr(o+0x10,cn); sptr(o+0x18,''); pad(8); b0=len(d); d.extend(b'\xff\xff'*len(bones)); pad(8); ptr(o+0x28,b0); q0=len(d); d.extend(bytes(0x28*len(bones))); ptr(o+0x30,q0); nc=0
        ptr(o+0x38,len(d)); baked=0
        for bi,(bn,has,T) in enumerate(bones):
            q=q0+0x28*bi; sptr(q,bn)
            if not has: struct.pack_into('<IBBBBi',d,q+0x18,0x00800000,0,0,0,0,nc); continue
            fl=0x03800000; base=b''; cv=[]
            for k,bit,cb,tg,m in(('s',3,6,4,3),('r',4,9,32,3),('t',5,13,16,3)):
                if k not in T: continue
                y=T[k]; fl|=1<<bit; base+=struct.pack(f'<{y.shape[1]}f',*y[0])
                for c in range(m):
                    if np.ptp(y[:,c])>1e-5: fl|=1<<(cb+c); cv.append((tg+4*c,y[:,c]))
            if cv:
                pad(8); c0=len(d); d.extend(bytes(0x30*len(cv))); ptr(q+8,c0)
            pad(8); ptr(q+0x10,len(d)); d.extend(base)
            struct.pack_into('<IBBBBi',d,q+0x18,fl,3 if 's' in T else 0,(3 if 's' in T else 0)+(3 if 'r' in T else 0),len(cv),(3 if 's' in T else 0)+(4 if 'r' in T else 0),nc); nc+=len(cv)
            for j,(tg,y) in enumerate(cv):
                c=c0+0x30*j; K=simplify(y,.0015 if tg>=32 else .0004); pad(8); ptr(c,len(d))
                if F<256: d.extend(bytes(K)); ft=2
                else: d.extend(struct.pack(f'<{len(K)}h',*[k*32 for k in K])); ft=1
                pad(8); ptr(c+8,len(d))
                for a,k in enumerate(K): d.extend(struct.pack('<4f',y[k],(y[K[a+1]]-y[k]) if a+1<len(K) else 0,0,0))
                struct.pack_into('<HHIfffff',d,c+0x10,ft,len(K),tg,K[0],K[-1],1.,0.,y[K[-1]]-y[K[0]])
        struct.pack_into('<IiIIHHHH',d,o+0x48,flags,F,nc,len(bones)*0x28,len(bones),0,0,0)
    pad(0x10); sb=len(d); d.extend(b'_STR'+bytes(12)); names=sorted({s for _,s in fix}-{''}); d.extend(struct.pack('<I',len(names))); d.extend(bytes(4)); S['']=sb+0x14
    for s in names: S[s]=len(d); b=s.encode(); d.extend(struct.pack('<H',len(b))+b+b'\0'); pad(2)
    for o,s in fix: ptr(o,S[s])
    ptr(0xb0,sb+0x14); end=len(d); struct.pack_into('<I',d,0xb8,end-sb-0x14); pad(8); r=len(d); struct.pack_into('<I',d,sb+8,r-sb); struct.pack_into('<II',d,0x10,S[name]+2,struct.unpack_from('<I',d,0x14)[0]); P=sorted(P)
    d.extend(b'_RLT'+struct.pack('<III',r,5,0)); d.extend(struct.pack('<QIIII',0,0,end,0,len(P))); [d.extend(struct.pack('<QIIII',0,end,0,len(P),0)) for _ in range(4)]
    for p in P: d.extend(struct.pack('<IHBB',p,1,1,0))
    struct.pack_into('<II',d,0x18,r,len(d)); return bytes(d)
if __name__=='__main__':
    import sys; sys.path.insert(0,'.'); from linkread import M
    # name tree against the game's own files
    ok=0
    for f in('raw/pa.bfres','raw/x.bfres'):
        try: m=M(open(f,'rb').read())
        except FileNotFoundError: continue
        o=m.u('Q',0x40); n=m.u('I',o+4); T=[struct.unpack_from('<iHH',m.d,o+8+16*i) for i in range(n+1)]; K=[m.st(m.u('Q',o+16+16*i)) for i in range(1,n+1)]
        print(f,n,'lookups in the original tree',sum(find(K,T,k)==i for i,k in enumerate(K)),'my tree identical',res_dict(K)==T,'my lookups',sum(find(K,res_dict(K),k)==i for i,k in enumerate(K)))
