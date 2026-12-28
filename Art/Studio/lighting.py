import bpy
from math import pi, sin, cos
from mathutils import Vector

scene=bpy.context.scene
studio=bpy.data.collections.new('Studio')
scene.collection.children.link(studio)
scene.render.engine='CYCLES'
prefs=bpy.context.preferences.addons['cycles'].preferences
for backend in ('OPTIX','CUDA','HIP','METAL'):
    try:
        prefs.compute_device_type=backend
    except TypeError:
        continue
    devices=prefs.get_devices_for_type(backend)
    if any(d.type==backend for d in devices):
        for d in devices:
            d.use=d.type==backend
            if d.use:
                print('GPU',backend,d.name,flush=True)
        scene.cycles.device='GPU'
        break
scene.cycles.use_denoising=True
scene.cycles.samples=64
scene.cycles.max_bounces=7
scene.render.resolution_x=2100
scene.render.resolution_y=1500
scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
scene.render.filepath='//Studio.png'
scene.view_settings.view_transform='AgX'
scene.view_settings.look='AgX - Medium High Contrast'
scene.world=bpy.data.worlds.new('Studio_Ambient')
scene.world.use_nodes=True
scene.world.node_tree.nodes['Background'].inputs['Strength'].default_value=.12
scene.view_settings.exposure=-.5

def aim(data,location,target):
    obj=bpy.data.objects.new(data.name,data)
    studio.objects.link(obj)
    obj.location=location
    obj.rotation_euler=(Vector(target)-obj.location).to_track_quat('-Z','Y').to_euler()
    return obj

cam=bpy.data.cameras.new('Studio_85mm')
cam.lens=85
scene.camera=aim(cam,(-.04,-6.73,1.05),(-.04,0,.876))
for label,loc,power,size,color in [
    ('Key',(-2.6,-3.4,3.75),465,3.1,(1,.92,.82)),
    ('Fill',(2.8,-2.5,2.3),265,3.2,(.8,.9,1)),
    ('Rim',(.35,1.3,3.9),295,2.7,(1,.94,.85))]:
    lamp=bpy.data.lights.new('Studio_'+label,'AREA')
    lamp.energy=power
    lamp.color=color
    lamp.shape='DISK'
    lamp.size=size
    aim(lamp,loc,(0,0,1))
profile=[(-8,0)]+[(1.5+sin(i*pi/40),1-cos(i*pi/40)) for i in range(21)]+[(2.5,7)]
mesh=bpy.data.meshes.new('Studio_Sweep')
mesh.from_pydata([(x,y,z) for y,z in profile for x in (-7,7)],[],
                 [(i,i+1,i+3,i+2) for i in range(0,2*len(profile)-2,2)])
for poly in mesh.polygons:
    poly.use_smooth=True
studio.objects.link(bpy.data.objects.new(mesh.name,mesh))
mat=bpy.data.materials.new('Studio_Gray')
mat.diffuse_color=(.27,.27,.27,1)
mat.use_nodes=True
mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.14,.14,.14,1)
mesh.materials.append(mat)
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            area.spaces.active.region_3d.view_perspective='CAMERA'
            area.spaces.active.shading.color_type='MATERIAL'
            area.spaces.active.overlay.show_overlays=False
