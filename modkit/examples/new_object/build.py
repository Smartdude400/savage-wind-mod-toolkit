"""Example: a new solid object (a plain table) placed beside the Dueling Peaks Stable. python build.py [output folder] [x y z]     find a height with: test do "goto x 500 z; wait 5; pos" """
import sys; from pathlib import Path; H=Path(__file__).resolve().parent; K=next(q for p in H.parents for q in(p,p/'modkit') if (q/'kit.py').exists()); sys.path.insert(0,str(K/'lib'))
import items,objects,numpy as np; from PIL import Image,ImageDraw
M=items.fresh(sys.argv[1] if len(sys.argv)>1 else H/'mod/Example Table','Example Table','A plain example table on the map.'); ON=items.installed([M.name]); at=[float(v) for v in sys.argv[2:5]] or [1732.,115.40,1939.]
r=np.random.default_rng(1); S=256; alb=Image.new('RGB',(S,S),(84,66,48)); d=ImageDraw.Draw(alb); [d.line((x,int(r.integers(-60,S)),x+int(r.integers(-3,4)),int(r.integers(60,S+60))),fill=tuple(int(v*k) for v in(84,66,48)),width=int(r.integers(1,4))) for x,k in zip(r.integers(0,S,90),r.choice([.8,.88,1.12,1.2],90))]
nrm=Image.new('RGB',(S,S),(128,128,0))                     # on world objects blue is the shine: 0 for wood
up=lambda m:{**m,'p':m['p'][:,[0,2,1]]*[1,1,-1],'n':m['n'][:,[0,2,1]]*[1,1,-1],'t':m['t'][:,[0,2,1]]*[1,1,-1]}      # items.box counts z as up; in the world y is up
table=up(items.join([items.box((0,0,.80),(2.4,1.1,.12)),*[items.box((x,y,.37),(.16,.16,.74),top=.85) for x in(-1,1) for y in(-.4,.4)]])); solid=[dict(at=(0,.43,0),size=(2.4,.86,1.1))]
Z=items.thing(M,'Obj_ExampleTable_A_01',[[table],None],{'Obj_BoxWood_A_01_Alb':np.asarray(alb),'Obj_BoxWood_A_01_Nrm':np.asarray(nrm)},solid,'Example table',new='Obj_ExTable_A',on=ON)
Z+=objects.put_on_map(M,[dict(name='Obj_ExampleTable_A_01',at=at,turn=.5,key='example table')],src=ON); print('room set for',objects.sizes(M,Z,ON),'files in',M)
