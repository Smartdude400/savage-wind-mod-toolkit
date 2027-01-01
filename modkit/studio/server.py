"""Mod Studio: a small window to look at mods and change them. Only this computer can reach it. server.py [port] [--no-window]"""
import sys,os,json,threading,time,subprocess,socket,traceback,shutil; from pathlib import Path; from http.server import ThreadingHTTPServer,BaseHTTPRequestHandler; from urllib.parse import urlparse,parse_qs
HERE=Path(__file__).resolve().parent; sys.path.insert(0,str(HERE.parent/'lib')); PORT=int(next((a for a in sys.argv[1:] if a.isdigit()),7795)); URL=f'http://127.0.0.1:{PORT}/'
if sys.stdout is None: sys.stdout=sys.stderr=open(HERE/'studio.log','w',encoding='utf-8')
LOCK=threading.RLock(); BEAT=[time.time()+60]; JOB=dict(name='',out='',busy=False,ok=None); QUIET=getattr(subprocess,'CREATE_NO_WINDOW',0)
def window():
    for c in [Path(os.environ.get(v,'C:/'))/p for v in('ProgramFiles','ProgramFiles(x86)','LOCALAPPDATA') for p in('Google/Chrome/Application/chrome.exe','Microsoft/Edge/Application/msedge.exe')]:
        if c.exists(): subprocess.Popen([str(c),f'--app={URL}','--window-size=1180,780']); return
    import webbrowser; webbrowser.open(URL)
def up():
    try: socket.create_connection(('127.0.0.1',PORT),.4).close(); return True
    except OSError: return False
def folder(m):
    import studio as s; p=s.project(m); assert p,'this mod has no work folder'; return p
def note(m,n):
    p=folder(m); f=(p/n).resolve(); assert f.parent==p.resolve() and f.suffix in('.txt','.md') and f.exists(),n; return f
def rebuild(m):
    p=folder(m); g=p/'go.cmd'; assert g.exists(),'this mod has no go.cmd: ask the AI to rebuild it'; assert not JOB['busy'],'still building'
    import bench; assert not bench.running(),'The game is open. Close it first, then press the button again.'
    JOB.update(name=m,out='',busy=True,ok=None)
    def go():
        try:
            q=subprocess.Popen(['cmd','/c',str(g)],cwd=p,env={**os.environ,'NOPAUSE':'1'},stdout=subprocess.PIPE,stderr=subprocess.STDOUT,stdin=subprocess.DEVNULL,text=True,errors='replace',creationflags=QUIET)
            for l in q.stdout: JOB['out']=(JOB['out']+l)[-20000:]
            JOB['ok']=q.wait()==0
        except Exception as e: JOB['out']+=str(e); JOB['ok']=False
        with LOCK:
            import studio; studio.fresh()
        JOB['busy']=False
    threading.Thread(target=go,daemon=True).start()
def blender(m,n):
    p=folder(m)/n; assert p.suffix=='.blend' and p.parent==folder(m) and p.exists(),n
    import paths; b=paths.blender(); assert b and b.exists(),'Blender was not found'; subprocess.Popen([str(b),str(p)])
class H(BaseHTTPRequestHandler):
    protocol_version='HTTP/1.1'
    def log_message(s,*a): pass
    def out(s,b,t='application/json',code=200):
        s.send_response(code); s.send_header('Content-Type',t); s.send_header('Content-Length',str(len(b))); s.send_header('Cache-Control','no-store'); s.end_headers(); s.wfile.write(b)
    def js(s,o,code=200): s.out(json.dumps(o,ensure_ascii=False,default=lambda x:x.item() if hasattr(x,'item') else str(x)).encode('utf-8','surrogatepass'),'application/json; charset=utf-8',code)
    def mine(s): return s.headers.get('Host') in(f'127.0.0.1:{PORT}',f'localhost:{PORT}')
    def run(s,f):
        try:
            with LOCK: r=f()
            s.out(*r) if isinstance(r,tuple) else s.js(r)
        except (BrokenPipeError,ConnectionError): pass
        except BaseException as e:
            print(traceback.format_exc()); s.js(dict(error=str(e) or type(e).__name__),400)
    def do_GET(s):
        if not s.mine(): return s.js({},403)
        u=urlparse(s.path); q={k:v[0] for k,v in parse_qs(u.query).items()}; m=q.get('mod',''); BEAT[0]=max(BEAT[0],time.time()); p=u.path
        if p in('/','/index.html','/app.js'): n='app.js' if p=='/app.js' else 'index.html'; return s.out((HERE/n).read_bytes(),'text/javascript; charset=utf-8' if n[-2:]=='js' else 'text/html; charset=utf-8')
        if p=='/api/beat': return s.js(dict(job=JOB))
        import studio as S,bench
        R={'/api/mods':lambda:dict(mods=S.mods(),game=bool(bench.running())),'/api/mod':lambda:{**S.contents(m),'steps':S.steps(m)},'/api/item':lambda:S.item(m,q['id']),'/api/model':lambda:S.model(m,q['file']),'/api/png':lambda:(S.png(m,q['file'],q['name']),'image/png'),'/api/icon':lambda:(S.png(m,q['file'],S.piclist(S.GAMEID if m==S.GAMEID else m,q['file'])[0]['name']),'image/png'),'/api/wav':lambda:(S.wav(m,q['file'],q['name']),'audio/wav'),'/api/screen':lambda:S.layout(m,q['file']),'/api/find':lambda:S.find(q.get('q','')),'/api/file':lambda:S.readable(m,q['file']),'/api/note':lambda:dict(text=note(m,q['name']).read_text(encoding='utf-8')),'/api/live':lambda:live(q),'/api/shot':lambda:((bench.SHOTS/Path(q['name']).name).read_bytes(),'image/png'),'/api/own':lambda:(own(m,q['name']),'image/png')}
        s.run(R[p]) if p in R else s.js({},404)
    def do_POST(s):
        if not s.mine() or s.headers.get('X-Studio')!='1': s.close_connection=True; return s.js({},403)
        d=json.loads(s.rfile.read(int(s.headers.get('Content-Length',0))) or '{}'); m=d.get('mod',''); p=urlparse(s.path).path
        import studio as S
        def ok(f): f(); return dict(ok=1)
        R={'/api/change':lambda:ok(lambda:S.change(m,d['steps'])),'/api/undo':lambda:ok(lambda:S.undo(m,d.get('all',False))),'/api/install':lambda:S.into_game(m),'/api/note':lambda:ok(lambda:note(m,d['name']).write_text(d['text'],encoding='utf-8',newline='\n')),'/api/blender':lambda:ok(lambda:blender(m,d['name'])),'/api/folder':lambda:ok(lambda:os.startfile(folder(m))),'/api/rebuild':lambda:ok(lambda:rebuild(m))}
        s.run(R[p]) if p in R else s.js({},404)
def live(q):
    import studio as S; return S.live(float(q.get('since') or 0),q.get('mod',''))
def own(m,n):
    p=folder(m); f=(p/n).resolve(); assert p.resolve() in f.parents and f.suffix=='.png',n; return f.read_bytes()
def main():
    show='--no-window' not in sys.argv
    if up(): show and window(); return
    v=ThreadingHTTPServer(('127.0.0.1',PORT),H); v.daemon_threads=True; threading.Thread(target=v.serve_forever,daemon=True).start(); print('open at',URL)
    if show: window()
    while '--stay' in sys.argv or JOB['busy'] or time.time()-BEAT[0]<200: time.sleep(3)      # closes itself when the window is gone
if __name__=='__main__': main()
