"""Hyrule's map: what stands where."""
import json,math; from paths import *; import files
def unit(x,z):
    """name of the 1 km square, for example G-5"""
    return f'{"ABCDEFGHIJ"[min(9,max(0,int((x+5000)//1000)))]}-{min(8,max(1,int((z+4000)//1000)+1))}'
def units(name,mods=(),field='MainField'):
    from nx import byml
    for k in('Static','Dynamic'):
        for q in(f'Map/{field}/{name}/{name}_{k}.smubin',f'Pack/TitleBG.pack//Map/{field}/{name}/{name}_{k}.smubin',f'Pack/AocMainField.pack//Map/{field}/{name}/{name}_{k}.smubin'):
            try: d=files.get(q,mods)
            except SystemExit: continue
            yield k,q,byml(d); break
f3=lambda t:[round(float(v),2) for v in t]
def near(x,z,r=20,mods=(),word=''):
    out=[]; S={unit(x+a*r,z+b*r) for a in(-1,0,1) for b in(-1,0,1)}
    for u in sorted(S):
        for k,q,m in units(u,mods):
            for o in m['Objs']:
                t=o['Translate']; d=math.hypot(t[0]-x,t[2]-z)
                if d<=r and word.lower() in o['UnitConfigName'].lower(): out.append((d,k,q,o))
    return sorted(out,key=lambda e:e[0])
def heads(names):
    """how a hash like the game's own is made for new objects: any unused 32-bit number is fine"""
    import zlib; return [zlib.crc32(n.encode())&0xffffffff for n in names]
