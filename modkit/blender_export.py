"""Any Blender objects -> one .npz the kit can turn into a game model.
blender -b file.blend -P blender_export.py -- out.npz <part>=<collection or object>[,<more>] ...
Parts become shapes of the game model (names are yours). A part called 'collision' is written as boxes: one per object (its size, place and turn). Blender's Z is up, the game's Y is up: this is converted.
Colours painted on the mesh (first colour attribute) are written too. Add '<part>_far=...' for a simpler version seen from far away, or it is made automatically."""
import bpy,sys,numpy as np,json; from mathutils import Matrix
A=sys.argv[sys.argv.index('--')+1:]; out={}; dg=bpy.context.evaluated_depsgraph_get(); Y=Matrix(((1,0,0,0),(0,0,1,0),(0,-1,0,0),(0,0,0,1)))
def objs(names):
    for n in names.split(','):
        if n in bpy.data.collections: yield from (o for o in bpy.data.collections[n].all_objects)
        else: yield bpy.data.objects[n]
def grab(L,ratio=1.):
    P=[];N=[];T=[];S=[];U=[];C=[];I=[];k=0
    for o in L:
        if o.type not in('MESH','CURVE','FONT','SURFACE'): continue
        m=None
        if ratio<1 and o.type=='MESH': m=o.modifiers.new('far','DECIMATE'); m.ratio=ratio; bpy.context.view_layer.update()
        me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); W=Y@o.matrix_world; flip=W.determinant()<0; me.transform(W)
        if flip: me.flip_normals()
        if not me.uv_layers: me.uv_layers.new()
        if any(len(q.vertices)>4 for q in me.polygons):
            tm=o.modifiers.new('tri','TRIANGULATE'); bpy.context.view_layer.update(); nm=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); nm.transform(W); me=nm; o.modifiers.remove(tm)
            if flip: me.flip_normals()
            if not me.uv_layers: me.uv_layers.new()
        me.calc_loop_triangles(); me.calc_tangents(); n=len(me.loops); g=lambda c,a,w,t=np.float32:(lambda q:(c.foreach_get(a,q),q.reshape(-1,w))[1])(np.empty(len(c)*w,t))
        vi=g(me.loops,'vertex_index',1,np.int32)[:,0]; P.append(g(me.vertices,'co',3)[vi]); N.append(g(me.loops,'normal',3)); T.append(g(me.loops,'tangent',3)); S.append(g(me.loops,'bitangent_sign',1)); uv=g(me.uv_layers.active.data,'uv',2); uv[:,1]=1-uv[:,1]; U.append(uv); a=me.color_attributes.active_color if me.color_attributes else None
        if a: c=g(a.data,'color',4); c=c if a.domain=='CORNER' else c[vi]
        else: c=np.ones((n,4),np.float32)
        C.append(c); I.append(g(me.loop_triangles,'loops',3,np.int32)+k); k+=n
        if m: o.modifiers.remove(m)
    return dict(p=np.concatenate(P),n=np.concatenate(N),t=np.concatenate(T),s=np.concatenate(S)[:,0],uv=np.concatenate(U),c=np.concatenate(C),i=np.concatenate(I))
parts=dict(a.split('=',1) for a in A[1:]); names=[p for p in parts if p!='collision' and not p.endswith('_far')]
for p in names:
    a=grab(list(objs(parts[p]))); b=grab(list(objs(parts[p+'_far']))) if p+'_far' in parts else grab(list(objs(parts[p])),.35); print('PART',p,len(a['i']),'triangles, far',len(b['i']))
    for l,m in enumerate((a,b)):
        for k,v in m.items(): out[f'{p}/{l}/{k}']=v
if 'collision' in parts:
    B=[]
    for o in objs(parts['collision']):
        if o.type!='MESH': continue
        q=np.array([v.co for v in o.data.vertices]); lo,hi=q.min(0),q.max(0); L,R,Sc=o.matrix_world.decompose(); c=Y@(o.matrix_world@__import__('mathutils').Vector((lo+hi)/2)); G=(Y@R.to_matrix().to_4x4()@Y.inverted()).to_euler('XYZ'); d=(hi-lo)*np.abs(np.array(Sc)); B.append(dict(name=o.name,at=list(c),size=[float(d[0]),float(d[2]),float(d[1])],turn=list(G)))
    out['collision']=np.array(json.dumps(B)); print('COLLISION',len(B),'boxes')
out['parts']=np.array(names); np.savez_compressed(A[0],**out)
