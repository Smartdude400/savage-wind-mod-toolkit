"""Reads the game's sound files (FWAV) into plain samples."""
import struct,numpy as np
def fwav_read(b):
    """-> (samples as float, mono mix), rate"""
    u=lambda f,o:struct.unpack_from('<'+f,b,o); n=u('H',16)[0]; R={u('H',20+12*i)[0]:u('I',24+12*i)[0] for i in range(n)}; I,D=R[0x7000]+8,R[0x7001]+8
    enc,loop,_,rate,ls,N,_=u('BBHIIII',I); T=I+20; nc=u('I',T)[0]; out=[]
    for c in range(nc):
        ci=T+u('I',T+4+8*c+4)[0]; so=D+u('I',ci+4)[0]
        if enc==1: x=np.frombuffer(b,'<i2',N,so).astype(float)
        elif enc==0: x=np.frombuffer(b,'i1',N,so).astype(float)*256
        elif enc==2:
            a=ci+u('I',ci+12)[0]; co=u('16h',a); _,h1,h2=u('Hhh',a+32); o=[]; p=so
            for f in range(-(-N//14)):
                hd=b[p]; s=1<<(hd&15); k=hd>>4; c1,c2=co[2*k],co[2*k+1]
                for i in range(14):
                    q=b[p+1+i//2] if p+1+i//2<len(b) else 0; q=q>>4 if i%2==0 else q&15; q=q-16 if q>7 else q
                    v=((q*s<<11)+1024+c1*h1+c2*h2)>>11; v=max(-32768,min(32767,v)); h2,h1=h1,v; o.append(v)
                p+=8
            x=np.array(o[:N],float)
        else: raise ValueError(enc)
        out.append(x/32768)
    return np.mean(out,0),rate
