"""Right-hand typing mesh and unmirrored no-watch copy. Unity mirrors the latter."""
import bpy as b, bmesh
from math import *
from mathutils import Vector as V
from pathlib import Path
D=Path(__file__).resolve().parent
b.ops.wm.open_mainfile(filepath=str(D/'Hand.blend'))
scene=b.context.scene
source=scene.objects['Hand']
names=['Index','Middle','Ring','Little','Thumb']
keys=[(-27,145),(-8,148),(11,146),(30,139),(-55,104)]
def smooth(q):
    q=max(0,min(1,q))
    return q*q*(3-2*q)
def finger(x,y,z):
    if x<-42 and y<115 and z<-8:
        return 4,smooth((y-65)/29)*smooth((-x-42)/11)
    if y<99:return 0,0
    k=min(range(4),key=lambda i: abs(x-[-31,-8,16,36][i]))
    return k,smooth((y-[105,106,104,100][k])/[44,47,44,32][k])
def make(name):
    obj=source.copy()
    obj.data=source.data.copy()
    scene.collection.objects.link(obj)
    obj.name=obj.data.name=name
    b.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    b.context.view_layer.objects.active=obj
    if name=='TypingLeft':
        bm=bmesh.new()
        bm.from_mesh(obj.data)
        watch={'Hand_Brass','Hand_Dial','Hand_Leather','Hand_Ivory'}
        bmesh.ops.delete(bm,geom=[f for f in bm.faces if obj.data.materials[f.material_index].name in watch and f.calc_center_median().y<0],context='FACES')
        bm.to_mesh(obj.data)
        bm.free()
    groups=[[] for _ in names]
    for vertex in obj.data.vertices:
        p=vertex.co*1000
        k,t=finger(*p)
        if t==0:continue
        groups[k].append((vertex.index,t))
        if k==4:continue
        # Increase distal joint flexion, preserving nail curvature.
        hinge=[121,127,122,109][k]
        a=radians(-[22,25,19,8][k])*smooth((p.y-hinge+11)/20)
        p.y,p.z=hinge+(p.y-hinge)*cos(a)-(p.z+9)*sin(a),-9+(p.y-hinge)*sin(a)+(p.z+9)*cos(a)
        vertex.co=p*.001
    for k,group in enumerate(groups):
        lowest=min((obj.data.vertices[i].co for i,t in group),key=lambda p:p.z)
        delta=V((*keys[k],-45))*.001-lowest
        for i,t in group:obj.data.vertices[i].co+=delta*t
    obj.data.update()
    obj.shape_key_add(name='Basis')
    for k,group in enumerate(groups):
        key=obj.shape_key_add(name=names[k],from_mix=False)
        key.value=0.0
        for i,t in group:key.data[i].co.z-=.0055*t
        contact=min((obj.data.vertices[i].co for i,t in group),key=lambda p:p.z)
        lowest=min(key.data[i].co.z for i,t in group)
        print(names[k],contact[:],lowest)
        assert abs(contact.z+.045)<.0004 and abs(lowest+.0505)<.0004
    assert obj.location.length==0
    b.ops.export_scene.fbx(filepath=str(D/(name+'.fbx')),use_selection=True,use_mesh_modifiers=False,axis_forward='-Z',axis_up='Y',bake_anim=False,add_leaf_bones=False)
    return obj
right=make('Typing')
left=make('TypingLeft')
source.hide_render=True
left.scale.x=-1
left.location.x=-.073
right.location.x=.073
for item in [left,right]:
    for k,(x,y) in enumerate(keys):
        b.ops.mesh.primitive_cube_add(size=1,location=(item.location.x+item.scale.x*x*.001,y*.001,-.053))
        key=b.context.object
        key.dimensions=(.017 if k!=4 else .031,.017,.005)
        b.ops.object.transform_apply(location=False,rotation=False,scale=True)
        bevel=key.modifiers.new('edge','BEVEL')
        bevel.width=.0016
        bevel.segments=3
        key.data.materials.append(b.data.materials['Hand_Dial'])
scene.camera.location=(-.1,-.23,.47)
scene.camera.rotation_euler=(V((0,.06,0))-scene.camera.location).to_track_quat('-Z','Y').to_euler()
scene.camera.data.ortho_scale=.345
scene.cycles.samples=3
scene.render.resolution_x=980
scene.render.resolution_y=720
scene.render.filepath=str(D/'Typing.png')
b.ops.render.render(write_still=True)
right.data.shape_keys.key_blocks['Index'].value=1
left.data.shape_keys.key_blocks['Little'].value=1
scene.camera.location=(-.15,.62,.16)
scene.camera.rotation_euler=(V((0,.11,-.02))-scene.camera.location).to_track_quat('-Z','Y').to_euler()
scene.camera.data.ortho_scale=.26
scene.render.filepath=str(D/'TypingPress.png')
b.ops.render.render(write_still=True)
b.ops.wm.read_factory_settings(use_empty=True)
for name in ['Typing','TypingLeft']:
    b.ops.import_scene.fbx(filepath=str(D/(name+'.fbx')))
    obj=b.data.objects[name]
    print(name,obj.data.shape_keys.key_blocks.keys())
    assert obj.data.shape_keys.key_blocks.keys()[1:]==names
    assert all(obj.data.shape_keys.key_blocks[n].value==0 for n in names)


