# Blender 5.3 -b -P Art/Cat/walk.py
# Distances below in centimetres. Animate leg swing about local X plus Lift (flexion).
from pathlib import Path
from mathutils.geometry import interpolate_bezier
root=Path(__file__).resolve().parent
src=(root/'study.py').read_text()
exec(src[:src.index('\nfluff((')])
animate=True
exec(src[src.index('fluff((0,-12,35)'):src.index('b.context.view_layer.update()')])
head=objects[-1]
head.location=V((0,-.165,.257))
# Bake a nearly level gaze into both the mesh and expression targets.
tilt=Matrix.Rotation(.16,3,'X').to_4x4()
head.data.transform(tilt,shape_keys=True)
animate=False
random.seed(46)

# Long rounded back with a waist and lower sternum.
profile=[(-20.8,24,.4,.6),(-20,23,4,4),(-18,22,6.7,6.7),(-14,21,8.2,8.7),(-9,20.6,8.6,9.05),(-3,20,8.43,9.19),(4,20,8.36,8.75),(8,20.6,8.03,8.51),(13,21.83,8.28,8.11),(17.3,22.04,7.8,7.76),(20.6,22.67,5.3,5.74),(22.8,22.9,1.3,2.1),(23,22.8,.1,.1)]
def sample(rows,t):
    j=int(t)
    return [a+(t-j)*(d-a) for a,d in zip(rows[j],rows[j+1])]
loft([[(w*cos(a),y,z-h*sin(a)) for a in circle(36)] for y,z,w,h in profile],0)
for j in range(3250):
    y,z,w,h=sample(profile,r(1,len(profile)-1.01))
    a=r(0,2*pi)
    N=V((cos(a),.093,sin(a)))
    p=V((w*cos(a),y,z+h*sin(a)))
    D=V((N.x*.48+r(-.18,.18),r(.55,1.12),-.93))
    D-=N*(D.dot(N)*.94-.154)
    if N.z>.53:
        D.y+=.21
        D.z+=.09
    lock(p,N,D,r(3,6.8),r(.28,.94),coat())
# At grazing angles a second shorter layer follows the spine.
for j in range(806):
    y,z,w,h=sample(profile,r(1.9,10.68))
    a=r(.48,2.66)
    N=V((cos(a),.082,sin(a)))
    p=V(((w+.27)*cos(a),y,z+(h+.27)*sin(a)))
    D=V((r(-.15,.15)+N.x*.73,.9,r(.07,.285)))
    lock(p,N,D,r(2.23,4.94),r(.23,.78),coat())
fluff((0,-15,23),(9.48,8.76,8.2),1570,7.4,.96,'mane')
for j in range(830):
    # Bowing uncovers the top of the mane. Comb these locks back onto the shoulders.
    if j<280:
        a=r(-pi,0)
        z=r(.4,1)
        h=sqrt(1-z*z)
        N=V((cos(a)*h,sin(a)*h,z))
        p=V((9.48*N.x,-15+8.76*N.y,23+8.2*z))
        d=V((N.x*.85+r(-.21,.21),1,-.36))
        lock(p,N,d-N*d.dot(N),r(3.1,5.35),r(.32,.79),coat())
        continue
    a=r(-pi,0)
    z=r(-.75,.39)
    h=sqrt(1-z*z)
    N=V((cos(a)*h,sin(a)*h,z))
    p=V((0,-15,23))+N*9.29
    d=V((N.x*.94+r(-.21,.21),.31+N.y*.75,-1))
    lock(p,N,d-N*d.dot(N)*.65,r(4.1,8.05),r(.15,.48),coat())
finish('Body',(0,0,0))

# Positive Y runs from muzzle toward tail. High hocks and a flexible carpal joint.
fore=[(1.2,0,2.05,2.1),(3.4,0,2.34,2.61),(5.7,.32,2.15,2.26),(9,.48,2.17,2.16),(14,1.21,2.56,2.61),(17,1.77,3.08,3.19),(20,.12,3.83,4.38),(23,0,3.79,4.04),(25,0,2.57,3.02),(26,.08,.25,.25)]
hind=[(1,0,2,2.1),(3.25,.24,2.31,2.48),(6.65,1.94,2.41,2.48),(9.42,3.49,2.49,2.37),(11,2,2.55,2.69),(14,-.28,2.99,3.51),(16,-1.87,3.68,4.72),(20,-.73,4.52,6.18),(23,0,4.48,6.12),(25,.43,4.07,5.64),(27,.68,2.9,3.86),(28,.59,.11,.12)]
for front in (True,False):
    rows=fore if front else hind
    y=-13.53 if front else 14.48
    for side in (1,-1):
        name=('Front' if front else 'Rear')+('L' if side>0 else 'R')
        x=side*(4.86 if front else 5.08)
        loft([[(x+w*cos(a),y+dy+h*sin(a),z) for a in circle(22)] for z,dy,w,h in rows],0)
        ball((x,y-1.02,2.24),(2.96,3.98,2.23),0,20)
        ball((x,y-1.23,.29),(1.77,1.61,.29),nose,12)
        for k in range(4):
            toe=x+(k-1.5)*1.31
            reach=y-3.94+.45*abs(k-1.5)
            ball((toe,reach,1.49),(1.11,1.88,1.49),0,14)
            ball((toe,reach,.22),(.6,.78,.22),nose,10)
        for i in range(565 if front else 711):
            z,dy,w,h=sample(rows,r(1.07,len(rows)-1.03))
            a=r(0,2*pi)
            N=V((cos(a),sin(a),.03))
            p=V((x+w*N.x,y+dy+h*N.y,z))
            lock(p,N,(N.x*.24+r(-.12,.12),r(.12,.48)+N.y*.31,-1),r(1.13,2.33)+.13*z,r(.15,.34)+.011*z,coat())
        for j in range(88 if front else 215):
            z,dy,w,h=sample(rows,r(len(rows)-4.85,len(rows)-1.03))
            a=r(-1.19,1.45)
            N=V((side*cos(a),sin(a),.36))
            p=V((x+(w+.19)*N.x,y+dy+(h+.19)*N.y,z))
            lock(p,N,(side*.44,r(.25,.87),-.86),r(2.26,4.28),r(.33,.71),coat())
        for j in range(162):
            a=r(0,2*pi); z=r(.08,.99); h=sqrt(1-z*z)
            N=V((cos(a)*h,sin(a)*h,z))
            p=V((x+N.x*3.03,y-1.07+N.y*4.02,2.24+z*2.32))
            lock(p,N,(N.x,-1,-.52),r(.58,1.67),r(.14,.32),coat())
        pivot=(x,y,22.48 if front else 22.99)
        finish(name,pivot)
        leg=objects[-1]
        leg.shape_key_add(name='Basis')
        lift=leg.shape_key_add(name='Lift')
        lift.value=0
        for pt in lift.data:
            p=pt.co*100+V(pivot)
            z=p.z
            k=min(1,max(0,(19-z)/14))
            k=k*k*(3-2*k)
            bend=math.exp(-((z-(13 if front else 15))*.21)**2)
            offset=(2.55 if front else -2.51)*bend
            if not front:offset+=1.84*math.exp(-((z-8)*.31)**2)
            p.y+=offset+.94*k
            p.z+=4.19*k+.28*k*(p.y-y+1)
            p.x+=side*.77*k
            pt.co=(p-V(pivot))*.01

# Upright brush tail. Slight forward curl at the tip.
path=[]
for pts in [[(0,20.6,23.6),(.4,30,26),(2,30,37),(1.42,29.2,45)],[(1.42,29.2,45),(.84,28,55),(-1,21,61),(-4,15.8,54.3)]]:
    path.extend(interpolate_bezier(*map(V,pts),25)[:-1])
def radius(t):return (2.34+sin(pi*t)*1.04)*min(1,sqrt(10*(1-t)))
tube(path,[radius(i/47) for i in range(48)],0,22,1,(1,0,0))
for j in range(1700):
    i=random.randrange(46)
    D=(path[i+1]-path[i]).normalized()
    f=V((1,0,0)).cross(D).normalized()
    g=D.cross(f)
    a=r(0,pi*2)
    N=f*cos(a)+g*sin(a)
    p=path[i]+N*radius(i/47)
    length=r(2.37,5.41)*(1-.35*i/47)
    lock(p,N,D+N*r(.13,.33),length,r(.31,.78),coat())
finish('Tail',path[0])
b.context.view_layer.update()
tris=sum(len(o.data.loop_triangles) for o in objects)
print('Triangles',tris)
for o in objects:print(o.name,o.location,o.dimensions)
assert len(objects)==7 and tris<790000
assert min((o.matrix_world@v.co).z for o in objects for v in o.data.vertices)>-.0001
b.ops.export_scene.fbx(filepath=str(root/'Walk.fbx'),object_types={'MESH'},axis_forward='-Z',axis_up='Y',apply_scale_options='FBX_SCALE_UNITS',bake_anim=False,use_mesh_modifiers=False)
scene=b.context.scene
b.ops.mesh.primitive_plane_add(size=200)
b.context.object.data.materials.append(mats[mat("Studio",(.23,.194,.166))])
scene.world=b.data.worlds.new("Studio")
scene.world.color=(.48,.49,.54)
def aim(obj,target):
    obj.rotation_euler=(V(target)-obj.location).to_track_quat('-Z','Y').to_euler()
for pos,w,size,c in [((.68,-.76,1.23),23,.85,(1,.88,.74)),((-.55,.34,.86),38,.47,(.72,.83,1)),((.54,-1,.52),7,.75,(1,.93,.87))]:
    b.ops.object.light_add(type='AREA',location=pos)
    l=b.context.object
    aim(l,(0,0,.25))
    l.data.energy=w;l.data.size=size;l.data.color=c
b.ops.object.camera_add(location=(1.32,-.94,.58))
scene.camera=b.context.object
aim(scene.camera,(0,0,.274))
scene.camera.data.lens=66
scene.render.engine='CYCLES';scene.cycles.samples=4
scene.render.resolution_x=960
scene.render.resolution_y=818
scene.render.filepath=str(root/'walk.png')
b.ops.render.render(write_still=True)
for leg,angle,flex in zip(objects[2:6],(-11,11,16,-16),(.86,0,0,.42)):
    leg.rotation_euler.x=math.radians(angle)
    leg.data.shape_keys.key_blocks['Lift'].value=flex
    if not flex:
        leg.location.z-=min((leg.rotation_euler.to_matrix()@p.co).z+leg.location.z for p in leg.data.vertices)
scene.camera.location=(1.55,-.36,.37)
aim(scene.camera,(0,0,.277))
scene.render.filepath=str(root/'stride.png')
b.ops.render.render(write_still=True)

scene.camera.location=(.73,-1.04,1.24)
aim(scene.camera,(0,0,.19))
scene.render.filepath=str(root/'walkTop.png')
b.ops.render.render(write_still=True)
