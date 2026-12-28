# Blender 5.3 -b -P Art/Tank/build.py. Dimensions in cm relative to tank base.
import bpy as b, bmesh, random
from math import *
from mathutils import Vector as V
from pathlib import Path
root=Path(__file__).resolve().parent
b.ops.wm.read_factory_settings(use_empty=True)
random.seed(419)
r=random.uniform
pick=random.choice
scene=b.context.scene
origin=V((-2.25,-.02,.8))
mats={}; verts=[]; faces=[]; ids=[]; smooth=[]
def mat(tag,h,alpha=1):
    name='Aqua_'+tag+'_'+h
    m=b.data.materials.new(name)
    m.use_nodes=True
    c=tuple((int(h[i:i+2],16)/255)**2.2 for i in (0,2,4))+(1,)
    p=m.node_tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value=m.diffuse_color=c
    p.inputs['Alpha'].default_value=alpha
    p.inputs['Roughness'].default_value=.12 if alpha<1 else .65
    if tag=='Glow':
        p.inputs['Emission Color'].default_value=c
        p.inputs['Emission Strength'].default_value=5
    mats[tag]=m
    return tag
def mesh(m,v,f,sm=False):
    k=len(verts)
    verts.extend(v)
    for row in f:
        faces.append(tuple(i+k for i in row))
        ids.append(m);smooth.append(sm)
def finish(name,pos=(0,0,0)):
    geo=b.data.meshes.new(name)
    geo.from_pydata([V(v)*.01 for v in verts],[],faces)
    tags=list(dict.fromkeys(ids))
    for tag in tags:geo.materials.append(mats[tag])
    for p,i,sm in zip(geo.polygons,ids,smooth):
        p.material_index=tags.index(i); p.use_smooth=sm
    geo.update()
    o=b.data.objects.new(name,geo)
    o.location=origin+V(pos)*.01
    b.context.collection.objects.link(o)
    verts.clear(); faces.clear(); ids.clear(); smooth.clear()
    return o
def box(m,c,size,bevel=.0):
    bm=bmesh.new()
    bmesh.ops.create_cube(bm,size=1)
    for p in bm.verts:p.co=V(c)+V([p.co[i]*size[i] for i in range(3)])
    if bevel:bmesh.ops.bevel(bm,geom=list(bm.edges),offset=bevel,segments=3,affect='EDGES')
    bm.verts.index_update()
    mesh(m,[p.co.copy() for p in bm.verts],[[v.index for v in f.verts] for f in bm.faces])
    bm.free()
def rings(m,rows,sm=True):
    n=len(rows[0])
    mesh(m,[v for row in rows for v in row],[(i+j,i+(j+1)%n,i+(j+1)%n+n,i+j+n) for i in range(0,(len(rows)-1)*n,n) for j in range(n)],sm)
def tube(m,a,d,w,t,n=8):
    q=(V(d)-V(a)).to_track_quat('Z','Y')
    rings(m,[[V(p)+q@V((cos(j*tau/n)*u,sin(j*tau/n)*u,0)) for j in range(n)] for p,u in [(a,w),(d,t)]])
def pebble(m,c,size,n=7,rough=.16):
    rows=[]
    for a in (-1.55,-.72,.25,.93,1.55):
        rows.append([V(c)+V((cos(t)*cos(a)*size[0],sin(t)*cos(a)*size[1],sin(a)*size[2]))*r(1-rough,1+rough) for t in [tau*j/n for j in range(n)]])
    rings(m,rows,rough<.1)
wood=mat('Walnut','77492E');oak=mat('Oak','A3744C'); grain=mat('Vein','94623D')
black=mat('Graphite','18212A');brass=mat('Brass','D6AC70')
box(black,(0,0,-77),(35,62,6),.35)
box(wood,(-1,0,-38.7),(39,67,71),.45)
box(oak,(0,0,-1.5),(42,68,3),.32)
for s in [-1,1]:
    box(oak,(19.6,s*16.7,-38.65),(2.1,32.96,70.25),.31)
    box(brass,(21,s*2.6,-12.8),(.93,.6,9),.23)
    for j in range(85):
        y=r(.6,32.8)*s; z=r(-73.4,-12)
        tube(grain,(20.66,y,z),(20.66,y+r(-.065,.065),min(-4,z+r(3,45))),r(.007,.048),.005,4)
box(black,(0,0,.33),(41.99,67.99,.66),.21)
finish('Cabinet')
glass=mat('Glass','B3EBF6',.067);water=mat('Water','50BCD8',.24); edge=mat('Edge','81AAA9')
box(mat('Depth','103036'),(-20.8,0,21),(.31,67.8,41.3),.08)
for s in [-1,1]:
    box(edge,(0,s*33.77,41.75),(41.96,.46,.3),.11)
    box(edge,(20.74,s*33.77,21.13),(.36,.37,41.36),.1)
box(edge,(20.75,0,41.75),(.48,67.92,.3),.09)
glow=mat('Glow','C8F6FF')
for s in [-1,1]:
    box(black,(-19,s*25,45.5),(1.1,1.6,10),.17)
    box(black,(-10,s*25,50),(18,1.6,1.1),.2)
box(black,(0,0,50),(8,59,1.8),.48)
box(glow,(0,0,49.05),(7,58,.47),.19)
finish('Luminaire')
mesh(glass,[(21,-34,.64),(21,34,.64),(21,34,41.7),(21,-34,41.7),(-21,-34,.64),(-21,34,.64),(-21,34,41.7),(-21,-34,41.7)],[(0,1,2,3),(4,0,3,7),(1,5,6,2)])
finish('FrontGlass')
def level(x,y):
    d=hypot(x+6,y-10)
    return 40+.052*sin(.54*x+.28*y)+.036*cos(.72*y-.26*x)+.164*sin(2.43*d)*exp(-.11*d)
def surface(x,y,dz=0):
    return (x,y,level(x,y)+dz)
nx,ny=65,105
mesh(water,[surface(-20.63+41.54*i/(nx-1),-33.87+67.74*j/(ny-1)) for i in range(nx) for j in range(ny)],
     [(k,k+ny,k+ny+1,k+1) for k in range(ny*(nx-1)) if k%ny!=ny-1],True)
mats[water].node_tree.nodes.get('Principled BSDF').inputs['Roughness'].default_value=.068
finish('WaterSurface')
lip=mat('Meniscus','79BBC7')
shine=mat('Glint','CAE8E6')
def reflection(path,width,m):
    for i in range(len(path)-1):
        radius=lambda j:width*(.13+.87*sin(pi*j/(len(path)-1)))
        tube(m,path[i],path[i+1],radius(i),radius(i+1),6)
for s in (-1,1):
    for j in range(64):
        x=-20.63+j*41.54/64
        tube(lip,surface(x,s*33.86),surface(x+41.54/64,s*33.86),.081,.081,6)
for j in range(104):
    y=-33.87+j*67.74/104
    tube(lip,surface(20.91,y),surface(20.91,y+67.74/104),.114,.114,7)
for y,w in [(-30,4),(-22,7),(-5,2.1),(1,8),(13,3.5),(25,5)]:
    reflection([surface(20.95,y+w*i/16,.098) for i in range(17)],.037,shine)
for j in range(10):
    radius=1.15+2.58*(j//2)
    start=(j%2)*pi+.71*j
    reflection([surface(-6+radius*cos(start+i*.062),10+radius*sin(start+i*.062),.066) for i in range(21)],.036,shine)
finish('Reflections')
sand=[mat('Sand'+str(i),h) for i,h in enumerate(('BBAC8D','DCD2B9','948A75','897861'))]
stones=[mat('Slate'+str(i),h) for i,h in enumerate(('343C3B','47554E','636A5F'))]
box(sand[2],(0,0,2.25),(41.44,67.7,3.36),.19)
for i in range(1280):
    x=r(-19.3,19.5);y=r(-32.8,32.8);u=r(.14,.78)
    pebble(pick(sand+stones[:1]),(x,y,3.92),(u,u*.88,u*.65),5)
for x,y,w,h in [(0,-18,9,16),(-10,-8,6,11),(7,-10,5,6),(-6,23,8,14),(6,22,6,7),(10,16,3,5)]:
    for j in range(7):
        u=w if not j else r(.19,.58)*w
        pebble(pick(stones),(x+r(-1,1)*(w-u),y+r(-1,1)*(w-u),4),(u*.87,u,h*u/w),9,.24)
finish('Riverbed')
bark=mat('Bogwood','4C3326')
def branch(a,v,w,depth):
    for j in range(4):
        d=V(a)+V(v)+V((r(-.55,.55),r(-.68,.68),r(-.72,.72)))
        d.x=max(-17,min(17,d.x));d.y=max(-31,min(31,d.y));d.z=min(d.z,37)
        tube(bark,a,d,w,w*.74)
        if depth and j in (1,3):
            branch(d,(r(-1,1),r(-1.9,1.9),r(.41,1.83)),w*.51,depth-1)
        a=d; w*=.77
branch((0,-19,12),(-1.5,5,4),3.25,2)
branch((-1,-16,14),(-.7,-2,4.87),2.18,2)
branch((-6,21,12),(-.55,-3.7,2.54),2.1,2)
finish('Roots')
leaves=[mat('Leaf'+str(i),h) for i,h in enumerate(('175938','459544','7EAF35','2D7844','9ABC40','759245','B55438'))]
def leaf(a,d,w,m):
    N=V((-d.y,d.x,0)).normalized()
    rows=[]
    for t in (0,.23,.55,.79,1):
        p=V(a)+V((d.x*t*t,d.y*t*t,d.z*sin(t*1.53)))
        u=w*(.022+sin(pi*t)**.79)
        rows.append([p+N*u,p+V((0,0,.24*u)),p-N*u,p-V((0,0,.061*u))])
    rings(m,rows,False)
for i in range(100):
    x=r(-17.4,-10);y=r(-28,28)
    h=r(9,33)
    m=pick(leaves[:5])
    for j in range(6):
        leaf((x,y,3.9),V((r(-2,8),r(-4,4),h*r(.5,1))),r(.32,1.16),m)
for X,Y,Z,H,count in [(1,-18,16,4,58),(-6,22,14,5,38),(11,-23,4,6,60),(12,22,4,4,65),(-3,25.7,4,12,14),(7,-8,4,2,37)]:
    for j in range(count):
        x=X+r(-4.4,4.4);y=Y+r(-5,5)
        m=pick(leaves[:6]) if H<10 else leaves[6]
        for k in range(7):
            a=k*tau/7
            leaf((x,y,Z-.8),V((cos(a)*2.63,sin(a)*2.63,H*r(.58,1.36))),r(.22,.67),m)
finish('Garden')
bubble=mat('Pearl','B0DEE2')
for i in range(47):
    z=r(6,39.5);u=r(.045,.185)
    pebble(bubble,(-6+r(-.72,.72),10+sin(z*.57)*.52+r(-1,1),z),(u,u,u),6,0)
finish('Bubbles')
from runpy import run_path
swim=run_path(str(root.parent/'Tank/swim.py'))['swim']
blue=mat('Neon','13DEFF');red=mat('Coral','F42C36');silver=mat('Silver','D8E4D7');fin=mat('Fin','769BBA')
for i,p in enumerate([(10,-24,26),(12,-17,23),(9,-13,28),(13,-9,20),(11,-4,25),(13,2,28),(10,7,21),(12,12,25),(9,19,29),(11,23,24),(9,26,21)]):
    u=r(.84,1.1)
    profile=[(-2.12,.125),(-1.58,.28),(-.48,.68),(.44,.78),(1.51,.57),(2.19,.12),(2.21,.002)]
    for s in (-1,1):
        for j in range(len(profile)-1):
            for low,high,m in [(-1,-.53,red if j<3 else silver),(-.53,-.04,red if j<3 else silver),(-.04,.42,blue),(.42,.82,fin),(.82,1,black)]:
                mesh(m,[(s*.52*u*w*sqrt(1-t*t),y*u,w*t*u) for y,w in profile[j:j+2] for t in (low,high)],[(0,2,3,1) if s==1 else (1,3,2,0)],True)
        for k,m in [(1,brass),(.73,black)]:
            pebble(m,(s*u*(.28+.06*(1-k)),1.43*u,.13*u),(.073,.18*k,.18*k),10,0)
    for m,pts in [(red,[(-1.85,0),(-3.14,.84),(-2.76,0),(-3.14,-.84)]),(fin,[(.45,.64),(-.64,1.31),(-1,.49)]),(fin,[(.05,-.5),(-.83,-1.03),(-1.13,-.39)])]:
        mesh(m,[(0,y*u,z*u) for y,z in pts],[list(range(len(pts))),list(reversed(range(len(pts))))])
    for s in (-1,1):
        mesh(fin,[(.29*s*u,.85*u,0),(.83*s*u,-.34*u,-.44*u),(.31*s*u,-.27*u,0)],[(0,1,2),(2,1,0)])
    swim(finish('Fish%02d'%(i+1),p),.0535*u,.0042*u)
b.context.view_layer.update()
points=[o.matrix_world@V(p) for o in scene.objects for p in o.bound_box]
print('bounds',[(min(p[i] for p in points),max(p[i] for p in points)) for i in range(3)])
assert all(-2.48<=p.x<=-2.02 and -.37<=p.y<=.33 and p.z>=-.0001 for p in points)
b.ops.export_scene.fbx(filepath=str(root/'Tank.fbx'),object_types={'MESH'},axis_forward='-Z',axis_up='Y',bake_anim=False,add_leaf_bones=False)
box(oak,(-26,0,0),(1,600,600))
box(wood,(0,0,-80.5),(600,600,1))
finish('Preview')
def aim(o,z):
    o.rotation_euler=(origin+V((0,0,z))-o.location).to_track_quat('-Z','Y').to_euler()
for pos,size,w in [((0,0,.478),.36,4.4),((1,-.61,1.53),1.5,42),((.73,.48,.39),.65,7)]:
    b.ops.object.light_add(type='AREA',location=origin+V(pos))
    l=b.context.object
    aim(l,-.1);l.data.energy=w;l.data.size=size
scene.world=b.data.worlds.new('Studio')
scene.world.color=(.45,.45,.45)
b.ops.object.camera_add(location=origin+V((1.58,.79,.334)))
scene.camera=b.context.object
aim(scene.camera,-.128)
scene.camera.data.lens=40
scene.render.engine='CYCLES'
scene.cycles.samples=6
scene.render.resolution_x=760
scene.render.resolution_y=1100
scene.render.filepath=str(root/'preview.png')
b.ops.render.render(write_still=True)
scene.camera.location=origin+V((.98,.19,.388))
aim(scene.camera,.23)
scene.render.resolution_x=1000
scene.render.resolution_y=690
scene.render.filepath=str(root/'detail.png')
b.ops.render.render(write_still=True)

