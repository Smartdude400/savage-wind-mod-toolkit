"""Turns any game file into readable text."""
import json,struct; from paths import *; from fast import dec
def names():
    """readable names for the hashed names in the game's parameter files, found by hashing every word in its program"""
    p=CACHE/'names.json'
    if p.exists(): return {int(k):v for k,v in json.loads(p.read_text()).items()}
    import re,zlib; from code_ import I
    w={x.decode() for x in re.findall(rb'[A-Za-z_][A-Za-z0-9_]{1,60}',I)}; w|={f'{b}{i}' for b in('Element','Child','Value','StringArray','AddRes_','Anim','BoneName','AS','ASDefine_','Range','RangeArray','FloatArray','IntArray','AI_','Action_','Behavior_','Query_','Life_','RigidBody_','ShapeParam_','Rigid','ParamSet_','vertex_') for i in range(700)}
    d={zlib.crc32(x.encode())&0xffffffff:x for x in w}; p.write_text(json.dumps(d)); return d
def aamp(d):
    from ptree import read,STR; N=names(); out=[]; nm=lambda h:N.get(h,f'#{h:08x}')
    def v(t,x):
        if t in STR: return json.dumps(x.decode('utf-8','replace'))
        if t==0: return str(bool(x[0]))
        if t==1: return f'{struct.unpack("<f",x)[0]:.6g}'
        if t in(2,17): return str(struct.unpack('<i' if t==2 else '<I',x)[0])
        if t in(3,4,5,6,16): return str([round(q,5) for q in struct.unpack(f'<{len(x)//4}f',x)])
        return f'<{len(x)} bytes, type {t}>'
    def go(l,k):
        for h,P in l.objs: out.append('  '*k+nm(h)+': '+', '.join(f'{nm(a)}={v(t,x)}' for a,t,x in P))
        for y in l.lists: out.append('  '*k+'['+nm(y.h)+']'); go(y,k+1)
    go(read(d)['root'],0); return '\n'.join(out)
def msbt(d):
    S={}; p=0x20
    while p+16<=len(d): n=struct.unpack_from('<I',d,p+4)[0]; S[d[p:p+4]]=d[p+16:p+16+n]; p=(p+16+n+15)&~15
    t=S[b'TXT2']; c=struct.unpack_from('<I',t)[0]; of=list(struct.unpack_from(f'<{c}I',t,4))+[len(t)]; L=S[b'LBL1']; r={}
    for g in range(struct.unpack_from('<I',L)[0]):
        n,o=struct.unpack_from('<II',L,4+8*g)
        for _ in range(n): l=L[o]; i=struct.unpack_from('<I',L,o+1+l)[0]; r[L[o+1:o+1+l].decode()]=t[of[i]:of[i+1]].decode('utf-16le','replace').rstrip('\0'); o+=l+5
    return r
def show(name,d):
    d=dec(d); m=d[:4]
    if m==b'SARC':
        from nx import sarc; s=sarc(d); return f'{len(s)} files inside:\n'+'\n'.join(f'{len(b):9} {k}' for k,b in sorted(s.items()))
    if d[:2]==b'YB': from nx import byml; return json.dumps(byml(d),indent=1,ensure_ascii=False,default=str)
    if m==b'AAMP': return aamp(d)
    if m==b'FLYT':
        import io,contextlib; from flyt import tree; f=io.StringIO()
        with contextlib.redirect_stdout(f): tree(d)
        return f.getvalue()
    if m==b'BARS':
        from sound import bars_read; from wavdec import fwav_read; o=[]
        for n,(_,w) in bars_read(d).items():
            try: x,r=fwav_read(w); o.append(f'{len(x)/r:7.2f} s  {n}')
            except Exception: o.append(f'   (long, in another file)  {n}')
        return '\n'.join(sorted(o,key=lambda s:s.split()[-1]))
    if m==b'BNTX' or b'BNTX\0' in d[:0x40000] or (m==b'FRES' and b'BNTX' in d):
        import bntx; return '\n'.join(f'{t["w"]:5}x{t["h"]:<5} format {t["fmt"]:#x}  {n}' for n,t in bntx.read(d,d.index(b'BNTX')).items())
    if d[:8]==b'MsgStdBn': return '\n'.join(f'{k} = {v!r}' for k,v in sorted(msbt(d).items()))
    if m==b'FRES':
        from linkread import M; o=[]; f=M(d)
        try: s=f.model(); o.append(f"model {s['name']}: {len(s['bones'])} bones, shapes: "+', '.join(str(h.get('name','?')) for h in s['shapes']))
        except Exception as e: pass
        try: c=f.clips(); o.append(f'{len(c)} motions: '+', '.join(c))
        except Exception: pass
        return '\n'.join(o) or 'model file, nothing readable'
    return f'{len(d)} bytes, starts with {d[:32].hex(" ")}'
