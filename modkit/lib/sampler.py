"""Which of the game's routines run right now, and how often: samples the running test copy.   python sampler.py [seconds]    prints the busiest routines per thread
Needs the test copy started by this kit. The game's own 'sample' command writes places in the translated program; this turns them back into the addresses used everywhere else."""
import sys,struct,time,bisect,collections; import bench; from paths import *; B=0x7000000000
import numpy as np
def table():
    """(host places sorted, their routines): both taken from the translated program itself"""
    d=(bench.D/'extracted/swgame.dll').read_bytes(); pe=struct.unpack_from('<I',d,0x3c)[0]; n=struct.unpack_from('<H',d,pe+6)[0]; opt=struct.unpack_from('<H',d,pe+20)[0]; o=pe+24; base=struct.unpack_from('<Q',d,o+24)[0]
    S=[struct.unpack_from('<IIII',d,o+opt+40*i+8) for i in range(n)]; off=lambda r:next(r-v+p for vs,v,rs,p in S if v<=r<v+max(vs,rs)); e=off(struct.unpack_from('<I',d,o+112)[0]); t=struct.unpack_from('<I',d,off(struct.unpack_from('<I',d,e+28)[0]))[0]
    q=struct.unpack_from('<Q',d,off(t+7+struct.unpack_from('<i',d,off(t)+3)[0])+16)[0]; m=struct.unpack_from('<7Q',d,off(q-base)); n=(m[5]-m[4])//8          # lea rax,[table]; ret  ->  the first module: name, start, size, .., guest places, host places
    g=np.frombuffer(d,'<u8',n,off(m[4]-base)); h=np.frombuffer(d,'<u8',n,off(m[5]-base))-np.uint64(base); k=np.argsort(h,kind='stable'); return h[k],g[k]
def run(seconds=3):
    f=bench.D/'build/samples.txt'; f.parent.mkdir(exist_ok=True); f.unlink(missing_ok=True); r=bench.cmd(f'sample start {seconds} 1000')
    for _ in range(int(seconds*4)+40):
        time.sleep(.25)
        if 'done' in str(bench.cmd('sample status')): break
    h,g=table(); C=collections.defaultdict(collections.Counter); N=collections.Counter(); lo=0
    for l in f.open():
        w=l.split()
        if w[0]=='M' and w[1]=='swgame': lo=int(w[2],16)
        elif w[0]=='S':
            a=np.array([int(x,16) for x in w[2:]],dtype=np.uint64); a=a[(a>=lo)&(a<lo+0xb000000)]-np.uint64(lo); N[w[1]]+=1
            for x in set((g[np.searchsorted(h,a,side='right')-1]-np.uint64(B)).tolist()): C[w[1]][x]+=1
    return C,N
if __name__=='__main__':
    C,N=run(float(sys.argv[1]) if len(sys.argv)>1 else 3)
    for t in sorted(C,key=lambda t:-len(C[t]))[:6]: print('thread',t,N[t],'samples:',' '.join(f'{a:x}:{n}' for a,n in C[t].most_common(60)))
