"""Writers: Yaz0 (stored), SARC, BYML, MSBT, RSTB."""
import struct,zlib
C=lambda s:zlib.crc32(s.encode())&0xffffffff
def yaz0(d,align=0):
    d=bytes(d); o=[b'Yaz0'+struct.pack('>III',len(d),align,0)]
    for i in range(0,len(d),8): o.append(b'\xff'); o.append(d[i:i+8])
    return b''.join(o)
def sarc_w(files,align):
    def h(s):
        r=0
        for c in s.encode(): r=(r*0x65+(c-256 if c>127 else c))&0xffffffff
        return r
    it=sorted((h(k),k,v) for k,v in files.items()); names=b''; nodes=b''; data=bytearray()
    for hh,k,v in it:
        data+=bytes(-len(data)%align); nodes+=struct.pack('<IIII',hh,0x01000000|len(names)//4,len(data),len(data)+len(v)); data+=v; n=k.encode()+b'\0'; names+=n+bytes(-len(n)%4)
    head=0x20+len(nodes)+8+len(names); base=head+(-head%max(align,0x100))
    return b'SARC'+struct.pack('<HHIIHH',0x14,0xfeff,base+len(data),base,0x100,0)+b'SFAT'+struct.pack('<HHI',12,len(it),0x65)+nodes+b'SFNT'+struct.pack('<HH',8,0)+names+bytes(base-head)+bytes(data)
def byml_w(root,ver=2):
    K,S=set(),set()
    def col(v):
        if isinstance(v,dict): K.update(v); [col(x) for x in v.values()]
        elif isinstance(v,list): [col(x) for x in v]
        elif isinstance(v,str): S.add(v)
    col(root); ks,ss=sorted(K,key=str.encode),sorted(S,key=str.encode); ki={k:i for i,k in enumerate(ks)}; si={k:i for i,k in enumerate(ss)}
    out=bytearray(16)
    def table(l):
        o=len(out); p=4+4*(len(l)+1); of=[]; blob=b''
        for s in l: of.append(p+len(blob)); blob+=s.encode()+b'\0'
        of.append(p+len(blob)); out.extend(struct.pack('<I',0xc2|len(l)<<8)+struct.pack(f'<{len(of)}I',*of)+blob); out.extend(bytes(-len(out)%4)); return o
    ko=table(ks); so=table(ss) if ss else 0; seen={}
    def enc(v):
        if isinstance(v,bool): return 0xd0,int(v)
        if isinstance(v,int): return 0xd1,v&0xffffffff
        if isinstance(v,float): return 0xd2,struct.unpack('<I',struct.pack('<f',v))[0]
        if isinstance(v,str): return 0xa0,si[v]
        if v is None: return 0xff,0
        if isinstance(v,tuple) and v[0]=='u32': return 0xd3,v[1]
        if isinstance(v,(dict,list)): return (0xc1 if isinstance(v,dict) else 0xc0),node(v)
        raise ValueError(v)
    def node(v):
        if isinstance(v,dict): b=struct.pack('<I',0xc1|len(v)<<8)+b''.join(struct.pack('<II',ki[k]|t<<24,x) for k in sorted(v,key=str.encode) for t,x in [enc(v[k])])
        else:
            e=[enc(x) for x in v]; t=bytes(a for a,_ in e); b=struct.pack('<I',0xc0|len(v)<<8)+t+bytes(-len(t)%4)+b''.join(struct.pack('<I',x) for _,x in e)
        if b in seen: return seen[b]
        o=len(out); out.extend(b); seen[b]=o; return o
    ro=node(root); out[:16]=b'YB'+struct.pack('<HIII',ver,ko,so,ro); return bytes(out)
def msbt_add(d,new):
    """append label/text pairs"""
    secs=[]; p=0x20
    while p+16<=len(d):
        t=d[p:p+4]; n=struct.unpack_from('<I',d,p+4)[0]; secs.append([t,d[p+16:p+16+n]]); p=(p+16+n+15)&~15
    s={t:b for t,b in secs}; b=s[b'LBL1']; ng=struct.unpack_from('<I',b,0)[0]; G=[[] for _ in range(ng)]
    for g in range(ng):
        c,o=struct.unpack_from('<II',b,4+g*8)
        for _ in range(c): l=b[o]; G[g].append((b[o+1:o+1+l],struct.unpack_from('<I',b,o+1+l)[0])); o+=l+5
    t=s[b'TXT2']; c=struct.unpack_from('<I',t,0)[0]; of=list(struct.unpack_from(f'<{c}I',t,4))+[len(t)]; X=[t[of[i]:of[i+1]] for i in range(c)]
    a=s.get(b'ATR1')
    for k,v in new.items():
        h=0
        for ch in k.encode(): h=(h*0x492+ch)&0xffffffff
        assert all(l!=k.encode() for g in G for l,_ in g); G[h%ng].append((k.encode(),len(X))); X.append((v+'\0').encode('utf-16le'))
        if a is not None: n,z=struct.unpack_from('<II',a,0); a=struct.pack('<II',n+1,z)+a[8:8+n*z]+a[8+(n-1)*z:8+n*z]+a[8+n*z:]
    lb=b''; hd=struct.pack('<I',ng)
    for g in G: hd+=struct.pack('<II',len(g),4+ng*8+len(lb)); lb+=b''.join(bytes([len(l)])+l+struct.pack('<I',i) for l,i in g)
    tx=struct.pack('<I',len(X)); q=4+4*len(X)
    for x in X: tx+=struct.pack('<I',q); q+=len(x)
    s[b'LBL1']=hd+lb; s[b'TXT2']=tx+b''.join(X)
    if a is not None: s[b'ATR1']=a
    o=bytearray(d[:0x20])
    for t,_ in secs: o+=t+struct.pack('<I',len(s[t]))+bytes(8)+s[t]; o+=b'\xab'*(-len(o)%16)
    struct.pack_into('<I',o,0x12,len(o)); return bytes(o)

def msbt_set(d,new):
    """replace the text of labels that exist"""
    secs=[]; p=0x20
    while p+16<=len(d):
        t=d[p:p+4]; n=struct.unpack_from('<I',d,p+4)[0]; secs.append([t,d[p+16:p+16+n]]); p=(p+16+n+15)&~15
    s=dict(map(tuple,secs)); b=s[b'LBL1']; L={}
    for g in range(struct.unpack_from('<I',b,0)[0]):
        c,o=struct.unpack_from('<II',b,4+g*8)
        for _ in range(c): l=b[o]; L[b[o+1:o+1+l].decode()]=struct.unpack_from('<I',b,o+1+l)[0]; o+=l+5
    t=s[b'TXT2']; c=struct.unpack_from('<I',t,0)[0]; of=list(struct.unpack_from(f'<{c}I',t,4))+[len(t)]; X=[t[of[i]:of[i+1]] for i in range(c)]
    for k,v in new.items(): X[L[k]]=(v+'\0').encode('utf-16le')
    tx=struct.pack('<I',c); q=4+4*c
    for x in X: tx+=struct.pack('<I',q); q+=len(x)
    s[b'TXT2']=tx+b''.join(X); o=bytearray(d[:0x20])
    for t,_ in secs: o+=t+struct.pack('<I',len(s[t]))+bytes(8)+s[t]; o+=b'\xab'*(-len(o)%16)
    struct.pack_into('<I',o,0x12,len(o)); return bytes(o)
