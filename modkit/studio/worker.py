"""The engine behind Mod Studio's window (app/, written in Rust). The window starts it and talks to it through a pipe: one JSON line in, one answer out.
in:   {"id":1,"do":"mods","args":{...}}          out: 4 bytes length + JSON {"id":1,"ok":...} or {"id":1,"error":"..."}, 4 bytes length + raw bytes (pictures, sounds)
Everything it can do is in WORK. By hand, for a look: python worker.py mods | python worker.py mod "mod=My Mod" """
import sys,time,json,struct,os,threading,traceback; from pathlib import Path; HERE=Path(__file__).resolve().parent; OUT=sys.stdout.buffer if sys.stdout else None; sys.argv,ARGS=sys.argv[:1],sys.argv[1:]
sys.path[:0]=[str(HERE.parent/'lib'),str(HERE)]
if not ARGS: sys.stdout=sys.stderr=open(HERE/'studio.log','a',encoding='utf-8',buffering=1)
import server as V,studio as S,bench
if (T:=os.environ.get('MOD_STUDIO_TEST')):                    # a throwaway game folder, as test_studio.py makes it
    import paths,mod,items; T=Path(T); assert (T/'KITTEST').exists(); S.GAME=T; S.MODS=mod.MODS=items.MODS=paths.MODS=T/'mods'; paths.GAME=T; S.PROJECTS=T/'projects'; S.KIT=mod.KIT=T; S.DR=T/'drafts'; bench.running=lambda:[]; import combine as K; K.MODS=T/'mods'; K.TXT=T/'mods.txt'; K.SEEN=T/'combine'; K.GAME=T
def savefile(m,f,t):
    try: v=json.loads(t)
    except ValueError as e: raise ValueError(f'This is not valid any more: {e}')
    S.change(m,[dict(do='json',file=f,path=[],value=v)])
def ok(f,*a): f(*a); return dict(ok=1)
def switch(q): import combine; return dict(switched=combine.switch(q['mod'],q['on'] in(True,'true'),say=print))
def update(q):
    import mod; w=S.working(q['mod']); assert w,'There is no newer version.'; mod.install(w); S.fresh(); return dict(ok=1)
def play(q): import combine; combine.play(); return dict(ok=1)
WORK=dict(
 mods=lambda q:dict(mods=S.mods(),game=bool(bench.running())), mod=lambda q:{**S.contents(q['mod']),'steps':S.steps(q['mod'])}, item=lambda q:S.item(q['mod'],q['id']), model=lambda q:S.model(q['mod'],q['file']), screen=lambda q:S.layout(q['mod'],q['file']),
 find=lambda q:S.find(q['q']), file=lambda q:S.readable(q['mod'],q['file']), note=lambda q:dict(text=V.note(q['mod'],q['name']).read_text(encoding='utf-8')), live=lambda q:S.live(float(q.get('since') or 0),q.get('mod','')), job=lambda q:dict(V.JOB),
 png=lambda q:S.png(q['mod'],q['file'],q['name']), icon=lambda q:S.png(q['mod'],q['file'],S.piclist(q['mod'],q['file'])[0]['name']), wav=lambda q:S.wav(q['mod'],q['file'],q['name']), own=lambda q:V.own(q['mod'],q['name']), shot=lambda q:(bench.SHOTS/Path(q['name']).name).read_bytes(),
 switch=switch, play=play, update=update, change=lambda q:ok(S.change,q['mod'],q['steps']), undo=lambda q:ok(S.undo,q['mod'],q.get('all',False)), install=lambda q:S.into_game(q['mod']), savenote=lambda q:ok(lambda:V.note(q['mod'],q['name']).write_text(q['text'],encoding='utf-8',newline='\n')),
 savefile=lambda q:ok(savefile,q['mod'],q['file'],q['text']), blender=lambda q:ok(V.blender,q['mod'],q['name']), folder=lambda q:ok(os.startfile,V.folder(q['mod'])), rebuild=lambda q:ok(V.rebuild,q['mod']), fresh=lambda q:ok(S.fresh))
def answer(r):
    try:
        a=WORK[r['do']](r.get('args') or {}); return (dict(id=r['id'],ok=1),a) if isinstance(a,bytes) else (dict(id=r['id'],ok=a),b'')
    except BaseException as e: print(traceback.format_exc()); return dict(id=r.get('id',0),error=str(e) or type(e).__name__),b''
def main():
    for l in sys.stdin.buffer:
        if not l.strip(): continue
        with V.LOCK: h,b=answer(json.loads(l))
        h=json.dumps(h,ensure_ascii=False,default=lambda x:x.item() if hasattr(x,'item') else str(x)).encode('utf-8','surrogatepass'); OUT.write(struct.pack('<I',len(h))+h+struct.pack('<I',len(b))+b); OUT.flush()
    while V.JOB['busy']: time.sleep(.5)                      # the window was closed during a rebuild: let it finish
if __name__=='__main__':
    if ARGS: h,b=answer(dict(id=1,do=ARGS[0],args=dict(x.split('=',1) for x in ARGS[1:]))); print(json.dumps(h,indent=1,ensure_ascii=False,default=str)[:4000],len(b),'bytes')
    else: main()
