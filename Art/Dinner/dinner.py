"""Original Vietnamese dinner, dimensions mm."""
import bpy as b,bmesh
from math import *
from mathutils import Vector as V,Euler,Matrix
from random import Random
from pathlib import Path
D=Path(__file__).resolve().parent
rng=Random(93)
U=rng.uniform
C=rng.choice
b.ops.wm.read_factory_settings(use_empty=True)
scene=b.context.scene
bm=bmesh.new()
mats={}
wood='A96841';dark='603522';brass='DFB978';jade='32635D';cream='FFF4D9';ink='234D61'
def material(c):
    if c in mats:return mats[c]
    m=b.data.materials.new('Dinner_'+c)
    m.use_nodes=True
    rgb=tuple((i/255)**2.2 for i in bytes.fromhex(c))+(1,)
    m.diffuse_color=rgb
    node=m.node_tree.nodes.get('Principled BSDF')
    node.inputs['Base Color'].default_value=rgb
    node.inputs['Roughness'].default_value=.23 if c in [cream,ink,jade,'D29939','FFA413'] else .5
    mats[c]=m
    return m
def add(c,vs,fs,s=True):
    material(c)
    idx=list(mats).index(c)
    pts=[bm.verts.new(v) for v in vs]
    for f in fs:
        face=bm.faces.new([pts[i] for i in f])
        face.material_index=idx
        face.smooth=s
def finish(name,pivot=(0,0,0)):
    global bm
    obj=b.data.objects.new(name,b.data.meshes.new(name))
    scene.collection.objects.link(obj)
    for m in mats.values():obj.data.materials.append(m)
    for v in bm.verts:
        v.co=(v.co+V((2110,-1985,900)))*.001
        assert 1.8799<v.co.x<2.3401 and -2.1421<v.co.y<-1.8279 and v.co.z>=.89999
        v.co-=V(pivot)
    obj.location=pivot
    bm.to_mesh(obj.data)
    bm.free();bm=bmesh.new();mats.clear()
def box(c,x,y,z,size,r,rot=0):
    tmp=bmesh.new()
    bmesh.ops.create_cube(tmp,size=1,matrix=Matrix.Diagonal((*size,1)))
    if r:bmesh.ops.bevel(tmp,geom=list(tmp.edges),offset=r,segments=4,affect='EDGES')
    tmp.verts.index_update()
    add(c,[Euler((0,0,rot)).to_matrix()@v.co+V((x,y,z)) for v in tmp.verts],[[v.index for v in f.verts] for f in tmp.faces],False)
    tmp.free()
def lathe(c,x,y,rings,n=56,warp=0,cap=True):
    vs=[];fs=[]
    for r,z in rings:
        for i in range(n):
            a=tau*i/n
            d=r*(1+warp*(.05*cos(3*a)+.1*sin(4*a)+.035*sin(11*a)+.018*sin(19*a)))
            vs.append((x+d*cos(a),y+d*sin(a),z))
    for k in range(len(rings)-1):
        for i in range(n):
            j=k*n+i;l=k*n+(i+1)%n
            fs.append((j,l,l+n,j+n))
    if cap:fs+=[list(reversed(range(n))),list(range(len(vs)-n,len(vs)))]
    add(c,vs,fs)
def ball(c,x,y,z,r,h,d,a=0,t=0,n=10):
    rot=Euler((0,t,a)).to_matrix()
    vs=[];fs=[]
    layers=n//2
    for j in range(layers):
        b=pi*((j+.25)/(layers-.5)-.5)
        for i in range(n):
            q=tau*i/n
            vs.append(V((x,y,z))+rot@V((r*cos(q)*cos(b),h*sin(q)*cos(b),d*sin(b))))
            if j:
                u=j*n+i;v=j*n+(i+1)%n
                fs.append((u-n,v-n,v,u))
    fs+=[list(reversed(range(n))),list(range(len(vs)-n,len(vs)))]
    add(c,vs,fs)
box(wood,0,0,5,(460,314,10),4)
for s in [-1,1]:
    box(dark,0,s*151,13,(459,12,19),4)
    box(wood,s*224,0,13,(12,296,19),4)
    box(brass,0,s*143,10,(434,1,1),0)
    box(brass,s*217,0,10,(1,286,1),0)
for i in range(10):box('935737',0,i*27-124,10,(424,.55,.5),0)
# Celadon ceramics
lathe(cream,-87,20,[(63,10),(66,11),(67,15),(84,17),(106,24),(114,30),(114,33),(110,34),(100,29),(82,23),(71,21),(20,21)])
lathe(jade,-87,20,[(114.2,30),(114.5,33),(113,35),(109,35),(108,33),(113,32)],cap=False)
def band(c,x,y,r,z,w):
    lathe(c,x,y,[(r,z),(r,z+w),(r-.9,z+w),(r-.9,z)],cap=False)
lathe(cream,110,62,[(29,10),(34,11),(35,17),(52,26),(64,49),(69,73),(68,76),(65,76),(61,52),(48,30),(32,22),(10,22)])
band(ink,110,62,68.9,71,3)
band(ink,110,62,67.8,66,1)
for i in range(30):
    a=tau*i/30
    ball(ink,110+65.9*cos(a),62+65.9*sin(a),60,5,1.4,2,a+pi/2,.5,8)
lathe(jade,135,-65,[(30,10),(32,12),(39,96),(38,100),(35,100),(30,24),(18,18)])
band(brass,135,-65,39,97,2)
for j in range(24):
    a=tau*j/24
    ball('42766B',135+35*cos(a),-65+35*sin(a),54,3,2,37,a,.079,8)
box(jade,-62,-115,15,(19,50,10),4)
finish('DinnerTray')
for y in [-122,-108]:
    box(dark,-66,y,23,(236,6,6),2)
    for x in [-172,-165,-162]:box(brass,x,y,23,(1.5,6.5,6.5),.74)
finish('RestSticks')
# Rice mound
lathe('F8E8C8',-126,29,[(48,21),(48,26),(45,40),(39,52),(30,60),(19,65),(5,67)])
rice=['FFFAE7','FCECC9','FFF1D7']
for i in range(590):
    a=i*2.39996
    t=acos(1-(i+.5)/590)
    r=48.3*sin(t)+U(-.8,.8)
    ball(C(rice),-126+r*cos(a),29+r*sin(a),25+44*cos(t)+U(-.8,.8),3.6,1.5,1.45,a+U(-1,1),t,6)
# Crispy egg
lathe('B86824',-36,12,[(31,21),(44,26),(44,30),(38,32)],80,1)
lathe(cream,-36,12,[(42,30),(41,32),(30,33),(14,34)],80,1)
ball('FFA413',-34,10,33,23,22,13,0,0,28)
for i in range(30):
    a=U(0,tau);r=U(25,38)
    ball(C(['C58949','FFFDEF']),-36+r*cos(a),12+r*sin(a),32,2,1.5,1.55,a,0,8)
# Cucumber and tomato slices
for i in range(5):
    x=-129+20*i;y=-35-9*sin(i*pi/4);z=29+i*.75
    ball('42743A',x,y,z,22,19,5,0,.26,16)
    ball('D0E090',x+1,y,z+2,20,17,4,0,.26,16)
    for j in range(6):
        a=tau*j/6
        ball('FAF1B5',x+8*cos(a),y+8*sin(a),z+6-2*cos(a),3,1,.6,a,0,8)
for i in range(3):
    x=-98+i*19;y=90-i*6
    ball('D84129',x,y,31+i*2,21,17,7,0,.38,18)
    ball('F98648',x+2,y,37+i*2,15,13,3,0,.38,12)
# Soup with greens, diced tofu, carrots
lathe('D29939',110,62,[(43,43),(64,65),(60,65.6)])
for i in range(18):
    a=tau*i/18;r=U(12,50)
    box(C([cream,'F68934']),110+r*cos(a),62+r*sin(a),64,(12,11,10),2,a)
for i in range(57):
    a=U(0,tau);r=U(3,57)
    ball(C(['44652D','719335','83B646']),110+r*cos(a),62+r*sin(a),66,6,2,1.2,U(0,tau),0,8)
for i in range(16):
    a=i*2.39996;r=i*1.3
    ball(C(['42743A','2E5726']),-116+r*cos(a),27+r*sin(a),68-r*.13,4,1.55,1.3,a,0,8)
lathe('AB5523',135,-65,[(31,66),(35,86),(33,86.5)])
finish('Food')
# Small clump on the near slope of the rice mound.
x,y,z=-142,7,65
ball('F8E8C8',x,y,z,9,6.8,6,0,-.32,14)
for i in range(64):
    a=i*2.39996
    t=acos(1-2*(i+.5)/64)
    p=V((x,y,z))+Matrix.Rotation(-.32,3,'Y')@V((9*sin(t)*cos(a),6.8*sin(t)*sin(a),6*cos(t)))
    ball(C(rice),*p,U(3,3.6),1.5,1.45,a+pi/2+U(-.5,.5),U(-.47,.47),8)
finish('Bite',((2110+x)*.001,(-1985+y)*.001,(900+z)*.001))
assert set(scene.objects.keys())=={'DinnerTray','RestSticks','Food','Bite'}
import sys

b.ops.export_scene.fbx(filepath=str(D/'Dinner.fbx'),axis_forward='-Z',axis_up='Y',bake_anim=False)
if '--export-only' in sys.argv:sys.exit(0)
scene.world=b.data.worlds.new('Studio')
scene.world.color=(.32,.34,.38)
def aim(o):o.rotation_euler=(V((2.11,-1.985,.925))-o.location).to_track_quat('-Z','Y').to_euler()
for loc,e in [((2.5,-2.45,1.53),13),((1.7,-1.4,1.35),7)]:
    b.ops.object.light_add(type='AREA',location=loc)
    obj=b.context.object;obj.data.energy=e;obj.data.size=.48;aim(obj)
b.ops.object.camera_add(location=(1.59,-2.33,1.6))
scene.camera=b.context.object
aim(scene.camera)
scene.camera.data.lens=52
scene.render.engine='CYCLES'
scene.cycles.samples=5
scene.cycles.use_denoising=True
scene.render.resolution_x=900
scene.render.resolution_y=700
scene.render.resolution_percentage=100
scene.render.filepath=str(D/'preview.png')
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(D/'Dinner.blend'))
b.ops.render.render(write_still=True)
scene.objects['Food'].hide_render=True
scene.objects['Bite'].hide_render=True
scene.render.filepath=str(D/'empty.png')
b.ops.render.render(write_still=True)

