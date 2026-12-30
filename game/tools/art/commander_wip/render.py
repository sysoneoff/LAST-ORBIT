import bpy
from pathlib import Path
from mathutils import Vector
p=Path(__file__).parent
bpy.ops.wm.open_mainfile(filepath=str(p/'models'/'commander.blend'))
s=bpy.context.scene
s.render.engine='CYCLES';s.cycles.samples=40;s.cycles.use_denoising=False
s.render.resolution_x=720;s.render.resolution_y=900;s.render.resolution_percentage=100
s.view_settings.view_transform='AgX'
s.world.use_nodes=True;s.world.node_tree.nodes.get('Background').inputs[0].default_value=(.045,.052,.065,1);s.world.node_tree.nodes.get('Background').inputs[1].default_value=.4
def aim(ob,point):ob.rotation_euler=(Vector(point)-ob.location).to_track_quat('-Z','Y').to_euler()
def light(name,loc,energy,color,size):
    bpy.ops.object.light_add(type='AREA',location=loc);o=bpy.context.object;o.name=name;o.data.energy=energy;o.data.color=color;o.data.shape='DISK';o.data.size=size;aim(o,(0,0,1))
light('Key',(-2,-3,3),150,(.8,.89,1),2)
light('Fill',(2,-2,1.5),85,(1,.88,.72),2)
light('Rim',(1,2,3),190,(.65,.79,1),1.5)
bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.002))
o=bpy.context.object;m=bpy.data.materials.new('Studio');m.diffuse_color=(.06,.065,.081,1);o.data.materials.append(m)
bpy.ops.object.camera_add(location=(2.1,-6,1.37));cam=bpy.context.object;aim(cam,(0,0,.93));cam.data.type='ORTHO';cam.data.ortho_scale=2.16;s.camera=cam
s.render.filepath=str(p/'commander-front.png');bpy.ops.render.render(write_still=True)
cam.location=(2.1,6,1.37);aim(cam,(0,0,.93));s.render.filepath=str(p/'commander-back.png');bpy.ops.render.render(write_still=True)
