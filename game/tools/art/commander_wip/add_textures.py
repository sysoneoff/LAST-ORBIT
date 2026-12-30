import bpy, math, random
from pathlib import Path
from array import array
p=Path(__file__).parent
bpy.ops.wm.open_mainfile(filepath=str(p/'models'/'commander.blend'))
random.seed(27)
N=256
def image(name, fn, noncolor=False):
    im=bpy.data.images.new(name,width=N,height=N,alpha=False)
    im.colorspace_settings.name='Non-Color' if noncolor else 'sRGB'
    a=array('f')
    for y in range(N):
        for x in range(N):a.extend(fn(x,y))
    im.pixels.foreach_set(a);im.update();im.pack()
    return im
def fabric(x,y):
    # Small woven textile lattice, low contrast; not a replacement for geometry.
    return .86+.035*math.cos(x*math.pi)+.025*math.cos(y*math.pi)+.06*random.random()+.035*math.sin(x*.073+y*.08)
def normal(x,y):
    dx=.12*math.sin(x*math.pi/2)*math.cos(y*math.pi/2);dy=.12*math.cos(x*math.pi/2)*math.sin(y*math.pi/2)
    return (.5+dx,.5+dy,1,1)
normal_img=image('woven_cloth_normals',normal,True)
# Store each base color texture in sRGB, no procedural nodes required in Godot.
def srgb(v):return 12.92*v if v<=.0031308 else 1.055*v**(1/2.4)-.055
for name in ['FLEX_BASE','WEBBING','JOINTS','SEAM','ROLE_ARMOR','PANEL','HARDWARE','PLANET_ACCENT']:
    m=bpy.data.materials.get(name);nodes=m.node_tree.nodes;links=m.node_tree.links;bs=nodes.get('Principled BSDF')
    col=tuple(srgb(v) for v in bs.inputs['Base Color'].default_value[:3])
    textile=name in ['FLEX_BASE','WEBBING','JOINTS','SEAM']
    def f(x,y):
        t=fabric(x,y) if textile else .96+.015*math.sin(x*.12+y*.07)+.028*random.random()
        return (*[min(1,max(0,t*v)) for v in col],1)
    im=image(name+'_basecolor',f)
    tex=nodes.new('ShaderNodeTexImage');tex.image=im;tex.extension='REPEAT';links.new(tex.outputs['Color'],bs.inputs['Base Color'])
    uv=nodes.new('ShaderNodeUVMap');uv.uv_map='UVMap'
    links.new(uv.outputs['UV'],tex.inputs['Vector'])
    if textile:
        normtex=nodes.new('ShaderNodeTexImage');normtex.image=normal_img;normtex.extension='REPEAT';links.new(uv.outputs['UV'],normtex.inputs['Vector'])
        n=nodes.new('ShaderNodeNormalMap');n.inputs['Strength'].default_value=.23;links.new(normtex.outputs['Color'],n.inputs['Color']);links.new(n.outputs['Normal'],bs.inputs['Normal'])
# Scale the UVs without a mapping node, glTF supports them directly.
mesh=bpy.data.objects.get('commander_mesh')
for uv in mesh.data.uv_layers.active.data:uv.uv*=7
bpy.ops.object.select_all(action='DESELECT')
mesh.select_set(True);mesh.parent.select_set(True);bpy.context.view_layer.objects.active=mesh.parent
bpy.ops.export_scene.gltf(filepath=str(p/'models'/'commander.glb'),export_format='GLB',use_selection=True,export_animations=False)
bpy.ops.wm.save_as_mainfile(filepath=str(p/'models'/'commander.blend'))
