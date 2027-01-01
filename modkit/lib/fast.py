import nx,os,struct,ctypes
_L=ctypes.CDLL(os.path.join(os.path.dirname(os.path.abspath(__file__)),'yzd.dll')); _L.yz.restype=ctypes.c_uint64; _L.yz.argtypes=[ctypes.c_char_p,ctypes.c_uint64,ctypes.c_void_p,ctypes.c_uint64]
def dec(d):
    if d[:4]!=b'Yaz0': return d
    d=bytes(d); m=struct.unpack_from('>I',d,4)[0]; b=ctypes.create_string_buffer(m+1); n=_L.yz(d,len(d),b,m); assert n==m,(n,m); return b.raw[:m]
nx.yaz0_dec=dec
def enc(d,align=0):
    """real packing (wr.yaz0 only wraps the data): for files where the size matters"""
    import ctypes,struct; from pathlib import Path
    L=ctypes.CDLL(str(Path(__file__).resolve().parent/'yze.dll')); o=ctypes.create_string_buffer(len(d)+len(d)//8+16); n=L.yze(bytes(d),len(d),o); r=b'Yaz0'+struct.pack('>III',len(d),align,0)+o.raw[:n]; r+=bytes(-len(r)%16); assert dec(r)==bytes(d); return r
