import struct
class A:
    def __init__(s,d): s.d=d
    def u(s,f,o): r=struct.unpack_from('<'+f,s.d,o); return r[0] if len(r)==1 else r
    def st(s,o): return s.d[o+2:o+2+s.u('H',o)].decode() if o else ''
    def curve(s,c):
        u=s.u; fl,n=u('2H',c+0x10); ft,kt,ct=fl&3,fl>>2&3,fl>>4&7; tg=u('I',c+0x14); st,en,sc=u('3f',c+0x18); of=u('f',c+0x24); de=u('f',c+0x28); fp,kp=u('2Q',c)
        fr=[u({0:'f',1:'h',2:'B'}[ft],fp+i*{0:4,1:2,2:1}[ft])/({0:1,1:32,2:1}[ft]) for i in range(n)]; per={0:4,1:2}.get(ct,1); f={0:'f',1:'h',2:'b'}[kt]; z={0:4,1:2,2:1}[kt]
        ks=[[u(f,kp+(i*per+j)*z) for j in range(per)] for i in range(n)]
        return dict(pos=c,flags=hex(fl),type=ct,ft=ft,kt=kt,target=tg,start=st,end=en,scale=sc,offset=of,delta=de,frames=fr,keys=ks,vals=[round(k[0]*sc+of,3) for k in ks] if ct<4 else ks,fp=fp,kp=kp)
    def anims(s):
        u=s.u; b=u('Q',0x48)
        for i in range(u('H',0xc0)):
            o=b+0x78*i; mats=[]
            for m in range(u('H',o+0x64)):
                q=u('Q',o+0x30)+0x40*m; P=[]
                for k in range(u('H',q+0x32)): e=u('Q',q+8)+0x18*k; P.append((s.st(u('Q',e)),u('6H',e+8)))
                mats.append((s.st(u('Q',q)),P,[s.curve(u('Q',q+0x18)+0x30*k) for k in range(u('H',q+0x38))],[u('If',u('Q',q+0x20)+8*k) for k in range(u('H',q+0x36))]))
            yield o,s.st(u('Q',o+0x10)),u('I',o+0x60),u('I',o+0x68),mats
if __name__=='__main__':
    import sys
    for f in sys.argv[1:]:
        for o,n,fl,fr,M in A(open(f,'rb').read()).anims():
            print(f'== {n} frames {fr} flags {fl:#x}')
            for m,P,C,K in M: print('  ',m,P); [print('      curve',c['flags'],'tgt',hex(c['target']),c['start'],c['end'],list(zip([round(x,1) for x in c['frames']],c['vals']))[:14]) for c in C]; print('      const',[(hex(a),round(b,3)) for a,b in K])
