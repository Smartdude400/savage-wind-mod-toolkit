import struct,zlib
C=lambda s:zlib.crc32(s.encode())&0xffffffff
def walk(d):
    """yield (list path hashes, object hash, param hash, type, data offset)"""
    u=lambda f,o:struct.unpack_from('<'+f,d,o); pio=u('I',0x14)[0]
    def L(o,path):
        h,lo,nl,oo,no=u('IHHHH',o)
        for i in range(no):
            q=o+oo*4+i*8; oh,po,np=u('IHH',q)
            for k in range(np):
                p=q+po*4+k*8; ph,x=u('II',p); yield path+(h,),oh,ph,x>>24,p+(x&0xffffff)*4
        for i in range(nl): yield from L(o+lo*4+i*12,path+(h,))
    yield from L(0x30+pio,())
def val(d,t,o):
    if t==0: return bool(struct.unpack_from('<I',d,o)[0])
    if t==1: return round(struct.unpack_from('<f',d,o)[0],5)
    if t==2: return struct.unpack_from('<i',d,o)[0]
    if t in(3,4,5,6): return tuple(round(x,4) for x in struct.unpack_from(f'<{ {3:2,4:3,5:4,6:4}[t]}f',d,o))
    if t in(7,8,14,15,16,20): return d[o:d.index(b'\0',o)].decode()
    if t==17: return ('u32',struct.unpack_from('<I',d,o)[0])
    return ('type',t)
