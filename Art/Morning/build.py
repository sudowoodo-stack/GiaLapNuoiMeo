"""Original geometry generated in Blender 5.3. Run blender -b -P Art/Morning/build.py from repo root."""
import bpy,bmesh,random
from math import *
from mathutils import Vector as V, Euler
from pathlib import Path
from functools import cache
root=Path(__file__).resolve().parent
bpy.ops.wm.read_factory_settings(use_empty=True)
random.seed(819)
U=random.uniform
C=random.choice
scene=bpy.context.scene
data={}
def mesh(m,v,f,s=False):
    vs,fs,sm=data.setdefault(m,([],[],[]))
    n=len(vs)
    vs.extend(v)
    fs.extend(tuple(i+n for i in face) for face in f)
    sm.extend([s]*len(f))
@cache
def cube(x,y,z,b):
    bm=bmesh.new()
    bmesh.ops.create_cube(bm,size=1)
    for v in bm.verts: v.co=V((v.co.x*x,v.co.y*y,v.co.z*z))
    if b: bmesh.ops.bevel(bm,geom=list(bm.edges),offset=min(b,min(x,y,z)*.48),segments=3,affect='EDGES')
    bm.verts.index_update()
    return [v.co.copy() for v in bm.verts],[tuple(v.index for v in f.verts) for f in bm.faces]
def B(m,x,y,z,w,d,h,b=0,r=(0,0,0)):
    v,f=cube(w,d,h,b)
    a=Euler(r).to_matrix()
    mesh(m,[a@p+V((x,y,z)) for p in v],f)
def lathe(m,p,profile,n=24,axis=(0,0,1)):
    q=V(axis).to_track_quat('Z','Y')
    pts=[q@V((r*cos(t*tau/n),r*sin(t*tau/n),z))+V(p) for z,r in profile for t in range(n)]
    last=len(pts)-n
    fs=[(i+j,i+(j+1)%n,i+(j+1)%n+n,i+j+n) for i in range(0,last,n) for j in range(n)]
    mesh(m,pts,fs,True)
    if len(profile)==2:mesh(m,pts[:n]+pts[-n:],[range(n-1,-1,-1),range(n,n*2)])
def rod(m,p,q,r,r2=None,n=12):
    d=V(q)-V(p)
    lathe(m,p,[(0,r),(d.length,r2 or r)],n,d)
def ball(m,x,y,z,w,d,h,k=1,t=0):
    def powr(a):return copysign(abs(a)**k,a)
    pts=[]
    for i in range(15):
        a=pi*(i/14-.5)*.999
        for j in range(28):
            u=j*tau/28
            X=w*powr(cos(a)*cos(u))
            Y=d*powr(cos(a)*sin(u))
            if k<.5 and w>.32:
                X+=.007*sin(19*Y+3*a)*sin(u+1)**2
                Y+=.008*cos(21*X-3*a)
                dz=.006*(sin(13*X+Y*5)+.48*cos(25*(X+Y)))*sin(2*a)
            else:dz=0
            pts.append((x+X*cos(t)-Y*sin(t),y+Y*cos(t)+X*sin(t),z+h*powr(sin(a))+dz))
    mesh(m,pts,[(i+j,i+(j+1)%28,i+(j+1)%28+28,i+j+28) for i in range(0,392,28) for j in range(28)]+[tuple(range(27,-1,-1)),tuple(range(392,420))],True)
cup='F3E4C7';coffee='532918';metal='B7B9BA';gold='C2854C';ink='253236';teal='365B54';wood='AB693F';paper='DDC69E'
x0,y0=1.968,-.480
Z=.914
# Walnut serving tray with inset bamboo base
B(wood,2.057,-.459,.907,.376,.252,.014,.006)
B('D7A774',2.057,-.459,.913,.358,.239,.002,.0008)
for i in [-1,1]:
    B(wood,2.057+i*.183,-.459,.916,.01,.249,.017,.004)
    B(wood,2.057,-.459+i*.121,.916,.363,.01,.017,.004)
# Turned porcelain, open interior and curved handle
lathe(cup,(x0,y0,Z),[(0,.031),(.004,.031),(.006,.033),(.012,.039),(.021,.042),(.054,.043),(.094,.046),(.097,.045),(.098,.043),(.097,.041),(.087,.041),(.021,.037),(.012,.031),(.011,.0001)],64)
rod(cup,(x0,y0,Z+.0001),(x0,y0,Z+.01),.0308,n=48)
def handle(a):return (x0,y0-.039-.04*sin(a*pi),.970+.031*cos(a*pi))
pts=[]
for j in range(41):
    axis=(V(handle(j/40+.0001))-V(handle(j/40-.0001))).normalized()
    side=axis.cross(V((1,0,0)))
    for k in range(16):
        a=k*tau/16
        pts.append(V(handle(j/40))+.0067*(cos(a)*V((1,0,0))+sin(a)*side))
mesh(cup,pts,[(i+j,i+(j+1)%16,i+16+(j+1)%16,i+16+j) for i in range(0,640,16) for j in range(16)],True)
lathe(coffee,(x0,y0,Z),[(.085,.04),(.089,.041)],64)
# Teaspoon
ball(metal,1.899,-.407,.918,.013,.02,.003)
B(metal,1.899,-.484,.919,.009,.124,.004,.002)
ball(metal,1.899,-.545,.919,.007,.011,.002)
# Stainless drip filter and recessed lid
px,py=1.997,-.389
lathe(metal,(px,py,Z),[(0,.048),(.003,.048),(.005,.036),(.011,.035),(.064,.038),(.067,.041),(.069,.041),(.071,.036),(.071,.001)],48)
rod(ink,(px,py,.984),(px,py,.987),.036,n=40)
rod(metal,(px,py,.987),(px,py,.991),.039,n=40)
rod(gold,(px,py,.991),(px,py,.999),.007)
rod(wood,(px,py,.999),(px,py,1.005),.012,n=24)
for i in [-1,1]:B(metal,px+i*.043,py,.964,.023,.018,.003,.001)
# Folded coffee bag with roast emblem
B('A16B42',2.162,-.386,.99,.063,.077,.152,.009)
B('A16B42',2.162,-.386,1.07,.031,.078,.014,.003)
B(ink,2.162,-.386,1.08,.024,.081,.009,.003)
B(paper,2.129,-.386,.998,.004,.057,.091,.002)
rod(teal,(2.127,-.386,1.012),(2.126,-.386,1.012),.023,n=32)
for i in [-1,1]:ball(gold,2.125,-.386+i*.005,1.012,.002,.004,.013)
for j in range(3):B(ink,2.126,-.386,.98-.007*j,.001,.038-.006*j,.002)
# Gooseneck pour-over kettle
kx,ky=2.128,-.505
lathe(teal,(kx,ky,Z),[(0,.057),(.005,.061),(.02,.062),(.031,.061),(.102,.043),(.108,.042),(.113,.045),(.116,.044)],56)
rod(gold,(kx,ky,.922),(kx,ky,.927),.062,n=48)
rod(ink,(kx,ky,1.03),(kx,ky,1.034),.045,n=48)
rod(gold,(kx,ky,1.034),(kx,ky,1.038),.044,n=48)
rod(wood,(kx,ky,1.038),(kx,ky,1.055),.012,n=24)
for j in range(3):
    rod(ink,(kx-.021,ky+.008*j,1.038),(kx-.021,ky+.008*j,1.039),.002)
def spout(t):return (kx-.048-.051*t,ky-.046*t,.94+.107*t-.016*sin(t*tau))
for i in range(28):
    rod(teal,spout(i/28),spout((i+1)/28),.012-i*.000245,.012-(i+1)*.000245)
rod(ink,spout(1),spout(1.015),.0039)
for i in [-1,1]:
    rod(ink,(kx+.041,ky,.971+i*.031),(kx+.089,ky,.971+i*.034),.008)
rod(wood,(kx+.089,ky,.93),(kx+.089,ky,1.012),.012,n=24)
# Bake by colour to limit renderers
for name,(vs,fs,sm) in data.items():
    rgb=[int(name[-6:][i:i+2],16)/255 for i in range(0,6,2)]
    rgb=tuple(c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4 for c in rgb)+(1,)
    mat=bpy.data.materials.new('Morning_'+name)

    mat.diffuse_color=rgb
    bs=mat.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=rgb
    bs.inputs['Roughness'].default_value=.18 if name in (cup,coffee,metal,gold) else .58
    if name in (metal,gold):bs.inputs['Metallic'].default_value=.73
    if name.startswith('Glow'):
        bs.inputs['Emission Color'].default_value=rgb
        bs.inputs['Emission Strength'].default_value=2.5
    geo=bpy.data.meshes.new(mat.name)
    geo.from_pydata(vs,[],fs)
    geo.update()
    assert not geo.validate(),name
    geo.polygons.foreach_set('use_smooth',sm)
    # Metric box projection, planar axes selected by face normal.
    uv=geo.uv_layers.new(name="UVMap")
    coords=[]
    for face in geo.polygons:
        a,b,c=map(abs,face.normal)
        for vi in face.vertices:
            x,y,z=vs[vi]
            coords.extend((x,y) if c>=max(a,b) else (y,z) if a>b else (x,z))
    uv.data.foreach_set("uv",coords)
    geo.materials.append(mat)
    ob=bpy.data.objects.new(mat.name,geo)
    if name in (cup,coffee):
        ob.name='Cup' if name==cup else 'Drink'
        ob.location=(x0,y0,.969)
        for vertex in geo.vertices: vertex.co-=ob.location
    scene.collection.objects.link(ob)
print('MATERIALS',len(data),'TRIANGLES',sum(len(f)-2 for _,fs,_ in data.values() for f in fs),flush=True)
bpy.ops.export_scene.fbx(filepath=str(root/'Morning.fbx'),object_types={'MESH'},axis_forward='-Z',axis_up='Y',apply_scale_options='FBX_SCALE_UNITS',bake_anim=False,add_leaf_bones=False)
def addlight(pos,power,color,size,target):
    bpy.ops.object.light_add(type='AREA',location=pos)
    ob=bpy.context.object
    ob.data.energy=power
    ob.data.color=color
    ob.data.size=size
    ob.rotation_euler=(V(target)-V(pos)).to_track_quat('-Z','Y').to_euler()

bpy.context.preferences.filepaths.save_version=0
assert 'Cup' in scene.objects and 'Drink' in scene.objects
bpy.ops.wm.save_as_mainfile(filepath=str(root/'Morning.blend'))
with bpy.data.libraries.load(str(root.parent/'Room/Room.blend')) as (lib,out):
    out.objects=[name for name in lib.objects if name.startswith('Room_')]
for ob in out.objects:scene.collection.objects.link(ob)
addlight((1.6,-.673,1.417),7,(1,.92,.82),.39,(2.09,-.49,.94))
addlight((2.25,-.49,1.46),3,(1,.81,.59),.26,(2.09,-.49,.94))
scene.world=bpy.data.worlds.new('Sky')
scene.render.engine='CYCLES'
scene.cycles.samples=5
scene.cycles.use_denoising=True
scene.render.resolution_x=920
scene.render.resolution_y=680
scene.render.resolution_percentage=100
bpy.ops.object.camera_add(location=(1.54,-.706,1.36))
cam=bpy.context.object
cam.rotation_euler=(V((2.075,-.468,.962))-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.lens=43
scene.camera=cam
scene.render.filepath=str(root/'Morning.png')
bpy.ops.render.render(write_still=True)
