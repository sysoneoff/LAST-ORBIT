import bpy, math, os, json
from mathutils import Vector
from pathlib import Path
OUT=Path(__file__).parent
MODELS=OUT/'models'
MODELS.mkdir(exist_ok=True)
# All figures are original, stylized modular humanoid meshes, not the concept image itself.
# Coordinates: Z up, -Y forward. Art direction V2. Scale ~1.8 m.
PROFILES={
 'commander':('#26364b','#a3afb6',1.00,1.00,0.95,0.12,'player'),
 'guardian':('#30383d','#a17b50',1.17,1.08,1.18,0.18,'player'),
 'engineer':('#444c3d','#8e9980',1.04,0.97,1.00,0.24,'player'),
 'explorer':('#676772','#77708d',0.91,1.02,0.89,0.09,'player'),
 'vanguard':('#34373c','#9f5546',1.08,1.01,1.08,0.13,'player'),
 'planet_sentinel':('#474b53','#c1c6c8',0.95,0.97,0.95,0.08,'bot'),
 'planet_support':('#4f5553','#c1c6c8',1.02,0.95,1.02,0.17,'bot'),
 'tower_warden':('#433e39','#8e7049',1.21,1.13,1.20,0.17,'tower'),
 'tower_scout':('#47444c','#9c7cc4',0.88,0.9,0.88,0.07,'tower')
}
def hexcol(s):
    sr=[int(s.lstrip('#')[i:i+2],16)/255 for i in (0,2,4)]
    return tuple((v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4) for v in sr)+(1,)
def mat(name,c,metal=0,rough=.5,emission=0):
    m=bpy.data.materials.new(name);m.diffuse_color=hexcol(c);m.use_nodes=True
    p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=hexcol(c);p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=rough
    if emission:
        p.inputs['Emission Color'].default_value=hexcol(c);p.inputs['Emission Strength'].default_value=emission
    return m
def reset():
    bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
    for me in list(bpy.data.meshes):
        if not me.users:bpy.data.meshes.remove(me)
    for ma in list(bpy.data.materials):
        if not ma.users:bpy.data.materials.remove(ma)
def build(role,profile):
    reset()
    primary,accent,w,h,armor,pack,kind=profile
    cloth=mat('FLEX_BASE','#20262b',0,.82)
    plates=mat('ROLE_ARMOR',primary,.28,.42)
    trim=mat('PLANET_ACCENT',accent,.25,.52)
    helmet=mat('SENSOR_GLASS','#101518',.06,.24)
    bright=mat('SENSOR_LIGHT','#a8e7ed' if kind=='player' else '#d9b070' if kind=='bot' else '#ad91e9',.06,.31,2.1)
    rubber=mat('JOINTS','#13171a',0,.77)
    objects=[]
    armdata=bpy.data.armatures.new(role+'_skeleton');rig=bpy.data.objects.new(role+'_rig',armdata);bpy.context.collection.objects.link(rig);bpy.context.view_layer.objects.active=rig;rig.select_set(True);bpy.ops.object.mode_set(mode='EDIT')
    bones={}
    def b(n,a,z,p=None):
        bone=armdata.edit_bones.new(n);bone.head=Vector(a);bone.tail=Vector(z)
        if p:bone.parent=bones[p]
        bones[n]=bone
    b('hips',(0,0,.88),(0,0,1.04));b('spine',(0,0,1.04),(0,0,1.24),'hips');b('chest',(0,0,1.24),(0,0,1.48),'spine');b('neck',(0,0,1.48),(0,0,1.57),'chest');b('head',(0,0,1.57),(0,0,1.82),'neck')
    for side,sg in [('L',1),('R',-1)]:
        b('upper_arm.'+side,(sg*.225*w,0,1.42),(sg*.49*w,0,1.23),'chest')
        b('forearm.'+side,(sg*.49*w,0,1.23),(sg*.66*w,0,1.00),'upper_arm.'+side)
        b('hand.'+side,(sg*.66*w,0,1.00),(sg*.70*w,0,.89),'forearm.'+side)
        b('thigh.'+side,(sg*.101*w,0,.94),(sg*.118*w,.008,.53),'hips')
        b('shin.'+side,(sg*.118*w,.008,.53),(sg*.125*w,.005,.14),'thigh.'+side)
        b('foot.'+side,(sg*.125*w,.005,.14),(sg*.125*w,-.15,.07),'shin.'+side)
    bpy.ops.object.mode_set(mode='OBJECT')
    rig.show_in_front=True
    def bind(obj,material,bone):
        obj.data.materials.append(material);obj.parent=rig
        vg=obj.vertex_groups.new(name=bone);vg.add(list(range(len(obj.data.vertices))),1.0,'REPLACE')
        mod=obj.modifiers.new('Skin','ARMATURE');mod.object=rig
        for poly in obj.data.polygons:poly.use_smooth=True
        objects.append(obj);return obj
    def rings(name,center,levels,bone,material,n=16,axis=None):
        # Cross sections: height, width-radius, depth-radius; rounded fitted solid contour.
        verts=[];faces=[]
        direction=Vector(axis or (0,0,1));rot=direction.normalized().to_track_quat('Z','Y')
        for z,rx,ry in levels:
            for i in range(n):
                a=2*math.pi*i/n
                v=rot@Vector((rx*math.cos(a),ry*math.sin(a),z))
                verts.append(tuple(Vector(center)+v))
        for j in range(len(levels)-1):
            for i in range(n):faces.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i))
        faces.extend([tuple(reversed(range(n))),tuple((len(levels)-1)*n+i for i in range(n))])
        me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces);me.update();ob=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(ob);return bind(ob,material,bone)
    def pill(name,a,z,r1,r2,depth,bone,material,n=14):
        a,z=Vector(a),Vector(z);delta=z-a;L=delta.length
        return rings(name,a,[(0,r1*.72,r1*depth*.72),(.06*L,r1,r1*depth),(.25*L,r1*1.02,r1*depth),(.78*L,r2,r2*depth),(.94*L,r2*.95,r2*depth*.95),(L,r2*.7,r2*depth*.7)],bone,material,n,delta)
    def shape(name,loc,scale,bone,material,segments=20,r=12):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=segments,ring_count=r,location=loc);o=bpy.context.object;o.name=name
        o.scale=scale;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
        return bind(o,material,bone)
    def bevelbox(name,loc,scale,bone,material,bevel=.012):
        bpy.ops.mesh.primitive_cube_add(size=1,location=loc);ob=bpy.context.object;ob.name=name;ob.dimensions=scale
        bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
        m=ob.modifiers.new('Bevel','BEVEL');m.width=bevel;m.segments=2
        bpy.context.view_layer.objects.active=ob;bpy.ops.object.modifier_apply(modifier=m.name)
        return bind(ob,material,bone)
    # Core suit and separate recognisable armor contours
    rings('pelvis',(0,0,.97),[(-.13,.10*w,.072),(-.09,.153*w,.105),(.03,.161*w,.105),(.095,.145*w,.09)],'hips',cloth,20)
    rings('abdominal flex',(0,0,1.13),[(-.11,.139*w,.091),(-.03,.142*w,.09),(.05,.161*w,.10),(.14,.18*w,.117)],'spine',cloth,20)
    rings('chest armor',(0,0,1.32),[(-.11,.155*w,.092),(-.055,.19*w,.119),(.09,.223*w,.122*armor),(.155,.19*w,.098),(.18,.143*w,.08)],'chest',plates,20)
    # Fitted frontal torso panels / recessed midline; shallow contour, not real equipment
    bevelbox('collar seal',(0,0,1.49),(.22*w,.17,.075),'chest',rubber,.018)
    shape('neck seal',(0,0,1.545),(.071,.066,.082),'neck',rubber)
    rings('helmet shell',(0,0,1.69),[(-.12,.073,.071),(-.09,.103,.101),(-.025,.117,.111),(.065,.107,.102),(.125,.075,.073),(.145,.035,.036)],'head',plates,24)
    # Continuous black sensor visor; distinct front, no cartoon eyes.
    shape('black sensor face',(0,-.070,1.691),(.097,.064,.104),'head',helmet,24,14)
    if kind=='player':
        bevelbox('sensor line',(0,-.133,1.709),(.118,.008,.008),'head',bright,.003)
        for x in [-.017,.017]:shape('sensor dot',(x,-.135,1.685),(.004,.003,.004),'head',bright,8,6)
    elif kind=='bot':
        bevelbox('bot sensor vertical',(0,-.134,1.70),(.024,.009,.064),'head',bright,.004)
    else:
        for x in [-.034,.034]:bevelbox('warden sensor',(x,-.128,1.70),(.012,.012,.045),'head',bright,.003)
    # Back power module gives obvious rear read
    bevelbox('rear module',(0,.112+pack*.12,1.32),(.17*w,.045+pack*.42,.22),'chest',plates,.017)
    bevelbox('rear identity',(0,.151+pack*.31,1.36),(.055,.012,.07),'chest',trim,.004)
    bevelbox('chest identity',(0,-.126*armor,1.355),(.095*w,.018,.028),'chest',trim,.005)
    bevelbox('belt',(0,0,1.015),(.302*w,.211,.052),'hips',rubber,.015)
    bevelbox('buckle',(0,-.11,1.015),(.078,.02,.044),'hips',trim,.006)
    for side,sg in [('L',1),('R',-1)]:
        a=Vector((sg*.225*w,0,1.42));el=Vector((sg*.49*w,0,1.23));wr=Vector((sg*.66*w,0,1))
        shape('shoulder '+side,a,(.092*armor,.103*armor,.105*armor),'upper_arm.'+side,plates)
        pill('upper sleeve '+side,a,el,.073*w,.052*w,.86,'upper_arm.'+side,cloth)
        pill('upper plate '+side,a.lerp(el,.13),a.lerp(el,.54),.081*armor,.068*armor,.94,'upper_arm.'+side,plates)
        shape('elbow '+side,el,(.057*w,.052,.065),'forearm.'+side,rubber)
        pill('forearm '+side,el,wr,.066*armor,.045*w,.9,'forearm.'+side,plates)
        pill('forearm stripe '+side,el.lerp(wr,.18),el.lerp(wr,.28),.068*armor,.065*armor,.94,'forearm.'+side,trim)
        pill('glove '+side,wr,(sg*.70*w,0,.89),.048*w,.039*w,.81,'hand.'+side,rubber)
        hip=Vector((sg*.101*w,0,.94));knee=Vector((sg*.118*w,.008,.53));ankle=Vector((sg*.125*w,.005,.14))
        pill('thigh suit '+side,hip,knee,.095*w,.063*w,.94,'thigh.'+side,cloth)
        pill('thigh plate '+side,hip.lerp(knee,.13),hip.lerp(knee,.65),.09*armor,.073*w,.99,'thigh.'+side,plates)
        shape('knee joint '+side,knee,(.064*w,.067,.077),'shin.'+side,rubber)
        shape('knee plate '+side,(knee.x,-.047,knee.z),(.062*w,.035,.075),'shin.'+side,plates)
        pill('shin armor '+side,knee,ankle,.07*armor,.053*w,.84,'shin.'+side,plates)
        shape('ankle '+side,ankle,(.057*w,.06,.05),'foot.'+side,rubber)
        bevelbox('boot '+side,(ankle.x,-.047,.076),(.128*w,.235,.108),'foot.'+side,plates,.032)
        bevelbox('sole '+side,(ankle.x,-.047,.027),(.134*w,.239,.036),'foot.'+side,rubber,.012)
        if role=='engineer' or role=='planet_support':
            bevelbox('utility side '+side,(hip.x+sg*.075,.024,.99),(.09,.12,.12),'hips',plates,.012)
        if role=='guardian' or role=='tower_warden':
            shape('guardian outer plate '+side,(a.x+sg*.04,0,a.z+.028),(.098*armor,.100,.085),'upper_arm.'+side,plates)
    # Broad badge and modular armor panels. Preserve black sensor visor and neutral base.
    if role=='commander':
        for sg in (-1,1):
            o=bevelbox('commander shoulder stripe',(sg*.18*w,-.055,1.445),(.12,.08,.025),'chest',trim,.008)
    elif role=='guardian' or role=='tower_warden':
        bevelbox('central chest panel',(0,-.116*armor,1.33),(.24*w,.045,.18),'chest',plates,.025)
        for sg in (-1,1):
            bevelbox('guardian trim '+str(sg),(sg*.095*w,-.144*armor,1.36),(.025,.014,.11),'chest',trim,.007)
    elif role=='explorer' or role=='tower_scout':
        for sg in (-1,1):
            bevelbox('mobility stripe '+str(sg),(sg*.10*w,-.113,1.35),(.018,.012,.12),'chest',trim,.004)
    elif role=='vanguard':
        for sg in (-1,1):
            bevelbox('vanguard stripe '+str(sg),(sg*.108*w,-.125*armor,1.335),(.056,.025,.12),'chest',trim,.01)
    else:
        bevelbox('utility chest panel',(.06,-.119,1.32),(.09,.045,.14),'chest',trim,.01)
    # Consolidate rigid skinned pieces into one mesh with shared material slots.
    bpy.ops.object.select_all(action='DESELECT')
    for o in objects:o.select_set(True)
    bpy.context.view_layer.objects.active=objects[0]
    bpy.ops.object.join()
    joined=bpy.context.object;joined.name=role+'_mesh'
    # All pieces' original vertex-group weights survive joining.
    objects=[joined]
    # Apply overall uniform stature to meshes and skeleton by rig scale (GLB transforms retain this).
    rig.scale=(1,1,h)
    # Select only rig and mesh descendants, export a rigged modular character.
    bpy.ops.object.select_all(action='DESELECT');rig.select_set(True)
    for o in objects:o.select_set(True)
    bpy.context.view_layer.objects.active=rig
    # A-Pose; create simple preview rig rotations, not production animation.
    bpy.ops.export_scene.gltf(filepath=str(MODELS/(role+'.glb')),export_format='GLB',use_selection=True,export_animations=False,export_yup=True,export_apply=False,export_draco_mesh_compression_enable=False)
    bpy.ops.wm.save_as_mainfile(filepath=str(MODELS/(role+'.blend')))
    return {'role':role,'kind':kind,'mesh_objects':len(objects),'tris':sum(sum(len(p.vertices)-2 for p in o.data.polygons) for o in objects),'rig_bones':len(rig.data.bones),'height_scale':h,'material_slots':6,'glb':role+'.glb'}
if __name__=='__main__':
    results=[]
    for k,v in PROFILES.items():
        results.append(build(k,v))
    (OUT/'manifest.json').write_text(json.dumps(results,indent=2))
    print('CHARACTER_MANIFEST',json.dumps(results))
