"""Blender -b -P Art/Studio/studio.py -- An | Linh | Materials | Studio"""
from pathlib import Path
import sys
import bpy
import numpy as np
from mathutils import Matrix, Vector, Quaternion
from mathutils.bvhtree import BVHTree

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here))
from base import base
from clothes import dress
from groom import groom


def palms(body):
    # Pronate progressively from elbow. Preserve MPFB finger spacing and wrist articulation.
    joint = lambda key: Vector(body['joint-l-'+key])
    elbow, wrist = joint('elbow'), joint('hand')
    fore = wrist-elbow
    forward = (joint('finger-3-1')-wrist).normalized()
    across = joint('finger-2-1')-joint('finger-5-1')
    goal = Vector((.46,-.54,-.705)).normalized()
    def frame(x,y):
        z = x.cross(y).normalized()
        return Matrix((x,z.cross(x),z)).transposed()
    rotation = (frame(goal,Vector((-.54,-.46,0))) @ frame(forward,across).transposed()).to_quaternion()
    twist = rotation.to_swing_twist('Y')[1]
    def pose(p):
        t = (p-elbow).dot(fore)/fore.length_squared
        if p.x<elbow.x-.015 or t<=0:
            return p
        blend = min(1,t)
        turn = Quaternion(fore.normalized(), rotation.to_swing_twist('Y')[1]*fore.normalized().y)
        q = Quaternion().slerp(turn,blend)
        if t>.75:
            q = q.slerp(rotation,min(1,(t-.75)*3.5))
        return wrist + q @ (p-wrist)
    for vertex in body.data.vertices:
        p = vertex.co.copy()
        side = -1 if p.x<0 else 1
        p.x *= side
        vertex.co = pose(p)
        vertex.co.x *= side
    for k in body.keys():
        if k.startswith('joint-l-finger'):
            body[k] = tuple(pose(Vector(body[k])))
    body.data.update()


def eyes(body, collection, name):
    for side, label in ((1,'L'),(-1,'R')):
        centre = Vector(body['joint-l-eye'])
        centre.x = side*abs(body.data.vertices[1].co.x)
        centre.z = (body.data.vertices[1].co.z + body.data.vertices[44].co.z)*.5
        centre.y = body.data.vertices[1].co.y+.0148
        for surface in ('Eye','Cornea'):
            key = name+'_'+surface+'_'+label
            bpy.ops.mesh.primitive_cube_add(size=2)
            eye = bpy.context.object
            eye.name = eye.data.name = key
            for owner in list(eye.users_collection):
                owner.objects.unlink(eye)
            collection.objects.link(eye)
            bpy.ops.object.mode_set(mode='EDIT')
            bpy.ops.mesh.subdivide(number_cuts=23)
            bpy.ops.object.mode_set(mode='OBJECT')
            for vertex in eye.data.vertices:
                d = vertex.co.normalized()
                bump = max(0,(-d.y-.88)/.12)**2
                vertex.co = centre + d*(.0141+(.00015+.00095*bump if surface=='Cornea' else 0))
            mat = bpy.data.materials.new(key)
            mat.diffuse_color = (.84,.8,.77,1) if surface=='Eye' else (1,1,1,.1)
            eye.data.materials.append(mat)
            for f in eye.data.polygons:
                f.use_smooth=True
            eye.modifiers.new('Optical smooth','SUBSURF').render_levels=1


def build(name):
    collection = bpy.data.collections.new('Char_'+name)
    bpy.context.scene.collection.children.link(collection)
    body = base(name)
    for owner in list(body.users_collection):
        owner.objects.unlink(body)
    collection.objects.link(body)
    palms(body)
    body.data.materials.append(bpy.data.materials.new(name+'_Skin'))
    for f in body.data.polygons:
        f.use_smooth=True
    body.modifiers.new('Skin','SUBSURF').render_levels=2
    dress(body, collection, name)
    eyes(body, collection, name)
    groom(body, collection, name)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    skin = BVHTree.FromObject(body,dg)
    for obj in collection.objects:
        if obj.type=='MESH':
            assert all(len(p.vertices)==4 for p in obj.data.polygons)
            if obj!=body and not obj.name.startswith((name+'_Eye',name+'_Cornea')):
                print('Overlap',obj.name,len(skin.overlap(BVHTree.FromObject(obj,dg))))
    hair = bpy.data.objects[name+'_Hair'].data
    coords = np.empty(len(hair.points)*3,dtype='f')
    hair.position_data.foreach_get('vector',coords)
    top = coords[2::3].max()
    floor = min(min(p[2] for p in o.bound_box) for o in collection.objects if o.type=='MESH')
    scale = (1.75 if name=='An' else 1.63)/(top-floor)
    dx = -.6 if name=='An' else .6
    transform = Matrix.Translation((dx,0,-floor*scale)) @ Matrix.Scale(float(scale),4)
    for obj in collection.objects:
        if obj.type=='CURVES':
            xyz = np.empty(len(obj.data.points)*3,dtype='f')
            obj.data.position_data.foreach_get('vector',xyz)
            xyz.reshape(-1,3)[:] = xyz.reshape(-1,3)*scale + (dx,0,-floor*scale)
            obj.data.position_data.foreach_set('vector',xyz)
            obj.data.update_tag()
        else:
            obj.data.transform(transform)
    for key in body.keys():
        if key.startswith('joint-l-'):
            body[key] = tuple(transform @ Vector(body[key]))
    print('Fit',name,top,floor,scale)
    bpy.ops.object.select_all(action='DESELECT')
    body.select_set(True)
    bpy.context.view_layer.objects.active = body


step = sys.argv[-1]
stages = ['An','Linh','Materials','Studio']
files = ['10_An','11_An_Linh','12_Materials','13_Studio']
i = stages.index(step)
if i:
    bpy.ops.wm.open_mainfile(filepath=str(here/(files[i-1]+'.blend')))
else:
    bpy.ops.wm.read_factory_settings(use_empty=True)
if i<2:
    build(step)
elif i==2:
    import materials
else:
    import lighting
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(here/(files[i]+'.blend')))
if step=='Studio':
    scene=bpy.context.scene
    scene.cycles.samples=12
    scene.render.resolution_percentage=60
    scene.render.filepath=str(here/'13_Preview.png')
    bpy.ops.render.render(write_still=True)
