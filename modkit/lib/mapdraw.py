"""The map pictures of the Sheikah Slate, drawn from the world itself (heights, water, objects, roads) the way the game's makers did it, and a changed or new place put into the game's own pictures.
draw(x0,z0,x1,z1,mods)          a picture of the opened map, 3 points per metre (size=840, 300, 135: the three small kinds, as points per km)
update(mod,area,mods)           writes every map picture that changes into the mod (all tower mixes, all four sizes); returns [(name, size)] for objects.sizes
changes(mod,mods)               the places (x0,z0,x1,z1) a mod changed on the ground, in the water, among objects and roads
mods: mod folders, highest priority first. What was measured on all 80 squares:
- Ground = the terrain plus rocks, cliffs and big ruins seen from above. A colour every 10 m of height (small kinds: 20 m), a thin line every 5 m (10, 20, 40), a thick one every 25 m (50, 100, 200).
- Water: lighter where it is less than 1.5 m deep; the sea is darker than lakes; from 90 m deep lakes are dark too; waterfalls are pale; lava is red and, 5 to 15 m deep, orange.
- Roads: the lines 'Route' in the map squares, 8 m wide, only if their DisableRenderMap is off. They lie over the ground, under buildings and trees.
- Buildings, bridges, walls: one brown, darker where the roof is steep, dark at every edge. Trees: one dark brown in the outline of the crown, with a dark ring outside.
- Bushes, fences, boxes, creatures, stables, shrines and towers are not drawn. What an object counts as is in mapkinds.json (measured by name); kinds={'actor': 'tree'|'build'|'ground'|'none'}, or the same as mapkinds.json in the mod's folder, overrules it.
- Not explained: the crowns of the Korok forest are bigger on the game's map, a cliff at the western edge (-4700, -1600) and the light shelf round Eventide Island are only on the picture.
- File names: MapTex_<square>[_<sum of 2^(tower-1) of the opened ones>][-<stage of a place that grows>]; no number = all open, _0 = none."""
import json,re,struct,zlib,pickle,functools,numpy as np; from paths import *; import files,bntx,land,terrain; from fast import dec,enc; from nx import sarc,byml
import cv2,numba as nb
C_=CACHE/'mapdraw'; C_.mkdir(exist_ok=True)
DIR='UI/MapTex/MainField/'; AREA='Pack/Bootup.pack//UI/MapTex/MainFieldArea.byaml'; TOWERS='Pack/Bootup.pack//Ecosystem/MapTower.sbeco'
# colour of the ground every 10 m, from 0 to 790 m
LAND=np.array([(62,47,0)]*10+[(63,49,3),(66,51,4),(69,53,8),(71,55,11),(71,58,14),(74,59,16),(77,61,19),(78,65,21),(80,66,25),(82,67,27),(85,70,27),(86,73,33),(88,74,33),(90,77,36),(90,79,41),(93,82,41),(96,84,44),(99,86,47),(99,88,49),(103,91,53),(104,93,55),(107,95,58),(107,97,60),(110,100,63),(112,103,66),(115,104,66),(115,107,71),(118,109,74),(119,111,74),(123,113,78),(123,115,82),(126,119,82),(129,120,88),(129,123,88),(132,124,90),(134,127,93),(136,130,95),(140,131,99),(140,132,101),(144,136,103),(145,138,107),(148,140,107),(148,143,112),(151,144,115),(154,147,118),(156,148,121),(156,152,123),(159,154,126),(160,156,128),(165,158,132),(165,161,132),(167,163,134),(170,165,137),(170,167,140),(173,170,143),(173,172,148),(177,174,148),(181,176,152),(181,179,154),(184,181,156),(186,183,159),(186,185,162),(189,188,165),(192,190,167),(193,192,169),(195,194,173),(197,196,173),(197,198,177),(202,200,181),(203,202,181)],float)
SHALLOW,LAKE,SEA,HOT,LAVA,LAVA2=(66,83,90),(53,65,70),(33,43,47),(55,77,69),(121,36,36),(140,70,16); FALL=(99,119,126); ROAD=(154,146,93); HOUSE,EDGE=(66,55,25),(49,32,0); TREE,RING=(58,49,25),(33,24,0); BORDER=(0,65,123); OWN={'TwnObj_Village_Korok_DekuTree_A_01':(71,59,30)}
# size: how fine it is drawn first, metres between thin and thick lines, metres per colour; in fine points: thin line down/up, thick line, ring round trees, edge of houses; half width of the border of a tower's region
KIND={3000:dict(k=2,thin=5,thick=25,step=10,a=2,b=2,c=4,ring=7,edge=3,border=2.2),840:dict(k=3,thin=10,thick=50,step=20,a=0,b=2,c=3,ring=3,edge=1,border=1.7),300:dict(k=4,thin=20,thick=100,step=20,a=1,b=2,c=4,ring=1,edge=0,border=1.1),135:dict(k=4,thin=40,thick=200,step=20,a=1,b=2,c=4,ring=1,edge=0,border=1.)}
PRE={3000:'MapTex_',840:'MapTex1_',300:'MapTex2_',135:'MapTex3_'}
ROWS='ZABCDEFGHIJK'
def corner(sq): l,n=sq.split('-'); return ROWS.index(l)*1000-6000,int(n)*1000-5000
def squares(x0,z0,x1,z1): return [f'{ROWS[i]}-{j}' for i in range(max(0,int((x0+6000)//1000)),min(11,int(np.ceil((x1+6000)/1000))-1)+1) for j in range(max(0,int((z0+5000)//1000)),min(9,int(np.ceil((z1+5000)/1000))-1)+1)]
# ---------- the world, game and mods together
@nb.njit(cache=True)
def _smooth(h,out,u0,v0,du):
    n=h.shape[0]
    for r in range(out.shape[0]):
        v=min(max(v0+r*du-.5,0.),n-1.0001); j=int(v); fv=v-j
        for c in range(out.shape[1]):
            u=min(max(u0+c*du-.5,0.),n-1.0001); i=int(u); fu=u-i; out[r,c]=(h[j,i]*(1-fu)+h[j,i+1]*fu)*(1-fv)+(h[j+1,i]*(1-fu)+h[j+1,i+1]*fu)*fv
@nb.njit(cache=True)
def _fill(Z,P,F):
    """triangles seen from above, P: across, height, down in points; the highest wins"""
    h,w=Z.shape
    for f in range(F.shape[0]):
        a,b,c=F[f]; x0,y0,z0=P[a,0],P[a,1],P[a,2]; x1,y1,z1=P[b,0],P[b,1],P[b,2]; x2,y2,z2=P[c,0],P[c,1],P[c,2]
        r0=max(0,int(np.ceil(min(z0,z1,z2)-.5))); r1=min(h-1,int(np.floor(max(z0,z1,z2)-.5))); c0=max(0,int(np.ceil(min(x0,x1,x2)-.5))); c1=min(w-1,int(np.floor(max(x0,x1,x2)-.5)))
        if r1<r0 or c1<c0: continue
        d=(z1-z2)*(x0-x2)+(x2-x1)*(z0-z2)
        if abs(d)<1e-9: continue
        for r in range(r0,r1+1):
            for q in range(c0,c1+1):
                px=q+.5; pz=r+.5; u=((z1-z2)*(px-x2)+(x2-x1)*(pz-z2))/d; v=((z2-z0)*(px-x2)+(x0-x2)*(pz-z2))/d; t=1-u-v
                if u<-1e-5 or v<-1e-5 or t<-1e-5: continue
                y=u*y0+v*y1+t*y2
                if y>Z[r,q]: Z[r,q]=y
def _keep(raw,tag,make):
    """something taken from a file, kept in the cache as long as the file stays the same"""
    f=C_/f'{tag}_{zlib.crc32(raw):08x}_{len(raw):x}.pkl'
    if f.exists(): return pickle.loads(f.read_bytes())
    v=make(); f.write_bytes(pickle.dumps(v,4)); return v
_tiles={}; _mesh={}; _J=json.loads((LIB/'mapkinds.json').read_text()); _family={f:k for k,L in _J['family'].items() for f in L}; _single={f:k for k,L in _J['single'].items() for f in L}
def family(n): return re.sub(r'((_[A-Z]{1,3}\d?)?(_\d+))*(_[A-Z]{1,2})?(_Far)?$','',n)
def _eul(r): (cx,cy,cz),(sx,sy,sz)=np.cos(r),np.sin(r); return np.array([[cz,-sz,0],[sz,cz,0],[0,0,1]])@np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]])@np.array([[1,0,0],[0,cx,-sx],[0,sx,cx]])
class World:
    def __init__(s,mods=(),kinds=None): s.mods=[Path(m) for m in mods]; s.base=files.base(s.mods); s.kinds={k:v for m in s.mods[::-1] if (m/'mapkinds.json').exists() for k,v in json.loads((m/'mapkinds.json').read_text()).items()}|dict(kinds or {}); s.un={}; s.info=_info(s.mods); s.game=_info(()) if s.mods else s.info
    def file(s,p): return next((b/p for b in s.base if (b/p).exists()),None)
    def tile(s,i,j,kind,l):
        c=terrain._code(i,j); f=s.file(f'Terrain/A/MainField/5{l}{c&~3:08X}.{kind}.sstera')
        if f is None: return None
        t=f.stat(); k=(str(f),t.st_mtime_ns,t.st_size)
        if k not in _tiles:
            if len(_tiles)>600: _tiles.clear()
            _tiles[k]=sarc(dec(f.read_bytes()))
        return _tiles[k].get(f'5{l}{c:08X}.{kind}')
    def grid(s,x0,z0,w,h,ppm,kind='hght'):
        """heights (or height and kind of the water) at the middle of each point, always from the finest tile there is"""
        H=np.full((h,w),0 if kind=='hght' else -99,np.float32); M=np.full((h,w),-1,np.int16); x1,z1=x0+w/ppm,z0+h/ppm
        for l in range(0,9):
            t=terrain.SIZE*2**(8-l)
            for i in range(max(0,int((x0+8000)//t)),min(2**l,int(-(-(x1+8000)//t)))):
                for j in range(max(0,int((z0+8000)//t)),min(2**l,int(-(-(z1+8000)//t)))):
                    d=s.tile(i,j,kind,l)
                    if d is None: continue
                    X,Z=i*t-8000,j*t-8000; a,b=(int(np.clip(np.ceil((v-x0)*ppm-.5),0,w)) for v in(X,X+t)); c,e=(int(np.clip(np.ceil((v-z0)*ppm-.5),0,h)) for v in(Z,Z+t))
                    if b<=a or e<=c: continue
                    n=256 if kind=='hght' else 64; q=np.frombuffer(d,'<u2').reshape(n,n,-1); o=np.empty((e-c,b-a),np.float32); u0,v0=(x0+(a+.5)/ppm-X)*n/t,(z0+(c+.5)/ppm-Z)*n/t; _smooth(q[...,0].astype(np.float32)*terrain.S,o,u0,v0,n/t/ppm); H[c:e,a:b]=o
                    if n==64: y,x=(np.minimum(63,(v+np.arange(m)*n/t/ppm).astype(int)) for v,m in((v0,e-c),(u0,b-a))); M[c:e,a:b]=(q[...,3]>>8).astype(np.int16)[y[:,None],x[None]]
        return H if kind=='hght' else (H,M)
    def unit(s,u):
        """objects [(actor, place, turn and size as a matrix)] and roads [(points, half width)] of a map square"""
        if u in s.un: return s.un[u]
        O,R=[],[]
        for k in('Static','Dynamic'):
            for q in(f'Map/MainField/{u}/{u}_{k}.smubin',f'Pack/TitleBG.pack//Map/MainField/{u}/{u}_{k}.smubin',f'Pack/AocMainField.pack//Map/MainField/{u}/{u}_{k}.smubin'):
                try: d=files.raw(q,s.mods)
                except SystemExit: continue
                o,r=_keep(d,'unit',lambda: _unit(byml(dec(d)))); O+=o; R+=r; break
        s.un[u]=O,R; return s.un[u]
    def kind(s,n):
        """what an object counts as on the map"""
        if n in s.kinds: return s.kinds[n]
        a=s.info.get(n)
        if not a or not a[1]: return 'none'
        if re.search('LavaFall|LavaPlane',n): return 'lava'
        if re.match('FldObj_DeathMountain_(Base.|Air)|TwnObj_HyruleCastleMap_',n): return 'none'
        if re.match('(FldObj|TwnObj).*WaterFall',n) and 'Cliff' not in n: return 'none' if 'Bottom' in n else 'water'
        if n.endswith('_Far'): return 'none'          # the coarse model for the distance stands in the same place
        if n in _single: return _single[n]
        if family(n) in _family: return _family[family(n)]
        if a[2] not in('MapConstPassive','MapDynamicPassive','MapDynamicActive','MapConstActive'): return 'none'
        if 'Tree' in n: return 'none' if re.search('Stump|Fallen|Root|Branch',n) else 'tree'
        if a[4] or re.search('Rock|Cliff|Mountain',n): return 'ground'
        if re.search('Plant|Grudge|Kibako|Barrel|TBox|Puddle|Remains|BoxIron|Raft',n): return 'none'
        if n.startswith('TwnObj') or 'Bridge' in n or 'Ruin' in n: return 'build'
        return 'build' if n not in s.game and a[5]>1.5 else 'none'          # a thing of your own that is at least 3 m wide
    def objects(s,x0,z0,x1,z1):
        out=[]
        for i in range(max(0,int((x0+4800)//1000)),min(9,int((x1+5200)//1000))+1):
            for j in range(max(0,int((z0+3800)//1000)),min(7,int((z1+4200)//1000))+1):
                for n,p,A in s.unit(f'{"ABCDEFGHIJ"[i]}-{j+1}')[0]:
                    if p[0]<x0-400 or p[0]>x1+400 or p[2]<z0-400 or p[2]>z1+400: continue
                    k=s.kind(n)
                    if k=='none': continue
                    r=s.info[n][3]*abs(A).max()*1.8+2
                    if x0-r<p[0]<x1+r and z0-r<p[2]<z1+r: out.append((k,n,p,A))
        return out
    def roads(s,x0,z0,x1,z1):
        return [r for i in range(10) for j in range(8) if -5050+1000*i-900<x1 and x0<-3950+1000*i+900 and -4050+1000*j-900<z1 and z0<-2950+1000*j+900 for r in s.unit(f'{"ABCDEFGHIJ"[i]}-{j+1}')[1] if r[0][:,0].min()-r[1]<x1 and r[0][:,0].max()+r[1]>x0 and r[0][:,2].min()-r[1]<z1 and r[0][:,2].max()+r[1]>z0]
    def mesh(s,n):
        """corners (metres), triangles and which of them are lava, of an actor's model as it stands"""
        b,m=s.info[n][:2]; fs=[]
        for q in s.base:
            fs=sorted(f for f in (q/'Model').glob(f'{b}*.sbfres') if re.fullmatch(re.escape(b)+r'(-\d+)?\.sbfres',f.name)) if q!=ROMFS else _models().get(b,[])
            if fs: break
        k=(m,*((str(f),f.stat().st_size,f.stat().st_mtime_ns) for f in fs[:1]))
        if k in _mesh: return _mesh[k]
        c=C_/f'mesh_{m}_{zlib.crc32(repr(k).encode()):08x}.npz'
        if c.exists(): Z=np.load(c); _mesh[k]=Z['p'],Z['i'],Z['l']
        else:
            r=next((r for r in (_model(f,m) for f in fs) if r),None) or (np.zeros((0,3),np.float32),np.zeros((0,3),np.int32),np.zeros(0,bool)); np.savez_compressed(c,p=r[0],i=r[1],l=r[2]); _mesh[k]=r
        return _mesh[k]
@functools.lru_cache(1)
def _models():
    D={}
    for f in (ROMFS/'Model').iterdir():
        if f.name.endswith('.sbfres') and '.Tex' not in f.name and not f.name.endswith('_Animation.sbfres'): D.setdefault(re.sub(r'(-\d+)?\.sbfres$','',f.name),[]).append(f)
    return D
def _info(mods):
    """actor -> (model file, model, profile, half width, is it painted like the ground, half width without height)"""
    d=files.raw('Actor/ActorInfo.product.sbyml',mods)
    def make():
        R={}
        for a in byml(dec(d))['Actors']:
            lo,hi=a.get('aabbMin'),a.get('aabbMax'); w=max(abs(v[k]) for v in(lo,hi) for k in'XZ') if lo else 0; R[a['name']]=(a.get('bfres',''),a.get('mainModel',''),a['profile'],max(w,a.get('boundingForTraverse',0) or 0,10),'terrainTextures' in a,w)
        return R
    k=(zlib.crc32(d),len(d))
    if k not in _infos: _infos[k]=_keep(d,'actors',make)
    return _infos[k]
_infos={}
def _unit(m):
    O,R=[],[]; import solids
    for o in m['Objs']:
        z=o.get('Scale',1.); O.append((o['UnitConfigName'],tuple(o['Translate']),(solids.of(o)*np.array(z if isinstance(z,(list,tuple)) else [z]*3)).astype(np.float32)))
    for r in m.get('Rails') or []:
        if r['UnitConfigName']!='Route' or (r.get('!Parameters') or {}).get('DisableRenderMap'): continue
        P=r['RailPoints']; L=[]; n=len(P); w=P[0].get('Scale',8.); w=w[0] if isinstance(w,(list,tuple)) else w
        for i in range(n if r.get('IsClosed') else n-1):
            a,b=P[i],P[(i+1)%n]; p0,p3=np.array(a['Translate']),np.array(b['Translate']); p1,p2=(p0+a['ControlPoints'][1],p3+b['ControlPoints'][0]) if 'ControlPoints' in a and 'ControlPoints' in b else (p0+(p3-p0)/3,p3-(p3-p0)/3); t=np.linspace(0,1,17)[:,None]; L.append((1-t)**3*p0+3*(1-t)**2*t*p1+3*(1-t)*t*t*p2+t**3*p3)
        if L: R.append((np.concatenate(L),w/2))
    return O,R
def _model(f,name):
    from linkread import M
    m=M(dec(f.read_bytes())); i=next((i for i in range(m.u('H',0xbc)) if m.st(m.u('Q',m.u('Q',0x28)+0x78*i+0x10))==name),None)
    if i is None: return None
    import solids; k=m.model(i); W=[]; Ps,Is,Ls,at=[],[],[],0
    for b in k['bones']:
        q=b['srt']; A=np.eye(4); A[:3,:3]=(_eul(q[3:6]) if b['flags']>>12&7==1 else solids.mat(q[3:7]))*np.array(q[:3])[None]; A[:3,3]=q[7:10]; W.append(W[b['parent']]@A if b['parent']>=0 else A)
    for h in k['shapes']:
        P=h['at']['_p0'][:,:3]; I=h['ix']
        if h['skin']==0: P=P@W[h['bone']][:3,:3].T+W[h['bone']][:3,3]
        elif h['skin']==1: B=np.array(W)[np.array(k['mb'])[h['at']['_i0'][:,0].astype(int)]]; P=np.einsum('nij,nj->ni',B[:,:3,:3],P)+B[:,:3,3]
        a,b,c=(P[I[:,j]][:,[0,2]] for j in range(3)); I=I[abs((b[:,0]-a[:,0])*(c[:,1]-a[:,1])-(b[:,1]-a[:,1])*(c[:,0]-a[:,0]))>1e-5]          # upright faces cannot be seen from above
        if len(I): u,v=np.unique(I,return_inverse=True); Ps.append(P[u]); Is.append(v.reshape(-1,3)+at); Ls.append(np.full(len(I),'Lava' in h['mat'])); at+=len(u)
    return (np.concatenate(Ps).astype(np.float32),np.concatenate(Is).astype(np.int32),np.concatenate(Ls)) if Ps else None
# ---------- drawing
def _k(r): return cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1))
def _grow(a,r): return cv2.dilate(a,_k(r)) if r else a
def _shrink(a,r): return cv2.erode(a,_k(r)) if r else a
def layers(W,x0,z0,w,h,ppm):
    """everything that is seen from above, in points: heights of ground, water, buildings; where trees and roads are"""
    G=W.grid(x0,z0,w,h,ppm); T,M=W.grid(x0,z0,w,h,ppm,'water.extm'); D={k:np.full(G.shape,-99,np.float32) for k in('build','tree','water','lava')}; D['ground']=G; bare=G.copy(); L=W.objects(x0,z0,x0+w/ppm,z0+h/ppm); S=np.array([ppm,1,ppm],np.float32); o0=np.array([x0,0,z0])
    for k,n,p,A in L:
        P,F,V=W.mesh(n)
        if len(F):
            Q=np.ascontiguousarray((P@A.T+(np.array(p)-o0).astype(np.float32))*S,np.float32)
            if V.any() and k=='ground' and W.info[n][5]>100:          # the lava in the cracks of Death Mountain
                _fill(D['lava'],Q,F[V]); F=F[~V]
            _fill(D[k],Q,F)
    R=np.zeros(G.shape,bool)
    for q,r in W.roads(x0,z0,x0+w/ppm,z0+h/ppm):
        m=np.full(G.shape,255,np.uint8); Y=np.full(G.shape,-99,np.float32); e=np.round(((q[:,[0,2]]-[x0,z0])*ppm-.5)*16).astype(np.int32); cv2.polylines(m,[e],False,0,1,cv2.LINE_8,4)
        for a,b,y in zip(e[:-1],e[1:],q[:,1]): cv2.line(Y,a.tolist(),b.tolist(),float(y),int(2*r*ppm)+3,cv2.LINE_8,4)
        R|=(cv2.distanceTransform(m,cv2.DIST_L2,5)<=r*ppm)&~((G>bare+3)&(G>Y+3))          # a road through a tunnel or under an arch is hidden
    D['sheet'],D['what'],D['road']=T,M,R; D['top']=np.maximum(G,T); q=D['water']>D['top']+.5; D['crest']=q&(D['water']-D['top']>.95*(cv2.dilate(D['water'],np.ones((int(8*ppm)|1,)*2,np.uint8))-D['top'])) if q.any() else q; D['hot']=(x0+w/ppm>1000)&(x0<3000)&(z0<-1000); own=[o for o in L if o[1] in OWN]; D['own']=[]
    for k,n,p,A in own: P,F=W.mesh(n)[:2]; z=np.full(G.shape,-99,np.float32); _fill(z,np.ascontiguousarray((P@A.T+(np.array(p)-o0).astype(np.float32))*S,np.float32),F); D['own'].append((z>=D['build']-.01,OWN[n]))
    return D
def paint(D,ppm,S):
    """colours for the layers"""
    G=D['ground']; n=S['step']//10; c=LAND[np.clip((G//S['step']).astype(int)*n+n-1,0,79)]; f=lambda v:np.floor(v).astype(np.float32); t=f(G*1.00204/S['thin']); u=f((G+.05)/S['thick'])          # the makers' thin lines sit 0.2 % low
    line=(_grow(t,S['a'])!=_shrink(t,S['b']))|(_grow(u,S['c'])!=_shrink(u,S['c'])); wet=D['sheet']>G; line|=(_grow(wet.astype(np.uint8),1)>0)&~wet; c=np.where(line[...,None],c*.43+np.array([14.3,7.8,0]),c)
    deep=D['sheet']-G; m=D['what']; w=np.zeros(c.shape); w[:]=SHALLOW; w[deep>=1.5]=LAKE; w[((deep>=1.5)&(m==7))|(deep>=90)]=SEA; w[m==1]=HOT; w[m==3]=LAVA; w[(m==3)&(deep>=5)&(deep<15.5)]=LAVA2; c[wet]=w[wet]; c[D['crest']]=FALL; v=D['lava']-D['top']; c[v>0]=LAVA; c[(v>=5)&(v<15.5)]=LAVA2; c[D['road']]=ROAD
    if D['hot']:          # round Death Mountain the makers drew high roads paler
        for z,o in((430,(173,167,123)),(490,(184,178,140)),(600,(203,200,173))): c[D['road']&(G>=z)]=o
    B=D['build']; b=B>D['top']
    if b.any(): Z=np.where(b,B,D['top']); g=np.hypot(cv2.Sobel(Z,cv2.CV_32F,1,0),cv2.Sobel(Z,cv2.CV_32F,0,1))/8*ppm; q=(1-_shrink((1/np.sqrt(1+g*g)).astype(np.float32),S['edge']))[...,None]**1.15; c[b]=(np.array(HOUSE)*(1-q)+np.array(EDGE)*q)[b]
    for q,o in D['own']: c[q&b]=o
    t=D['tree']>np.maximum(D['top'],B); c[(_grow(t.astype(np.uint8),S['ring'])>0)&~t]=RING; c[t]=TREE; return c
def draw(x0,z0,x1,z1,mods=(),size=3000,kinds=None,world=None):
    """the opened map between two corners (metres) as it would look if everything were drawn anew"""
    S=KIND[size]; n=size/1000; a,b=int(round(x0*n)),int(round(z0*n)); w,h=int(round(x1*n))-a,int(round(z1*n))-b; W=world or World(mods,kinds); pad=8; k=S['k']; out=np.zeros((h,w,3),np.uint8)
    for r in range(0,h,1500):          # in strips, to save memory
        e=min(h,r+1500); o=paint(layers(W,(a-pad)/n,(b+r-pad)/n,(w+2*pad)*k,(e-r+2*pad)*k,n*k),n*k,S); o=o.reshape(e-r+2*pad,k,w+2*pad,k,3).mean((1,3))[pad:-pad,pad:-pad]; out[r:e]=np.rint(o).clip(0,255)
    return out
# ---------- the picture files
def _best(bits):
    n=2**bits; v=np.arange(n)*255/(n-1); m=(2*v[:,None]+v[None])/3; w=abs(v[:,None]-v[None])*.03; return [np.unravel_index(int((abs(m-t)+w).argmin()),m.shape) for t in range(256)]
_ONE=[np.array(_best(b)) for b in(5,6,5)]
def pack(p):
    """BC1 for blocks of 16 colours; a block of a single colour is hit as well as the format can"""
    o=bntx.ebc1(p.reshape(-1,4,3).astype(float)).reshape(-1,8); u=(p==p[:,:1]).all((1,2)); c=np.rint(p[u,0]).astype(int).clip(0,255)
    if len(c): a,b=(sum(_ONE[i][c[:,i],j]<<s for i,s in((0,11),(1,5),(2,0))) for j in(0,1)); hi,lo=np.maximum(a,b),np.minimum(a,b); ix=np.where(a==b,0,np.where(a>b,0xAAAAAAAA,0xFFFFFFFF)).astype('<u4'); q=np.zeros((len(c),8),np.uint8); q[:,0]=hi&255; q[:,1]=hi>>8; q[:,2]=lo&255; q[:,3]=lo>>8; q[:,4:]=ix[:,None].copy().view(np.uint8); o[u]=q
    return o
class Pic:
    """one map picture of the game (or of a mod below)"""
    def __init__(s,name,mods=()): s.name=name; s.d=files.get(f'{DIR}{name}.sbmaptex',mods); B=s.d.find(b'BNTX'); s.tex=next(iter(bntx.read(s.d,B))); s.t=bntx.read(s.d,B)[s.tex]; s.b=bntx.unsw(s.d,s.t,0).copy(); s.n=s.t['w']
    def look(s,c): """colours of a window of blocks (top, bottom, left, right)"""; q=s.b[c[0]:c[1],c[2]:c[3]]; return np.rint(bntx.dbc1(q,q.shape[1]*4,q.shape[0]*4)).astype(np.uint8)
    def paint(s,c,im,ch):
        """puts new colours into the window where ch says so; all other blocks stay as they are"""
        h,w=ch.shape; i,j=np.nonzero(ch.reshape(h//4,4,w//4,4).any((1,3))); B=im.reshape(h//4,4,w//4,4,3).transpose(0,2,1,3,4)
        for k in range(0,len(i),60000): a,b=i[k:k+60000],j[k:k+60000]; s.b[c[0]+a,c[2]+b]=pack(B[a,b].reshape(-1,16,3))
    def save(s,mod,name):
        """under any name: for a new one a file whose name is as long is taken as the pattern"""
        d=s.d; t=s.t
        if name!=s.name:
            f=ROMFS/f'{DIR}{name}.sbmaptex'
            if f.exists(): q=Pic(name); d,t=q.d,q.t
            else:
                for g in sorted((ROMFS/DIR).glob(f'{name.split("_")[0]}_*.sbmaptex')):
                    o=g.name.split('.')[0]
                    if len(o)!=len(name) or ('-' in o[-3:])!=('-' in name[-3:]): continue
                    q=Pic(o); d=q.d.replace(o.encode(),name.encode()); B=d.find(b'BNTX'); T=bntx.read(d,B)
                    import mesh
                    try: mesh.dicts(d)
                    except ValueError: continue
                    if list(T)==[q.tex.replace(o,name)]: t=T[q.tex.replace(o,name)]; break
                else: raise SystemExit(f'no map picture with a name as long as {name}')
        o=np.frombuffer(d,np.uint8).copy(); bntx.sw(s.b,t,0,o[t['off'][0]:t['off'][0]+t['size']]); b=o.tobytes(); f=Path(mod)/'romfs'/f'{DIR}{name}.sbmaptex'; f.parent.mkdir(parents=True,exist_ok=True); f.write_bytes(enc(b,0x2000)); return f'{DIR}{name}.bmaptex',len(b)
def _eco(mods): d=files.get(TOWERS,mods); return d,land.Eco(d)
def _regions(E,sq,n,w):
    """number of the tower (1 ...) each point belongs to"""
    x,z=corner(sq); xs=x+(np.arange(w[2],w[3])+.5)*1000/n; zs=z+(np.arange(w[0],w[1])+.5)*1000/n; i=np.clip(xs+5000,0,9999).astype(int); return np.stack([E.row(v)[i] for v in zs]).astype(np.int32)+1
def _mask(mods): u=lambda v:v[1] if isinstance(v,tuple) else v; return {k:u(v) for k,v in byml(files.get(AREA,mods))['Mask'].items()}
def _between(R):
    """the smoothed line between two regions, as a distance in points from it"""
    d=np.full(R.shape,99,np.float32)
    for v in np.unique(R):
        a=cv2.GaussianBlur((R==v).astype(np.float32),(0,0),2)>.5; d=np.minimum(d,np.where(a,cv2.distanceTransform(a.astype(np.uint8),cv2.DIST_L2,5),99))
    return d if len(np.unique(R))>1 else np.full(R.shape,99,np.float32)
@functools.lru_cache(4)
def _pattern(n): """the dark pattern of closed parts without any border line: it repeats every km"""; return np.median(np.stack([Pic(f'{PRE[n]}{s}_0').look((0,(n+3)//4,0,(n+3)//4)) for s in('A-6','G-5','C-7')]),0).astype(np.uint8)
def _versions(sq,mods): """(stage of a growing place) -> there are pictures for it"""; return ['']+sorted({f.name[len(f'MapTex_{sq}'):-len('.sbmaptex')] for f in (ROMFS/DIR).glob(f'MapTex_{sq}-*.sbmaptex')})
def square(mod,sq,rects,mods=(),inside=None,whole=False,kinds=None,sizes=(3000,840,300,135)):
    """all versions of the pictures of one square. Returns (entries, points changed in the big picture)"""
    new=[Path(mod),*map(Path,mods)]; old=list(map(Path,mods)); x,z=corner(sq); N,O=World(new,kinds),World(old,kinds); E1,E0=_eco(new),_eco(old); m1,m0=_mask(new).get(sq,0),_mask(old).get(sq,0); moved=E1[0]!=E0[0]; out=[]; many=0
    for n in sizes:
        m=n/1000; B=(n+3)//4; w=(0,n,0,n); R1,R0=_regions(E1[1],sq,n,w),_regions(E0[1],sq,n,w); C=(R1!=R0) if moved and sq[0] in 'ABCDEFGHIJ' and sq[2] in '12345678' else np.zeros((n,n),bool); ch=np.zeros((n,n),bool); im=np.zeros((n,n,3),np.uint8); g=(np.arange(n)+.5)/m
        for a,b,c,e in _join([(max(0,int((r[0]-x-4)*m)-2),max(0,int((r[1]-z-4)*m)-2),min(n,int((r[2]-x+4)*m)+3),min(n,int((r[3]-z+4)*m)+3)) for r in rects]):
            if c<=a or e<=b: continue
            box=(x+a/m,z+b/m,x+c/m,z+e/m); p=draw(*box,size=n,world=N); q=draw(*box,size=n,world=O); d=cv2.dilate((abs(p.astype(int)-q).max(-1)>3).astype(np.uint8),_k(2 if n==3000 else 1))>0          # with a small margin, so that no rest of an old line stays
            if whole: d[:]=True
            if inside: d&=np.broadcast_to(inside(x+g[a:c][None],z+g[b:e][:,None]),d.shape)
            im[b:e,a:c][d]=p[d]; ch[b:e,a:c]|=d
        if not ch.any() and not C.any() and m1==m0: continue
        if n==3000: many=int(ch.sum())
        P=lambda a: np.pad(a,((0,B*4-n),(0,B*4-n))+((0,0),)*(a.ndim-2),'edge'); full=(0,B,0,B); ch,im,C,R1,R0=map(P,(ch,im,C,R1,R0)); one=lambda R:int(np.bincount(R.ravel()).argmax())-1; b1=m1 or 1<<one(R1); b0=m0 or 1<<one(R0); bits=[1<<i for i in range(31) if b1>>i&1]
        near=cv2.dilate(C.astype(np.uint8),np.ones((int(14*m/3)*2+5,)*2,np.uint8))>0; L1=_between(R1)<=KIND[n]['border']; L0=_between(R0)<=KIND[n]['border']+(4 if n==3000 else 1); opn=lambda v,R:(v>>(R-1)&1)>0
        def lines(v):
            """points of a border where not both sides are open"""
            a=opn(v,R1).astype(np.uint8); r=int(KIND[n]['border'])+1; return L1&(cv2.erode(a,_k(r+1))==0)
        sub=lambda v,b:'' if v==b else f'_{v}'
        for st in _versions(sq,old):
            vs=['']+[v for v in (sub(sum(c),b1) for c in _sums(bits)) if v] if m1 else ['','_0']
            if st: vs=[v for v in vs if not v or (ROMFS/f'{DIR}MapTex_{sq}{v}{st}.sbmaptex').exists()]
            F=Pic(f'{PRE[n]}{sq}{st}',old); all_=F.look(full); canvas=np.where(ch[...,None],im,all_)
            for v in vs:
                val=b1 if not v else int(v[1:]); k=val&b0 if m0 else (b0 if val&b0 or not v else 0); o=Pic(f'{PRE[n]}{sq}{sub(k,b0)}{st}',old); was=o.look(full); now=was.copy(); op=opn(val,R1) if v else np.ones(C.shape,bool); blue=abs(was.astype(int)-all_).sum(-1)>60
                put=ch&op&~(blue&~C); now[put]=im[put]
                if C.any():
                    dark=_pattern(n) if sq[0] in 'ABCDEFGHIJ' and sq[2] in '12345678' else Pic(f'{PRE[n]}{sq}_0',old).look(full); q=C|(near&L0); now[q&op]=canvas[q&op]; now[q&~op]=dark[q&~op]; l=lines(val)&near if v else np.zeros(C.shape,bool); now[l]=BORDER; put|=q|l
                put&=(now!=was).any(-1)
                if not put.any() and f'{PRE[n]}{sq}{v}{st}'==o.name: continue
                o.paint(full,now,put); out.append(o.save(mod,f'{PRE[n]}{sq}{v}{st}'))
    return out,many
def _sums(bits): return [[b for i,b in enumerate(bits) if k>>i&1] for k in range(2**len(bits))]
def _join(L,far=40):
    """rectangles that touch or nearly touch become one"""
    L=[tuple(r) for r in L if r[2]>r[0] and r[3]>r[1]]; go=True
    while go:
        go=False; o=[]
        for r in sorted(L):
            for i,q in enumerate(o):
                u=(min(r[0],q[0]),min(r[1],q[1]),max(r[2],q[2]),max(r[3],q[3])); A=lambda t:(t[2]-t[0])*(t[3]-t[1])
                if r[0]<=q[2]+far and q[0]<=r[2]+far and r[1]<=q[3]+far and q[1]<=r[3]+far and A(u)<1.6*(A(r)+A(q))+far*far*4: o[i]=u; go=True; break
            else: o.append(r)
        L=o
    return L
def changes(mod,mods=(),kinds=None):
    """what a mod changed in Hyrule, as places (x0,z0,x1,z1) in metres"""
    M=Path(mod); N,O=World([M,*mods],kinds),World(mods,kinds); out=[]; root=files.base([M])[0]
    for f in sorted((root/'Terrain/A/MainField').glob('5*.sstera')):
        g,kind=f.name.split('.',1); kind=kind[:-7]
        if kind not in('hght','water.extm'): continue
        l=int(g[1]); c=int(g[2:],16); t=terrain.SIZE*2**(8-l); new=sarc(dec(f.read_bytes()))
        for k in range(4):
            i,j=(sum((c+k>>2*b+s&1)<<b for b in range(8)) for s in(0,1)); d=new.get(f'5{l}{c+k:08X}.{kind}')
            if d is None: continue
            a=O.tile(i,j,kind,l); n=256 if kind=='hght' else 64; X,Z=i*t-8000,j*t-8000
            if a==d: continue
            if a is None: out.append((X,Z,X+t,Z+t)); continue
            e=(np.frombuffer(a,np.uint8).reshape(n,n,-1)!=np.frombuffer(d,np.uint8).reshape(n,n,-1)).any(-1); r,q=np.nonzero(e.any(1))[0],np.nonzero(e.any(0))[0]; out.append((X+(q[0]-1)*t/n,Z+(r[0]-1)*t/n,X+(q[-1]+2)*t/n,Z+(r[-1]+2)*t/n))
    units={p.parent.name for p in (root/'Map/MainField').glob('*/*.smubin')}
    for p in ('Pack/TitleBG.pack','Pack/AocMainField.pack'):
        if (root/p).exists(): a,b=sarc(dec((root/p).read_bytes())),sarc(dec((O.file(p) or root/p).read_bytes())); units|={n.split('/')[2] for n,d in a.items() if n.startswith('Map/MainField/') and b.get(n)!=d}
    for u in sorted(units):
        key=lambda o:(o[0],tuple(np.round(o[1],2)),tuple(np.round(o[2],3).ravel().tolist()))
        a,b=({},{})
        for W,D in((N,a),(O,b)):
            for o in W.unit(u)[0]:
                if W.kind(o[0])!='none': D[key(o)]=(o,W)
        for k in a.keys()^b.keys(): (n,p,A),W=(a.get(k) or b[k]); P=W.mesh(n)[0]; out+=[(*(q.min(0)[[0,2]]+[p[0],p[2]]),*(q.max(0)[[0,2]]+[p[0],p[2]])) for q in [P@A.T] if len(q)]
        r=[{(q.round(2).tobytes(),w):(q,w) for q,w in W.unit(u)[1]} for W in(N,O)]
        for k in r[0].keys()^r[1].keys(): q,w=r[0].get(k) or r[1][k]; out.append((q[:,0].min()-w,q[:,2].min()-w,q[:,0].max()+w,q[:,2].max()+w))
    other={re.sub(r'(-\d+)?\.sbfres$','',f.name) for f in (root/'Model').glob('*.sbfres') if '.Tex' not in f.name}; other={n for n,i in N.info.items() if i[0] in other and n in O.info and N.kind(n)!='none' and not (len(N.mesh(n)[0])==len(O.mesh(n)[0]) and (N.mesh(n)[0]==O.mesh(n)[0]).all())}
    if other:          # another model for things that already stand somewhere
        for i in range(10):
            for j in range(1,9): out+=[(*(q.min(0)[[0,2]]+[p[0],p[2]]),*(q.max(0)[[0,2]]+[p[0],p[2]])) for n,p,A in N.unit(f'{"ABCDEFGHIJ"[i]}-{j}')[0] if n in other for q in [np.concatenate([N.mesh(n)[0],O.mesh(n)[0]])@A.T] if len(q)]
    return [tuple(float(v) for v in r) for r in _join(out,20)]
def _job(a): return square(*a[:-1],**a[-1])
def update(mod,area=None,mods=(),inside=None,whole=False,kinds=None,procs=3,say=print):
    """area: (x0,z0,x1,z1) or None (then it finds what changed by itself); inside(x,z): only these points; whole: draw everything in the area anew, not only what changed"""
    import concurrent.futures as cf; L=changes(mod,mods,kinds) if area is None else [tuple(area)]; new=[Path(mod),*mods]; S={}
    for r in L:
        for s in squares(r[0]-4,r[1]-4,r[2]+4,r[3]+4): S.setdefault(s,[]).append(r)
    a,b=_eco(new),_eco(mods); m1,m0=_mask(new),_mask(mods)
    for s in {k for k in m1 if m1[k]!=m0.get(k,0)}: S.setdefault(s,[])
    if a[0]!=b[0]:
        for s in [f'{c}-{j}' for c in 'ABCDEFGHIJ' for j in range(1,9)]:
            if (_regions(a[1],s,135,(0,135,0,135))!=_regions(b[1],s,135,(0,135,0,135))).any():
                S.setdefault(s,[]); x,z=corner(s)
                if s not in m1 and len(np.unique(_regions(a[1],s,135,(0,135,0,135))))>1: say(f'  careful: square {s} now belongs to several towers but has no entry in MainFieldArea.byaml (Mask)')
    say('  places:',', '.join(f'{r[0]:.0f} {r[1]:.0f} to {r[2]:.0f} {r[3]:.0f}' for r in L[:12])+(' ...' if len(L)>12 else '') if L else 'nothing on the ground changed'); J=[(mod,s,S[s],tuple(map(str,mods)),None if procs>1 else inside,whole,kinds,{}) for s in sorted(S)]; Z=[]
    def done(s,r): Z.extend(r[0]); say(f'  {s}: {r[1]} points changed, {len(r[0])} pictures')
    if procs>1 and len(J)>1 and inside is None:
        with cf.ProcessPoolExecutor(min(procs,len(J))) as E: [done(j[1],r) for j,r in zip(J,E.map(_job,J))]
    else: [done(j[1],square(mod,j[1],j[2],mods,inside,whole,kinds)) for j in J]
    return Z
def run(mod,area=None,on=(),whole=False):
    """the kit's command: update, the size table, and pictures this command made earlier that are not needed any more"""
    import objects; mod=Path(mod).resolve(); assert (mod/'romfs').exists(),f'{mod} has no romfs folder'; K=C_/f'made_{zlib.crc32(str(mod).lower().encode()):08x}.json'; before=json.loads(K.read_text()) if K.exists() and area is None else []; Z=update(mod,area,on,whole=whole); now=[n.replace('.b','.sb') for n,_ in Z]
    for n in set(before)-set(now): (mod/'romfs'/n).unlink(missing_ok=True)
    K.write_text(json.dumps(sorted(set(now)|(set(json.loads(K.read_text())) if area is not None and K.exists() else set())))); n=objects.sizes(mod,Z,on) if Z else 0; print(f'{len(Z)} map pictures written, {n} entries in the size table changed'); return Z
