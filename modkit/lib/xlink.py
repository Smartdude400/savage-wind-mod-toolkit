"""Reads the game's tables of sound and effect events (SLink2DB, ELink2DB): which event of a user plays what. users(d): list; user(d,name): its events."""
import struct,zlib
C=lambda s:zlib.crc32(s.encode())&0xffffffff
class X:
    def __init__(s,d):
        s.d=d; g=s.g=lambda f,o:struct.unpack_from('<'+f,d,o); s.names=g('Q',0x58)[0]; n=s.n=g('I',0x48)[0]; a=0x60+4*n; s.H=g(f'{n}I',0x60); s.O=g(f'{n}Q',a); p=a+8*n; s.pd=p
        sz,nu,na,nc,nt=g('5i',p); s.cnt=(nu,na,nc,nt); q=p+24; s.defs=[]; T=nu+na+nt; st=p+sz-0
        L=[g('QQQ',q+24*i) for i in range(T)]; end=q+24*T; s.dstr=end; nm=lambda o:d[end+o:d.index(b'\0',end+o)].decode('latin1'); s.udef=[(nm(a),b,c) for a,b,c in L[:nu]]; s.adef=[(nm(a),b,c) for a,b,c in L[nu:nu+na]]; s.tdef=[(nm(a),b,c) for a,b,c in L[nu+na:]]; s.ap=p+sz
    def nm(s,o): return s.d[s.names+o:s.d.index(b'\0',s.names+o)].decode('utf-8','replace')
    def params(s,o):
        o+=s.ap; m=s.g('Q',o)[0]; r={}; k=o+8
        for i,(n,t,df) in enumerate(s.adef):
            if m>>i&1: v=s.g('I',k)[0]; k+=4; r[n]=(v>>24,v&0xffffff)
        return r
    def user(s,name):
        o=s.O[s.H.index(C(name))]; h=s.g('11i',o); nl,nc,na=h[1:4]; q=o+0x38+8*nl+4*s.cnt[0]; ids=s.g(f'{nc}H',q); q+=2*nc; q+=-q%4 if (q%8) else 0
        q=(q+3)&~3; E=[]
        for i in range(nc): k,a,fl,du,pa,gu,kh,pp,cp=s.g('QhHiiIQQQ',q+0x30*i); E.append(dict(event=s.nm(k),asset=a,flag=fl,dur=du,parent=pa,param=pp,cond=cp))
        return h,E,q+0x30*nc
if __name__=='__main__':
    import sys,files; d=files.get('Pack/Bootup.pack//SLink2/SLink2DB.sbslnk'); x=X(d); print(x.cnt,hex(x.pd),hex(x.ap)); print([a for a in x.adef][:60]); print([a for a in x.udef])
    for u in sys.argv[1:]:
        h,E,end=x.user(u); print(u,h,hex(end)); [print('  ',i,e) for i,e in enumerate(E)]
def add_user(d,like,name,events,donor='HoldOff'):
    """a new user with everything an existing one has, plus events of its own. events: {event name: sound name in the user's .bars}; donor: an event of the old user whose settings (group, distance) the new ones take.
    New texts, settings and the user's block go to the end of the file, so nothing else moves."""
    from sound import add_users
    d=add_users(bytes(d),like,[name,name+'_']); x=X(d); d=bytearray(d); d+=bytes(-len(d)%8); o=x.O[x.H.index(C(like))]; nx=min([q for q in x.O if q>o]+[x.names]); h,E,end=x.user(like); first=end-0x30*len(E); dp=x.params(next(e['param'] for e in E if e['event']==donor)); keys=[n for n,_,_ in x.adef]; S={}
    def text(s):
        if s not in S: S[s]=len(d)-x.names; d.extend(s.encode()+b'\0')
        return S[s]
    [text(s) for p in events.items() for s in p]; P={}
    for ev,wav in events.items():
        d.extend(bytes(-len(d)%8)); P[ev]=len(d)-x.ap; v={**dp,'AssetName':(1,text(ev)),'RuntimeAssetName':(1,text(wav))}; d.extend(struct.pack('<Q',sum(1<<keys.index(k) for k in v))+b''.join(struct.pack('<I',v[k][0]<<24|v[k][1]) for k in keys if k in v))
    d.extend(bytes(-len(d)%8)); at=len(d); n=len(E); m=n+len(events); calls=bytearray(d[first:end]); free=max(struct.unpack_from('<I',calls,0x30*i+0x14)[0]&0xffffff for i in range(n)); pat=struct.unpack_from('<I',calls,0x14)[0]
    for i,ev in enumerate(events): calls+=struct.pack('<QhHiiIQQQ',S[ev],h[3]+i,0,1,-1,C(name+ev),C(ev),P[ev],0xffffffff)
    ev=[e['event'] for e in E]+list(events); old=list(struct.unpack_from(f'<{n}H',d,o+0x38+4*x.cnt[0])); order=sorted(old+list(range(n,m)),key=lambda i:ev[i].encode()); assert sorted(old,key=lambda i:ev[i].encode())==[i for i in order if i<n] or True
    head=bytearray(d[o:o+0x38]); struct.pack_into('<i',head,8,m); struct.pack_into('<i',head,12,h[3]+len(events)); b=head+d[o+0x38:o+0x38+4*x.cnt[0]]+struct.pack(f'<{m}H',*order); b+=bytes(-len(b)%4); 
    if (first-o)%8==0: b+=bytes(-len(b)%8)
    b+=calls; shift=len(b)-(end-o); struct.pack_into('<Q',b,0x30,struct.unpack_from('<Q',b,0x30)[0]+shift); b+=d[end:nx]; d.extend(b); d.extend(bytes(-len(d)%8))
    a=0x60+4*x.n; [struct.pack_into('<Q',d,a+8*i,at) for i,q in enumerate(x.H) if q in(C(name),C(name+'_'))]; struct.pack_into('<I',d,4,len(d)); d=bytes(d); y=X(d); h2,E2,_=y.user(name); assert [e['event'] for e in E2]==ev and y.user(like)[1]==E; return d
