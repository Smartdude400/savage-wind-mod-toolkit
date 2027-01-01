import struct
def ptrs(d,r,base=0):
    """every pointer position the relocation table lists: (section, position)"""
    n=struct.unpack_from('<I',d,r+8)[0]; e=r+16+n*24; out=[]
    for s in range(n):
        q,pos,sz,ei,ec=struct.unpack_from('<QIIII',d,r+16+s*24)
        for k in range(ei,ei+ec):
            p,sc,oc,pad=struct.unpack_from('<IHBB',d,e+k*8)
            for a in range(sc):
                for b in range(oc): out.append((s,p+(a*(oc+pad)+b)*8))
    return out
