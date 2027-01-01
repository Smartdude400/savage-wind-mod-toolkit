"""ELF shared library -> NSO (uncompressed)"""
import struct,sys,hashlib
def make(e):
    ph=struct.unpack_from('<Q',e,32)[0]; n=struct.unpack_from('<H',e,56)[0]; L=[struct.unpack_from('<IIQQQQQQ',e,ph+56*i) for i in range(n)]; L=[p for p in L if p[0]==1]; assert len(L)==3,L
    segs=[]; body=b''; off=0x101
    dat=[e[p[2]:p[2]+p[5]] for p in L]; bss=(L[2][3]+L[2][6]+0xfff&~0xfff)-(L[2][3]+len(dat[2]))
    h=bytearray(0x100); h[:4]=b'NSO0'; f=0x101
    for i,(p,d) in enumerate(zip(L,dat)):
        struct.pack_into('<4I',h,0x10+16*i,f,p[3],len(d),[1,1,bss][i]); struct.pack_into('<I',h,0x60+4*i,len(d)); h[0xa0+32*i:0xc0+32*i]=hashlib.sha256(d).digest(); f+=len(d)
    sh=struct.unpack_from('<Q',e,40)[0]; ns=struct.unpack_from('<H',e,60)[0]; S=[struct.unpack_from('<IIQQQQIIQQ',e,sh+64*i) for i in range(ns)]; ro=L[1][3]
    for s in S:
        if s[1]==11: struct.pack_into('<II',h,0x98,s[3]-ro,s[5])
        if s[1]==3 and s[2]&2: struct.pack_into('<II',h,0x90,s[3]-ro,s[5])
    h[0x40:0x60]=hashlib.sha256(b''.join(dat)).digest()[:20]+bytes(12); return bytes(h)+b'\0'+b''.join(dat)
if __name__=='__main__': open(sys.argv[2],'wb').write(make(open(sys.argv[1],'rb').read()))
