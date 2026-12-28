"""Render photographed Mực and animation checks from 04_Muc.blend."""
import sys, bpy as b
import numpy as np
from mathutils import Vector
from pathlib import Path
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root))
from mouth import mouth
scene=b.context.scene
rig=b.data.objects['Muc_Rig']
assert len(rig.animation_data.nla_tracks)==5 and scene.render.fps==30
cat=b.data.collections.new('Char_Muc')
scene.collection.children.link(cat)
for o in list(scene.objects):
    cat.objects.link(o)
    scene.collection.objects.unlink(o)
mouth(rig,b.data.objects['Head'])
# Interpolate fibers radially across the three original iris material slots.
head=b.data.objects['Head'].data
polar=np.zeros((len(head.vertices),3),'f')
shade=np.zeros(len(polar),'f')
for start in (78252,152571):
    a=np.arange(128)*np.pi/64
    for j,dark in enumerate((.11,.52,.84,.97,1,.91,.87,.62,.21)):
        zone=slice(start+128*j,start+128*(j+1))
        polar[zone]=np.column_stack((np.cos(a),np.sin(a),np.full(128,j*.008)))
        shade[zone]=dark*(.86-.27*np.sin(a))
head.attributes.new('IrisRay','FLOAT_VECTOR','POINT').data.foreach_set('vector',polar.ravel())
head.attributes.new('IrisDepth','FLOAT','POINT').data.foreach_set('value',shade)
for name in ('Nose','Amber','Honey','Bronze','Pupil','Kohl'):
    m=b.data.materials['Coon_'+name]
    n=m.node_tree.nodes
    link=m.node_tree.links.new
    bs=n.get('Principled BSDF')
    if name in ('Pupil','Amber','Honey','Bronze'):
        bs.inputs['Roughness'].default_value=.138
        bs.inputs['Specular IOR Level'].default_value=.066
        bs.inputs['Coat Weight'].default_value=.053
        bs.inputs['Coat Roughness'].default_value=.086
    if name=='Pupil':continue
    coord=n.new('ShaderNodeTexCoord')
    coord.location=(-1000,60)
    texture=n.new('ShaderNodeTexNoise')
    texture.location=(-765,65)
    texture.inputs['Scale'].default_value=1350
    texture.inputs['Detail'].default_value=4
    link(coord.outputs['Object'],texture.inputs['Vector'])
    if name in ('Nose','Kohl'):
        bump=n.new('ShaderNodeBump')
        bump.location=(-310,0)
        bump.inputs['Strength'].default_value=.17
        bump.inputs['Distance'].default_value=.00026
        link(texture.outputs[0],bump.inputs['Height'])
        link(bump.outputs[0],bs.inputs['Normal'])
    else:
        radial=n.new('ShaderNodeAttribute')
        radial.attribute_name='IrisRay'
        radial.location=(-1000,325)
        link(radial.outputs['Vector'],texture.inputs['Vector'])
        texture.inputs['Scale'].default_value=25
        tones=n.new('ShaderNodeValToRGB')
        tones.location=(-420,100)
        for e,rgb,position in zip(tones.color_ramp.elements,((.104,.084,.047),(.441,.395,.245)),(.26,.73)):
            e.position=position
            e.color=(*rgb,1)
        link(texture.outputs[0],tones.inputs[0])
        light=n.new('ShaderNodeAttribute')
        light.location=(-405,-173)
        light.attribute_name='IrisDepth'
        tint=n.new('ShaderNodeVectorMath')
        tint.location=(-105,256)
        tint.operation='SCALE'
        link(tones.outputs[0],tint.inputs[0])
        link(light.outputs['Fac'],tint.inputs['Scale'])
        link(tint.outputs[0],bs.inputs['Base Color'])
if '--fur' in sys.argv:
    from fur import groom
    groom(cat)
scene.render.engine='CYCLES'
prefs=b.context.preferences.addons['cycles'].preferences
prefs.compute_device_type='OPTIX'
prefs.refresh_devices()
for d in prefs.devices:d.use=d.type=='OPTIX'
if any(d.use for d in prefs.devices):scene.cycles.device='GPU'
scene.cycles.samples=28
scene.cycles.use_denoising=True
scene.cycles.max_bounces=5
scene.cycles.diffuse_bounces=2
scene.cycles.glossy_bounces=2
scene.view_settings.view_transform='AgX'
scene.view_settings.look='AgX - Medium High Contrast'
scene.world=b.data.worlds.new('Softbox')
scene.world.color=(.31,.31,.33)
scene.render.resolution_percentage=100
scene.render.resolution_x=1400
scene.render.resolution_y=1200
scene.render.image_settings.file_format='PNG'
from math import cos,sin,pi
sweep=[(-6,0)]+[(1.4+.88*sin(i*pi/48),.88*(1-cos(i*pi/48))) for i in range(25)]+[(2.28,6)]
me=b.data.meshes.new('Sweep')
me.from_pydata([(x,y,z) for y,z in sweep for x in (-9,9)],[],[(i,i+1,i+3,i+2) for i in range(0,len(sweep)*2-2,2)])
for poly in me.polygons:poly.use_smooth=True
floor=b.data.objects.new('Backdrop',me)
scene.collection.objects.link(floor)
stone=b.data.materials.new('Stone')
stone.use_nodes=True
stone.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(.21,.173,.15,1)
floor.data.materials.append(stone)
def aim(o,p):
    o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
for name,loc,p,size,c in [
    ('Window',(-.53,-.49,.87),23,.66,(1,.906,.796)),
    ('Edge',(.52,.8,.82),23,.61,(.81,.88,1)),
    ('Eye light',(.52,-.36,.51),4,.55,(.974,.964,1))]:
    b.ops.object.light_add(type='AREA',location=loc)
    l=b.context.object
    l.name=name
    l.data.energy=p
    l.data.color=c
    l.data.size=size
    l.data.shape='DISK' if name!='Window' else 'SQUARE'
    aim(l,(0,.23,.27))
b.ops.object.camera_add()
cam=scene.camera=b.context.object
cam.name='Muc_Portrait'
cam.data.lens=74
cam.data.clip_start=.003
def pose(key,frame):
    for t in rig.animation_data.nla_tracks:t.mute=key not in t.name
    assert sum(not t.mute for t in rig.animation_data.nla_tracks)==1
    rig.update_tag()
    scene.frame_set(frame)
    assert all(d.driver.is_valid for d in b.data.objects['Head'].data.shape_keys.animation_data.drivers)
def framecam(loc,target):
    cam.location=Vector(loc)
    aim(cam,target)
def facecam(x=0,dist=.65,above=.07):
    pb=rig.pose.bones['head']
    m=rig.matrix_world@pb.matrix@pb.bone.matrix_local.inverted()
    target=Vector((0,-.235,.297))
    framecam(m@(target+Vector((x,-dist,above))),m@target)
def save():
    b.context.preferences.filepaths.save_version=0
    for a in b.context.screen.areas:
        if a.type=='VIEW_3D':
            a.spaces.active.region_3d.view_perspective='CAMERA'
            a.spaces.active.overlay.show_overlays=False
            a.spaces.active.shading.color_type='MATERIAL'
    b.ops.object.select_all(action='DESELECT')
    b.context.view_layer.objects.active=rig
    b.ops.wm.save_as_mainfile(filepath=str(root/'Muc.blend'),compress=True)
quick='--quick' in sys.argv
def render(key):
    if '--close' in sys.argv and key not in ('Face','Meow','Look'):return
    scene.render.filepath=str(root/(('test_' if quick else 'Muc_')+key+'.png'))
    b.ops.render.render(write_still=True)
pose('Idle',10)
framecam((.955,-1.103,.664),(0,.39,.286))
if not quick:save()
else:
    scene.render.resolution_percentage=47
    scene.cycles.samples=6
render('Idle')
pose('Sit',61)
facecam(-.042,.747,.061)
cam.rotation_euler.rotate_axis('Z',.14)
render('Face')
facecam(.006,.704,.046)
cam.rotation_euler.rotate_axis('Z',.36)
render('Look')
pose('Sit',72)
facecam(.105,.789,.026)
render('Meow')
pose('Walk',6)
framecam((1.36,-.81,.62),(0,.375,.28))
render('Walk')
pose('Idle',46)
facecam(.224,.754,.213)
render('Blink')
pose('Stretch',53)
facecam(.254,.775,.17)
render('Yawn')
framecam((1.013,-1.077,.46),(0,.361,.276))
render('Stretch')
pose('Pounce',40)
framecam((1.487,-.698,.56),(0,.245,.39))
render('Pounce')
pose('Idle',14)
framecam((.545,1.853,1.204),(0,.443,.28))
render('Back')
pose('Sit',65)
framecam((.492,-.844,.831),(0,.361,.193))
render('Sit')
