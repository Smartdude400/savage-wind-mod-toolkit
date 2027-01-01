"""Example: a new one-handed sword as an item of its own, made only from code, stuck in the ground beside the Dueling Peaks Stable. python build.py [output folder] [x y z of the tip]
For a real one, model it in Blender, export it with modkit/blender_export.py and read it with objects.load."""
import sys; from pathlib import Path; H=Path(__file__).resolve().parent; K=next(q for p in H.parents for q in(p,p/'modkit') if (q/'kit.py').exists()); sys.path.insert(0,str(K/'lib'))
import items,objects,numpy as np; from PIL import Image,ImageDraw
M=items.fresh(sys.argv[1] if len(sys.argv)>1 else H/'mod/Example Sword','Example Sword','A plain example sword.'); ON=items.installed([M.name])
# the picture: left half steel, right half leather. Weapons are painted in plain areas; the shine picture says what is metal (green)
S=128; alb=Image.new('RGB',(S,S),(78,82,86)); d=ImageDraw.Draw(alb); d.rectangle((0,0,10,S),fill=(112,116,120)); d.rectangle((64,0,S,S),fill=(66,44,32)); [d.line((64,y,S,y+14),fill=(46,30,22),width=3) for y in range(-14,S,12)]
nrm=Image.new('RGB',(S,S),(128,128,255)); spm=Image.new('RGB',(S,S),(200,235,0)); ImageDraw.Draw(spm).rectangle((64,0,S,S),fill=(70,0,0)); steel,wrap=(.02,.02,.46,.98),(.54,.02,.98,.98)
# the shape: +z is along the blade, the hand is at 0, x is the width (- the sharp side), in metres
sword=items.join([items.box((0,0,.50),(.085,.020,.78),steel,.75),items.box((0,0,.095),(.26,.05,.05),steel),items.box((0,0,-.03),(.042,.036,.20),wrap),items.box((0,0,-.16),(.07,.05,.06),steel)])
pic=Image.new('RGBA',(300,300)); p=ImageDraw.Draw(pic); [p.line(a,fill=c,width=w) for a,c,w in(((70,230,250,50),(170,176,184,255),26),((40,260,90,210),(120,82,60,255),18),((60,190,110,240),(150,156,164,255),16))]
Z=items.weapon(M,'Weapon_Sword_001','Weapon_Sword_951',[[sword]],dict(Alb=alb,Nrm=nrm,Spm=spm),'Example Sword','A sword made by an example script.\nChange its shape, its colours and\nits numbers.',{'Attack.Power':12,'General.Life':25},picture=pic,on=ON)
at=[float(v) for v in sys.argv[2:5]] or [1734.5,115.45,1938.]; Z+=objects.put_on_map(M,[dict(name='Weapon_Sword_951',at=[at[0],at[1]+.72,at[2]],turn=(1.57,0.,0.),key='example sword',more={'!Parameters':items.FOUND})],src=ON)      # turned by 90 degrees round x, the blade points down
print('room set for',objects.sizes(M,Z,ON),'files in',M)
