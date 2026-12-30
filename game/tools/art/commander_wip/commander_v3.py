import bpy, math, os, json
from mathutils import Vector
from pathlib import Path
OUT=Path(__file__).parent
MODELS=OUT/'models'
MODELS.mkdir(exist_ok=True)
import random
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
    cloth=mat('FLEX_BASE','#354052',0,.88)
    plates=mat('ROLE_ARMOR','#29303a',.12,.57)
    trim=mat('PLANET_ACCENT',accent,.25,.52)
    helmet=mat('SENSOR_GLASS','#101518',.06,.24)
    bright=mat('SENSOR_LIGHT','#a8e7ed' if kind=='player' else '#d9b070' if kind=='bot' else '#ad91e9',.06,.31,2.1)
    rubber=mat('JOINTS','#252a30',0,.83)
    seam=mat('SEAM','#161c23',0,.8)
    web=mat('WEBBING','#515861',0,.83)
    hardware=mat('HARDWARE','#555c65',.42,.39)
    panel=mat('PANEL','#424c57',.18,.63)
    objects=[]
    armdata=bpy.data.armatures.new(role+'_skeleton');rig=bpy.data.objects.new(role+'_rig',armdata);bpy.context.collection.objects.link(rig);bpy.context.view_layer.objects.active=rig;rig.select_set(True);bpy.ops.object.mode_set(mode='EDIT')
    bones={}
    def b(n,a,z,p=None):
        bone=armdata.edit_bones.new(n);bone.head=Vector(a);bone.tail=Vector(z)
        if p:bone.parent=bones[p]
        bones[n]=bone
    b('hips',(0,0,.88),(0,0,1.04));b('spine',(0,0,1.04),(0,0,1.24),'hips');b('chest',(0,0,1.24),(0,0,1.48),'spine');b('neck',(0,0,1.48),(0,0,1.57),'chest');b('head',(0,0,1.57),(0,0,1.82),'neck')
    for side,sg in [('L',1),('R',-1)]:
        b('upper_arm.'+side,(sg*.225*w,0,1.42),(sg*.33*w,0,1.23),'chest')
        b('forearm.'+side,(sg*.33*w,0,1.23),(sg*.39*w,0,1.00),'upper_arm.'+side)
        b('hand.'+side,(sg*.39*w,0,1.00),(sg*.405*w,0,.83),'forearm.'+side)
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
        for j,(z,rx,ry) in enumerate(levels):
            for i in range(n):
                a=2*math.pi*i/n
                v=rot@Vector((rx*math.cos(a)*(1+(.017*math.sin(i*3.3+j*2.1) if 'suit' in name or 'sleeve' in name or 'flex' in name else 0)),ry*math.sin(a)*(1+(.025*math.cos(i*2.4+j*2.3) if 'suit' in name or 'sleeve' in name or 'flex' in name else 0)),z))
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
    def panel_shape(name,loc,outline,depth,bone,material,bevel=.008):
        # A faceted raised textile or composite panel, defined on the X/Z plane.
        n=len(outline)
        verts=[(x, y, z) for y in (-depth/2,depth/2) for x,z in outline]
        faces=[tuple(range(n-1,-1,-1)),tuple(range(n,n*2))]
        faces.extend((i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n))
        me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces);me.update()
        ob=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(ob);ob.location=loc
        bpy.context.view_layer.objects.active=ob;ob.select_set(True)
        m=ob.modifiers.new('Edge rounding','BEVEL');m.width=bevel;m.segments=3
        bpy.ops.object.modifier_apply(modifier=m.name)
        return bind(ob,material,bone)
    def boot_shape(name,x,levels,bone,material):
        # Cross sections with longer toes and narrow ankle; anatomically grounded silhouette.
        verts=[];n=24
        for z,c,rx,ry in levels:
            for i in range(n):
                a=2*math.pi*i/n
                verts.append((x+rx*math.cos(a),c+ry*math.sin(a),z))
        faces=[tuple(reversed(range(n))),tuple((len(levels)-1)*n+i for i in range(n))]
        for j in range(len(levels)-1):
            faces.extend((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for i in range(n))
        me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces);me.update()
        ob=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(ob)
        return bind(ob,material,bone)
    # Core suit and separate recognisable armor contours
    rings('pelvis',(0,0,.97),[(-.14,.108,.079),(-.10,.145,.105),(-.045,.166,.121),(.015,.169,.119),(.08,.147,.101)],'hips',cloth,32)
    rings('abdominal flex',(0,0,1.13),[(-.13,.145,.105),(-.10,.151,.106),(-.065,.145,.10),(-.025,.151,.104),(.02,.154,.108),(.06,.165,.11),(.11,.173,.114),(.14,.18,.117)],'spine',cloth,32)
    rings('chest suit',(0,0,1.32),[(-.14,.15,.096),(-.08,.168,.11),(-.02,.183,.121),(.05,.208,.127),(.10,.215,.114),(.145,.185,.094),(.18,.111,.077)],'chest',cloth,32)
    # Fitted frontal torso panels / recessed midline; shallow contour, not real equipment
    bevelbox('collar seal',(0,0,1.49),(.176*w,.148,.048),'chest',rubber,.018)
    shape('neck seal',(0,0,1.545),(.063,.059,.061),'neck',rubber)
    rings('helmet shell',(0,0,1.69),[(-.12,.073,.071),(-.09,.103,.101),(-.025,.117,.111),(.065,.107,.102),(.125,.075,.073),(.145,.035,.036)],'head',plates,24)
    # Continuous black sensor visor; distinct front, no cartoon eyes.
    shape('black sensor face',(0,-.068,1.695),(.099,.067,.112),'head',helmet,40,24)
    if kind=='player':
        bevelbox('sensor line',(0,-.135,1.709),(.101,.006,.004),'head',bright,.003)
        for x in [-.017,.017]:shape('sensor dot',(x,-.135,1.685),(.004,.003,.004),'head',bright,8,6)
    elif kind=='bot':
        bevelbox('bot sensor vertical',(0,-.134,1.70),(.024,.009,.064),'head',bright,.004)
    else:
        for x in [-.034,.034]:bevelbox('warden sensor',(x,-.128,1.70),(.012,.012,.045),'head',bright,.003)
    # Back power module gives obvious rear read
    bevelbox('rear module',(0,.112+pack*.12,1.32),(.17*w,.045+pack*.42,.22),'chest',plates,.017)
    bevelbox('rear identity',(0,.151+pack*.31,1.36),(.055,.012,.07),'chest',trim,.004)
    bevelbox('chest identity',(0,-.127*armor,1.389),(.056*w,.010,.013),'chest',trim,.004)
    bevelbox('belt',(0,0,1.015),(.302*w,.211,.052),'hips',rubber,.015)
    bevelbox('buckle',(0,-.11,1.015),(.078,.02,.044),'hips',trim,.006)
    for side,sg in [('L',1),('R',-1)]:
        a=Vector((sg*.225*w,0,1.42));el=Vector((sg*.33*w,0,1.23));wr=Vector((sg*.39*w,0,1))
        shape('shoulder '+side,a,(.085,.089,.090),'upper_arm.'+side,cloth)
        pill('upper sleeve '+side,a,el,.085,.063,.97,'upper_arm.'+side,cloth,24)
        pill('shoulder band '+side,a.lerp(el,.10),a.lerp(el,.28),.087,.082,1.0,'upper_arm.'+side,trim,24)
        shape('elbow '+side,el,(.066,.061,.076),'forearm.'+side,cloth)
        pill('forearm sleeve '+side,el,wr,.071,.051,.97,'forearm.'+side,cloth,24)
        pill('forearm cuff '+side,el.lerp(wr,.73),el.lerp(wr,.94),.056,.053,1.01,'forearm.'+side,web,24)
        pill('glove palm '+side,wr,(sg*.406,0,.918),.043,.039,.69,'hand.'+side,rubber,20)
        for i in range(4):
            x=sg*(.374+i*.019)
            z=.857+(.012 if i==3 else 0)
            pill('glove finger '+side+str(i),(x,-.008,.938),(x+sg*.008,-.017,z),.0114,.009,.88,'hand.'+side,rubber,12)
            shape('glove knuckle '+side+str(i),(x,.019,.928),(.009,.006,.013),'hand.'+side,panel,12,8)
        pill('glove thumb '+side,(sg*.358,-.014,.974),(sg*.342,-.023,.921),.016,.012,.85,'hand.'+side,rubber,12)
        hip=Vector((sg*.101*w,0,.94));knee=Vector((sg*.118*w,.008,.53));ankle=Vector((sg*.125*w,.005,.14))
        pill('thigh suit '+side,hip,knee,.113,.075,1.02,'thigh.'+side,cloth,28)
        bevelbox('thigh pocket '+side,(sg*.165,-.076,.785),(.089,.067,.136),'thigh.'+side,cloth,.014)
        bevelbox('thigh pocket flap '+side,(sg*.165,-.112,.831),(.091,.015,.041),'thigh.'+side,web,.008)
        bevelbox('thigh pocket seam '+side,(sg*.165,-.121,.787),(.006,.005,.063),'thigh.'+side,seam,.002)
        shape('knee joint '+side,knee,(.079,.078,.095),'shin.'+side,cloth)
        guard=[(-.043,-.053),(-.052,.023),(-.035,.065),(.033,.065),(.052,.023),(.044,-.053),(.025,-.074),(-.025,-.074)]
        panel_shape('knee plate '+side,(knee.x,-.084,knee.z+.008),guard,.042,'shin.'+side,plates,.009)
        panel_shape('knee inset '+side,(knee.x,-.11,knee.z+.008),[(x*.76,z*.76) for x,z in guard],.012,'shin.'+side,panel,.005)
        pill('shin suit '+side,knee,ankle,.081,.053,1.05,'shin.'+side,cloth,28)
        shape('ankle '+side,ankle,(.057,.060,.052),'foot.'+side,cloth)
        boot_shape('boot shell '+side,ankle.x,[(.026,-.061,.066,.127),(.042,-.061,.072,.129),(.065,-.060,.069,.123),(.090,-.054,.062,.105),(.112,-.025,.056,.081),(.15,.008,.054,.061),(.20,.012,.057,.058),(.224,.012,.056,.057)],'foot.'+side,rubber)
        boot_shape('sole '+side,ankle.x,[(.008,-.061,.065,.126),(.018,-.061,.072,.131),(.036,-.061,.072,.13)],'foot.'+side,seam)
        for i in range(4):
            bevelbox('boot seam '+side+str(i),(ankle.x,-.066+i*.012,.106+i*.013),(.066,.009,.005),'foot.'+side,web,.002)
        for i in range(5):
            # fabric wrinkle ridges at knee and ankle, rather than exposed robot joints
            z=.255+i*.022
            r=.055+i*.0013
            rings('cuff fold',(ankle.x,.007,z),[(-.008,r,.058),(0,r+.006,.065),(.008,r,.058)],'shin.'+side,cloth,20)
        panel_shape('forearm protection '+side,(sg*.375,-.059,1.10),[(-.033,.07),(.031,.07),(.038,-.03),(.022,-.064),(-.022,-.064),(-.038,-.03)],.018,'forearm.'+side,plates,.007)
        strip_dummy=0
        if role=='engineer' or role=='planet_support':
            bevelbox('utility side '+side,(hip.x+sg*.075,.024,.99),(.09,.12,.12),'hips',plates,.012)
        if role=='guardian' or role=='tower_warden':
            shape('guardian outer plate '+side,(a.x+sg*.04,0,a.z+.028),(.098*armor,.100,.085),'upper_arm.'+side,plates)
    # Fictional sealed exploration suit: contour-fitted fabric panels, straps, seams.
    def strip(name,points,width,depth,bone,material):
        for i,(a,b) in enumerate(zip(points,points[1:])):
            a,b=Vector(a),Vector(b)
            o=bevelbox(name+str(i),(a+b)/2,(width,depth,(b-a).length+.004),bone,material,min(width*.22,.004))
            o.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler()
    for sg in [-1,1]:
        strip('harness',[(sg*.139,-.081,1.485),(sg*.138,-.121,1.398),(sg*.125,-.135,1.30),(sg*.118,-.118,1.22)],.034,.017,'chest',web)
        bevelbox('harness clasp',(sg*.137,-.139,1.387),(.045,.021,.045),'chest',hardware,.007)
        bevelbox('clasp inset',(sg*.137,-.152,1.388),(.025,.006,.023),'chest',seam,.004)
        strip('side seam',[(sg*.165,-.09,1.31),(sg*.145,-.106,1.235),(sg*.133,-.109,1.17),(sg*.133,-.10,1.075)],.012,.009,'spine',seam)
        strip('back harness',[(sg*.135,.080,1.48),(sg*.139,.115,1.39),(sg*.128,.121,1.24)],.028,.015,'chest',web)
        bevelbox('hip pouch',(sg*.137,-.068,1.012),(.084,.094,.117),'hips',plates,.013)
        bevelbox('hip pouch flap',(sg*.137,-.116,1.044),(.084,.013,.035),'hips',web,.006)
        bevelbox('belt loop',(sg*.072,-.111,1.015),(.021,.015,.060),'hips',web,.004)
        # Rounded side helmet shell and subtle hardware.
        shape('helmet side shell',(sg*.101,0,1.695),(.023,.064,.068),'head',plates,24,16)
        shape('helmet side insert',(sg*.12,.006,1.695),(.009,.034,.038),'head',hardware,20,12)
        strip('shoulder accent',[(sg*.105,-.052,1.49),(sg*.171,-.067,1.459),(sg*.213,-.048,1.432)],.026,.015,'chest',trim)
    # Fitted chest yoke and back panel with beveled polygon silhouette.
    for sg in [-1,1]:
        pts=[(sg*x,z) for x,z in [(0.008,.059),(.09,.074),(.155,.048),(.149,-.013),(.108,-.035),(.008,-.024)]]
        panel_shape('chest yoke',(0,-.117,1.365),pts,.017,'chest',plates,.006)
        strip('trouser side stitching',[(sg*.203,-.028,.862),(sg*.199,-.04,.75),(sg*.181,-.041,.64)],.006,.005,'thigh.'+('L' if sg>0 else 'R'),seam)
        strip('sleeve stitching',[(sg*.269,-.067,1.39),(sg*.296,-.068,1.32),(sg*.326,-.06,1.25)],.006,.005,'upper_arm.'+('L' if sg>0 else 'R'),seam)
    panel_shape('abdomen insert',(0,-.105,1.178),[(-.092,.052),(.092,.052),(.115,-.013),(.075,-.057),(-.075,-.057),(-.115,-.013)],.012,'spine',cloth,.006)
    # Collar rings, centered seam, small fictional status badge.
    for i in range(3):
        rings('collar fold',(0,0,1.48+i*.013),[(-.007,.082,.076),(0,.089,.083),(.007,.083,.076)],'neck',rubber,32)
    strip('front center seam',[(0,-.132,1.43),(0,-.133,1.32),(0,-.116,1.23)],.012,.008,'chest',seam)
    bevelbox('status module',(.13,-.151,1.342),(.046,.027,.076),'chest',plates,.008)
    bevelbox('status glass',(.13,-.168,1.355),(.024,.006,.029),'chest',helmet,.004)
    bevelbox('status dot',(.13,-.172,1.355),(.009,.002,.004),'chest',bright,.001)
    bevelbox('back module cover',(0,.186,1.342),(.13,.025,.155),'chest',panel,.013)
    for i in range(4):
        bevelbox('back recessed line'+str(i),(0,.202,1.294+i*.024),(.085,.006,.008),'chest',seam,.002)
    # Consolidate rigid skinned pieces into one mesh with shared material slots.
    bpy.ops.object.select_all(action='DESELECT')
    for o in objects:o.select_set(True)
    bpy.context.view_layer.objects.active=objects[0]
    bpy.ops.object.join()
    joined=bpy.context.object;joined.name=role+'_mesh'
    # Smooth skinning of fabric only; keep composite panels firmly attached.
    cloth_ids={i for i,m in enumerate(joined.data.materials) if m.name=='FLEX_BASE'}
    cloth_vertices=set(v for poly in joined.data.polygons if poly.material_index in cloth_ids for v in poly.vertices)
    matrix=joined.matrix_world
    for i in cloth_vertices:
        v=joined.data.vertices[i];co=matrix@v.co
        x,y,z=co
        if abs(x)>.23:
            side='L' if x>0 else 'R';transition=1.23;lower='forearm.'+side;upper='upper_arm.'+side;span=.075
        elif z<.75:
            side='L' if x>0 else 'R';transition=.53;lower='shin.'+side;upper='thigh.'+side;span=.09
        elif abs(x)<.16:
            transition=1.24;lower='spine';upper='chest';span=.065
        else:continue
        if abs(z-transition)>span:continue
        t=(z-transition+span)/(2*span);t=t*t*(3-2*t)
        for vg in joined.vertex_groups:vg.remove([i])
        if t>0:joined.vertex_groups[upper].add([i],t,'REPLACE')
        if t<1:joined.vertex_groups[lower].add([i],1-t,'REPLACE')
    # All pieces' original vertex-group weights survive joining.
    objects=[joined]
    bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.mesh.normals_make_consistent(inside=False);bpy.ops.uv.smart_project(angle_limit=1.15,island_margin=0.01);bpy.ops.object.mode_set(mode='OBJECT')
    # Apply overall uniform stature to meshes and skeleton by rig scale (GLB transforms retain this).
    rig.scale=(1,1,h)
    # Select only rig and mesh descendants, export a rigged modular character.
    bpy.ops.object.select_all(action='DESELECT');rig.select_set(True)
    for o in objects:o.select_set(True)
    bpy.context.view_layer.objects.active=rig
    # A-Pose; create simple preview rig rotations, not production animation.
    bpy.ops.export_scene.gltf(filepath=str(MODELS/(role+'.glb')),export_format='GLB',use_selection=True,export_animations=False,export_yup=True,export_apply=False,export_draco_mesh_compression_enable=False)
    bpy.ops.wm.save_as_mainfile(filepath=str(MODELS/(role+'.blend')))
    return {'role':role,'kind':kind,'mesh_objects':len(objects),'tris':sum(sum(len(p.vertices)-2 for p in o.data.polygons) for o in objects),'rig_bones':len(rig.data.bones),'height_scale':h,'material_slots':len(joined.data.materials),'glb':role+'.glb'}
if __name__=='__main__':
    results=[]
    for k,v in [('commander',PROFILES['commander'])]:
        results.append(build(k,v))
    (OUT/'manifest.json').write_text(json.dumps(results,indent=2))
    print('CHARACTER_MANIFEST',json.dumps(results))
