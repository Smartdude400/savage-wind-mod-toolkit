"""Finds a word in the content of every game file (names, texts, event scripts, maps, AI ...)."""
import re,sys,hashlib,time; from paths import *; import files; from fast import dec; from nx import sarc
SKIP=('sbfres','sbmaptex','sbitemico','bcamanim','shknm2','shktmrb','hkcl','hkrb','shksc','hkrg','sblwp','jpg','bfstm','webm','gtx','bfsha','sbfsha','sstera','sesetlist','bntx','bnsh','sbreviewtex','sbstftex','sbmapopen','sfmc','bars')
def build():
    p=CACHE/'content.bin'; print('reading every game file (once, about a minute) ...',file=sys.stderr); seen={}; out=open(p,'wb'); rx=re.compile(rb'[\x20-\x7e\xc2-\xf4\x80-\xbf]{3,}')
    def one(n,b):
        h=hashlib.md5(b).digest()
        if h in seen: return
        seen[h]=n; s=set(rx.findall(b))
        if b[:8]==b'MsgStdBn': s|={x.replace(b'\0',b'') for x in re.findall(rb'(?:[\x20-\x7e]\0){3,}',b)}
        out.write(b'\n'+n.encode()+b'\t'+b'\x1f'.join(x.replace(b'\n',b' ') for x in s))
    def go(d,pre):
        for n,b in d.items():
            e=n.rsplit('.',1)[-1]
            if e in SKIP: continue
            try: b=dec(b)
            except Exception: continue
            if b[:4]==b'SARC': go(sarc(b),pre+n+'//')
            else: one(pre+n,b)
    for f in sorted(ROMFS.rglob('*')):
        if f.is_file() and f.suffix[1:] not in SKIP:
            n=f.relative_to(ROMFS).as_posix()
            if n.startswith(('Pack/Bootup_','Pack/TitleBG_')) and 'USen' not in n: continue
            go({n:f.read_bytes()},'')
    out.close(); return p
def usage(word,limit=80):
    p=CACHE/'content.bin'
    if not p.exists(): build()
    d=p.read_bytes(); L=d.lower(); w=word.lower().encode(); i=-1; r=[]
    while (i:=L.find(w,i+1))>=0:
        a=d.rfind(b'\n',0,i)+1; e=d.find(b'\n',i); e=len(d) if e<0 else e; t=d.find(b'\t',a); hits=[x for x in d[t+1:e].split(b'\x1f') if w in x.lower()]
        if hits: r.append((d[a:t].decode('utf-8','replace'),[h.decode('utf-8','replace')[:90] for h in hits]))
        i=e-1 if e<len(d) else len(d)
    return r
