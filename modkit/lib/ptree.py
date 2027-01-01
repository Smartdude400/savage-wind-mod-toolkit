"""Full reader/writer for the game's parameter files, so whole blocks can be added (aamp.py only edits values in place)."""
import struct; from aamp import C
FIX={0:4,1:4,2:4,3:8,4:12,5:16,6:16,9:128,10:256,11:384,12:512,16:16,17:4}
STR=(7,8,15,20)
class L:
    def __init__(s,h): s.h=h; s.lists=[]; s.objs=[]
    def list(s,n): k=C(n) if isinstance(n,str) else n; return next((x for x in s.lists if x.h==k),None)
    def obj(s,n): k=C(n) if isinstance(n,str) else n; return next((x for x in s.objs if x[0]==k),None)
def read(d):
    u=lambda f,o:struct.unpack_from('<'+f,d,o); assert d[:4]==b'AAMP' and u('I',4)[0]==2; pio=u('I',0x14)[0]; ty=d[0x30:0x30+pio]
    def go(o):
        h,lo,nl,oo,no=u('IHHHH',o); r=L(h)
        for i in range(no):
            q=o+oo*4+i*8; oh,po,np=u('IHH',q); P=[]
            for k in range(np):
                p=q+po*4+k*8; ph,x=u('II',p); t=x>>24; a=p+(x&0xffffff)*4
                if t in STR: v=d[a:d.index(b'\0',a)]
                elif t in FIX: v=d[a:a+FIX[t]]
                else: raise ValueError(('type',t))
                P.append([ph,t,v])
            r.objs.append([oh,P])
        for i in range(nl): r.lists.append(go(o+lo*4+i*12))
        return r
    return dict(ver=u('I',0x10)[0],flags=u('I',8)[0],type=ty,root=go(0x30+pio))
def write(t):
    order=[t['root']]; i=0
    while i<len(order): order+=order[i].lists; i+=1
    nl=len(order); base=0x30+len(t['type']); lp={id(x):base+12*i for i,x in enumerate(order)}
    objs=[(x,o) for x in order for o in x.objs]; ob=base+12*nl; op={}; q=ob
    for x,o in objs: op[id(o)]=q; q+=8
    pb=q; pp={}
    for x,o in objs: pp[id(o)]=q; q+=8*len(o[1])
    out=bytearray(q); data=bytearray(); D=q; seen={}; S=bytearray(); ss={}
    for x,o in objs:
        for h,ty,v in o[1]:
            if ty not in STR and (v) not in seen:
                seen[v]=len(data); data+=v+bytes(-len(v)%4)
    SB=D+len(data)
    for x,o in objs:
        for h,ty,v in o[1]:
            if ty in STR and v not in ss: ss[v]=len(S); S+=v+b'\0'; S+=bytes(-len(S)%4)
    out[0x30:base]=t['type']
    for x in order:
        p=lp[id(x)]; lo=(lp[id(x.lists[0])]-p)//4 if x.lists else 0; oo=(op[id(x.objs[0])]-p)//4 if x.objs else 0; assert max(lo,oo)<65536
        struct.pack_into('<IHHHH',out,p,x.h,lo,len(x.lists),oo,len(x.objs))
        for o in x.objs:
            a=op[id(o)]; b=pp[id(o)]; assert (b-a)//4<65536; struct.pack_into('<IHH',out,a,o[0],(b-a)//4,len(o[1]))
            for k,(h,ty,v) in enumerate(o[1]):
                z=b+8*k; g=(SB+ss[v] if ty in STR else D+seen[v])-z; assert g%4==0; struct.pack_into('<II',out,z,h,g//4|ty<<24)
    tot=SB+len(S); np=sum(len(o[1]) for _,o in objs)
    struct.pack_into('<4sIIIIIIIIIII',out,0,b'AAMP',2,t['flags'],tot,t['ver'],len(t['type']),nl,len(objs),np,len(data),len(S),0)
    return bytes(out+data+S)
def flat(d):
    r=[]
    def go(x,p):
        p=p+(x.h,)
        for o in x.objs:
            for h,t,v in o[1]: r.append((p,o[0],h,t,v))
        for y in x.lists: go(y,p)
    go(read(d)['root'],()); return r
def enc(t,v):
    return (int(v).to_bytes(4,'little') if t==0 else struct.pack('<f',v) if t==1 else struct.pack('<i',v) if t==2 else struct.pack('<3f',*v) if t==4 else struct.pack('<I',v) if t==17 else v.encode())
def setv(tree,obj,par,v):
    """change one value in the parameter list's top objects"""
    n=0
    def go(x):
        nonlocal n
        for o in x.objs:
            if o[0]==C(obj):
                for p in o[1]:
                    if p[0]==C(par): p[2]=enc(p[1],v); n+=1
        for y in x.lists: go(y)
    go(tree['root']); assert n==1,(obj,par,n)
# ---- animation selectors
def leaf_swap(tree,variants,sel=3,morph={},free={}):
    """every element that plays clip X becomes 'which ammunition?' -> one copy per gun, or the original. variants: {clip:{ammunition:new clip}}.
    Equal elements share their copies: the game can't load more than 512 elements in one file."""
    import copy; E=tree['root'].list('Elements'); n=0; seen={}
    if E is None: return 0
    def key(l): return (tuple((o[0],tuple((p[0],p[1],p[2]) for p in o[1])) for o in l.objs),tuple((x.h,key(x)) for x in l.lists))
    for i in range(len(E.lists)):
        e=E.lists[i]; P=e.obj('Parameters'); g=lambda k:next((p for p in P[1] if p[0]==C(k)),None)
        if not P or struct.unpack('<i',g('TypeIndex')[2])[0]!=67 or not g('FileName'): continue
        clip0=g('FileName')[2].decode(); var=variants.get(clip0)
        if not var: continue
        k0=key(e)
        if k0 not in seen:
            ch=[]
            for det,clip in list(var.items())+[('default',None)]:
                c=copy.deepcopy(e); c.h=C(f'Element{len(E.lists)}')
                if clip:
                    Q=c.obj('Parameters')[1]; next(p for p in Q if p[0]==C('FileName'))[2]=clip.encode()
                    mo=morph.get((clip0,det),morph.get(clip0))
                    if mo is not None:
                        m=next((p for p in Q if p[0]==C('Morph')),None)
                        if m: m[2]=enc(1,mo)
                if (clip0,det) in free:                       # frame from which the next action may start
                    for l in c.list('Extend').list('HoldEvents').objs:
                        if next(p for p in l[1] if p[0]==C('TypeIndex'))[2]==enc(2,2): next(p for p in l[1] if p[0]==C('StartFrame'))[2]=enc(1,free[(clip0,det)])
                ch.append((det,len(E.lists))); E.lists.append(c)
            seen[k0]=ch
        ch=seen[k0]; s=L(e.h); s.objs=[[C('Parameters'),[[C('TypeIndex'),2,enc(2,sel)],[C('JudgeOnce'),0,enc(0,0)]]],[C('Children'),[[C(f'Child{k}'),2,enc(2,j)] for k,(_,j) in enumerate(ch)]]]
        x=L(C('Extend')); sa=L(C('StringArray')); sa.objs=[[C('StringArray0'),[[C(f'Value{k}'),8,enc(8,dt)] for k,(dt,_) in enumerate(ch)]]]; x.lists=[sa]; s.lists=[x]; E.lists[i]=s; n+=1
    return n
if __name__=='__main__':
    import pickle; s=pickle.load(open('player.pkl','rb')); n=bad=0; from collections import Counter; c=Counter()
    for k,v in s.items():
        if v[:4]==b'AAMP':
            try: w=write(read(v)); ok=flat(w)==flat(v); n+=1; bad+=not ok; c[len(w)==len(v)]+=1
            except Exception as e: print(k,repr(e)[:80]); bad+=1
    print('files',n,'wrong',bad,'same length',c)
    from aamp import walk,val; r=read(s['Actor/AS/Player_CutCharge.bas']); e=r['root'].list('Elements').list('Element21'); print([(hex(o[0]),len(o[1])) for o in e.objs],[(hex(l.h),[(hex(y.h),len(y.objs)) for y in l.lists]) for l in e.lists],C('Extend'),C('Children')); print(s['Actor/AS/Player_BowCharge.bas'][:0x40])
