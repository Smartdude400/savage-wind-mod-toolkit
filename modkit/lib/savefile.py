"""Values in a copy of a save (game_data.sav): pairs of name number and value. Never use it on the user's own save."""
import struct,zlib; from pathlib import Path
C=lambda s:zlib.crc32(s.encode())&0xffffffff
def _where(d):
    I={}
    for o in range(12,len(d)-8,8): I.setdefault(struct.unpack_from('<I',d,o)[0],[]).append(o+4)
    return I
def get(f,name):
    """list of raw 32-bit values (a position has three, a text eight)"""
    d=Path(f).read_bytes(); return [struct.unpack_from('<I',d,o)[0] for o in _where(d).get(C(name),[])]
def change(f,todo):
    """todo: {name: whole number, decimal number, True/False, text, or a list of decimal numbers}. Unknown names are returned"""
    d=bytearray(Path(f).read_bytes()); I=_where(d); miss=[]
    for n,v in todo.items():
        P=I.get(C(n),[]); b=v.encode().ljust(4*len(P),b'\0') if isinstance(v,str) else b''.join(struct.pack('<f',x) for x in v) if isinstance(v,(list,tuple)) else struct.pack('<f',v) if isinstance(v,float) else struct.pack('<I',int(v))
        if not P or len(b)!=4*len(P): miss.append(n); continue
        for k,o in enumerate(P): d[o:o+4]=b[4*k:4*k+4]
    Path(f).write_bytes(d); return miss
