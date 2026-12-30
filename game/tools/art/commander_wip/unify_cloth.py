import bpy, bmesh
from pathlib import Path
from mathutils.kdtree import KDTree
p=Path(__file__).parent
bpy.ops.wm.open_mainfile(filepath=str(p/'models'/'commander.blend'))
ob=bpy.data.objects['commander_mesh']
bpy.ops.object.select_all(action='DESELECT');ob.select_set(True);bpy.context.view_layer.objects.active=ob
# Select fabric surfaces; retain the armor, visor, accessories and boots.
bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='DESELECT');bpy.context.tool_settings.mesh_select_mode=(False,False,True)
bm=bmesh.from_edit_mesh(ob.data)
idx=next(i for i,m in enumerate(ob.data.materials) if m.name=='FLEX_BASE')
for f in bm.faces:f.select_set(f.material_index==idx)
bmesh.update_edit_mesh(ob.data)
bpy.ops.mesh.separate(type='SELECTED');bpy.ops.object.mode_set(mode='OBJECT')
cloth=next(o for o in bpy.context.selected_objects if o!=ob and o.type=='MESH')
# Preserve original vertex weights for transfer to the unified fabric surface.
kd=KDTree(len(cloth.data.vertices));weights=[]
for i,v in enumerate(cloth.data.vertices):
    kd.insert(v.co,i);weights.append({cloth.vertex_groups[g.group].name:g.weight for g in v.groups if g.weight>0})
kd.balance()
bpy.ops.object.select_all(action='DESELECT');cloth.select_set(True);bpy.context.view_layer.objects.active=cloth
for mod in list(cloth.modifiers):cloth.modifiers.remove(mod)
cloth.data.remesh_voxel_size=.0065
bpy.ops.object.voxel_remesh()
sm=cloth.modifiers.new('Tailored smooth cloth','SMOOTH');sm.factor=.34;sm.iterations=4;bpy.ops.object.modifier_apply(modifier=sm.name)
dec=cloth.modifiers.new('Reduce fabric mesh','DECIMATE');dec.ratio=min(1,10500/max(1,len(cloth.data.polygons)));bpy.ops.object.modifier_apply(modifier=dec.name)
# Reassign material to all fabric and reconstruct normalized interpolated skin weights.
cloth.data.materials.clear();cloth.data.materials.append(bpy.data.materials['FLEX_BASE'])
for f in cloth.data.polygons:f.material_index=0;f.use_smooth=True
cloth.vertex_groups.clear()
groups={b.name:cloth.vertex_groups.new(name=b.name) for b in ob.parent.data.bones}
for v in cloth.data.vertices:
    acc={}
    for co,j,d in kd.find_n(v.co,4):
        k=1/max(.002,d)**2
        for name,w in weights[j].items():acc[name]=acc.get(name,0)+w*k
    best=sorted(acc.items(),key=lambda x:-x[1])[:4]
    total=sum(w for _,w in best)
    if total==0:groups['hips'].add([v.index],1,'REPLACE')
    else:
        for name,w in best:groups[name].add([v.index],w/total,'REPLACE')
mod=cloth.modifiers.new('Skin','ARMATURE');mod.object=ob.parent
bpy.ops.object.select_all(action='DESELECT');cloth.select_set(True);ob.select_set(True);bpy.context.view_layer.objects.active=ob
bpy.ops.object.join()
# Rebuild UVs after voxel topology change and maintain weave scale.
bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.mesh.normals_make_consistent(inside=False);bpy.ops.uv.smart_project(angle_limit=1.15,island_margin=.008);bpy.ops.object.mode_set(mode='OBJECT')
for uv in ob.data.uv_layers.active.data:uv.uv*=7
bpy.ops.object.select_all(action='DESELECT');ob.select_set(True);ob.parent.select_set(True);bpy.context.view_layer.objects.active=ob.parent
bpy.ops.export_scene.gltf(filepath=str(p/'models'/'commander.glb'),export_format='GLB',use_selection=True,export_animations=False)
bpy.ops.wm.save_as_mainfile(filepath=str(p/'models'/'commander.blend'))
print('TRIANGLES',sum(len(f.vertices)-2 for f in ob.data.polygons))
