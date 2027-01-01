"""New things for the world: a new actor made from an existing one, with own model, solid shape and settings; placing things on the map. All of it is plain data afterwards, so everything can still be changed with open/apply."""
import json,struct,zlib,numpy as np; from pathlib import Path; from paths import *; import files,text,mesh; from nx import byml,sarc; from fast import enc; from wr import byml_w,sarc_w
C=lambda s:zlib.crc32(s.encode())&0xffffffff
def load(npz):
    Z=np.load(npz); parts=[str(p) for p in Z['parts']]; return {p:[{k:Z[f'{p}/{l}/{k}'] for k in('p','n','t','s','uv','c','i')} for l in(0,1)] for p in parts},json.loads(str(Z['collision'])) if 'collision' in Z.files else []
def write(mod,name,data): f=Path(mod)/'romfs'/name; f.parent.mkdir(parents=True,exist_ok=True); f.write_bytes(data)
def model(mod,base,new,shapes,pics,bones=None,like=None,values=None):
    """base, new: model file names of equal length; shapes: per shape of the base a list of meshes or None; pics: {base texture name: picture}; bones, like: see mesh.bones; values: see mesh.params"""
    b=files.get(f'Model/{base}.sbfres'); b=mesh.bones(b,bones,like) if bones else b; b=mesh.params(b,values) if values else b; b=mesh.model(b,shapes,{base:new}); t=mesh.textures(files.get(f'Model/{base}.Tex.sbfres'),pics,{base:new})
    import rules,io,contextlib; q=io.StringIO()
    with contextlib.redirect_stdout(q): ok=rules.check(b,new) and rules.check(t,new+'.Tex')
    assert ok,q.getvalue(); write(mod,f'Model/{new}.sbfres',enc(b,0x2000)); write(mod,f'Model/{new}.Tex.sbfres',enc(t,0x2000)); return [(f'Model/{new}.bfres',len(b)),(f'Model/{new}.Tex.bfres',len(t))]
def solid(boxes,like,layer='EntityGroundObject',material=('Wood','Wood_Heavy')):
    """a parameter file for a thing that stands still and is solid; like: a physics file with a box, as JSON. boxes: dict(at,size,turn, wall: how its sides behave, for example 'NoClimb')"""
    j=json.loads(json.dumps(like)); S=j['lists']['ParamSet']; O=S['objects']; first=next(iter(O.values())); R=S['lists']['RigidBodySet']['lists']; k=next(iter(R)); R={k:R[k]}; S['lists']['RigidBodySet']['lists']=R; first['use_rigid_body_set_num:i32']=1
    b=R[k]['lists']['RigidBody_0']['objects']; pk=next(p for p,v in b.items() if 'motion_type:str32' in v); P=b[pk]; box=b['ShapeParam_0']; lo=np.min([np.array(x['at'])-np.linalg.norm(x['size'])/2 for x in boxes],0); hi=np.max([np.array(x['at'])+np.linalg.norm(x['size'])/2 for x in boxes],0); mid=[float(v) for v in(lo+hi)/2]
    P.update({'motion_type:str32':'Fixed','shape_num:i32':len(boxes),'center_of_mass:vec3':mid,'bounding_center:vec3':mid,'bounding_extents:vec3':[float(v) for v in hi-lo]})
    for q in list(P):
        if q.startswith('layer:'): P[q]=layer
    b={pk:P}
    for i,x in enumerate(boxes): y=dict(box); y.update({'translate_0:vec3':[float(v) for v in x['at']],'translate_1:vec3':[float(v) for v in x['size']],'rotate:vec3':[float(v) for v in x.get('turn',(0,0,0))]}); [y.__setitem__(q,material[0]) for q in y if q.startswith('material:')]; [y.__setitem__(q,material[1]) for q in y if q.startswith('sub_material:')]; [y.__setitem__(q,x['wall']) for q in y if q.startswith('wall_code:') and x.get('wall')]; b[f'ShapeParam_{i}']=y
    R[k]['lists']['RigidBody_0']['objects']=b; return j
def actor(mod,name,pack,info,src=()):
    """adds (or replaces) an actor. pack: {file name inside: bytes or JSON}, info: its row in ActorInfo. src: mods to build on"""
    P={n:(text.from_json(v) if isinstance(v,dict) else v) for n,v in pack.items()}; b=sarc_w(P,16); write(mod,f'Actor/Pack/{name}.sbactorpack',enc(b)); f='Actor/ActorInfo.product.sbyml'; A=byml(files.get(f,[mod]+list(src))); L=[a for a in A['Actors'] if a['name']!=name]+[{**info,'name':name}]; L.sort(key=lambda a:C(a['name'])); H=[C(a['name']) for a in L]; assert len(set(H))==len(H); A['Actors']=L; A['Hashes']=[h if h<2**31 else ('u32',h) for h in H]; w=byml_w(A); write(mod,f,enc(w)); files._c.clear(); return [(f'Actor/Pack/{name}.bactorpack',len(b)),('Actor/ActorInfo.product.byml',len(w))]+[(n,len(v)) for n,v in P.items()]
def put_on_map(mod,things,field='MainField',kind='Dynamic',src=()):
    """things: list of dict(name, at=(x,y,z), turn=radians or (x,y,z), key='a name of your own', more={...}). Placing the same key again moves it"""
    import world; done={}
    for t in things:
        x,y,z=t['at']; f=f'Map/{field}/{world.unit(x,z)}/{world.unit(x,z)}_{kind}.smubin'; d=done.get(f) or byml(files.get(f,[mod]+list(src))); done[f]=d; h=C('modkit:'+t['key']); used={o['HashId'][1] if isinstance(o['HashId'],tuple) else o['HashId'] for o in d['Objs']}; d['Objs']=[o for o in d['Objs'] if (o['HashId'][1] if isinstance(o['HashId'],tuple) else o['HashId'])!=h]; num=lambda n:n if n<2**31 else ('u32',n); F=lambda v:float(np.float32(v)); r=t.get('turn',0.); o={'HashId':num(h),'Rotate':[F(v) for v in r] if isinstance(r,(list,tuple)) else F(r),'SRTHash':C(repr((t['at'],r)))-2**31,'Translate':[F(v) for v in t['at']],'UnitConfigName':t['name'],**t.get('more',{})}
        hid=lambda o:o['HashId'][1] if isinstance(o['HashId'],tuple) else o['HashId']; d['Objs'].append(o); d['Objs'].sort(key=hid)
    out=[]
    for f,d in done.items(): w=byml_w(d); assert byml(w)==d; write(mod,f,enc(w)); out.append((f.replace('.smubin','.mubin'),len(w)))
    files._c.clear(); return out
def sizes(mod,L,src=()):
    """room in the size table for everything that was written"""
    import work; d=files.get(work.RS,[mod]+list(src)); T,rest,n2=work.rstb(d); T0=work.rstb(files.get(work.RS))[0]; n=0
    for name,s in L:
        need=max(work.estimate(name,s,T0),T.get(C(name),0)); n+=T.get(C(name))!=need; T[C(name)]=need
    write(mod,work.RS,enc(b'RSTB'+struct.pack('<II',len(T),n2)+b''.join(struct.pack('<II',a,T[a]) for a in sorted(T))+rest)); return n
