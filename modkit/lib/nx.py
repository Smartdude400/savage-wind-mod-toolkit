"""Minimal readers/writers for Yaz0, SARC, BYML (LE), AAMP."""
import struct
from pathlib import Path
def yaz0_dec(d):
    if d[:4]!=b'Yaz0': return d
    n=struct.unpack('>I',d[4:8])[0]; o=bytearray(); p=16
    while len(o)<n:
        c=d[p]; p+=1
        for i in range(8):
            if len(o)>=n: break
            if c&(0x80>>i): o.append(d[p]); p+=1
            else:
                a,b=d[p],d[p+1]; p+=2; dist=((a&15)<<8|b)+1; l=a>>4
                if l==0: l=d[p]+18; p+=1
                else: l+=2
                s=len(o)-dist
                if dist>=l: o+=o[s:s+l]
                else:
                    for k in range(l): o.append(o[s+k])
    return bytes(o)
def sarc(d):
    d=yaz0_dec(d); assert d[:4]==b'SARC',d[:4]
    base=struct.unpack('<I',d[12:16])[0]; n=struct.unpack('<H',d[0x1a:0x1c])[0]; nodes=0x20; sfnt=nodes+n*16+8; r={}
    for i in range(n):
        h,a,s,e=struct.unpack('<IIII',d[nodes+i*16:nodes+i*16+16]); q=sfnt+(a&0xffffff)*4; r[d[q:d.index(b'\0',q)].decode()]=d[base+s:base+e]
    return r
def byml(d):
    d=yaz0_dec(d); assert d[:2]==b'YB',d[:4]
    ver,ko,so,ro=struct.unpack('<HIII',d[2:16])
    def u32(o): return struct.unpack_from('<I',d,o)[0]
    def cnt(o): return u32(o)>>8
    def strs(o):
        if not o: return []
        r=[]
        for i in range(cnt(o)):
            q=o+u32(o+4+i*4); r.append(d[q:d.index(b'\0',q)].decode())
        return r
    K,S=strs(ko),strs(so)
    def val(t,v):
        if t==0xa0: return S[v]
        if t in(0xc0,0xc1): return node(v)
        if t==0xd0: return bool(v)
        if t==0xd1: return struct.unpack('<i',struct.pack('<I',v))[0]
        if t==0xd2: return struct.unpack('<f',struct.pack('<I',v))[0]
        if t==0xd3: return ('u32',v)
        if t==0xff: return None
        if t==0xd4: return ('i64',struct.unpack_from('<q',d,v)[0])
        if t==0xd5: return ('u64',struct.unpack_from('<Q',d,v)[0])
        if t==0xd6: return ('f64',struct.unpack_from('<d',d,v)[0])
        raise ValueError(hex(t))
    def node(o):
        t=d[o]; n=cnt(o)
        if t==0xc0:
            v=o+4+((n+3)&~3); return [val(d[o+4+i],u32(v+i*4)) for i in range(n)]
        r={}
        for i in range(n):
            a,b=u32(o+4+i*8),u32(o+8+i*8); r[K[a&0xffffff]]=val(a>>24,b)
        return r
    return node(ro)
