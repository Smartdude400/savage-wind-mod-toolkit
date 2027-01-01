"""The common edits: a value in a parameter file, a row of the item list, a text."""
import json,struct; from pathlib import Path; from paths import *; import files
def convert(old,kind,v,text):
    if kind in text: return v.encode()
    if kind==0: return struct.pack('<I',v.lower() in('1','true','yes')).ljust(len(old),b'\0')
    if kind==1: return struct.pack('<f',float(v))
    if kind in(2,17): return struct.pack('<i' if kind==2 else '<I',int(v))
    w=struct.pack(f'<{len(old)//4}f',*map(float,v.strip('[]').split(','))); return w
def run(c,a,o):
    on=[MODS/o] if o else []; assert not on or on[0].exists(),f'no installed mod called {o}'; M,*a=a; src=[M]+on
    if c=='put': print('written',files.put(M,a[0],Path(a[1]).read_bytes(),on))
    elif c=='set':
        from ptree import read,write,C as H,STR; d=read(files.get(a[0],src))
        for e in a[1:]:
            k,v=e.split('=',1); O,P=k.split('.'); n=0; L=[d['root']]
            while L:
                l=L.pop(); L+=l.lists
                for ob in l.objs:
                    for q in ob[1]:
                        if ob[0]==H(O) and q[0]==H(P): q[2]=convert(q[2],q[1],v,STR); n+=1
            assert n==1,f'{k}: found {n} times'; print(k,'=',v)
        print('written',files.put(M,a[0],write(d),on))
    elif c=='itemset':
        from nx import byml; from wr import byml_w; f='Actor/ActorInfo.product.sbyml'; b=byml(files.get(f,src)); x=next((q for q in b['Actors'] if q['name']==a[0]),None); assert x,'no such actor'
        for e in a[1:]:
            k,v=e.split('=',1); old=x.get(k)
            x[k]=v.lower()=='true' if isinstance(old,bool) else int(v) if isinstance(old,int) else float(v) if isinstance(old,float) else json.loads(v) if old is None and v[:1] in '-0123456789{[' else v; print(k,old,'->',x[k])
        w=byml_w(b); assert byml(w)==b; print('written',files.put(M,f,w,on))
    else:
        from wr import msbt_set,msbt_add; import show
        for L in('USen','EUen'):
            if not (ROMFS/f'Pack/Bootup_{L}.pack').exists(): continue
            f=f'Pack/Bootup_{L}.pack//Message/Msg_{L}.product.ssarc//{a[0]}'; b=files.get(f,src); has=a[1] in show.msbt(b); n=(msbt_set if has else msbt_add)(b,{a[1]:a[2]}); assert show.msbt(n)[a[1]]==a[2]; print('changed' if has else 'added',files.put(M,f,n,on)); files._c.clear()
