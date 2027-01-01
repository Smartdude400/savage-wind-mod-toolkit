"""The ground of Hyrule from the game's own height map: height at a place, and whole pieces as numpy arrays."""
import struct,functools,numpy as np; from paths import *
T=ROMFS/'Terrain/A/MainField'; SIZE=16000/256; S=800/65535             # the finest tiles are 62.5 m wide with 256 x 256 heights
def _code(i,j): return sum(((i>>b&1)<<2*b)|((j>>b&1)<<2*b+1) for b in range(8))
@functools.lru_cache(400)
def tile(i,j,kind='hght',level=8):
    """one tile as it is stored (or None): i from west to east, j from north to south; level 8 is the finest, 7 is twice as wide ..."""
    from nx import sarc; from fast import dec; c=_code(i,j); f=T/f'5{level}{c&~3:08X}.{kind}.sstera'
    if not f.exists(): return None
    return sarc(dec(f.read_bytes())).get(f'5{level}{c:08X}.{kind}')
@functools.lru_cache(400)
def heights(i,j,level=8):
    d=tile(i,j,'hght',level); return None if d is None else np.frombuffer(d,'<u2').reshape(256,256).astype(np.float32)*S
def height(x,z):
    """metres above zero at a place (terrain only, not rocks and buildings); flat areas are only stored coarsely"""
    for l in range(8,1,-1):
        w=SIZE*2**(8-l); a,b=(x+8000)/w,(z+8000)/w; h=heights(int(a),int(b),l)
        if h is not None: break
    else: return None
    u,v=(a%1)*255,(b%1)*255; i,j=min(int(u),254),min(int(v),254); u-=i; v-=j; return float((h[j,i]*(1-u)+h[j,i+1]*u)*(1-v)+(h[j+1,i]*(1-u)+h[j+1,i+1]*u)*v)
