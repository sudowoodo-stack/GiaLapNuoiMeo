"""Original liquid-cooled showcase. Blender 5.3. Local design dimensions in mm."""
import bpy as b,bmesh
from mathutils import Vector as V,Matrix as M
from math import *
from pathlib import Path
D=Path(__file__).resolve().parent
b.ops.wm.read_factory_settings(use_empty=True)
scene=b.context.scene
base=V((1920,860,750))
mats=[]
def mat(label,col,metal=.4,rough=.33):
    m=b.data.materials.new('PC_'+label+'_'+col)
    mats.append(m)
    m.use_nodes=True
    c=tuple((i/255)**2.2 for i in bytes.fromhex(col))+(1,)
    m.diffuse_color=c
    p=m.node_tree.nodes.get('Principled BSDF')
    for k,val in [('Base Color',c),('Roughness',rough),('Metallic',metal)]:p.inputs[k].default_value=val
    if label=='Glow':
        p.inputs['Emission Color'].default_value=c
        p.inputs['Emission Strength'].default_value=2.7
    if label=='Glass':p.inputs['Alpha'].default_value=.055
    return len(mats)-1
black=mat('Obsidian','141921')
frame=mat('Alloy','303947',.73)
bright=mat('Satin','9AA7B5',.8)
rubber=mat('Rubber','10131B',.03,.64)
pcb=mat('Board','1E2931',.15)
blade=mat('Rotor','52657B',.27)
copper=mat('Copper','BC8461',.8)
glass=mat('Glass','648399',0,.11)
ice,blue,lilac,rose=[mat('Glow',h,.05) for h in ['72F4FF','4282FF','AD75FF','FF659A']]
bm=bmesh.new()
X,Y,Z=[V(a) for a in [(1,0,0),(0,1,0),(0,0,1)]]
def add(m,verts,faces,smooth=False):
    vs=[bm.verts.new(v) for v in verts]
    for face in faces:
        f=bm.faces.new([vs[i] for i in face]);f.material_index=m;f.smooth=smooth
def box(m,p,size,r=0):
    tmp=bmesh.new()
    bmesh.ops.create_cube(tmp,size=1,matrix=M.Diagonal((*size,1)))
    if r:bmesh.ops.bevel(tmp,geom=list(tmp.edges),offset=r,segments=3,affect='EDGES')
    tmp.verts.index_update()
    add(m,[v.co+V(p) for v in tmp.verts],[[v.index for v in face.verts] for face in tmp.faces])
    tmp.free()
def disk(m,p,r,h,n=Z,seg=24):
    rot=Z.rotation_difference(n)
    vs=[V(p)+rot@V((r*cos(tau*i/seg),r*sin(tau*i/seg),z)) for z in [-h*.5,h*.5] for i in range(seg)]
    add(m,vs,[(i,(i+1)%seg,(i+1)%seg+seg,i+seg) for i in range(seg)]+[list(reversed(range(seg))),list(range(seg,2*seg))])
def ring(m,p,r,t,n,segments=64):
    rot=Z.rotation_difference(n)
    vs=[];faces=[]
    for i in range(segments):
        for j in range(8):
            a=tau*i/segments;q=tau*j/8
            u=r+t*cos(q)
            vs.append(V(p)+rot@V((u*cos(a),u*sin(a),t*sin(q))))
            k=i*8+j;l=i*8+(j+1)%8
            faces.append((k,(k+8)%(8*segments),(l+8)%(8*segments),l))
    add(m,vs,faces,True)
def hose(m,path,r):
    curve=b.data.curves.new('Route','CURVE')
    curve.dimensions='3D'
    curve.bevel_depth=r
    curve.resolution_u=6
    curve.bevel_resolution=2
    spline=curve.splines.new('BEZIER')
    spline.bezier_points.add(len(path)-1)
    for pt,p in zip(spline.bezier_points,path):
        pt.co=p;pt.handle_left_type=pt.handle_right_type='AUTO'
    obj=b.data.objects.new('Cable',curve)
    scene.collection.objects.link(obj)
    b.context.view_layer.update()
    ob=obj.evaluated_get(b.context.evaluated_depsgraph_get())
    me=ob.to_mesh()
    add(m,[v.co for v in me.vertices],[f.vertices[:] for f in me.polygons],True)
    ob.to_mesh_clear()
    b.data.objects.remove(obj,do_unlink=True)
def finish(name,pivot=-base):
    global bm
    obj=b.data.objects.new(name,b.data.meshes.new(name))
    scene.collection.objects.link(obj)
    obj.location=(base+pivot)*.001
    used=sorted(set(f.material_index for f in bm.faces))
    for i in used:obj.data.materials.append(mats[i])
    for f in bm.faces:f.material_index=used.index(f.material_index)
    for vertex in bm.verts:
        vertex.co=(vertex.co-pivot)*.001
        assert all(a-.0001<=v<=b+.0001 for v,a,b in zip(vertex.co+obj.location,(1.87,.665,.75),(2.48,1.015,1.38)))
    bm.to_mesh(obj.data);bm.free();bm=bmesh.new()
fans=[]
def fan(name,p,n,R,m,m2):
    p=V(p);rot=Z.rotation_difference(n)
    ring(frame,p,R-4,5,n)
    ring(m,p+4*n,R-6,2.7,n)
    ring(m2,p+3*n,R-12,1.4,n)
    for a in [-1,1]:
        for d in [-1,1]:
            pt=p+rot@V((a*(R-8),d*(R-8),0))
            disk(frame,pt,7,8,n,12)
            disk(bright,pt+n*4,3,2,n,8)
    fans.append((name,p,n,R,m,m2))
def rotor(name,p,n,R,m,m2):
    rot=Z.rotation_difference(n)
    disk(black,p,16,15,n)
    disk(frame,p+8*n,13,2,n)
    ring(m,p+9*n,12,1.3,n,36)
    disk(m2,p+10*n,4,1,n,12)
    for i in range(9):
        vs=[];faces=[]
        for j in range(8):
            t=j/7;r=13+(R-25)*t
            for k in range(2):
                a=tau*i/9+.67*t+.54*k
                vs.append(p+rot@V((r*cos(a),r*sin(a),k*5-4)))
            if j:faces.append((2*j-2,2*j,2*j+1,2*j-1))
        add(blade,vs,faces,True)
        add(blade,vs,[tuple(reversed(f)) for f in faces],True)
    finish(name,p)
# Frame and acoustic feet
for x in [45,464]:
    for y in [-98,98]:
        box(rubber,(x,y,10),(53,47,20),6)
        box(frame,(x,y,21),(62,56,12),4)
for z in [32,530]:box(frame,(255,0,z),(510,266,19),5)
box(black,(255,-128,280),(502,9,490),3)
for x in [14,497]:
    for y in [-118,118]:
        box(black,(x,y,281),(22,27,502),4)
box(black,(503,0,268),(9,252,482),3)
box(frame,(29,0,277),(23,236,474),5)
box(black,(265,0,80),(454,250,95),7)
box(frame,(266,124,80),(444,6,84),2)
box(ice,(264,127,119),(420,2,2))
for i in range(38):
    box(black,(78+i*6,127,79),(3,2,46),.8)
for i,m in enumerate((rose,lilac,ice)):
    fan('RotorFront'+str(i+1),(12,0,132+i*144),-X,71,m,[lilac,blue,blue][i])
for y in [-100,100]:
    box(frame,(8,y,279),(16,21,472),5)
    box(blue,(0,y,279),(2,2,439))
for x in range(50,455,6):
    box(rubber,(x,-6,540),(3,158,1))
for i in range(2):
    box(black,(64+28*i,101,540),(19,8,2))
    box(ice,(64+28*i,101,541),(15,2,1))
disk(black,(133,101,541),11,4)
ring(ice,(133,101,543),8,1,Z,32)
disk(rubber,(165,101,541),5,3)
# Mainboard, radiator and memory
box(pcb,(289,-86,316),(358,14,353),3)
box(black,(266,5,494),(421,200,43),4)
for i in range(94):box(frame,(64+4.3*i,105,495),(1.8,5,31))
for i in range(3):fan('RotorTop'+str(i+1),(130+133*i,12,467),-Z,64,lilac,blue)
fan('RotorRear',(489,29,388),-X,62,ice,blue)
for i in range(4):
    x=183+i*15
    box(frame,(x,-48,361),(12,60,136),3)
    box([ice,blue,lilac,rose][i],(x,-17,361),(7,4,130),2)
for x in [145,390]:
    box(black,(x,-63,365),(48,40,160),3)
    for j in range(27):box(bright,(x,-41,298+j*5),(44,3,1))
for i in range(10):
    disk(bright,(253+i*11,-59,431),4,24,Y,12)
disk(frame,(300,-46,357),48,60,Y,56)
disk(black,(300,-13,357),43,8,Y,56)
ring(blue,(300,-8,357),40,3,Y)
ring(ice,(300,-7,357),36,1,Y)
for i in range(2):
    hose(rubber,[(280+i*17,-14,320),(220+i*11,72,315),(113+i*20,86,375),(88+i*22,83,478)],7.8)
    disk(bright,(88+i*22,83,469),10,22)
# Graphics card
box(black,(314,1,225),(346,183,66),7)
box(frame,(314,94,226),(339,7,58),3)
for i in range(66):box(rubber,(164+i*4.6,98,225),(2,3,28))
box(lilac,(310,98,249),(309,3,3))
for j in range(3):
    box(copper,(310,86,259+j*3),(308,4,2))
for i in range(8):
    x=190+4*i
    hose(rubber if i%3 else frame,[(x,99,219),(x,112,178),(x-23,89,139),(x-23,46,117)],2.65)
# Original double mountain insignia
for x,y,z,size in [(300,-4,357,1),(407,130,78,1.22),(381,101,224,.7)]:
    for dx,m in [(-6,ice),(7,lilac)]:
        pts=[(x+(dx+a)*size,y,z+d*size) for a,d in [(-14,-10),(0,14),(14,-10),(8,-10),(0,4),(-8,-10)]]
        add(m,pts,[(0,1,4,5),(1,2,3,4)])
for x in [15,497]:
    for z in [54,511]:disk(bright,(x,133,z),5,6,Y,12)
finish('Chassis')
box(glass,(255,130,282),(488,3,478),1)
finish('SideGlass')
for row in fans:rotor(*row)
b.ops.export_scene.fbx(filepath=str(D/'PC.fbx'),axis_forward='-Z',axis_up='Y',bake_anim=False)
scene.world=b.data.worlds.new('Studio')
scene.world.color=(.15,.16,.19)
focus=V((2.175,.86,1.02))
def point(obj):obj.rotation_euler=(focus-obj.location).to_track_quat('-Z','Y').to_euler()
for loc,e in [((1,2,2),60),((3,2,1.3),35),((2.2,1,.97),.4)]:
    b.ops.object.light_add(type='AREA',location=loc)
    a=b.context.object;a.data.energy=e;a.data.size=.65;point(a)
b.ops.object.camera_add(location=(1.25,2.27,1.55))
scene.camera=b.context.object
point(scene.camera)
scene.camera.data.lens=69
scene.render.engine='CYCLES'
scene.cycles.samples=10
scene.cycles.use_denoising=True
scene.render.resolution_x=800
scene.render.resolution_y=800
scene.render.resolution_percentage=100
scene.render.filepath=str(D/'preview.png')
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(D/'PC.blend'))
b.ops.render.render(write_still=True)

