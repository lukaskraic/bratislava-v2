import sys,os; sys.path.insert(0,os.path.dirname(__file__))
import bpy,time; bpy.ops.wm.read_factory_settings(use_empty=True)
import palace,math
from lib import *
t=time.time(); mb,win,Ws,g,ops,U=palace.build(); a=mb.obj('Palace'); b=win.obj('PalaceWin'); print('faces',len(mb.f),len(win.f),time.time()-t)
cols={'facade':(.85,.84,.8),'trim':(.9,.88,.84),'roof':(.7,.2,.07),'quoin':(.8,.78,.72),'glass':(.05,.08,.12),'glass_dark':(.03,.04,.06),'win_wood':(.2,.08,.04),'setts':(.35,.35,.35),'sandstone':(.6,.5,.33),'door_red':(.25,.05,.03),'glass_blue':(.05,.3,.5),'roof_metal':(.2,.25,.27),'statue':(.8,.78,.72)}
for m in bpy.data.materials:
    c=cols.get(m.name,(.5,.5,.5)); m.diffuse_color=(*c,1)
sc=bpy.context.scene; sc.render.engine='BLENDER_WORKBENCH'; sc.display.shading.light='STUDIO'; sc.display.shading.color_type='MATERIAL'; sc.display.shading.show_shadows=True; sc.display.shading.show_cavity=True; sc.display.shading.show_backface_culling=True
sc.render.resolution_x=1400; sc.render.resolution_y=800
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera=cam; cam.data.clip_end=2000
for i,(p,t_,l) in enumerate([((-8,-100,8),(-5,-35,26),24),((95,20,3),(42,-10,22),22),((-80,-75,4),(-30,-20,26),24),((10,-6,10.3),(-20,14,20),18),((60,-90,75),(0,0,20),30)]):
    cam.location=p; cam.rotation_euler=(V(t_)-V(p)).to_track_quat('-Z','Y').to_euler(); cam.data.lens=l; sc.render.filepath=os.path.join(os.environ['SP'],f'm/p{i}.png'); bpy.ops.render.render(write_still=True)
