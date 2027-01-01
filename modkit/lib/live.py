"""What is being worked on right now, in plain words: Mod Studio shows it live. The kit reports its own commands; 'kit.py now "..."' says it better."""
import json,os,time; from pathlib import Path; from paths import *
F=CACHE/'live.jsonl'
def say(what,mod='',pic='',state='',**k):
    """state: '' something happened, 'start' begins now, 'done', 'failed'"""
    try:
        if F.exists() and F.stat().st_size>400_000: L=F.read_text(encoding='utf-8').splitlines()[-300:]; F.write_text('\n'.join(L)+'\n',encoding='utf-8')
        with F.open('a',encoding='utf-8') as f: f.write(json.dumps(dict(t=round(time.time(),2),what=str(what)[:300],mod=mod,pic=pic,state=state,who=os.getpid(),**k),ensure_ascii=False)+'\n')
    except OSError: pass                                   # never in the way of the real work
def read(since=0.,most=120):
    if not F.exists(): return []
    L=[]
    for l in F.read_text(encoding='utf-8',errors='replace').splitlines()[-most:]:
        try: e=json.loads(l)
        except ValueError: continue
        if e['t']>since: L.append(e)
    return L
def named(a):
    """the mod a command is about"""
    for x in a:
        p=Path(x)
        if (p/'info.json').exists() or (p/'romfs').exists(): return p.name
    return ''
def words(c,a):
    """a command in plain words, or '' for things nobody wants to read"""
    b=[x for x in a if not x.startswith('--')]; n=lambda i=0:Path(b[i]).name if len(b)>i else ''
    if c=='test':
        s=n(); r=b[1:]
        if s=='try': return 'Trying in the test world: '+', '.join(r[:4])
        if s=='world': return 'Starting the test world'+(' with '+', '.join(Path(x).name for x in r) if r else '')
        if s=='start': return 'Starting the hidden test game'+(' with '+', '.join(Path(x).name for x in r) if r else '')
        return {'do':'Testing in the hidden game','stop':'Closing the hidden test game'}.get(s,'')
    if c=='link': return {'new':'Bringing Link into Blender','export':'Taking Link\'s new motions out of Blender','check':'Checking Link\'s motions'}.get(n(),'')
    return {'new':f'Starting a new mod: {n()}','build':f'Building the program of {n()}','check':f'Checking {n()}','install':f'Putting {n()} in the game','apply':f'Putting changed files into {n()}','set':f'Changing values in {n()}','itemset':f'Changing {n(1)} in {n()}','label':f'Changing a text in {n()}','put':f'Adding a file to {n()}','project':f'Starting the project {n()}',
            'find':'Looking for '+' '.join(b[:3]),'actor':'Looking up '+' '.join(b[:2]),'text':'Searching the game\'s texts: '+' '.join(b[:4]),'near':'Looking at the map','usage':'Looking where '+n()+' is used','show':'Reading '+n(),'dis':'Reading the game\'s program','calls':'Reading the game\'s program','refs':'Reading the game\'s program','site':'Reading the game\'s program'}.get(c,'')
