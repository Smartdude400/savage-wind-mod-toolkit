"""Event scripts (.bfevfl): conversations, quests' steps, cutscene order. read(bytes) -> plain dictionary, write(dictionary) -> bytes.
Everything refers to other things by name, so events can be added, removed and rewired freely."""
import struct
KIND=['argument','container','int','bool','float','string','wstring','int[]','bool[]','float[]','string[]','wstring[]','actor']
def read(d):
    u=lambda f,o:(lambda r:r[0] if len(r)==1 else r)(struct.unpack_from('<'+f,d,o)); assert d[:8]==b'BFEVFL\0\0'
    def s(o): return d[o+2:o+2+u('H',o)].decode('utf-8') if o else None
    def dic(o):
        if not o: return []
        return [s(u('Q',o+8+16*(i+1)+8)) for i in range(u('I',o+4))]
    def item(o):
        t,_,n,_,dc=u('BBHIQ',o); k=KIND[t]; q=o+16
        if k=='container': return {nm:item(u('Q',q+8*i)) for i,nm in enumerate(dic(dc))}
        if k in('int','int[]'): v=list(u(f'{n}i',q)) if n>1 else [u('i',q)] if n else []
        elif k in('bool','bool[]'): v=[u('I',q+4*i)!=0 for i in range(n)]
        elif k in('float','float[]'): v=[u('f',q+4*i) for i in range(n)]
        elif k in('string','string[]','argument'): v=[s(u('Q',q+8*i)) for i in range(n)]
        elif k in('wstring','wstring[]'): v=[(lambda p:d[p+2:p+2+2*u('H',p)].decode('utf-16le'))(u('Q',q+8*i)) for i in range(n)]
        else: v=[s(u('Q',q)),s(u('Q',q+8))]
        return {'type':k,'value':v if k.endswith('[]') or k=='actor' else v[0]} if k not in('int','bool','float','string') else v[0]
    par=lambda o:item(o) if o else None
    out=dict(name=s(u('I',0x10)-2),version=u('I',8),flows=[]); nf,nt=u('HH',0x20); assert nt==0,'a timeline file'
    for i in range(nf):
        F=u('Q',u('Q',0x28)+8*i); assert d[F:F+4]==b'EVFL'; na,_,_,ne,nn=u('5H',F+0x10); A=[]; E=[]
        nm,ap,ep,ed,en=u('5Q',F+0x20)
        for j in range(na):
            o=ap+0x38*j; a,b,c,ac,qu,pr=u('6Q',o); x,y,entry,cut=u('HHHB',o+0x30); A.append(dict(name=s(a),secondary=s(b),argument=s(c),actions=[s(u('Q',ac+8*k)) for k in range(x)],queries=[s(u('Q',qu+8*k)) for k in range(y)],params=par(pr),entry=entry,cut=cut))
        EN=[s(u('Q',ep+0x28*j)) for j in range(ne)]; to=lambda k:None if k==0xffff else EN[k] if k<ne else f'#{k}'; who=lambda k:A[k]['name']+('/'+A[k]['secondary'] if A[k]['secondary'] else '')
        for j in range(ne):
            o=ep+0x28*j; t=d[o+8]; a,b,c=u('3H',o+10); p,q,r=u('3Q',o+16); e=dict(name=EN[j])
            if t==0: e.update(type='action',actor=who(b),do=A[b]['actions'][c],params=par(p),next=to(a))
            elif t==1: e.update(type='switch',actor=who(b),ask=A[b]['queries'][c],params=par(p),cases={str(u('I',q+16*k)):to(u('H',q+16*k+4)) for k in range(a)})
            elif t==2: e.update(type='fork',join=to(b),branches=[to(u('H',p+2*k)) for k in range(a)])
            elif t==3: e.update(type='join',next=to(a))
            else: e.update(type='flow',flow=s(q),entry=s(r),params=par(p),next=to(a))
            E.append(e)
        N=[]
        for j,n in enumerate(dic(ed)):
            o=en+0x20*j; sf,vd,vp,ns,nv,me,_=u('QQQHHHH',o); V={}
            for k,vn in enumerate(dic(vd) if nv else []):
                w=vp+16*k; cnt,ty=u('HB',w+8); kd=KIND[ty]; V[vn]=dict(type=kd,value=u('i' if kd=='int' else 'f' if kd=='float' else 'I',w) if cnt<=1 and not kd.endswith('[]') else [u('i' if 'int' in kd else 'f' if 'float' in kd else 'I',u('Q',w)+4*z) for z in range(cnt)])
            N.append(dict(name=n,start=to(me),flows=[EN[k] for k in u(f'{ns}H',sf)] if ns>1 else [EN[u('H',sf)]] if ns else [],**({'vars':V} if V else {})))
        out['flows'].append(dict(name=s(nm),entries=N,actors=A,events=E))
    return out
def _dic(keys):
    """name lookup tree"""
    from animfile import res_dict
    return res_dict(keys) if keys else [(-1,0,0)]
class B:
    def __init__(s): s.d=bytearray(); s.p=[]; s.f=[]; s.S={}
    def at(s): return len(s.d)
    def al(s,n=8): s.d+=bytes(-len(s.d)%n)
    def put(s,f,*v): s.d+=struct.pack('<'+f,*v)
    def ptr(s,o): s.p.append(o)                      # a pointer that will be filled later is at o
    def link(s,o,to): struct.pack_into('<Q',s.d,o,to); s.p.append(o)
    def text(s,o,t): s.f.append((o,t)); s.p.append(o); s.S.setdefault(t,0)
def write(x):
    b=B(); b.put('8sIHBBIHHIIHHI',b'BFEVFL\0\0',x.get('version',0x300),0xfeff,3,0,0,0,0,0,0,len(x['flows']),0,0); b.put('4Q',0,0,0,0); X=x['flows']
    def dic(names):
        b.al(); o=b.at(); b.put('4sI',b'DIC ',len(names))
        for (r,l,g),n in zip(_dic(names),['']+list(names)): b.put('iHHQ',r,l,g,0); b.text(b.at()-8,n)
        return o
    def item(v):
        b.al(); o=b.at()
        if isinstance(v,dict) and not(set(v)=={'type','value'}):
            b.put('BBHIQ',1,0,len(v),0,0); q=b.at(); b.d+=bytes(8*len(v)); b.link(o+8,dic(list(v)))
            for i,k in enumerate(v): b.link(q+8*i,item(v[k]))
            return o
        if isinstance(v,dict): k,v=v['type'],v['value']
        else: k='bool' if isinstance(v,bool) else 'int' if isinstance(v,int) else 'float' if isinstance(v,float) else 'string'
        L=v if isinstance(v,list) else [v]; b.put('BBHIQ',KIND.index(k),0,len(L) if k!='actor' else 2,0,0)
        if 'int' in k: b.put(f'{len(L)}i',*L)
        elif 'bool' in k: b.put(f'{len(L)}I',*[0x80000001 if q else 0 for q in L])
        elif 'float' in k: b.put(f'{len(L)}f',*L)
        elif 'wstring' in k: raise ValueError('wstring is not supported yet')
        else:
            for t in L: b.put('Q',0); b.text(b.at()-8,t or '')
        return o
    b.al(); o=b.at(); b.link(0x28,o); b.d+=bytes(8*len(X)); FP=o; b.link(0x30,dic([f['name'] for f in X])); heads=[]
    for n,f in enumerate(X):
        b.al(); F=b.at(); heads.append(F); b.link(FP+8*n,F); A,E,N=f['actors'],f['events'],f['entries']; ix={e['name']:i for i,e in enumerate(E)}; assert len(ix)==len(E),'two events share a name'
        key=lambda a:a['name']+('/'+a['secondary'] if a.get('secondary') else ''); ai={key(a):i for i,a in enumerate(A)}
        to=lambda k:0xffff if k is None else int(k[1:]) if k[:1]=='#' and k not in ix else ix[k]
        for e in E:                                  # actions and questions an event uses are added to its actor when missing
            if e['type'] in('action','switch'):
                a=A[ai[e['actor']]]; l,w=('actions',e['do']) if e['type']=='action' else ('queries',e['ask'])
                if w not in a[l]: a[l].append(w)
        b.put('4sIII',b'EVFL',0,0,0); b.put('8H',len(A),sum(len(a['actions']) for a in A),sum(len(a['queries']) for a in A),len(E),len(N),0,0,0); h=b.at(); b.put('5Q',0,0,0,0,0); b.text(h,f['name'])
        ap=b.at(); b.link(h+8,ap)
        for a in A: o=b.at(); b.put('6QHHHBB',0,0,0,0,0,0,len(a['actions']),len(a['queries']),a.get('entry',0xffff),a.get('cut',1),0); [b.text(o+8*i,a.get(k) or '') for i,k in enumerate(('name','secondary','argument'))]
        ep=b.at(); b.link(h+16,ep)
        for e in E:
            o=b.at(); t=['action','switch','fork','join','flow'].index(e['type']); v=[(lambda:(to(e['next']),ai[e['actor']],A[ai[e['actor']]]['actions'].index(e['do']))),(lambda:(len(e['cases']),ai[e['actor']],A[ai[e['actor']]]['queries'].index(e['ask']))),(lambda:(len(e['branches']),to(e['join']),0)),(lambda:(to(e['next']),0,0)),(lambda:(to(e['next']),0,0))][t](); b.put('QBB3HQQQ',0,t,0,*v,0,0,0); b.text(o,e['name'])
        for i,a in enumerate(A):
            for k,l in((3,'actions'),(4,'queries')):
                if a[l]:
                    b.al(); q=b.at(); b.d+=bytes(8*len(a[l])); b.link(ap+0x38*i+8*k,q)
                    for z,t in enumerate(a[l]): b.text(q+8*z,t)
            if a.get('params') is not None: b.link(ap+0x38*i+0x28,item(a['params']))
        for i,e in enumerate(E):
            o=ep+0x28*i; t=e['type']
            if t in('action','switch','flow') and e.get('params') is not None: b.link(o+16,item(e['params']))
            if t=='switch' and e['cases']:
                b.al(); q=b.at(); [b.put('IHHQ',int(k),to(v),0,0) for k,v in e['cases'].items()]; b.link(o+24,q)
            if t=='fork': b.al(); q=b.at(); [b.put('H',to(v)) for v in e['branches']]; b.link(o+16,q); b.al()
            if t=='flow': b.text(o+24,e['flow']); b.text(o+32,e['entry'])
        b.link(h+24,dic([n_['name'] for n_ in N])); b.al(); en=b.at(); b.link(h+32,en); b.d+=bytes(0x20*len(N))
        for i,n_ in enumerate(N):
            o=en+0x20*i; fl=n_.get('flows') or []; V=n_.get('vars') or {}; struct.pack_into('<4H',b.d,o+24,len(fl),len(V),to(n_['start']),0)
            if fl: b.al(); q=b.at(); b.put(f'{len(fl)}H',*[ix[k] for k in fl]); b.al(); b.link(o,q)
            if V:
                b.link(o+8,dic(list(V))); b.al(); q=b.at(); b.d+=bytes(16*len(V)); b.link(o+16,q)
                for k,v in enumerate(V.values()):
                    y=v['value']; ty=v['type']; fm='i' if 'int' in ty else 'f' if 'float' in ty else 'I'
                    if isinstance(y,list): b.al(); z=b.at(); b.put(f'{len(y)}{fm}',*y); b.link(q+16*k,z)
                    else: struct.pack_into('<'+fm,b.d,q+16*k,y)
                    struct.pack_into('<HB',b.d,q+16*k+8,len(y) if isinstance(y,list) else 1,ty_ if (ty_:=KIND.index(ty)) else 0)
        b.al()
    b.al(); st=b.at(); names=sorted(b.S,key=lambda t:t.encode()[::-1]); b.put('4s3I',b'STR ',0,0,0); b.S.setdefault('',0); file=x['name']
    if file not in b.S: names.append(file)
    names=['']+[t for t in names if t]; b.put('I',len(names)-1)
    for t in names: b.al(2); b.S[t]=b.at(); e=t.encode(); b.put('H',len(e)); b.d+=e+b'\0'
    for o,t in b.f: struct.pack_into('<Q',b.d,o,b.S[t])
    struct.pack_into('<I',b.d,0x10,b.S[file]+2)
    for F in heads: struct.pack_into('<I',b.d,F+4,st-F)
    b.al(); r=b.at(); struct.pack_into('<I',b.d,0x18,r); P=sorted(set(b.p)); L=[]; i=0
    while i<len(P):
        o=P[i]; m=0
        while i<len(P) and P[i]<o+256 and (P[i]-o)%8==0: m|=1<<(P[i]-o)//8; i+=1
        L.append((o,m))
    b.put('4sIII',b'RELT',r,1,0); b.put('QIIII',0,0,r-2,0,len(L)); [b.put('II',*l) for l in L]; struct.pack_into('<I',b.d,0x1c,b.at()); struct.pack_into('<H',b.d,0x16,heads[0] if heads else 0); return bytes(b.d)
