"""Prints a screen layout (.bflyt) as a tree of panes."""
import struct
def tree(d,show=True):
    hs=struct.unpack_from('<H',d,6)[0]; n=struct.unpack_from('<H',d,16)[0]; o=hs; dep=0; out=[]
    for _ in range(n):
        m=d[o:o+4]; z=struct.unpack_from('<I',d,o+4)[0]
        if m==b'pas1': dep+=1
        elif m==b'pae1': dep-=1
        elif m in(b'pan1',b'pic1',b'txt1',b'wnd1',b'bnd1',b'prt1'):
            nm=d[o+12:o+36].split(b'\0')[0].decode(); us=d[o+36:o+44].split(b'\0')[0].decode('latin1'); T=struct.unpack_from('<10f',d,o+44); ex=''
            if m==b'txt1': ex=str(struct.unpack_from('<HHHH',d,o+84))
            if m==b'prt1': q=struct.unpack_from('<I',d,o+84)[0]; ex=str(q)+' '+d[o+96+0:o+z].split(b'\0')[-2].decode('latin1','replace')[-30:]
            out.append((dep,m.decode(),nm,o,z)); 
            if show: print('  '*dep,m.decode(),nm,'vis' if d[o+8]&1 else 'HID',f'org{d[o+9]} a{d[o+10]}',us,'T',[round(x,1) for x in T[:2]],'S',[round(x,2) for x in T[6:8]],'WH',[round(x,1) for x in T[8:10]],ex)
        elif show: print('  '*dep,m,z, (d[o+8:o+z] if m in(b'txl1',b'fnl1') else b'')[:400])
        o+=z
    return out
