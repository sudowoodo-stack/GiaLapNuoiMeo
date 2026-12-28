import bpy
from math import sin,cos,pi,exp
from mathutils import Matrix


def mouth(rig,head):
    """Build one bone-bound insert in Muc's rest space, dimensions in mm."""
    assert head.type == "MESH" and 'head' in rig.data.bones
    mesh = bpy.data.meshes.new("Muc_Mouth")
    obj = bpy.data.objects.new(mesh.name,mesh)
    col = bpy.data.collections.new("Muc_Mouth")
    rig.users_collection[0].children.link(col)
    col.objects.link(obj)
    obj.parent = rig
    obj.parent_type = 'BONE'
    obj.parent_bone = 'head'
    bone = rig.data.bones['head']
    obj.matrix_parent_inverse = (bone.matrix_local @ Matrix.Translation((0,bone.length,0))).inverted()
    for name,rgb,rough in [
        ('Lips',(.024,.007,.009),.56),('Cavity',(.032,.002,.006),.75),
        ('Tongue',(.75,.125,.182),.32),('MilkTeeth',(.9,.75,.57),.26)]:
        mat = bpy.data.materials.new("Muc_"+name)
        mat.diffuse_color = (*rgb,1)
        mat.roughness = rough
        mat.use_nodes = True
        bsdf = mat.node_tree.nodes.get("Principled BSDF")
        bsdf.inputs["Base Color"].default_value = (*rgb,1)
        bsdf.inputs["Roughness"].default_value = rough
        bsdf.inputs["Specular IOR Level"].default_value = .15 if rough>.5 else .32
        mesh.materials.append(mat)

    faces,indices = [],[]
    def build(yawn,topology=False):
        pts = []
        def rings(rows,steps,index,sample):
            start = len(pts)
            for j in range(rows):
                for i in range(steps):
                    x,y,z = sample(j,2*pi*i/steps)
                    pts.append((x*.001,y*.001,z*.001))
                    if topology and j:
                        a = start+(j-1)*steps+i
                        b = start+(j-1)*steps+(i+1)%steps
                        faces.append((a,b,b+steps,a+steps))
                        indices.append(index(j))
        width = 13+5*yawn
        height = 8+8*yawn
        center = 259-height
        def bowl(j,t):
            r,depth = [(1.12,6),(1.04,.55),(.98,0),(.9,.38),(.79,1),(.5,1.4),(.001,1.8)][j]
            x = width*r*cos(t)
            z = center+height*r*sin(t)
            return x,-303+depth+1.2*cos(t)**2*r+(.13*(259-z)),z
        rings(7,64,lambda j:0 if j<4 else 1,bowl)
        def tongue(j,t):
            u = pi*(j/20-.5)
            x = width*.7*cos(u)*cos(t)
            y = 3.1*cos(u)*sin(t)
            z = center-height*(.5-.43*sin(u))
            return x,-301.5+y+.13*(259-z)+.65*exp(-x*x/1.6),z
        rings(21,40,lambda j:2,tongue)
        for s in (-1,1):
            def tooth(j,t):
                u = j/10
                r = 1.36*u**.65
                return s*(width*(.59-.09*yawn)+.42*u)+r*cos(t),-302.6+r*sin(t),252.7+4.6*u
            rings(11,24,lambda j:3,tooth)
        return pts

    meow = build(0,True)
    closed = [(x*.62,-.283,.258+(z-.258)*.002) for x,y,z in meow]
    mesh.from_pydata(closed,[],faces)
    for f,i in zip(mesh.polygons,indices):
        f.material_index = i
        f.use_smooth = True
    mesh.update()
    obj.shape_key_add(name='Basis',from_mix=False)
    for name,coords in [('Meow',meow),('Yawn',build(1))]:
        k = obj.shape_key_add(name=name,from_mix=False)
        for pt,v in zip(k.data,coords):
            pt.co = v
        drv = k.driver_add('value').driver
        for prop in ('Meow','Yawn'):
            var = drv.variables.new()
            var.name = prop.lower()
            var.type = 'SINGLE_PROP'
            var.targets[0].id = rig
            var.targets[0].data_path = '["Expr_Mouth_'+prop+'"]'
        drv.expression = 'yawn' if name=='Yawn' else 'meow*(1-yawn)'
    return obj

if __name__=='__main__' and __file__.endswith("mouth.py"):
    import tempfile
    from pathlib import Path
    from mathutils import Vector
    rig=bpy.data.objects['Muc_Rig']
    o=mouth(rig,bpy.data.objects['Head'])
    scene=bpy.context.scene
    scene.render.engine='CYCLES'
    scene.cycles.samples=3
    scene.cycles.use_denoising=True
    scene.render.resolution_percentage=100
    scene.render.resolution_x=420
    scene.render.resolution_y=420
    scene.world=bpy.data.worlds.new("Studio")
    scene.world.color=(.6,.6,.6)
    bpy.ops.object.camera_add()
    cam=scene.camera=bpy.context.object
    cam.data.type='ORTHO'
    cam.data.ortho_scale=.12
    cam.data.clip_start=.001
    bpy.ops.object.light_add(type='AREA')
    light=bpy.context.object
    light.data.energy=6
    light.data.shape='DISK'
    light.data.size=.32
    for n,f in [('Sit',72),('Stretch',53),('Idle',1)]:
        for tr in rig.animation_data.nla_tracks:
            tr.mute=n not in tr.name
        rig.update_tag()
        scene.frame_set(f)
        b=rig.pose.bones['head']
        m=rig.matrix_world@b.matrix@b.bone.matrix_local.inverted()
        aim=m@Vector((0,-.296,.269))
        cam.location=m@Vector((.042,-.65,.268))
        light.location=m@Vector((-.15,-.57,.478))
        for ob in (cam,light):
            ob.rotation_euler=(aim-ob.location).to_track_quat('-Z','Y').to_euler()
        scene.render.filepath=str(Path(tempfile.gettempdir())/('MucTest'+n+'.png'))
        bpy.ops.render.render(write_still=True)

