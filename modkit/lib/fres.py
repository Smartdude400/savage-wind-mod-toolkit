import struct,sys
from pathlib import Path
class F:
    def __init__(s,p): s.d=bytearray(Path(p).read_bytes())
    def u(s,f,o): r=struct.unpack_from('<'+f,s.d,o); return r[0] if len(r)==1 else r
    def st(s,o):
        n=s.u('H',o); return s.d[o+2:o+2+n].decode()
def dump(p):
    f=F(p); u=f.u; print('==',p); print('hdr u64',[hex(x) for x in u('26Q',0)]); m=u('Q',0x28)
    print('FMDL',f.st(u('Q',m+0x10)),[hex(x) for x in u('11Q',m+0x10)],u('4H2I',m+0x68))
    vtx,shp,mat,sk=u('Q',m+0x28),u('Q',m+0x30),u('Q',m+0x40),u('Q',m+0x20)
    nv,ns,nm=u('3H',m+0x68)
    for i in range(nv):
        o=vtx+i*96; print('FVTX',i,[hex(x) for x in u('8Q',o+0x10)],u('i2BH2I',o+0x50)); na,nb=u('2B',o+0x54)
        for a in range(na): q=u('Q',o+0x10)+a*16; print('   attr',f.st(u('Q',q)),'fmt',hex(u('>H'[1:],q+8)),'off,buf',u('2H',q+12))
        for b in range(nb): print('   buf size',u('4I',u('Q',o+0x38)+b*16),'stride',u('4I',u('Q',o+0x40)+b*16))
    for i in range(ns):
        o=shp+i*112; print('FSHP',i,f.st(u('Q',o+0x10)),[hex(x) for x in u('9Q',o+0x18)],hex(u('I',o+0x58)),u('5H',o+0x5c),u('6B',o+0x66))
        for l in range(u('B',o+0x67)): q=u('Q',o+0x20)+l*56; print('   mesh',[hex(x) for x in u('4Q',q)],u('5I2H',q+0x20),'sub',[u('2I',u('Q',q)+k*8) for k in range(u('H',q+0x34))])
        nb=sum(u('H',u('Q',o+0x20)+l*56+0x34)+1 for l in range(u('B',o+0x67))); print('   bound',[tuple(round(x,3) for x in u('6f',u('Q',o+0x40)+k*24)) for k in range(nb)],'rad',u('4f',u('Q',o+0x48)))
    for i in range(nm):
        o=mat+i*184; print('FMAT',i,f.st(u('Q',o+0x10)),[hex(x) for x in u('19Q',o+0x18)])
    print('FSKL',[hex(x) for x in u('11Q',sk+0x10)],u('2I6H',sk+0x10-0x0+0x40))
    print(bytes(f.d[sk:sk+112]).hex())
    rl=u('I',0x18); print('RLT',hex(rl),'n',u('I',rl+8)); n=u('I',rl+8)
    for k in range(n): print('  sec',[hex(x) for x in u('QIIII',rl+16+k*24)])
    print('fsize',hex(u('I',0x1c)),hex(len(f.d)))
    return f
if __name__=='__main__':
    for n in sys.argv[2:]: dump(Path(sys.argv[1])/'raw'/f'{n}.bfres')
