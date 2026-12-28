"""Original modeled pet tools in metres. Blender 5.3 -b -P tools.py."""
import bpy as b
from math import *
from mathutils import Vector, Euler
from pathlib import Path
from random import Random
D=Path(__file__).resolve().parent
b.ops.wm.read_factory_settings(use_empty=True)
scene=b.context.scene
rng=Random(516)
def mat(name,color,rough=.4,metal=0):
    m=b.data.materials.new(name)
    m.use_nodes=True
    m.diffuse_color=tuple((v/255)**2.2 for v in bytes.fromhex(color))+(1,)
    p=m.node_tree.nodes.get('Principled BSDF')
    for k,v in [('Base Color',m.diffuse_color),('Metallic',metal),('Roughness',rough)]:p.inputs[k].default_value=v
    return m
jade=mat('SeaGlass','438980',.29)
cream=mat('Porcelain','F5E8CC',.21)
navy=mat('Indigo','305C76',.25)
wood=mat('Beech','C88D54',.62)
brass=mat('Brass','CA9652',.29,.7)
steel=mat('Steel','B5BDBA',.29,.59)
water=mat('Water','75C6D5',.12)
foods=[mat('Biscuit'+str(i),c,.82) for i,c in enumerate(['97532D','A56238','794328','BB7B44'])]
def group(name):
    b.ops.object.empty_add(type='PLAIN_AXES')
    root=b.context.object
    root.empty_display_size=.015
    root.name=name
    return root
def finish(o,m,bev=0):
    o.data.materials.append(m)
    o.name=m.name+'Part'
    if bev:
        mod=o.modifiers.new('Round','BEVEL')
        mod.width=bev
        mod.segments=3
        mod.harden_normals=True
        b.ops.object.modifier_apply(modifier=mod.name)
    return o
def bar(m,loc,dims,r,rot=0):
    b.ops.mesh.primitive_cube_add(size=1,location=loc)
    o=b.context.object
    o.dimensions=dims
    b.ops.object.transform_apply(location=False,rotation=False,scale=True)
    o.rotation_euler.x=rot
    return finish(o,m,r)
def vessel(y,rings,m,n=80,aspect=1,closed=False):
    verts=[];faces=[]
    for r,z,s in rings:
        for j in range(n):
            a=tau*j/n
            f=max(0,sin(a))**34
            verts.append((cos(a)*r,y+sin(a)*r*aspect+s*f,z+.38*s*f))
    for i in range(len(rings)-1):
        for j in range(n):
            k=i*n+j;l=i*n+(j+1)%n
            faces.append((k,l,l+n,k+n))
    if not closed:faces.extend([tuple(reversed(range(n))),tuple(range(len(verts)-n,len(verts)))])
    me=b.data.meshes.new(m.name)
    me.from_pydata(verts,[],faces)
    o=b.data.objects.new(m.name,me)
    scene.collection.objects.link(o)
    for p in me.polygons:p.use_smooth=True
    return finish(o,m)
def combine(root,name):
    parts=[o for o in scene.objects if o.type=='MESH' and o.parent is None]
    b.ops.object.select_all(action='DESELECT')
    for o in parts:o.select_set(True)
    b.context.view_layer.objects.active=parts[0]
    if len(parts)>1:b.ops.object.join()
    o=parts[0]
    o.name=name
    b.ops.object.transform_apply(location=True,rotation=True,scale=True)
    o.scale=(.001,)*3
    b.ops.object.transform_apply(location=False,rotation=False,scale=True)
    o.parent=root
    assert o.location.length==0 and .04<o.dimensions.y<.31
def handle(m):
    bar(m,(0,-47,0),(23,127,14),6.8)
    bar(brass,(0,5,0),(24,12,15),4)
    bar(steel,(0,16,-1),(17,21,9),3)
    for y in [-95,-18]:
        b.ops.mesh.primitive_cylinder_add(vertices=28,radius=3,depth=14.6,location=(0,y,0))
        finish(b.context.object,brass,.65)
s=group('Scoop')
handle(wood)
vessel(78,[(25,-29,0),(30,-28,0),(36,-23,0),(39,-15,0),(41,4,0),(40.8,6,0),(39.7,6.7,0),(38,6,0),(37.8,4,0),(36,-14,0),(33,-20,0),(28,-24,0),(20,-25,0)],jade,aspect=1.32)
vessel(78,[(40.6,3,0),(41,4,0),(40.9,5.1,0)],brass,aspect=1.32,closed=True)
vessel(78,[(37,-21,0),(38,-19,0),(37.8,-18,0)],cream,aspect=1.32,closed=True)
combine(s,'Measure')
# Baked lentils. Irregular pressed rims, dimple and toasted crumbs.
vs=[];fs=[];colors=[]
for layer in range(5):
    for i in range(-4,5):
        for j in range(-5,6):
            x=i*9.3+4.65*(j%2)+rng.uniform(-1,1)
            y=j*8.25+rng.uniform(-1,1)
            d=hypot(x,y/1.3)
            if d>[29,31,32,33,26][layer]:continue
            z=-9+layer*5+rng.uniform(-1,1)-d*d*.005
            rot=Euler((rng.uniform(-.65,.65),rng.uniform(-.65,.65),rng.random()*tau)).to_matrix()
            pos=Vector((x,78+y,z))
            k=len(vs)
            hue=rng.randrange(4)
            n=rng.choice([7,8,9])
            for r,h in [(.82,-2.05),(1,-1.15),(.99,1.35),(.76,2.12),(.33,1.65)]:
                for q in range(n):
                    t=tau*q/n
                    m=r*(1+.08*sin(3*t)+rng.uniform(-.05,.05))
                    vs.append(pos+rot@Vector((4.65*m*cos(t),3.93*m*sin(t),h+rng.uniform(-.18,.18))))
            for row in range(4):
                for q in range(n):
                    a=k+n*row+q;b1=k+n*row+(q+1)%n
                    fs.append((a,b1,b1+n,a+n))
                    colors.append(hue)
            fs.extend([list(reversed(range(k,k+n))),list(range(k+4*n,k+5*n))])
            colors.extend([hue,2])
            for q in range(4):
                t=q*1.57+rng.random()
                base=Vector((2.25*cos(t),2.25*sin(t),2.03))
                m=len(vs)
                for p in [(-.38,-.25,0),(.48,-.23,0),(0,.34,0),(0,0,.29)]:
                    vs.append(pos+rot@(base+Vector(p)))
                for j1 in range(3):
                    fs.append((m+j1,m+(j1+1)%3,m+3));colors.append(3 if q%2 else 2)
me=b.data.meshes.new('Biscuits')
me.from_pydata(vs,[],fs)
for m in foods:me.materials.append(m)
for p,c in zip(me.polygons,colors):p.material_index=c;p.use_smooth=len(p.vertices)==4
scene.collection.objects.link(b.data.objects.new('Biscuits',me))
combine(s,'Kibble')
j=group('Jug')
vessel(70,[(25,-55,0),(30,-55,0),(31,-51,0),(37,-49,0),(42,-41,0),(45,-22,0),(44,0,0),(40,22,6),(42,35,19),(44,38,21),(43,40,21),(41,40,21),(39,37,20),(36,21,6),(40,0,0),(41,-22,0),(38,-40,0),(31,-46,0),(22,-47,0)],cream,112)
vessel(70,[(41,20,5),(41.3,21,6),(41,25,9),(40.3,26,10)],navy,112,closed=True)
vessel(70,[(43.7,37,20),(44,38,21),(43.7,39,21)],navy,112,closed=True)
vessel(70,[(39.1,35.5,18),(38.9,36.8,19),(39.6,38,19.9)],navy,112,closed=True)
vessel(70,[(39.7,-45,0),(41,-43,0),(41.9,-41,0)],navy,112,closed=True)
for i in range(32):
    a=tau*i/32
    if sin(a)>.91 or sin(a)<-.93:continue
    b.ops.mesh.primitive_uv_sphere_add(segments=10,ring_count=6,location=(42.15*cos(a),70+42.15*sin(a),11.5),rotation=(-.15,.49,a+pi/2))
    o=b.context.object
    o.scale=(4.3,.65,4.5)
    finish(o,navy)
    b.ops.object.transform_apply(location=False,rotation=False,scale=True)
curve=b.data.curves.new('Handle','CURVE')
curve.dimensions='3D'
curve.bevel_depth=8
curve.bevel_resolution=5
curve.use_fill_caps=True
path=curve.splines.new('BEZIER')
points=[(25,12),(15,8),(0,0),(-76,0),(-92,-7),(-79,-15),(-15,-20),(7,-29),(24,-34)]
path.bezier_points.add(len(points)-1)
for p,(y,z) in zip(path.bezier_points,points):
    p.co=(0,y,z)
    p.handle_left_type=p.handle_right_type='AUTO'
o=b.data.objects.new('Grip',curve)
scene.collection.objects.link(o)
b.ops.object.select_all(action='DESELECT')
o.select_set(True)
b.context.view_layer.objects.active=o
b.ops.object.convert(target='MESH')
finish(b.context.object,cream)
combine(j,'Ceramic')
vessel(70,[(38,5,0),(40,8,0),(38,9,0),(36,8,0),(28,8,0)],water)
combine(j,'Liquid')
t=group('Sieve')
handle(jade)
# Perforate a single steel sheet with eight rounded longitudinal cuts.
deck=bar(steel,(0,93,-7),(86,123,4),1)
for i in range(8):
    cutter=bar(steel,((i-3.5)*10,93,-7),(6.6,96,14),3.2)
    b.context.view_layer.objects.active=deck
    mod=deck.modifiers.new('Slots','BOOLEAN')
    mod.operation='DIFFERENCE'
    mod.object=cutter
    b.ops.object.modifier_apply(modifier=mod.name)
    b.data.objects.remove(cutter,do_unlink=True)
mod=deck.modifiers.new('Rolled','BEVEL')
mod.width=.68;mod.segments=2
b.ops.object.modifier_apply(modifier=mod.name)
deck.rotation_euler.x=.085
bar(steel,(0,155,1),(90,19,5),2,.31)
bar(steel,(0,34,-9),(86,17,10),4)
for sign in [-1,1]:
    wall=bar(steel,(42*sign,90,0),(6,130,30),2.9)
    for p in wall.data.vertices:
        slope=(p.co.y+65)/130
        p.co.z+=(slope-.5)*11-19*slope**3*((p.co.z+15)/30)
    bar(jade,(42*sign,69,13),(6,88,4),1.95)
    for y in [45,105]:
        b.ops.mesh.primitive_cylinder_add(vertices=16,radius=2.5,depth=6,location=(sign*42,y,4),rotation=(0,pi/2,0))
        finish(b.context.object,brass,.6)
bar(steel,(0,29,3),(84,8,26),3)
bar(jade,(0,29,14),(82,8,6),2)
combine(t,'SlottedShovel')
assert all(o.location.length==0 for o in scene.objects)
b.ops.export_scene.fbx(filepath=str(D/'Tools.fbx'),axis_forward='-Z',axis_up='Y',bake_anim=False)
for root,x in zip([s,j,t],[-.135,0,.135]):root.location.x=x
scene.world=b.data.worlds.new('Studio')
scene.world.color=(.22,.24,.26)
scene.render.engine='CYCLES'
scene.cycles.samples=5
scene.cycles.use_denoising=True
scene.render.resolution_x=1200
scene.render.resolution_y=900
scene.render.resolution_percentage=100
def aim(o):
    o.rotation_euler=(Vector((0,.028,0))-o.location).to_track_quat('-Z','Y').to_euler()
for loc in [(-.26,.31,.4),(.28,-.32,.22)]:
    b.ops.object.light_add(type='AREA',location=loc)
    o=b.context.object
    o.data.energy=4
    o.data.size=.32
    aim(o)
b.ops.object.camera_add(location=(.12,-.44,.68))
scene.camera=b.context.object
aim(scene.camera)
scene.camera.data.type='ORTHO'
scene.camera.data.ortho_scale=.47
scene.render.filepath=str(D/'preview.png')
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(D/'Tools.blend'))
b.ops.render.render(write_still=True)




