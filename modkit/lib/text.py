"""Any structured game file <-> JSON text, without losing anything. BYML (maps, quests, flags, item list), AAMP (all parameters, AI, cutscenes), MSBT (texts), BFEVFL (event scripts)."""
import json,struct,zlib
C=lambda s:zlib.crc32(s.encode())&0xffffffff
T={0:'bool',1:'f32',2:'i32',3:'vec2',4:'vec3',5:'vec4',6:'color',7:'str32',8:'str64',9:'curve1',10:'curve2',11:'curve3',12:'curve4',13:'i32s',14:'f32s',15:'str256',16:'quat',17:'u32',18:'u32s',19:'bytes',20:'str'}; TI={v:k for k,v in T.items()}
def _short(x):
    """shortest number that is the same 32-bit value"""
    if x!=x or x in(float('inf'),float('-inf')): return repr(x)
    for n in range(1,10):
        y=float(f'{x:.{n}g}')
        if struct.pack('<f',y)==struct.pack('<f',x): return y
    return x
def kind(d): return {b'YB':'byml',b'AA':'aamp',b'Ms':'msbt'}.get(d[:2]) or ('evfl' if d[:8]==b'BFEVFL\0\0' else None)
# --- AAMP: {"lists": {...}, "objects": {object: {"parameter:type": value}}}
def aamp_out(d):
    from ptree import read; import show; N=show.names(); t=read(d); nm=lambda h:N[h] if h in N and C(N[h])==h else f'#{h:08x}'
    def val(k,x):
        if k in(7,8,15,20): 
            try: return x.decode('utf-8')
            except UnicodeDecodeError: return {'hex':x.hex()}
        if k==0: return struct.unpack('<I',x)[0]!=0
        if k==1: return _short(struct.unpack('<f',x)[0])
        if k==2: return struct.unpack('<i',x)[0]
        if k==17: return struct.unpack('<I',x)[0]
        if k in(3,4,5,6,16): return [_short(v) for v in struct.unpack(f'<{len(x)//4}f',x)]
        return {'hex':x.hex()}
    def uniq(L): assert len({k for k,_ in L})==len(L),'two entries share a name'; return dict(L)
    def go(l):
        r={}
        if l.objs: r['objects']=uniq([(nm(h),uniq([(f'{nm(a)}:{T[k]}',val(k,x)) for a,k,x in P])) for h,P in l.objs])
        if l.lists: r['lists']=uniq([(nm(y.h),go(y)) for y in l.lists])
        return r
    return {'format':'aamp','version':t['ver'],'flags':t['flags'],'type':t['type'].hex(),'root':nm(t['root'].h),**go(t['root'])}
def aamp_in(j):
    from ptree import write,L; H=lambda s:int(s[1:],16) if s[:1]=='#' and len(s)==9 else C(s)
    def val(k,v):
        if isinstance(v,dict): return bytes.fromhex(v['hex'])
        if k in(7,8,15,20): return v.encode()
        if k==0: return struct.pack('<I',int(v))
        if k==1: return struct.pack('<f',float(v))
        if k==2: return struct.pack('<i',v)
        if k==17: return struct.pack('<I',v)
        return struct.pack(f'<{len(v)}f',*map(float,v))
    def go(l,j):
        for o,P in j.get('objects',{}).items():
            q=[]
            for k,v in P.items(): n,ty=k.rsplit(':',1); q.append([H(n),TI[ty],val(TI[ty],v)])
            l.objs.append([H(o),q])
        for n,y in j.get('lists',{}).items(): m=L(H(n)); go(m,y); l.lists.append(m)
    r=L(H(j['root'])); go(r,j); return write(dict(ver=j['version'],flags=j['flags'],type=bytes.fromhex(j['type']),root=r))
def byml_out(d):
    from nx import byml
    def f(v):
        if isinstance(v,dict): return {k:f(x) for k,x in v.items()}
        if isinstance(v,list): return [f(x) for x in v]
        if isinstance(v,tuple): return {'!'+v[0]:v[1]}
        return _short(v) if isinstance(v,float) else v
    return {'format':'byml','version':struct.unpack_from('<H',d,2)[0],'data':f(byml(d))}
def byml_in(j):
    from wr import byml_w
    def f(v):
        if isinstance(v,dict):
            if len(v)==1 and next(iter(v))[:1]=='!': k,x=next(iter(v.items())); return (k[1:],x)
            return {k:f(x) for k,x in v.items()}
        return [f(x) for x in v] if isinstance(v,list) else v
    return byml_w(f(j['data']),j['version'])
def to_json(d):
    k=kind(d)
    if k=='evfl':
        import evfl
        if struct.unpack_from('<HH',d,0x20)[1]: return None
        return {'format':'evfl',**evfl.read(d)}
    if k=='msbt': import show; return {'format':'msbt','texts':show.msbt(d)}
    return {'aamp':aamp_out,'byml':byml_out}[k](d) if k else None
def from_json(j,old=None):
    k=j['format']
    if k=='evfl': import evfl; return evfl.write({a:b for a,b in j.items() if a!='format'})
    if k=='msbt':
        from wr import msbt_set,msbt_add; import show; d=old or empty_msbt(); h=show.msbt(d); c={a:b for a,b in j['texts'].items() if a in h and h[a]!=b}; n={a:b for a,b in j['texts'].items() if a not in h}
        if c: d=msbt_set(d,c)
        return msbt_add(d,n) if n else d
    return {'aamp':aamp_in,'byml':byml_in}[k](j)
def empty_msbt():
    S=[(b'LBL1',struct.pack('<I',101)+struct.pack('<II',0,4+101*8)*101),(b'ATR1',struct.pack('<II',0,1)),(b'TXT2',struct.pack('<I',0))]; o=bytearray(b'MsgStdBn\xff\xfe\0\0\x01\x03\x03\0\0\0'+bytes(14)); o=o[:0x20]
    for t,b in S: o+=t+struct.pack('<I',len(b))+bytes(8)+b; o+=b'\xab'*(-len(o)%16)
    struct.pack_into('<I',o,0x12,len(o)); return bytes(o)
def dumps(j): return json.dumps(j,ensure_ascii=False,indent=1)
