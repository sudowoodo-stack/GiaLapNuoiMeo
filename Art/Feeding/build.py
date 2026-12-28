"""Original geometry generated in Blender 5.3. Run blender -b -P Art/Feeding/build.py from repo root."""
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
    if len(profile)==2 or n in (16,18):mesh(m,pts[:n]+pts[-n:],[range(n-1,-1,-1),range(n,n*2)])
def rod(m,p,q,r,r2=None,n=12):
    d=V(q)-V(p)
    lathe(m,p,[(0,r),(d.length,r2 or r)],n,d)
# Feeding props
teal='387668';mint='92A997';ink='45352B';cream='F6E6C5';pink='D77E64';honey='D9914B'
def ellipse(m,p,rx,ry,axis='z'):
    x,y,z=p
    mesh(m,[(x+rx*cos(t),y+ry*sin(t),z) if axis=='z' else (x,y+rx*cos(t),z+ry*sin(t)) for t in [i*tau/24 for i in range(24)]],[range(24)])
def paw(m,x,y,z,r):
    ellipse(m,(x,y,z),r*.38,r*.53)
    for t in [-1.2,-.39,.39,1.2]:ellipse(m,(x+r*(.23+.51*cos(t)),y+r*.746*sin(t),z),r*.19,r*.152)
# Rounded silicone liner with a raised spill lip
def rounded(inset,z):
    return [(-1.82+.201*sx+(.061-inset)*cos(t),-.86+.369*sy+(.061-inset)*sin(t),z) for i,(sx,sy) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)]) for t in [(i+j/11)*pi/2 for j in range(12)]]
rings=[rounded(d,z) for d,z in [(.002,.0001),(0,.002),(0,.008),(.003,.011),(.005,.011),(.008,.008),(.008,.005),(.012,.003)]]
mesh(mint,sum(rings,[]),[(k+i,k+(i+1)%48,k+48+(i+1)%48,k+48+i) for k in range(0,336,48) for i in range(48)],True)
mesh(mint,rings[-1],[range(48)])
for s in [-1,1]:
    for j in range(14):B('ABC0A6',-1.82,-.86+s*(.363+j*.0034),.0034,.392,.0014,.0008)
paw('925F3D',-1.664,-.86,.05255,.021)
paw(teal,-1.598,-1.193,.0035,.021)
# Satin pouch panels. The print follows the curved face.
cx=-2.20;cy=-.61
def panel(u,v,side=1,lift=0):
    edge=abs(u)**4
    wave=.004*sin(13*u+5*v)+.002*sin(31*u-4*v)
    depth=(.076-.018*v-.022*v**6)*(1-u*u)**.51
    return (cx+side*(depth+lift)+wave*(edge+.2),cy+u*(.099+.009*v+.008*v**8),.001+v*(.315+.006*sin(5*u)+.002*cos(u*12)))
for side in [-1,1]:
    for a,b,m in [(0,.08,teal),(.08,.091,honey),(.091,.764,cream),(.764,.78,honey),(.78,.906,teal),(.906,.92,cream),(.92,1,teal)]:
        n=72;k=max(1,round((b-a)*56))
        pts=[panel(i*2/n-1,a+(b-a)*j/k,side) for j in range(k+1) for i in range(n+1)]
        fs=[(i,i+1,i+n+2,i+n+1)[::side] for i in range((n+1)*k) if i%(n+1)<n]
        mesh(m,pts,fs,True)
        mesh('BD965D',[(x-.00095*side,y,z) for x,y,z in pts],[f[::-1] for f in fs],True)
    for i in range(44):rod(cream,panel(i/22-1,1,side),panel((i+1)/22-1,1,side),.0015,n=6)
# Kibble
mesh('633923',[panel(cos(i*tau/48),.677,1 if i<24 else -1) for i in range(48)],[range(47,-1,-1)])
for i in range(172):
    t=U(0,tau); r=U(0,.92)**.5
    x=cx+.051*r*cos(t);y=cy+.094*r*sin(t);z=.211+.018*(1-r)+U(0,.011)
    rod(C(['803D22','A65B30','633923']),(x,y,z-.006),(x+U(-.003,.003),y,z+.005),.009,.007,n=7)
# Graphic on pack, layered kitten face with salmon cheeks
def patch(m,p,layer):
    def at(a,b):return panel(a,b,1,.0012*layer)
    center=tuple(sum(v)/len(p) for v in zip(*p))
    pts=[at(*center)]
    faces=[]
    for j in range(1,13):
        for i,(a,b) in enumerate(p):
            pts.append(at(center[0]+(a-center[0])*j/12,center[1]+(b-center[1])*j/12))
            left=1+(j-1)*len(p)+i
            right=left+1 if i+1<len(p) else left-i
            faces.append((0,left,right) if j==1 else (left-len(p),left,right,right-len(p)))
    mesh(m,pts,faces,True)
def dot(m,u,v,w,h,l):
    patch(m,[(u+w*cos(i*tau/48),v+h*sin(i*tau/48)) for i in range(48)],l)
dot(teal,0,.465,.733,.246,1)
for s in [-1,1]:
    patch(honey,[(.182*s,.57),(.459*s,.477),(.434*s,.663)][::s],2)
    patch(pink,[(.263*s,.574),(.413*s,.517),(.393*s,.628)][::s],3)
dot(honey,0,.461,.537,.151,4)
dot(cream,0,.405,.376,.088,5)
for s in [-1,1]:
    dot(ink,.218*s,.471,.046,.022,6)
    dot(cream,.209*s,.478,.014,.005,7)
    dot(pink,.378*s,.422,.085,.017,6)
    dot(ink,.071*s,.405,.087,.028,6)
    dot(cream,.071*s,.413,.086,.028,7)
    for j in range(2):
        rod(cream,panel(.435*s,.409+.031*j,1,.005),panel(.616*s,.39+.053*j,1,.005),.0014,n=6)
dot(ink,0,.431,.052,.014,8)
for i in range(-2,3):dot(cream,i*.224,.843,.04,.014,2)
# Glazed brushed tool holder and long bamboo utensils
x=-2.218;y=-.924
lathe(cream,(x,y,0),[(0,.049),(.006,.053),(.012,.055),(.103,.052),(.119,.055),(.126,.054),(.128,.05),(.125,.046),(.02,.044)],48)
lathe(teal,(x,y,.027),[(0,.055),(.01,.055),(.015,.055)],48)
for a in [.047,.115]:
    lathe(honey,(x,y,a),[(0,.054),(.001,.054),(.002,.054)],48)
for j in range(3):
    a=j*tau/3
    pos=V((x,y,.024));v=V((.064*cos(a),.064*sin(a),.19+.015*j))
    rod('C98E53',pos,pos+v,.006,.009,n=16)
    if j==1:
        lathe(teal,pos+v,[(0,.01),(.008,.014),(.041,.012),(.049,.008)],18,v)
        for k in range(7):rod(teal,pos+v*1.045+V((0,0,k*.005)),pos+v*1.045+V((.023,0,k*.005)),.002,n=8)
    else:
        lathe(C([honey,teal]),pos+v,[(0,.009),(.004,.012),(.026,.011),(.028,.008)],16,v)
# Bake by colour to limit renderers
for name,(vs,fs,sm) in data.items():
    rgb=[int(name[-6:][i:i+2],16)/255 for i in range(0,6,2)]
    rgb=tuple(c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4 for c in rgb)+(1,)
    mat=bpy.data.materials.new('Feeding_'+name)

    mat.diffuse_color=rgb
    bs=mat.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=rgb
    bs.inputs['Roughness'].default_value=.32 if name in (cream,teal) else .73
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
    scene.collection.objects.link(ob)
print('MATERIALS',len(data),'TRIANGLES',sum(len(f)-2 for _,fs,_ in data.values() for f in fs),flush=True)
bpy.ops.export_scene.fbx(filepath=str(root/'Feeding.fbx'),object_types={'MESH'},axis_forward='-Z',axis_up='Y',apply_scale_options='FBX_SCALE_UNITS',bake_anim=False,add_leaf_bones=False)
def addlight(pos,power,color,size,target):
    bpy.ops.object.light_add(type='AREA',location=pos)
    ob=bpy.context.object
    ob.data.energy=power
    ob.data.color=color
    ob.data.size=size
    ob.rotation_euler=(V(target)-V(pos)).to_track_quat('-Z','Y').to_euler()
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(root/'Feeding.blend'))
# Preview only with the existing bowls and tray
with bpy.data.libraries.load(str(root.parent/'Care.blend')) as (lib,out):
    out.objects=[name for name in lib.objects if name.startswith(('Tray','Ceramic','Glaze','Meal','Water'))]
for ob in out.objects:scene.collection.objects.link(ob)
bpy.ops.mesh.primitive_plane_add(size=8,location=(0,0,-.00001))
floor=bpy.data.materials.new('Preview wood')
floor.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(.231,.116,.059,1)
bpy.context.object.data.materials.append(floor)
addlight((-1.55,-1.52,1.31),24,(1,.89,.76),.75,(-2,-.795,.13))
addlight((-2.4,-.23,.95),11,(.85,.94,1),.62,(-2,-.795,.13))
scene.render.engine='CYCLES'
scene.cycles.samples=8
scene.cycles.use_denoising=True
scene.render.resolution_x=1100
scene.render.resolution_y=750
scene.render.resolution_percentage=100
bpy.ops.object.camera_add(location=(-.87,-1.157,.895))
cam=bpy.context.object
cam.rotation_euler=(V((-1.936,-.823,.08))-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.lens=36
scene.camera=cam
scene.render.filepath=str(root/'Feeding.png')
bpy.ops.render.render(write_still=True)

