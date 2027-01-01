"""The game's program (exefs/main, version 1.9.0): search, disassembly, named places."""
import struct,json,mmap,re,warnings; warnings.filterwarnings('ignore'); import numpy as np; from paths import *
def lz4(s,n):
    o=bytearray(); p=0
    while len(o)<n:
        t=s[p]; p+=1; l=t>>4
        if l==15:
            while 1:
                b=s[p]; p+=1; l+=b
                if b!=255: break
        o+=s[p:p+l]; p+=l
        if p>=len(s): break
        k=s[p]|s[p+1]<<8; p+=2; l=(t&15)
        if l==15:
            while 1:
                b=s[p]; p+=1; l+=b
                if b!=255: break
        l+=4; q=len(o)-k; o+=o[q:q+l] if k>=l else (o[q:]*(l//k+1))[:l]
    return bytes(o)
def _img():
    p=CACHE/'main.img'
    if not p.exists():
        d=(EXEFS/'main').read_bytes(); fl=struct.unpack_from('<I',d,12)[0]; S=[struct.unpack_from('<3I',d,0x10+16*k) for k in range(3)]; cz=struct.unpack_from('<3I',d,0x60); o=bytearray(max(m+s for _,m,s in S)+0x1000)
        for k,(fo,mo,sz) in enumerate(S): o[mo:mo+sz]=lz4(d[fo:fo+cz[k]],sz) if fl>>k&1 else d[fo:fo+sz]
        p.write_bytes(o); (CACHE/'main.json').write_text(json.dumps(dict(id=d[0x40:0x60].hex(),seg=[(m,s) for _,m,s in S])))
    return p.read_bytes(),json.loads((CACHE/'main.json').read_text())
I,_m=_img(); BUILD=_m['id']; T0,TS=_m['seg'][0]; W=np.frombuffer(I,'<u4',TS//4,T0)
def _sites():
    """names of about 440 places in the game's code, from the table inside the recompiled game"""
    p=CACHE/'sites.json'
    if p.exists(): return json.loads(p.read_text())
    f=open(GAME/'extracted/swgame.dll','rb'); d=mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ); pe=struct.unpack_from('<I',d,0x3c)[0]; n=struct.unpack_from('<H',d,pe+6)[0]; os_=struct.unpack_from('<H',d,pe+20)[0]; ib=struct.unpack_from('<Q',d,pe+48)[0]; sec=[struct.unpack_from('<8sIIII',d,pe+24+os_+40*i) for i in range(n)]
    va=lambda o:next(ib+s[2]+o-s[4] for s in sec if s[4]<=o<s[4]+s[3]); off=lambda v:next((v-ib-s[2]+s[4] for s in sec if ib+s[2]<=v<ib+s[2]+s[3]),None)
    def nm(o):
        q=off(struct.unpack_from('<Q',d,o)[0])
        if q is None: return None
        s=d[q:q+60].split(b'\0')[0]; return s.decode() if s and all(32<c<127 for c in s) else None
    a=d.find(struct.pack('<Q',va(d.find(b'\0pouch_mgr\0')+1))); T={}
    while nm(a-16): a-=16
    while nm(a): T[nm(a)]=struct.unpack_from('<Q',d,a+8)[0]&0xffffffff; a+=16
    p.write_text(json.dumps(T,indent=0)); return T
SITES=_sites(); NAME={v:k for k,v in SITES.items()}
EXTRA=json.loads((KIT/'addresses.json').read_text(encoding='utf-8')) if (KIT/'addresses.json').exists() else {}
for _k,_v in EXTRA.items(): NAME.setdefault(int(_v[0],16),_k)
def _xref():
    p=CACHE/'xref.npz'
    if p.exists(): z=np.load(p); return z['pc'],z['to']
    pc=np.arange(len(W),dtype=np.int64)*4+T0; ad=(W&0x9f000000)==0x90000000; im=((W>>5&0x7ffff).astype(np.int64)<<2|(W>>29&3)); im=np.where(im>=1<<20,im-(1<<21),im); pg=(pc&~0xfff)+(im<<12); R=[]; Q=[]; ix=np.nonzero(ad)[0]
    for k in range(1,9):
        j=ix[ix+k<len(W)]; w=W[j+k]; same=(w>>5&31)==(W[j]&31); a=same&((w&0xffc00000)==0x91000000); R.append(pc[j+k][a]); Q.append(pg[j][a]+(w[a]>>10&0xfff))
        for op,sh in((0xf9400000,3),(0xb9400000,2),(0xbd400000,2),(0x39400000,0),(0xf9000000,3),(0xb9000000,2)): l=same&((w&0xffc00000)==op); R.append(pc[j+k][l]); Q.append(pg[j][l]+((w[l]>>10&0xfff).astype(np.int64)<<sh))
    r,q=np.concatenate(R),np.concatenate(Q); o=np.argsort(q,kind='stable'); np.savez(p,pc=r[o],to=q[o]); return r[o],q[o]
_x=None
def refs(a):
    """code that uses the address of a string or variable"""
    global _x; _x=_x or _xref(); i,j=np.searchsorted(_x[1],[a,a+1]); return sorted({int(v) for v in _x[0][i:j]})
def calls(a):
    """code that calls (bl) or jumps (b) to a"""
    pc=np.arange(len(W),dtype=np.int64)*4+T0; m=(W&0x7c000000)==0x14000000; im=(W&0x3ffffff).astype(np.int64); im=np.where(im>=1<<25,im-(1<<26),im); return pc[m&(pc+im*4==a)].tolist()
def strings(word):
    b=word.encode(); i=-1
    while (i:=I.find(b,i+1))>=0: s=I.rfind(b'\0',0,i)+1; e=I.index(b'\0',i); yield s,I[s:e].decode('utf-8','replace')
def word(a): return struct.unpack_from('<I',I,a)[0]
def start(a):
    """best guess of where the function around a begins"""
    k=(a-T0)//4
    for j in range(k,max(k-6000,0),-1):
        w=int(W[j]); p=int(W[j-1])
        if ((w&0xffc003ff)==0xd10003ff or (w&0xffc07fff)==0xa9807bfd or (w&0xffc003e0)==0xa98003e0 or (w&0xffe00fe0)==0xf8000fe0 or (w&0xfc4003e0)==0x6c0003e0) and (p==0xd65f03c0 or (p&0xfc000000)==0x14000000 or p in(0,0xd503201f) or (p&0xfffffc1f)==0xd61f0000): return T0+4*j
def addr(s):
    """'0xce81ac', 'ce81ac' or a name"""
    if s in SITES: return SITES[s]
    if s in EXTRA: return int(EXTRA[s][0],16)
    v=int(s,16); return v-0x7000000000 if v>=0x7000000000 else v
def dis(a,n):
    import capstone; reg={}
    for x in capstone.Cs(capstone.CS_ARCH_ARM64,capstone.CS_MODE_ARM).disasm(I[a:a+4*n],a):
        t=''; o=x.op_str
        if x.mnemonic=='adrp': r,p=o.split(', #'); reg[r]=int(p,16)
        elif '#' in o and x.mnemonic.startswith(('add','ldr','str')):
            m=re.search(r'(x\d+), #(0x[0-9a-f]+|\d+)\]?$',o)
            if m and m[1] in reg:
                v=reg[m[1]]+int(m[2],0); t=f'  ; {v:x} {NAME.get(v,"")}'
                if x.mnemonic=='add':
                    c=I[v:v+60].split(b'\0')[0]
                    if len(c)>2 and all(32<=k<127 for k in c): t+=f' "{c.decode()}"'
        if x.mnemonic in('bl','b') and '#' in o: t='  ; '+NAME.get(int(o[1:],16),'')
        yield f'{x.address:x}  {x.mnemonic} {o}{t}'
