"""Own sound user + sound file for the axe."""
import struct, zlib, numpy as np; from pathlib import Path
from nx import yaz0_dec,sarc; from wr import *
def sarc_like(raw,new):
    """repack a SARC keeping every file's alignment"""
    raw=yaz0_dec(raw); base,n=struct.unpack_from('<I',raw,12)[0],struct.unpack_from('<H',raw,0x1a)[0]; al={}
    old=sarc(raw)
    ext={}
    for i in range(n):
        _,a,st,_=struct.unpack_from('<IIII',raw,0x20+16*i); q=0x20+n*16+8+(a&0xffffff)*4; nm=raw[q:raw.index(b'\0',q)].decode(); o=base+st; ext.setdefault(nm.rsplit('.',1)[-1],[]).append(o&-o if o else 0x2000)
    f=lambda k:min(0x2000,min(ext.get(k.rsplit('.',1)[-1],[0x80])))
    h=lambda s:__import__('functools').reduce(lambda r,c:(r*0x65+c)&0xffffffff,s.encode(),0)
    it=sorted((h(k),k,v) for k,v in new.items()); names=b''; nodes=b''; data=bytearray(); mx=max(max(map(f,new)),0x100); head=0x20+16*len(it)+8+sum((len(k)+4)&~3 for k in new); b=head+(-head%mx)
    for hh,k,v in it: data+=bytes(-len(data)%max(f(k),4)); nodes+=struct.pack('<IIII',hh,0x01000000|len(names)//4,len(data),len(data)+len(v)); data+=v; s=k.encode()+b'\0'; names+=s+bytes(-len(s)%4)
    return b'SARC'+struct.pack('<HHIIHH',0x14,0xfeff,b+len(data),b,0x100,0)+b'SFAT'+struct.pack('<HHI',12,len(it),0x65)+nodes+b'SFNT'+struct.pack('<HH',8,0)+names+bytes(b-head)+bytes(data)
def add_users(d,like,names):
    """new entries in the user table that share the data of an existing user (two at a time keeps everything aligned)"""
    d=bytes(d); g=lambda f,o:struct.unpack_from('<'+f,d,o)[0]; n=g('I',0x48); H=list(struct.unpack_from(f'<{n}I',d,0x60)); a=0x60+4*n; assert a%8==0 and len(names)%2==0; O=list(struct.unpack_from(f'<{n}Q',d,a)); at=O[H.index(C(like))]; D=12*len(names); assert D%8==0
    U=sorted(list(zip(H,O))+[(C(x),at) for x in names]); assert len({h for h,_ in U})==n+len(names)
    hd=bytearray(d[:0x60]); struct.pack_into('<I',hd,4,g('I',4)+D); struct.pack_into('<I',hd,0x48,n+len(names))
    for p in (0x18,0x20,0x40,0x50,0x58): struct.pack_into('<Q',hd,p,g('Q',p)+D)
    return bytes(hd)+struct.pack(f'<{len(U)}I',*[h for h,_ in U])+struct.pack(f'<{len(U)}Q',*[o+D for _,o in U])+d[a+8*n:]
def add_hashes(d,al):
    """like add_users, by number: {new user: existing user}. One more is added when the count is odd (everything must stay aligned)"""
    d=bytes(d); g=lambda f,o:struct.unpack_from('<'+f,d,o)[0]; n=g('I',0x48); H=list(struct.unpack_from(f'<{n}I',d,0x60)); a=0x60+4*n; O=list(struct.unpack_from(f'<{n}Q',d,a)); al=dict(al)
    if len(al)%2: k=next(iter(al.values())); x=next(q for q in range(0xfffffff0,0,-1) if q not in H and q not in al); al[x]=k
    D=12*len(al); U=sorted(list(zip(H,O))+[(k,O[H.index(v)]) for k,v in al.items()]); assert len({h for h,_ in U})==n+len(al); hd=bytearray(d[:0x60]); struct.pack_into('<I',hd,4,g('I',4)+D); struct.pack_into('<I',hd,0x48,n+len(al))
    for p in (0x18,0x20,0x40,0x50,0x58): struct.pack_into('<Q',hd,p,g('Q',p)+D)
    return bytes(hd)+struct.pack(f'<{len(U)}I',*[h for h,_ in U])+struct.pack(f'<{len(U)}Q',*[o+D for _,o in U])+d[a+8*n:]
def bars_read(d):
    n=struct.unpack_from('<I',d,12)[0]; o=16+4*n; r={}; P=[struct.unpack_from('<II',d,o+8*i) for i in range(n)]; al=sorted({x for p in P for x in p if x!=0xffffffff}|{len(d)})
    for m,w in P:
        s=d.find(b'STRG',m); L=struct.unpack_from('<I',d,s+4)[0]; nm=d[s+8:s+8+L].split(b'\0')[0].decode(); ln=struct.unpack_from('<I',d,m+8)[0]; r[nm]=(d[m:m+ln],None if w==0xffffffff else d[w:w+struct.unpack_from('<I',d,w+12)[0]])
    return r
def fwav(pcm,rate=48000):
    """mono 16-bit wave in the game's container"""
    pcm=np.asarray(pcm); x=np.rint(np.clip(pcm,-1,1)*32767).astype('<i2').tobytes(); n=len(pcm)
    info=struct.pack('<BBHIIII',1,0,0,rate,0,n,0)+struct.pack('<I',1)+struct.pack('<HHI',0x7100,0,0xc)          # one channel
    info+=struct.pack('<HHI',0x1f00,0,0x38)+struct.pack('<HHI',0,0,0xffffffff)+struct.pack('<I',0); info=b'INFO'+struct.pack('<I',0)+info; info+=bytes(-len(info)%0x20); info=info[:4]+struct.pack('<I',len(info))+info[8:]
    data=b'DATA'+struct.pack('<I',0)+bytes(0x38)+x; data+=bytes(-len(data)%0x20); data=data[:4]+struct.pack('<I',len(data))+data[8:]; hs=0x40
    h=b'FWAV'+struct.pack('<HHIIHH',0xfeff,hs,0x10200,hs+len(info)+len(data),2,0)+struct.pack('<HHII',0x7000,0,hs,len(info))+struct.pack('<HHII',0x7001,0,hs+len(info),len(data)); return h+bytes(hs-len(h))+info+data
def bars_write(items,ver):
    it=sorted((C(k),k,m,w) for k,(m,w) in items.items()); n=len(it); o=bytearray(16+12*n); pos=[]
    for _,k,m,w in it: o+=bytes(-len(o)%4); pos.append([len(o),0]); o+=m
    for p,(_,k,m,w) in zip(pos,it): o+=bytes(-len(o)%0x40); p[1]=len(o); o+=w
    struct.pack_into('<4sIHHI',o,0,b'BARS',len(o),0xfeff,ver,n); struct.pack_into(f'<{n}I',o,16,*[h for h,*_ in it])
    for i,p in enumerate(pos): struct.pack_into('<II',o,16+4*n+8*i,*p)
    return bytes(o)
