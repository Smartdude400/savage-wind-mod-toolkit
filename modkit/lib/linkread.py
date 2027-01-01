import struct,numpy as np
from fmaa import A
class M(A):
    def model(s,i=0):
        u=s.u; m=u('Q',0x28)+0x78*i; k=u('Q',m+0x20); nb=u('H',k+0x3c); bp=u('Q',k+0x18); ns,nr=u('2H',k+0x3e); fl=u('I',k+0x38)
        B=[dict(name=s.st(u('Q',bp+0x50*j)),parent=u('h',bp+0x50*j+0x1a),flags=u('I',bp+0x50*j+0x24),srt=u('10f',bp+0x50*j+0x28)) for j in range(nb)]; mb=list(struct.unpack_from(f'<{ns+nr}H',s.d,u('Q',k+0x20)))
        info=u('Q',0x90); G=u('Q',info+8) if info else 0; S=[]; vt,sh,mt=u('Q',m+0x28),u('Q',m+0x30),u('Q',m+0x40); MN=[s.st(u('Q',mt+184*j+0x10)) for j in range(u('H',m+0x6c))]; TX=[]
        for j in range(u('H',m+0x6c)):
            o=mt+184*j; nt=u('B',o+0xa9); ns_=u('B',o+0xa8); t=[s.st(u('Q',u('Q',o+0x38)+8*q)) for q in range(nt)] if nt else []; di=u('Q',o+0x50); sm=[s.st(u('Q',di+8+16*(q+1)+8)) for q in range(ns_)] if di else []; TX.append(list(zip(sm,t)))
        for j in range(u('H',m+0x6a)):
            o=sh+112*j; v=vt+96*u('H',o+0x62); n=u('I',v+0x58); q=G+u('I',v+0x50); bs=[]
            for b in range(u('B',v+0x55)): z=u('I',u('Q',v+0x38)+16*b); q=(q+7)&~7; bs.append((q,z,u('I',u('Q',v+0x40)+16*b))); q+=z
            At={}
            for a in range(u('B',v+0x54)):
                p=u('Q',v+0x10)+16*a; nm=s.st(u('Q',p)); f=u('H',p+8); of,b=u('2H',p+12); st,z,sd=bs[b]; raw=np.frombuffer(s.d,np.uint8,z,st).reshape(n,sd)[:,of:]; F={0x1505:('<f2',4,0),0x1805:('<f4',3,0),0x1201:('<u2',2,65535),0x1202:('<i2',2,32767),0x1205:('<f2',2,0),0x901:('u1',2,255),0x902:('i1',2,127),0x903:('u1',2,-1),0xb01:('u1',4,255),0xb02:('i1',4,127),0xb03:('u1',4,-1),0x203:('u1',1,-1),0x201:('u1',1,255),0x1705:('<f4',2,0),0x1f05:('<f4',4,0)}
                if f==0xe02: x=raw[:,:4].copy().view('<u4')[:,0].astype(np.int64); At[nm]=np.stack([(((x>>h)&1023)^512)-512 for h in(0,10,20)],1)/511; continue
                if f not in F: print('  unknown format',nm,hex(f)); continue
                t,c,dv=F[f]; w=np.dtype(t).itemsize*c; x=raw[:,:w].copy().view(t).reshape(n,c); At[nm]=x.astype(int) if dv==-1 else x.astype(float)/(dv or 1)
            l=u('Q',o+0x20); ni,fv=u('I',l+0x2c),u('I',l+0x30); fm=u('I',l+0x28); ix=np.frombuffer(s.d,{0:'u1',1:'<u2',2:'<u4'}[fm],ni,G+u('I',l+0x20)).reshape(-1,3).astype(int)+fv
            S.append(dict(name=s.st(u('Q',o+0x10)),mat=MN[u('H',o+0x5e)],tex=TX[u('H',o+0x5e)],bone=u('H',o+0x60),skin=u('B',o+0x66),at=At,ix=ix))
        return dict(name=s.st(u('Q',m+0x10)),bones=B,mb=mb,ns=ns,flags=fl,shapes=S)
    def clips(s):
        u=s.u; b=u('Q',0x38); return {s.st(u('Q',b+0x60*i+0x10)):b+0x60*i for i in range(u('H',0xbe))}
    def clip(s,o):
        u=s.u; nb=u('H',o+0x58); ba=u('Q',o+0x30); R=[]
        for i in range(nb):
            q=ba+0x28*i; fl=u('I',q+0x18); nc=u('B',q+0x1e); cv=[s.curve(u('Q',q+8)+0x30*k) for k in range(nc)]; bd=u('Q',q+0x10); k=0; base={}
            for bit,n,c in((3,'s',3),(4,'r',4),(5,'t',3)):
                if fl>>bit&1: base[n]=struct.unpack_from(f'<{c}f',s.d,bd+4*k); k+=c
            R.append((s.st(u('Q',q)),fl,base,cv))
        return dict(flags=u('I',o+0x48),frames=u('i',o+0x4c),bones=R)
def ev(c,f):
    F=c['frames']; f=min(max(f,F[0]),F[-1]); i=min(max(int(np.searchsorted(F,f,'right'))-1,0),len(F)-1); k=c['keys'][i]; n=F[min(i+1,len(F)-1)]-F[i]; t=(f-F[i])/n if n else 0; s,o=c['scale'],c['offset']
    return sum(k[j]*t**j for j in range(4))*s+o if c['type']==0 else (k[0]+k[1]*t)*s+o if c['type']==1 else k[0]*s+o
if __name__=='__main__':
    for f in ('Link','Armor_Default','pa'):
        import os; a=M(open(f'raw/{f}.sbfres' if os.path.exists(f'raw/{f}.sbfres') else f'raw/{f}.bfres','rb').read()); m=a.model(); print(f,m['name'],len(m['bones']),'bones flags',hex(m['flags']),'smooth',m['ns'])
        for h in m['shapes']: print('   ',h['name'],h['mat'],'skin',h['skin'],'bone',h['bone'],len(h['ix']),list(h['at']),[t for _,t in h['tex']][:3])
        if f=='Link': print([(b['name'],m['bones'][b['parent']]['name'] if b['parent']>=0 else None) for b in m['bones']])
    c=a.clips(); print(len(c)); print([n for n in c if 'Lsword' in n or 'LSword' in n][:120])
    w=[n for n in c if 'Lsword' in n and 'Wait' in n]
    if w: k=a.clip(c[w[0]]); print(w[0],hex(k['flags']),k['frames'],[(b[0],hex(b[1]),{x:[round(v,2) for v in y] for x,y in b[2].items()},[(hex(q['target']),q['type'],q['kt'],len(q['frames'])) for q in b[3]]) for b in k['bones'][:7]])
