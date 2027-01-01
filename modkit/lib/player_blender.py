"""The Blender half of player.py (runs inside Blender):  new <data folder> <out.blend>   |   export <ask.json> <out.npz>   Lines that start with '> ' are shown to the user."""
import bpy,sys,json,math,numpy as np; from pathlib import Path; from mathutils import Matrix,Vector as V
A=sys.argv[sys.argv.index('--')+1:]
def new(D,OUT):
    D=Path(D); Z=np.load(D/'link.npz'); J=json.loads((D/'link.json').read_text()); bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; S.name='Link'; S.render.fps=30; FIX=Matrix.Rotation(math.pi/2,4,'X')
    def coll(n): c=bpy.data.collections.new(n); S.collection.children.link(c); return c
    def mat(al):
        n=al or 'no picture'; m=bpy.data.materials.get(n)
        if m: return m
        m=bpy.data.materials.new(n); m.use_nodes=True; t=m.node_tree; b=t.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=.85; b.inputs['Specular IOR Level'].default_value=.15; p=D/'tex'/f'{al}.png'
        if al and p.exists():
            i=t.nodes.new('ShaderNodeTexImage'); i.image=bpy.data.images.load(str(p)); i.image.pack(); i.location=(-400,200); t.links.new(i.outputs[0],b.inputs['Base Color'])
            if 'lash' in al: t.links.new(i.outputs[1],b.inputs['Alpha'])
        return m
    def mesh(k,al):
        p,n,uv,ix=(Z[f'{k}/{q}'] for q in('p','n','uv','i')); me=bpy.data.meshes.new(k.split('|')[1]); me.from_pydata(p.tolist(),[],ix.tolist()); l=np.empty(len(me.loops),np.int32); me.loops.foreach_get('vertex_index',l); u=uv[l].copy(); u[:,1]=1-u[:,1]
        me.uv_layers.new(name='UVMap').data.foreach_set('uv',u.astype(np.float32).ravel()); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); me.normals_split_custom_set_from_vertices((n/np.linalg.norm(n,axis=1,keepdims=True).clip(1e-6)).tolist()); me.materials.append(mat(al)); return bpy.data.objects.new(me.name,me)
    col=coll('Link'); ad=bpy.data.armatures.new('Link'); arm=bpy.data.objects.new('Link',ad); col.objects.link(arm); bpy.context.view_layer.objects.active=arm; arm.matrix_world=FIX; bpy.ops.object.mode_set(mode='EDIT'); eb=[]
    for (n,p),w in zip(J['bones'],Z['rest']):
        b=ad.edit_bones.new(n); b.head=(0,0,0); b.tail=(0,.04,0); b.matrix=Matrix(w.tolist()).normalized(); eb.append(b)
        if p>=0: b.parent=eb[p]
    bpy.ops.object.mode_set(mode='OBJECT'); ad.display_type='STICK'; names=[n for n,_ in J['bones']]; par=[p for _,p in J['bones']]; assert max(abs(np.array(ad.bones[n].matrix_local)-w).max() for n,w in zip(names,Z['rest']))<1e-3,'rest pose differs'
    for h in J['meshes']:
        k=h['name']; o=mesh(k,h['alb']); col.objects.link(o); o.parent=arm; o.modifiers.new('Skeleton','ARMATURE').object=arm; o.hide_select=True; g,w=Z[k+'/g'],Z[k+'/w']
        for j in np.unique(g): o.vertex_groups.new(name=names[j])
        for c in range(g.shape[1]):
            for v,(j,x) in enumerate(zip(g[:,c],w[:,c])):
                if x>0: o.vertex_groups[names[j]].add([v],float(x),'ADD')
    for h in J['hold']:
        c=coll('Holds '+h['name']); e=bpy.data.objects.new('HAND '+h['name'],None); e.empty_display_size=.1; e.empty_display_type='ARROWS'; c.objects.link(e); k=e.constraints.new('COPY_TRANSFORMS'); k.target=arm; k.subtarget=h['bone']
        f=bpy.data.objects.new('HOLD '+h['name'],None); f.empty_display_size=.05; c.objects.link(f); f.parent=e; f.location=h['offset']
        for m in h['meshes']: o=mesh(m['name'],m['alb']); c.objects.link(o); o.parent=f
    R=Z['rest']; IL=np.linalg.inv(np.array([np.linalg.inv(R[p])@R[i] if p>=0 else R[i] for i,p in enumerate(par)])); arm.animation_data_create(); first=None
    for n,F,loop in J['clips']:
        B=IL[None]@Z['clip/'+n].astype(float); a=bpy.data.actions.new(n); a.use_fake_user=True; a['like']=n; a.use_cyclic=loop; sl=a.slots.new(id_type='OBJECT',name='Link'); bag=a.layers.new('Motion').strips.new(type='KEYFRAME').channelbag(sl,ensure=True); first=first or (a,sl,F)
        for j,bn in enumerate(names):
            X=B[:,j]; still=abs(X-X[0]).max()<1e-6
            if still and abs(X[0]-np.eye(4)).max()<1e-6 and j: continue
            s=np.linalg.norm(X[:,:3,:3],axis=1); q=[Matrix((x[:3,:3]/y).tolist()).to_quaternion() for x,y in zip(X,s)]
            for u,v in zip(q,q[1:]):
                if u.dot(v)<0: v.negate()
            for path,v in(('location',X[:,:3,3]),('rotation_quaternion',np.array([tuple(x) for x in q])))+((('scale',s),) if abs(s-1).max()>1e-4 else ()):
                for c in range(v.shape[1]):
                    fr=np.array([0,F]) if still else np.arange(F+1); fc=bag.fcurves.new(f'pose.bones["{bn}"].{path}',index=c); fc.keyframe_points.add(len(fr)); fc.keyframe_points.foreach_set('co',np.stack([fr+1,v[fr,c]],1).ravel()); fc.keyframe_points.foreach_set('interpolation',[1]*len(fr)); fc.update()
    arm.animation_data.action=first[0]; arm.animation_data.action_slot=first[1]; S.frame_start,S.frame_end=1,first[2]+1; S.frame_set(1)
    L=Z['clip/'+J['clips'][0][0]][0].astype(float); W=[]
    for i,p in enumerate(par): W.append((W[p] if p>=0 else np.eye(4))@L[i])
    e=max(abs(np.array(arm.pose.bones[n].matrix)-w).max() for n,w in zip(names,W)); assert e<1e-2,f'the pose differs from the game by {e}'; print(f'> pose compared with the game: at most {e:.6f} off')
    sun=bpy.data.objects.new('Sun',bpy.data.lights.new('Sun','SUN')); sun.data.energy=3.2; sun.rotation_euler=(math.radians(50),math.radians(12),math.radians(-35)); S.collection.objects.link(sun); cam=bpy.data.objects.new('Camera',bpy.data.cameras.new('Camera')); S.collection.objects.link(cam); S.camera=cam; cam.location=(-1.6,-4.2,1.35); cam.rotation_euler=(V((0,0,.85))-cam.location).to_track_quat('-Z','Y').to_euler()
    w=bpy.data.worlds.new('Sky'); w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.45,.52,.6,1); S.world=w; S.render.engine='BLENDER_EEVEE'; S.view_settings.view_transform='Standard'
    for sc in bpy.data.screens:
        for ar in sc.areas:
            if ar.type=='VIEW_3D': ar.spaces[0].shading.type='MATERIAL'; ar.spaces[0].region_3d.view_perspective='CAMERA'
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT))
def export(ask,out):
    q=json.loads(Path(ask).read_text()); S=bpy.context.scene; arm=next((o for o in bpy.data.objects if o.type=='ARMATURE' and all(b in o.pose.bones for b in('Skl_Root','Spine_1','Weapon_R'))),None); assert arm,"no skeleton with the names of Link's bones in this file"
    miss=[b for b in q['bones'] if b not in arm.pose.bones]; assert not miss,'bones are missing: '+', '.join(miss[:10]); arm.hide_viewport=False; arm.animation_data_create(); ad=arm.animation_data; P=[arm.pose.bones[b] for b in q['bones']]; out_={}; info={}
    for t in ad.nla_tracks: t.mute=True
    no=[n for n in q['actions'] if n not in bpy.data.actions]; assert not no,'no such action: '+', '.join(no)
    for a in bpy.data.actions:
        if a.name not in q['actions'] if q['actions'] else (a.name in q['game'] or not a.slots): continue
        sl=next((s for s in a.slots if s.target_id_type=='OBJECT'),None)
        if not sl: continue
        if not q['actions'] and not any(fc.data_path.startswith('pose.bones') for l in a.layers for st in l.strips for bag in st.channelbags for fc in bag.fcurves): continue
        for pb in arm.pose.bones: pb.matrix_basis.identity()
        ad.action=a; ad.action_slot=sl; f0,f1=[int(round(x)) for x in a.frame_range]; M=[]
        for f in range(f0,f1+1): S.frame_set(f); M.append([np.array(p.matrix) for p in P])
        out_[a.name]=np.array(M); info[a.name]=dict(loop=bool(a.use_cyclic),like=str(a.get('like','')))
    np.savez_compressed(out,info=np.array(json.dumps(info)),**out_)
dict(new=new,export=export)[A[0]](*A[1:])
