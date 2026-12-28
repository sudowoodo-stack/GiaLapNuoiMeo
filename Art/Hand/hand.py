"""Original procedural right hand. Blender 5.3 -b -P hand.py. Units mm before export."""
import bpy as b
from math import *
from mathutils import Vector as V
from pathlib import Path
D=Path(__file__).resolve().parent
b.ops.wm.read_factory_settings(use_empty=True)
scene=b.context.scene
def material(name,hexcolor,r=.5,m=0):
    a=b.data.materials.new('Hand_'+name)
    a.use_nodes=True
    c=tuple((x/255)**2.2 for x in bytes.fromhex(hexcolor))+(1,)
    a.diffuse_color=c
    a.roughness=r
    a.metallic=m
    n=a.node_tree.nodes.get('Principled BSDF')
    for k,v in [('Base Color',c),('Roughness',r),('Metallic',m)]: n.inputs[k].default_value=v
    return a
skin=material('Skin','E6AB87',.53)
nail=material('Nail','EBA797',.32)
ivory=material('Ivory','FEE0C4',.42)
shirt=material('Chambray','57788F',.86)
fold=material('Cuff','7395A9',.85)
thread=material('Thread','ABC1C5',.83)
strap=material('Leather','57382B',.48)
gold=material('Brass','DEA967',.28,.82)
dark=material('Dial','162E39',.27,.25)
def active(o):
    b.ops.object.select_all(action='DESELECT')
    o.select_set(True)
    b.context.view_layer.objects.active=o
    return o
def modify(o,t,**kw):
    active(o)
    mod=o.modifiers.new(t,t)
    for k,v in kw.items(): setattr(mod,k,v)
    b.ops.object.modifier_apply(modifier=mod.name)
def mesh(mat,verts,faces,sub=0):
    me=b.data.meshes.new(mat.name)
    me.from_pydata(verts,[],faces)
    me.update()
    o=b.data.objects.new(mat.name,me)
    scene.collection.objects.link(o)
    me.materials.append(mat)
    for p in me.polygons:p.use_smooth=True
    if sub:modify(o,'SUBSURF',levels=sub)
    return o
def sweep(mat,rows,n=24,sub=1,shape=None):
    verts=[];faces=[]
    for i,(x,y,z,w,h) in enumerate(rows):
        for j in range(n):
            a=tau*j/n
            p=(x+w*cos(a),y,z+h*sin(a))
            verts.append(shape(*p,a,i) if shape else p)
            k=i*n+j;l=i*n+(j+1)%n
            if i:faces.append((k-n,k,l,l-n))
    faces.extend([tuple(range(n)),tuple(reversed(range(len(verts)-n,len(verts))))])
    o=mesh(mat,verts,faces,sub)
    if mat in [shirt,fold]:
        unwrap(o,lambda i,x,y,z:(1624+378*atan2(x,z)/pi,(800 if mat==fold else 0)+20+(y+340)*3))
        uv=o.data.uv_layers.active.data
        for face in o.data.polygons:
            loops=[uv[j] for j in face.loop_indices]
            if len(loops)==4 and max(q.uv.x for q in loops)-min(q.uv.x for q in loops)>.30:
                for q in loops:
                    if q.uv.x<1624/N:q.uv.x+=756/N
    return o
def join(items):
    active(items[0])
    for o in items:o.select_set(True)
    b.ops.object.join()
    return items[0]
def g(x):return exp(-x*x)
def palm(x,y,z,a,i):
    t=max(0,min(1,y/82))
    z-=t*(x/39)**2*6
    if z>0:
        z+=sin(a)**2*sum(1.55*g((x-u*(.56+.44*t))/4.2)*g((y-52)/43) for u in [-28,-7,13,31])
    return x,y,z
body=sweep(skin,[(2,-310,-7,43,39),(2,-180,-3,42,35),(0,-103,0,34,27),(0,-53,0,30,22),(0,-25,0,28,19.8),(0,-8,0,28,18),(0,3,0,30,17),(0,26,-1,33,17),(-1,54,-1,39,17),(0,75,0,41,16),(0,89,0,40,14),(0,99,-2,37,11),(-3,107,-3,32,6)],64,2,palm)
sweep(skin,[(-12,8,-5,6,5),(-21,30,-6,17,14),(-26,49,-8,19,16),(-29,67,-10,17,13),(-27,82,-9,10,8)],24,2)
digits=[
(-28,87,10.1,77,-12,-2,27),
(-7,90,10.0,83,-2,1,32),
(13.5,86,9.45,78,6,0,35),
(31,79,8.4,65,13,-4,32)]
tips=[]
for x,y,r,L,spread,z,drop in digits:
    def center(t):
        return V((x+t*spread,y+t*L,z-drop*(.23*max(0,t)+.77*max(0,(t-.4)/.6)**1.42)))
    rows=[]
    for t,w,h in [(-.29,.78,.48),(-.14,1.06,.92),(-.06,1.13,1.14),(0,1.09,1.26),(.1,1,1.03),(.25,.94,.93),(.41,.87,.87),(.46,.94,.98),(.49,.94,.96),(.54,.88,.87),(.65,.81,.83),(.72,.80,.84),(.76,.83,.89),(.8,.79,.81),(.89,.78,.84),(.94,.73,.78),(.985,.56,.56),(1.02,.19,.22)]:
        rows.append((*center(t),w*r,h*r))
    sweep(skin,rows,20,2)
    tips.append((center(.88),center(.94)-center(.83),r,0))
sweep(skin,[(-27,27,-5,9,9),(-34,45,-9,13,13),(-42,56,-14,14,14),(-49,65,-18,12,12),(-54,72,-21,10.8,11),(-58,81,-25,10.7,10.6),(-60,85,-26,11,10.8),(-61,89,-28,10,10),(-63,99,-34,10,10),(-64,105,-37,8,8),(-64,111,-39,3,4)],24,2)
hand=join(list(scene.objects))
hand.data.remesh_voxel_size=.78
b.ops.object.voxel_remesh()
modify(hand,'SMOOTH',factor=.74,iterations=10)
modify(hand,'DECIMATE',ratio=.29)
print('skin',len(hand.data.polygons))
from mathutils.bvhtree import BVHTree
for v in hand.data.vertices:
    x,y,z=v.co
    if z<1 or y< -17:continue
    relief=0
    for x0,y0,r,L,spread,z0,drop in digits:
        t=(y-y0)/L
        axis=x0+spread*t if t>0 else x0*(.45+.55*y/y0)
        d=(x-axis)/r
        relief+=g(d/.32)*g((y-48)/39)*.69
        relief+=g(d/.7)*g(t/.092)*1.6
        relief-=g(d/.8)*g((t-.12)/.05)*.5
    v.co.z+=relief*min(1,z/7)
for v in hand.data.vertices:
    x,y,z=v.co
    if y<101:continue
    for x0,y0,r,L,spread,z0,drop in digits:
        t=(y-y0)/L
        d=(x-x0-spread*t)/r
        if abs(d)>1:continue
        depth=z-z0+drop*(.23*max(0,t)+.77*max(0,(t-.4)/.6)**1.42)
        if depth<.42*r:continue
        for joint in [.47,.76]:
            dist=(t-joint)*L+.94*d*d+.18*sin(x*1.3)
            v.co.z+=g(d/.66)*(.78*g(dist/4)-.87*g(dist/.82)-.44*g((dist-2.2)/.78)-.33*g((dist+2.2)/.78))
modify(hand,'DECIMATE',ratio=.35)
hand.data.update()
tree=BVHTree.FromPolygons([v.co for v in hand.data.vertices],[p.vertices[:] for p in hand.data.polygons])

# Shared sRGB atlas. Dorsal projection keeps the visible face continuous.
import numpy as np
import zlib,struct
rng=np.random.default_rng(41)
N=2048
atlas=np.zeros((N,N,3),np.uint8)
def noise(h,w,step):
    a=rng.standard_normal((h//step+2,w//step+2),dtype=np.float32)
    if step==1:return a[:h,:w]
    y,x=np.ogrid[:h,:w]
    fy=(y%step/step).astype('f')
    fx=(x%step/step).astype('f')
    i,j=y//step,x//step
    return ((1-fy)*((1-fx)*a[i,j]+fx*a[i,j+1])+fy*((1-fx)*a[i+1,j]+fx*a[i+1,j+1]))
def bell(d):
    return np.exp(-d*d)
def paint_skin():
    h,w=N,1200
    y,x=np.ogrid[:h,:w]
    x=x.astype('f')/8-82
    y=(y.astype('f')-872)/6.4
    def n(s):return noise(h,w,s)
    grain=n(1)*3.4+n(3)*1.9+n(7)*1.75+n(20)*1.8+n(91)*2.1
    pores=np.maximum(n(1)-1.38,0)*14
    mottling=n(55)*3+n(17)*1.9+n(5)
    red=.16*mottling
    shade=grain-pores-1.6
    veins=np.zeros_like(shade)
    for a,b,c in [(-22,7,1),(-3,5,3),(16,9,6),(10,4,8)]:
        distance=x-a-b*np.sin(y*.045+c)-1.7*np.sin(y*.19+c)-.24*n(19)
        veins+=bell(distance/1.7)*bell((y-24)/49)
    wav=n(6)*.08+n(17)*.15
    for x0,y0,r,L,spread,z0,drop in digits+[(-37,48,12,62,-30,-7,32)]:
        t=(y-y0)/L
        d=(x-x0-spread*t)/r
        red+=1.5*bell((t-.95)/.12)*bell(d/.93)
        shade-=7*bell((t-.915)/.081)*bell((abs(d)-.52)/.077)
        for joint in [0,.47,.76]:
            dist=(t-joint)*L+.94*d*d+.18*np.sin(x*1.3)+wav
            red+=1.6*bell(d/.87)*bell(dist/(9 if joint==0 else 5.5))
            shade+=6*bell(d/.42)*bell(dist/4)
            for delta,power in [(-3.6,7),(-2,11),(-.75,8),(0,23),(1,9),(2.2,17),(3.4,7)]:
                v=dist+delta*(1+.27*d*d)+.13*np.sin(d*8+delta)
                shade+=(.38*bell((v-.38)/.24)-bell(v/.23))*power*bell((d+.14*sin(delta))/.52)
    for i in range(84):
        a=rng.uniform(-28,29);b=rng.uniform(-100,82)
        shade-=rng.uniform(5,32)*bell((x-a)/rng.uniform(.17,.63))*bell((y-b)/rng.uniform(.2,.6))
    shade-=12*bell((y+31)/12)
    for k,(base,heat,vein) in enumerate([(230,-1,-13),(174,-13,-5),(141,-9,-2)]):
        atlas[:,:w,k]=np.clip(base+shade+heat*red+vein*veins,0,255)
paint_skin()
for start,col in [(0,[87,120,143]),(800,[115,149,169])]:
    y,x=np.ogrid[:800,:848]
    texture=noise(800,848,1)*6+noise(800,848,13)*2+noise(800,848,70)*4
    texture+=5*np.sin(2.6*x)+5*np.cos(2.2*y)+6*np.cos(1.45*(x-y))
    atlas[start:start+800,1200:]=np.clip(texture[...,None]+col,0,255)
v,u=np.ogrid[:448,:848]
v=(v-24)/400
u=(u-424)/360
pale=bell((v-.02+.17*u**2)/.135)+bell((v-.99-.04*u**2)/.11)
grain=noise(448,848,2)+noise(1,848,12)*1.12
atlas[1600:,1200:]=np.clip([235,164,155]+pale[...,None]*[9,36,28]+(grain-18*u*u+9*v)[...,None],0,255)
def chunk(tag,data):
    return struct.pack('>I',len(data))+tag+data+struct.pack('>I',zlib.crc32(tag+data))
texpath=D.parent.parent/'Assets/Models/Skin.png'
raw=b''.join(bytes([0])+row.tobytes() for row in atlas[::-1])
texpath.write_bytes(bytes.fromhex('89504e470d0a1a0a')+chunk(b'IHDR',struct.pack('>IIBBBBB',N,N,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(raw,2))+chunk(b'IEND',b''))
image=b.data.images.load(str(texpath))
for mat in [skin,nail,shirt,fold]:
    nodes=mat.node_tree.nodes
    tex=nodes.new('ShaderNodeTexImage')
    tex.image=image
    tex.location=(-320,280)
    p=nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value=(1,1,1,1)
    mat.node_tree.links.new(tex.outputs[0],p.inputs['Base Color'])
def unwrap(obj,fn):
    me=obj.data
    uv=me.uv_layers.new(name='UVMap')
    for loop in me.loops:
        i=loop.vertex_index
        x,y=fn(i,*me.vertices[i].co)
        uv.data[loop.index].uv=(x/N,y/N)
unwrap(hand,lambda i,x,y,z:((x+82)*8,max(8,872+y*6.4)))

def patch(c,d,r,rot):
    d=d.normalized()
    up=V((0,0,1))
    side=d.cross(up).normalized()
    up=side.cross(d)
    u=up*cos(rot)+side*sin(rot)
    s=side*cos(rot)-up*sin(rot)
    verts=[];faces=[]
    for i,(t,w,h) in enumerate([(-.64,.26,.48),(-.56,.51,.54),(-.38,.56,.59),(.30,.56,.62),(.46,.54,.60),(.49,.51,.56),(.61,.35,.48)]):
        for j in range(11):
            q=(j-5)/5
            p=c+r*(s*w*q+d*(t-.18-.075*q*q*(1 if t>0 else -1)))
            hit=tree.ray_cast(p+u*18,-u,26)[0]
            assert hit is not None,(p,c)
            verts.append(hit+u*(.09+.39*(1-q*q)))
            k=i*11+j
            if i and j:faces.append((k-12,k-11,k,k-1))
    o=mesh(nail,verts,faces)
    unwrap(o,lambda i,x,y,z:(1264+72*(i%11),1624+400*(i//11)/6))
    o.data.materials.append(ivory)
    for p in list(o.data.polygons)[-10:]:p.material_index=1
    modify(o,'SUBSURF',levels=1)
    modify(o,'SOLIDIFY',thickness=.64)
for row in tips:patch(*row)
patch(V((-63,97,-33)),V((-.2,1,-.53)),12.1,-1.13)
def wrinkle(x,y,z,a,i):
    f=1+.024*cos(9*a+y*.052)+.022*cos(7*a+y*.023)+.032*cos(4*a-y*.026)
    return x*f,y+3*sin(2*a+.3)+2*sin(5*a+y*.012),z*f
sweep(shirt,[(0,y,0,r,r-6) for y,r in [(-328,46),(-318,55),(-246,54),(-207,54),(-196,49),(-186,52),(-167,57),(-155,50),(-147,45),(-142,48),(-132,51),(-125,42),(-114,40)]],36,1,wrinkle)
for mat,dy,r in [(shirt,-149,49),(fold,-126,46)]:
    sweep(mat,[(0,dy+y,0,r+dr,r+dr-6) for y,dr in [(-9,-5),(-10,0),(-6,3),(6,1),(23,-1),(25,-3),(25,-8),(21,-11)]],36,1,wrinkle)
    sweep(thread,[(0,dy+y,0,r,r-6) for y in [17,17.8,18.5]],36,1,wrinkle)
def disk(mat,x,y,z,r,h):
    b.ops.mesh.primitive_cylinder_add(vertices=64 if r>3 else 16,radius=r,depth=h,location=(x,y,z))
    o=b.context.object
    o.data.materials.append(mat)
    modify(o,'BEVEL',width=min(.55,h*.26),segments=3)
    return o
def bar(mat,x,y,z,w,l,h,a):
    b.ops.mesh.primitive_cube_add(size=1,location=(x,y,z),rotation=(0,0,a))
    o=b.context.object
    o.dimensions=w,l,h
    b.ops.object.transform_apply(location=False,rotation=False,scale=True)
    o.data.materials.append(mat)
    modify(o,'BEVEL',width=.14,segments=1)
sweep(strap,[(0,y,0,w,h) for y,w,h in [(-41,28,19),(-41,32,23),(-40,32,23),(-22,31,22),(-21,31,22),(-21,27,19)]],48,1)
for y in [-39,-23]:
    for a in [i*.12 for i in range(52)]:
        bar(ivory,(31.85 if y==-39 else 31.05)*cos(a),y,(22.90 if y==-39 else 22.08)*sin(a),1.45,.36,.42,0)
disk(gold,0,-31,23,17.8,6.4)
disk(dark,0,-31,26.12,16,1)
for i in range(60):
    a=i*tau/60
    major=i%5==0
    bar(gold if major else ivory,13.9*sin(a),-31+13.9*cos(a),26.69,.9 if major else .27,3 if major else .94,.2,-a)
for angle,length,width,mat in [(-1,9,1.35,gold),(1.05,12,.98,ivory),(3.5,13,.36,gold)]:
    bar(mat,.4*length*sin(angle),-31+.4*length*cos(angle),26.96,width,length*1.2,.29,-angle)
disk(gold,0,-31,27.2,1.2,.7)
disk(gold,0,-49,23,2,3.4)
o=join([hand]+[item for item in scene.objects if item!=hand])
o.name='Hand'
o.data.name='RightHand'
print([m.name for m in o.data.materials],len(o.data.loop_triangles))
o.scale=(.001,)*3
b.ops.object.transform_apply(location=False,rotation=False,scale=True)
assert .49<o.dimensions.y<.53 and o.location.length==0
print(o.dimensions,len(o.data.polygons))
b.ops.export_scene.fbx(filepath=str(D.parent.parent/'Assets/Models/Hand.fbx'),use_selection=True,axis_forward='-Z',axis_up='Y',bake_anim=False,add_leaf_bones=False)
scene.world=b.data.worlds.new('Studio')
scene.world.color=(.24,.26,.30)
scene.render.engine='CYCLES'
scene.cycles.samples=12
scene.cycles.use_denoising=True
scene.render.resolution_x=1280
scene.render.resolution_y=1000
scene.render.resolution_percentage=100
aim=V((0,.022,0))
def point(o):
    o.rotation_euler=(aim-o.location).to_track_quat('-Z','Y').to_euler()
for x,y,z,e in [(-.36,.16,.38,5),(.45,-.12,.22,2.5)]:
    b.ops.object.light_add(type='AREA',location=(x,y,z))
    a=b.context.object
    a.data.energy=e
    a.data.size=.33
    point(a)
b.ops.object.camera_add(location=(-.19,-.25,.60))
cam=b.context.object
scene.camera=cam
point(cam)
cam.data.type='ORTHO'
cam.data.ortho_scale=.36
cam.data.clip_start=.01
scene.render.filepath=str(D/'preview.png')
b.context.preferences.filepaths.save_version=0
image.pack()
b.ops.wm.save_as_mainfile(filepath=str(D/'Hand.blend'))
b.ops.render.render(write_still=True)




