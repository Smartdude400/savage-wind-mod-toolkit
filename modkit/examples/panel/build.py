"""Example: a program in the game that shows a small panel of its own with Link's position. python build.py [output folder]
A real panel's picture is better made in Blender or a paint program than in code."""
import sys,shutil; from pathlib import Path; H=Path(__file__).resolve().parent; K=next(q for p in H.parents for q in(p,p/'modkit') if (q/'kit.py').exists()); sys.path.insert(0,str(K/'lib'))
import items,objects,ui,mod,files,numpy as np; from PIL import Image,ImageDraw
M=items.fresh(sys.argv[1] if len(sys.argv)>1 else H/'mod/Example Panel','Example Panel','Shows where Link is.'); ON=items.installed([M.name])
im=Image.new('RGBA',(256,64)); ImageDraw.Draw(im).rounded_rectangle((1,1,254,62),14,fill=(8,10,8,180),outline=(255,252,198,120),width=2)
u=ui.Screen(files.get('Pack/Bootup.pack',ON)); m=u.picture_material('M_ExPicture',u.texture('Nt_GamePadBG_00^r',np.asarray(im))); c=u.text_material('M_ExCream',(255,252,198))
u.panel('N_Example_00',-470,-300,[u.pic('P_ExamplePlate_00',0,0,256,40,m,(0,0,256,64)),u.text('T_Example_00',0,0,240,30,c,'...',18,0,32)]); b,n=u.save(); objects.write(M,'Pack/Bootup.pack',b); objects.sizes(M,[('Layout/Common.blarc',n)],ON); shutil.copytree(H/'source',M/'source'); mod.build(M)
