"""Checks a Switch model/texture file against the layout rules in SWMM+'s writer, and simulates the loader's relocation."""
import struct; from pathlib import Path; from nx import yaz0_dec; from rlt import ptrs
def check(d,name):
    bad=[]; u=lambda f,o:(lambda r:r[0] if len(r)==1 else r)(struct.unpack_from('<'+f,d,o)); ok=lambda c,t:bad.append(t) if not c else None
    r=u('I',0x18); ok(d[r:r+4]==b'_RLT','table magic'); ok(u('I',r+4)==r,'table own position'); ok(u('I',0x1c)==len(d),'file size'); n=u('I',r+8); ok(n==(5 if d[:4]==b'FRES' else 2),'section count')
    sec=[u('IIII',r+16+k*24+8) for k in range(n)]; P=ptrs(d,r); out=bytearray(d); base=0x7200000000; delta=u('I',0x18)-u('I',r+4)
    for s,p in P:
        v=u('Q',p); a,z=sec[s][:2]; ok(p+8<=r,'pointer outside'); ok(v==0 or a<=v<=a+z,f'{hex(p)}->{hex(v)} outside section {s}')
        q=p+delta
        if v: struct.pack_into('<Q',out,q,base+v)
    listed={p for _,p in P}
    if d[:4]==b'FRES':
        sb=d.index(b'_STR'); ok(u('I',sb+8)==r-sb,'string block size'); ok(sec[0][0]==0,'section 0')
        ok(u('Q',0xb0)==sb+0x14,'string pool pointer')
        if u('Q',0x28):
            bi=u('Q',0x90); g=u('Q',bi+8); rg=u('I',bi+4); ok(rg%0x1000==0 and g%0x1000==0,'buffer alignment'); ok(sec[1][0]==g and sec[1][0]+sec[1][1]==sec[2][0] and sec[2][0]+sec[2][1]==g+rg==sec[3][0],'buffer sections')
            ok(sec[3][1]==0x120 and sec[4][0]+sec[4][1]==r,'end sections'); m=u('Q',0x28); nv,ns,nm=u('3H',m+0x68); tot=0; ib=vb=0
            for i in range(nv):
                v=u('Q',m+0x28)+96*i; c=u('I',v+0x58); tot+=c; q=u('i',v+0x50); ok(d[v:v+4]==b'FVTX' and q%8==0 and q>=sec[1][1],'vertex start')
                for b in range(u('B',v+0x55)): z=u('I',u('Q',v+0x38)+16*b); ok(z==c*u('I',u('Q',v+0x40)+16*b),'vertex size'); q=(q+7&~7)+z
                ok(q<=rg,'vertex end'); vb=max(vb,q)
            ok(tot<=u('I',m+0x70),'total vertices'); last=0
            for i in range(ns):
                o=u('Q',m+0x30)+112*i; ok(d[o:o+4]==b'FSHP','shape'); c=u('I',u('Q',m+0x28)+96*u('H',o+0x62)+0x58)
                for l in range(u('B',o+0x67)):
                    q=u('Q',o+0x20)+56*l; at,pr,fm,cn,fv=u('5I',q+0x20); ok(at%8==0 and at>=last and at+cn*2<=sec[1][1],'index range'); last=at+cn*2; ok(u('I',u('Q',q+0x18))==cn*2,'index size'); ix=struct.unpack_from(f'<{cn}H',d,g+at); ok(max(ix)+fv<c,'index beyond vertices'); ok(sum(u('I',u('Q',q)+8*k+4) for k in range(u('H',q+0x34)))==cn,'sub mesh')
                    ok(all(x in listed for x in(q,q+8,q+16,q+24)),'mesh pointers listed')
        # after the loader's pass the header and model must hold real addresses
        for o in (0x28,0x90,0xf0):
            v=u('Q',o)
            if v and o in listed: ok(struct.unpack_from('<Q',out,o)[0]==base+v,f'header {hex(o)} not converted')
    print(('OK  ' if not bad else 'BAD ')+name,len(P),'pointers',sorted(set(bad))[:6]); return not bad
def both(d,name):
    a=check(d,name)
    if name.endswith('.Tex') : z=struct.unpack_from('<Q',d,0xf8)[0]; a&=check(d[0x1000:0x1000+z],name+' (textures)')
    return a
if __name__=='__main__':
    R,M=map(Path,sys.argv[1:3]); g=True
    for n in ('015','060','013','024','041','054'):
        for x in ('','.Tex'): g&=both(yaz0_dec((R/f'Model/Weapon_Lsword_{n}{x}.sbfres').read_bytes()),f'original {n}{x}')
    print('--- previous build (should fail)'); [both(yaz0_dec((M/f'modout3/romfs/Model/Weapon_Lsword_115{x}.sbfres').read_bytes()),'old axe'+x) for x in ('','.Tex')]
    print('--- new build'); k=all([both(yaz0_dec((M/f'modout4/romfs/Model/Weapon_Lsword_115{x}.sbfres').read_bytes()),'new axe'+x) for x in ('','.Tex')]); print('RESULT originals',g,'axe',k); sys.exit(not(g and k))
