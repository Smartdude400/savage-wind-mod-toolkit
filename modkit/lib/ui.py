"""Own panels on the game's main screen: pictures made elsewhere (Blender) and texts in the game's font. Your C program fills in texts (set_text) and shows or hides panes (pane, show).
u=Screen(bootup bytes); t=u.texture('Nt_GamePadBGJPja_01^r',rgba picture); m=u.picture_material('M_My',t); u.panel('N_My_00',x,y,[u.pic(...),u.text(...)]); bytes,size=u.save()
The screen is 1280 x 720 with 0,0 in the middle and y up. uv: pixels in your picture (x0,y0,x1,y1). org: 0 middle, 1 left, 2 right."""
import struct; from nx import sarc; from fast import dec,enc; from sound import sarc_like; import bntx
def secs(d):
    o=struct.unpack_from('<H',d,6)[0]; r=[]
    for _ in range(struct.unpack_from('<H',d,16)[0]): z=struct.unpack_from('<I',d,o+4)[0]; r.append([d[o:o+4],bytes(d[o+8:o+z])]); o+=z
    return r
def names(b): n=struct.unpack_from('<H',b)[0]; return [b[4+struct.unpack_from('<I',b,4+4*i)[0]:].split(b'\0')[0].decode() for i in range(n)]
def strlist(L):
    h=b''; s=b''
    for x in L: h+=struct.pack('<I',4*len(L)+len(s)); s+=x.encode()+b'\0'
    r=struct.pack('<HH',len(L),0)+h+s; return r+bytes(-len(r)%4)
def mats(b): n=struct.unpack_from('<H',b)[0]; of=list(struct.unpack_from(f'<{n}I',b,4))+[len(b)+8]; return [b[of[i]-8:of[i+1]-8] for i in range(n)]
def matsec(M):
    h=b''; s=b''
    for x in M: h+=struct.pack('<I',12+4*len(M)+len(s)); s+=x
    return struct.pack('<HH',len(M),0)+h+s
def base(name,x,y,w,h,org=0,alpha=255,vis=1): return struct.pack('<4B24s8s10f',vis,org,alpha,0,name.encode(),b'',x,y,0,0,0,0,1,1,w,h)
class Screen:
    P='blyt/MainScreen_00.bflyt'; K='Layout/Common.sblarc'
    def __init__(s,bootup):
        s.boot=bootup; s.B=sarc(bootup); s.raw=dec(s.B[s.K]); s.A=sarc(s.raw); s.d=s.A[s.P]; s.S=secs(s.d); AP=secs(s.A['blyt/PaArrowPointer_00.bflyt']); m=mats(next(b for a,b in AP if a==b'mat1')); s.tx=next(b for a,b in AP if a==b'txt1' and b'T_BowNum_00' in b); s.TM=next(x for x in m if x.startswith(b'T_BowNum_00\0')); s.PM=next(x for x in m if x.startswith(b'P_Sh_00\0')); s.M=mats(next(b for a,b in s.S if a==b'mat1')); s.size={}
        g=next((b for a,b in s.S if a==b'txl1'),None); s.T=names(g) if g else []; g=next((b for a,b in s.S if a==b'fnl1'),None); s.F=names(g) if g else []
        if 'NormalS_00.bffnt' not in s.F: s.F.append('NormalS_00.bffnt')
    def texture(s,spot,im):
        s.A['timg/__Combined.bntx']=bntx.replace(s.A['timg/__Combined.bntx'],spot,im); assert spot not in s.T,'another mod uses this place already'; s.T.append(spot); s.size[len(s.T)-1]=im.shape[1],im.shape[0]; return len(s.T)-1
    def text_material(s,name,col): m=bytearray(s.TM); m[:28]=name.encode().ljust(28,b'\0'); m[40:44]=bytes((*col,255)); m[36:40]=bytes(4); s.M.append(bytes(m)); return len(s.M)-1
    def picture_material(s,name,t): m=bytearray(s.PM); m[:28]=name.encode().ljust(28,b'\0'); m[36:44]=bytes((0,0,0,0,255,255,255,255)); struct.pack_into('<H',m,44,t); s.M.append(bytes(m)); s.size['m',len(s.M)-1]=s.size[t]; return len(s.M)-1
    def text(s,name,x,y,w,h,m,t,size,org=1,n=36,slant=.144):
        q=bytearray(s.tx); q[:4]=bytes((1,org,255,q[3])); assert len(name)<24; q[4:28]=name.encode().ljust(24,b'\0'); struct.pack_into('<2f',q,36,x,y); struct.pack_into('<2f',q,68,w,h); a=(t+'\0').encode('utf-16le').ljust(2*n,b'\0'); assert len(a)==2*n and n%2==0; f=s.F.index('NormalS_00.bffnt'); struct.pack_into('<4H',q,76,2*n,2*n,m,f); q[84]=org; q[85]=org; q[86]=0x24 if org!=1 else 0x26; struct.pack_into('<f',q,88,slant); struct.pack_into('<2f',q,104,size*.8,size); i=b'@'+name.encode()+b'\0'; i+=bytes(-len(i)%4); struct.pack_into('<I',q,120,0xa8+len(a)); return [b'txt1',bytes(q[:0xa0])+a+i]
    def pic(s,name,x,y,w,h,m,uv,org=0): W,H=s.size['m',m]; a,b,c,d=uv[0]/W,uv[1]/H,uv[2]/W,uv[3]/H; return [b'pic1',base(name,x,y,w,h,org)+b'\xff'*16+struct.pack('<HBB',m,1,0)+struct.pack('<8f',a,b,c,b,a,d,c,d)]
    def panel(s,name,x,y,kids,into='N_All_00',vis=0):
        j=next(j for j,(a,b) in enumerate(s.S) if a==b'pan1' and b[4:28].split(b'\0')[0]==into.encode()); dep=0
        for e in range(j+1,len(s.S)):
            dep+=(s.S[e][0]==b'pas1')-(s.S[e][0]==b'pae1')
            if dep==0: break
        s.S[e:e]=[[b'pan1',base(name,x,y,30,40,vis=vis)],[b'pas1',b''],*kids,[b'pae1',b'']]
    def save(s):
        """the new Bootup.pack and the size of the screen file for the size table"""
        s.S=[x for x in s.S if x[0] not in(b'txl1',b'fnl1')]; i=next(j for j,(a,b) in enumerate(s.S) if a==b'mat1'); s.S[i][1]=matsec(s.M); s.S[i:i]=[[b'txl1',strlist(s.T)],[b'fnl1',strlist(s.F)]]; o=b''.join(a+struct.pack('<I',len(b)+8)+b for a,b in s.S); assert all(len(b)%4==0 for _,b in s.S); hs=struct.unpack_from('<H',s.d,6)[0]; h=bytearray(s.d[:hs]); struct.pack_into('<I',h,12,hs+len(o)); struct.pack_into('<H',h,16,len(s.S)); s.A[s.P]=bytes(h)+o; n=sarc_like(s.raw,s.A); assert sarc(n)==s.A; s.B[s.K]=enc(n,0x1000); b=sarc_like(s.boot,s.B); assert sarc(b)==s.B; return b,len(n)
