"""BNTX read + block-linear swizzle + BC1/BC4/BC5 decode/encode (numpy)."""
import struct, numpy as np
BPB={0x1a:8,0x1b:16,0x1c:16,0x1d:8,0x1e:16,0x20:16}
def gob_index(w,h,bpb,bh):
    """byte offset of each block (y,x) in block linear layout; w,h in blocks"""
    y,x=np.mgrid[0:h,0:w]; xb=x*bpb; bhl=1<<bh
    wg=(w*bpb+63)//64
    off=(y//(8*bhl))*(512*bhl*wg)+(xb//64)*512*bhl+((y%(8*bhl))//8)*512
    xx=xb%64; yy=y%8
    return off+((xx%64)//32)*256+((yy%8)//2)*64+((xx%32)//16)*32+(yy%2)*16+xx%16
def mips(t):
    r=[]; w,h,bh=t['w'],t['h'],t['bh']
    for m in range(t['mips']):
        bw,bhh=max(1,((w>>m) or 1)+3>>2),max(1,((h>>m) or 1)+3>>2); b=bh
        while b>0 and bhh<=8*(1<<(b-1)): b-=1
        r.append((bw,bhh,b))
    return r
def read(d,B):
    u=lambda f,o:struct.unpack_from('<'+f,d,B+o); n=u('I',0x24)[0]; arr=u('Q',0x28)[0]; out={}
    for i in range(n):
        o=u('Q',arr+i*8)[0]; h=o+16; fl,dim,tm,sw,nm,ns,fmt,acc,w,ht,dep,al,l1,l2=u('BBHHHIIIiiiiii',h); isz,=u('I',h+0x40); q=u('8Q',h+0x50); nl=u('H',q[0])[0]
        name=d[B+q[0]+2:B+q[0]+2+nl].decode(); out[name]=dict(w=w,h=ht,mips=nm,fmt=fmt,bh=l1,size=isz,comp=u('I',h+0x48)[0],off=[B+x for x in u(f'{nm}Q',q[2])],brti=B+o)
    return out
def unsw(d,t,m):
    bw,bh,b=mips(t)[m]; bp=BPB[t['fmt']>>8]; idx=gob_index(bw,bh,bp,b)
    a=np.frombuffer(d,np.uint8); return a[(t['off'][m]+idx)[...,None]+np.arange(bp)]
def sw(blocks,t,m,out):
    bw,bh,b=mips(t)[m]; bp=BPB[t['fmt']>>8]; idx=gob_index(bw,bh,bp,b); out[(idx[...,None]+np.arange(bp)).ravel()]=blocks.reshape(-1)
def _join(px,w,h): bh,bw=px.shape[:2]; return px.transpose(0,2,1,3,4).reshape(bh*4,bw*4,-1)[:h,:w]
def dbc1(b,w,h):
    c=b[...,:4].copy().view('<u2').astype(int); f=lambda v:np.stack([(v>>11)*255/31,((v>>5)&63)*255/63,(v&31)*255/31],-1)
    a,e=f(c[...,0]),f(c[...,1]); four=(c[...,0]>c[...,1])[...,None]
    pal=np.stack([a,e,np.where(four,(2*a+e)/3,(a+e)/2),np.where(four,(a+2*e)/3,0)],-2)
    bits=b[...,4:8].copy().view('<u4')[...,0]; ix=(bits[...,None]>>(2*np.arange(16,dtype=np.uint32)))&3
    return _join(np.take_along_axis(pal,ix[...,None].astype(int),-2).reshape(*b.shape[:2],4,4,3),w,h)
def dbc4(b,w,h):
    a,e=b[...,0].astype(float),b[...,1].astype(float); g=a>e
    p=[a,e]+[np.where(g,((7-i)*a+i*e)/7,((5-i)*a+i*e)/5 if i<5 else (0 if i==5 else 255)) for i in range(1,7)]; pal=np.stack(p,-1)
    v=sum(b[...,2+i].astype(np.uint64)<<np.uint64(8*i) for i in range(6)); ix=(v[...,None]>>(np.uint64(3)*np.arange(16,dtype=np.uint64)))&np.uint64(7)
    return _join(np.take_along_axis(pal,ix.astype(int),-1).reshape(*b.shape[:2],4,4,1),w,h)
def decode(d,t,m=0):
    b=unsw(d,t,m); w,h=max(1,t['w']>>m),max(1,t['h']>>m); k=t['fmt']>>8
    if k==0x1a: return dbc1(b,w,h)
    if k==0x1d: return dbc4(b,w,h)
    if k==0x1e: return np.concatenate([dbc4(b[...,:8],w,h),dbc4(b[...,8:],w,h)],-1)
    raise ValueError(hex(k))
def _blk(im): h,w,c=im.shape; H,W=(h+3)//4*4,(w+3)//4*4; im=np.pad(im,((0,H-h),(0,W-w),(0,0)),'edge'); return im.reshape(H//4,4,W//4,4,c).transpose(0,2,1,3,4).reshape(H//4,W//4,16,c).astype(float)
def ebc1(im):
    p=_blk(im); mu=p.mean(2,keepdims=True); q=p-mu; cov=np.einsum('...ki,...kj->...ij',q,q); v=np.linalg.eigh(cov)[1][...,-1]
    t=np.einsum('...ki,...i->...k',q,v); lo,hi=t.min(-1),t.max(-1); a=mu[...,0,:]+v*hi[...,None]; e=mu[...,0,:]+v*lo[...,None]
    def q565(x): x=np.clip(x,0,255); return (np.rint(x[...,0]*31/255).astype(int)<<11)|(np.rint(x[...,1]*63/255).astype(int)<<5)|np.rint(x[...,2]*31/255).astype(int)
    c0,c1=q565(a),q565(e); c0,c1=np.maximum(c0,c1),np.minimum(c0,c1)
    f=lambda v:np.stack([(v>>11)*255/31,((v>>5)&63)*255/63,(v&31)*255/31],-1); A,E=f(c0),f(c1)
    pal=np.stack([A,E,(2*A+E)/3,(A+2*E)/3],-2); ix=((p[...,None,:]-pal[...,None,:,:])**2).sum(-1).argmin(-1); ix=np.where((c0==c1)[...,None],0,ix)
    bits=(ix.astype(np.uint32)<<(2*np.arange(16,dtype=np.uint32))).sum(-1).astype('<u4')
    o=np.zeros((*c0.shape,8),np.uint8); o[...,0]=c0&255; o[...,1]=c0>>8; o[...,2]=c1&255; o[...,3]=c1>>8; o[...,4:]=bits[...,None].copy().view(np.uint8); return o
def ebc4(im):
    p=_blk(im)[...,0]; a=np.rint(p.max(-1)).clip(0,255); e=np.rint(p.min(-1)).clip(0,255); pal=np.stack([a,e]+[((7-i)*a+i*e)/7 for i in range(1,7)],-1)
    ix=np.abs(p[...,None]-pal[...,None,:]).argmin(-1); ix=np.where((a==e)[...,None],0,ix).astype(np.uint64)
    v=np.bitwise_or.reduce(ix<<(np.uint64(3)*np.arange(16,dtype=np.uint64)),-1); o=np.zeros((*a.shape,8),np.uint8); o[...,0]=a; o[...,1]=e
    for i in range(6): o[...,2+i]=(v>>np.uint64(8*i))&np.uint64(255)
    return o
def encode(im,fmt):
    k=fmt>>8; im=im.astype(float)
    return ebc1(im) if k==0x1a else ebc4(im) if k==0x1d else np.concatenate([ebc4(im[...,:1]),ebc4(im[...,1:2])],-1)
PLAIN={0x0b:4,0x02:1,0x07:2,0x09:2}
def picture(d,t):
    """first size of a texture as RGBA (uint8), with the channels placed as the game reads them"""
    k=t['fmt']>>8; w,h=t['w'],t['h']
    if k in PLAIN:
        b=PLAIN[k]; gi=gob_index(w,h,b,t['bh']); a=np.frombuffer(d,np.uint8)[t['off'][0]:][:t['size']]; p=a[gi[...,None]+np.arange(b)]
        if k==0x07: v=p[...,0].astype(int)|p[...,1].astype(int)<<8; p=np.dstack([(v&31)*255//31,(v>>5&63)*255//63,(v>>11)*255//31])
        if k==0x02 or k==0x09: p=p.astype(int)
    elif k==0x1c: b=unsw(d,t,0); p=np.dstack([dbc1(b[...,8:],w,h),dbc4(b[...,:8],w,h)])
    elif k==0x1a: p=np.dstack([decode(d,t),holes(d,t)])
    else: p=decode(d,t)
    p=np.asarray(p).clip(0,255); c=[np.zeros((h,w)),np.full((h,w),255)]+[p[...,i] if i<p.shape[2] else np.zeros((h,w)) for i in range(4)]; return np.dstack([c[min(t['comp']>>8*i&255,5)] for i in range(4)]).astype(np.uint8)
def holes(d,t):
    """alpha of a BC1 picture: 0 where a block says 'nothing here'"""
    b=unsw(d,t,0); c=b[...,:4].copy().view('<u2'); ix=(b[...,4:8].copy().view('<u4')[...,0][...,None]>>(2*np.arange(16,dtype=np.uint32)))&3; a=np.where((c[...,0]<=c[...,1])[...,None]&(ix==3),0,255); return _join(a.reshape(*b.shape[:2],4,4,1),t['w'],t['h'])
def replace(d,name,im):
    """puts an RGBA picture (uint8, h x w x 4) over an existing texture of the file, which must be at least as big in bytes. Returns the new file.
    Only for textures without smaller copies (mips) and only over one the game does not need any more"""
    B=d.index(b'BNTX'); d=bytearray(d); t=read(d,B)[name]; h,w=im.shape[:2]; bh=0
    while bh<4 and h>8<<bh: bh+=1
    n=(w*4+63)//64*512*(1<<bh)*-(-h//(8<<bh)); assert len(t['off'])==1 and n<=t['size'],f'needs {n} bytes, {name} has {t["size"]}'
    a=np.zeros(t['size'],np.uint8); gi=gob_index(w,h,4,bh); a[(gi[...,None]+np.arange(4)).ravel()]=im.reshape(-1); o=t['off'][0]; d[o:o+t['size']]=a.tobytes(); q=t['brti']+16
    struct.pack_into('<I',d,q+0xc,0xb06); struct.pack_into('<ii',d,q+0x14,w,h); struct.pack_into('<i',d,q+0x24,bh); struct.pack_into('<I',d,q+0x40,n); struct.pack_into('<I',d,q+0x48,0x5040302); return bytes(d)
