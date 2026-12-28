# Original procedural model. Run Blender -b -P Art/Cat/cat.py from project root.
import bpy as b, random, math
from math import sin,cos,pi,sqrt
from mathutils import Vector as V, Matrix
from pathlib import Path
root=Path(__file__).resolve().parent
b.ops.wm.read_factory_settings(use_empty=True)
random.seed(827)
r=random.uniform
mats=[]
def mat(name,c,rough=.974):
    m=b.data.materials.new("Coon_"+name)
    m.use_nodes=True
    p=m.node_tree.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value=m.diffuse_color=(*c,1)
    p.inputs["Roughness"].default_value=rough
    if rough>.96:p.inputs["Specular IOR Level"].default_value=.134
    mats.append(m)
    return len(mats)-1
fur=mat("Onyx",(.017,.015,.016))
mat("Slate",(.023,.022,.024))
mat("Smoke",(.039,.034,.033))
mat("Sable",(.024,.018,.014))
dark=mat("Kohl",(.002,.0018,.002))
nose=mat("Nose",(.062,.035,.041),.42)
ear=mat("Ear",(.104,.058,.06))
gold=mat("Amber",(.45,.225,.054),.26)
honey=mat("Honey",(.72,.437,.104),.24)
olive=mat("Bronze",(.226,.096,.021),.29)
pupil=mat("Pupil",(.001,.002,.003),.12)
glint=mat("Catchlight",(.98,.99,1),.12)
silver=mat("Whisker",(.265,.25,.242))
verts=[]; faces=[]; colors=[]; objects=[]
def face(ids,m):
    faces.append(ids); colors.append(m)
def loft(rows,m,reverse=False):
    n=len(rows[0])
    k=len(verts)
    for j,row in enumerate(rows):
        verts.extend(row)
        if j:
            for i in range(n):
                a=k+i; d=k+(i+1)%n
                ids=(a,d,d+n,a+n)
                face(ids[::-1] if reverse else ids,m if isinstance(m,int) else m[j-1])
            k+=n
def circle(n):
    return [2*pi*i/n for i in range(n)]
def ball(c,s,m=0,n=20,tilt=0):
    rot=Matrix.Rotation(tilt,3,'Y')
    loft([[V(c)+rot@V((s[0]*cos(a)*sin(t),s[1]*sin(a)*sin(t),-s[2]*cos(t))) for a in circle(n)] for t in [pi*j/(n//2) for j in range(n//2+1)]],m)
def tube(points,radii,m,n=7,flat=1,normal=None):
    rows=[]
    for j,p in enumerate(points):
        tangent=(V(points[min(len(points)-1,j+1)])-V(points[max(0,j-1)])).normalized()
        axis=V(normal) if normal is not None else V((0,1,0)) if abs(tangent.y)<.92 else V((0,0,1))
        x=axis.cross(tangent).normalized()
        y=tangent.cross(x)
        rows.append([V(p)+(x*cos(a)+y*(flat*sin(a)))*radii[j] for a in circle(n)])
    loft(rows,m)
def coat():return random.choice((0,0,0,1,1,3,3,2))
def lock(p,normal,d,length,w,m):
    N=V(normal).normalized()
    D=V(d).normalized()*length
    p=V(p)
    side=N.cross(D).normalized()
    # Reduced cross section near the ends, separated flyaway hairs.
    for j in range(5):
        u=(j-2)*.41
        start=p+side*w*u-N*(.02+w*.08)
        delta=D*r(.72,1.14)+side*w*(u*.58+r(-.18,.18))
        lift=N*(r(.03,.105)*length)
        mid=start+delta*.48+lift
        end=start+delta+lift*.64-V((0,0,.027*length))
        width=w*r(.15,.39) if j<2 else w*r(.027,.122)
        k=len(verts)
        for anchor,scale in [(start,1),(mid,.72)]:
            a=side*(width*scale)
            b=N*(width*scale*.42)
            verts.extend([anchor-a-b,anchor+a-b,anchor+b])
        verts.append(end)
        tone=m if j<2 else coat()
        for t in range(3):
            x=k+t; y=k+(t+1)%3
            face((x,y,y+3,x+3),tone)
            face((x+3,y+3,k+6),tone)
def fluff(c,s,count,L,w,style='body'):
    ball(c,s,0,32)
    for i in range(count):
        a=r(0,2*pi); z=r(-.93,1)
        h=sqrt(1-z*z)
        n=V((cos(a)*h,sin(a)*h,z))
        p=V(c)+V([n[k]*s[k] for k in range(3)])
        N=V([n[k]/s[k] for k in range(3)]).normalized()
        if style=='face' and n.y<-.45 and abs(n.x)<.76:continue
        if style=='mane' and n.y<-.45 and z>.43: continue
        d=V((n.x*.46+r(-.22,.22),.32+n.y*.53+r(-.17,.17),-1))
        if style=='face': d=V((n.x,.54,-.47+r(-.32,.25)))
        d-=N*d.dot(N)*.75
        l=L*r(.48,1.18)
        if p.z<l+1:continue
        lock(p,N,d,l,w*r(.42,1.16),coat())
def finish(name,pivot):
    mesh=b.data.meshes.new(name)
    rot=Matrix.Rotation(math.radians(-10 if name=='Head' else 0),3,'X')
    mesh.from_pydata([rot@(V(v)-V(pivot))*.01 for v in verts],[],faces)
    mesh.validate()
    used=sorted(set(colors))
    for i in used:mesh.materials.append(mats[i])
    for f,m in zip(mesh.polygons,colors):
        f.material_index=used.index(m); f.use_smooth=True
    for v in mesh.vertices:
        v.co.z=max(v.co.z,-pivot[2]*.01)
    mesh.update()
    obj=b.data.objects.new(name,mesh)
    obj.location=V(pivot)*.01
    b.context.collection.objects.link(obj)
    objects.append(obj)
    verts.clear();faces.clear();colors.clear()
fluff((0,6,14),(10,15,13),1350,5,1.05)
fluff((0,-3,22),(8.6,10,12.8),480,5,1)
for s in (-1,1):
    fluff((s*8,4,9),(5.8,10,9),710,3.6,.68)
    ball((s*8.6,-4,2.3),(3.4,7,2.3))
    tube([(s*x,y,z) for x,y,z in [(4.5,-12,1),(4.6,-11,5),(5,-10.5,10),(5.3,-9,16),(5,-7,22)]],[2.35,2.48,2.87,3.4,3.8],0,22)
    ball((s*4.5,-13.3,2.3),(3.13,4,2.3))
    for k in range(4):
        ball((s*4.5+(k-1.5)*1.31,-16+.43*abs(k-1.5),1.55),(1.14,2.05,1.55),0,16)
    for i in range(305):
        a=r(0,2*pi); z=r(.16,.99); h=sqrt(1-z*z)
        N=V((cos(a)*h,sin(a)*h,z))
        pos=V((s*4.5+N.x*3.15,-13.3+N.y*4,2.3+z*2.32))
        lock(pos,N,(N.x,-1,-.38),r(.68,1.69),r(.12,.33),coat())
    for i in range(242):
        a=r(0,pi*2); z=r(5,17)
        N=V((cos(a),sin(a),0))
        lock(V((s*(4.5+.05*z),-12+.16*z,z))+N*(2.05+.079*z),N,(r(-.2,.2),-.18,-1),r(1.2,3),r(.22,.55),coat())
fluff((0,-7,26),(10.8,10.4,10.2),1250,7,1.17,'mane')
for j in range(2260):
    a=r(0,pi*2)
    z=r(-.74,.48)
    h=sqrt(1-z*z)
    N=V((cos(a)*h,sin(a)*h,z))
    p=V((0,-7,26))+N*10.75
    d=V((N.x*.55+r(-.12,.12),.27+N.y*.62+r(-.12,.12),-1))
    d-=N*d.dot(N)*.75
    lock(p,N,d,r(3,7.7),r(.085,.29),coat())
finish('Body',(0,0,0))
# Curled plume
from mathutils.geometry import interpolate_bezier
path=[]
for pts in [[(0,16,7),(6,28,2.8),(21,24,3.8),(22,5,4)],[(22,5,4),(23,-7,4),(19,-13,3.9),(12,-15,3.1)]]:
    path.extend(interpolate_bezier(*map(V,pts),26)[:-1])
def radius(t):return (2.7+1.25*sin(pi*t))*min(1,sqrt((1-t)*9))
tube(path,[radius(i/49) for i in range(50)],0,20,1,(0,0,1))
for i in range(1030):
    j=random.randrange(47); a=r(0,pi*2)
    D=(path[j+1]-path[j]).normalized()
    N=D.cross(V((0,0,1)))*cos(a)+V((0,0,sin(a)))
    if N.z<-.76:continue
    lock(path[j]+N*radius(j/49),N,D+N*r(.08,.26),r(2,5.4),r(.32,1),coat())
for i in range(830):
    j=random.randrange(44); a=r(0,pi*2)
    D=(path[j+1]-path[j]).normalized()
    N=D.cross(V((0,0,1)))*cos(a)+V((0,0,sin(a)))
    if N.z<-.72:continue
    lock(path[j]+N*radius(j/49),N,D+N*r(.08,.23),r(3,6.9),r(.12,.38),coat())
finish('Tail',path[0])
fluff((0,-12,35),(8.55,7.36,7.56),970,3.8,.68,'face')
ball((0,-18.5,31.05),(3.5,2.82,2.14))
loft([[(w*cos(a),y+d*sin(a),z) for a in circle(22)] for z,w,y,d in [(33,1.4,-19.8,1.85),(34.4,1.74,-20,1.94),(35.6,1.68,-18.96,1.79),(36.7,1.68,-18.4,1.53),(38.5,2.9,-17.75,1.33),(39.6,2.74,-16.47,.77)]],0)
for s in (-1,1):
    # Curved pinna, raised rim
    def pin(t,u,depth=0):
        return V((s*(5.65+2.89*t+u*(2.82+1.33*min(1,t*3))*(1-t)**.81),-12.6+1.62*t+u*2.06*(1-t)-u*u*2.32*(1-t)+depth,38.46+9.96*t-u*1.43*(1-t)))
    for depth in (0,):
        loft([[pin(j/16,i/8-1,depth*(1-j/16)) for i in range(17)]+[pin(j/16,i/8-1,depth*(1-j/16)+.27*(1-j/16)) for i in reversed(range(17))] for j in range(17)],0,s<0)
    for side in (-1,1):
        tube([pin(j/17,side,.59*(1-j/17)) for j in range(18)],[.84*(1-j/17) for j in range(18)],0,10)
    loft([[pin(j/16,i/8-1,(1-j/16)*(2.7-1.7*(i/8-1)**2)) for i in range(17)]+[pin(j/16,i/8-1,(1-j/16)*(2.78-1.7*(i/8-1)**2)) for i in reversed(range(17))] for j in range(17)],0,s<0)
    for i in range(2):
        pts=[pin(j/15,i*2-1,.05) for j in range(16)]
        tube(pts,[.69*(1-j/15)**.6*(.08 if j==0 else 1) for j in range(16)],1,12)
    loft([[pin(.09+j*.058,u/10,-.11) for u in range(-8,9)]+[pin(.09+j*.058,u/10,-.08) for u in reversed(range(-8,9))] for j in range(15)],ear,s<0)
    for j in range(204):
        t=r(.05,.84); u=random.choice((-1,1))*r(.59,1)
        lock(pin(t,u,-.57),(0,-1,.1),(-s*u*.87,-.44,r(.3,1)),r(.58,3.25)*(1-t*.65),r(.08,.29),coat())
    for j in range(34):
        lock(pin(.89,r(-1,1)),(0,-1,0),(s*r(.02,.46),r(-.36,.26),1),r(1.6,4.1),r(.04,.22),0)
    # Lids, amber iris
    def eye(a,t):
        x=cos(a)*1.742*t
        return V((s*(3.74+x),-19.45+x*.46+1.02*t*t,36.61+x*.092+sin(a)*1.28*t*(1-.132*abs(cos(a)))))
    loft([[eye(a,t) for a in circle(48)] for t in (1.23,1.07,.98,.86,.62,.42,.15,0)], [0,dark,olive,gold,honey,gold,gold],s<0)
    for a in circle(60):
        p=eye(a,.91); q=eye(a,r(.54,.82))
        tube([p+V((0,-.028,0)),q+V((0,-.055,0))],[.024,0],random.choice((honey,olive)),4)
    def cornea(x,z,depth):
        return V((s*3.74+x,-19.45+s*x*.46+1.02*((x/1.75)**2+(z/1.28)**2)-depth,36.61+s*x*.092+z))
    loft([[cornea(cos(a)*.85*t,sin(a)*1.153*t,.118) for a in circle(40)] for t in (1,.81,.62,.38,.19,0)],pupil)
    ball(cornea(-.284,.417,.173),(.165,.073,.15),glint,14)
    ball(cornea(.37,.057,.166),(.049,.052,.051),glint,10)
    tube([eye(a,1.12) for a in [j*pi/16 for j in range(17)]],[.132+.301*sin(j*pi/16) for j in range(17)],0,10)
    tube([eye(pi+a,1.105) for a in [j*pi/16 for j in range(17)]],[.08+.114*sin(j*pi/16) for j in range(17)],dark,10)
    for i in range(128):
        a=r(.19,pi-.42)
        lock(eye(a,1.2)+V((0,.07,.18)),(s*.45,-1,.15),(s*r(.25,1),.42,r(.35,1)),r(.6,2.1),r(.11,.31),coat())
    fluff((s*1.62,-20,32.92),(2.58,2.36,1.96),85,1.34,.21,'face')
    for j in range(13):
        x=r(1.44,3.45); z=r(32.35,33.92)
        y=-20-2.36*sqrt(1-((x-1.62)/2.58)**2-((z-32.92)/1.96)**2)
        ball((s*x,y,z),(.078,.08,.075),dark,8)
        end=r(10,16); bend=(-4.3+7.4*j/12+r(-.55,.55))
        tube([(s*(x+t*end),y+.15-3.2*sin(t*2.1)+t*t*3,z+t*bend+sin(t*pi)*.9) for t in [k/12 for k in range(13)]],[.031*(1-k/13) for k in range(13)],silver if j%3 else 1,5)
    for j in range(5):
        tube([(s*(3.6+t*(2+j*.82)),-18.46-1.2*sin(t*pi),38+t*(7-j*.65)) for t in [k/10 for k in range(11)]],[.033*(1-k/10) for k in range(11)],2,5)
    tube([(s*.02,-21.96,32.1),(s*.72,-21.89,31.66),(s*1.67,-21.68,31.54),(s*2.42,-21.37,31.62)],[.077,.094,.066,0],dark)
loft([[(w*cos(a),-22.01+d*sin(a),z) for a in circle(24)] for z,w,d in [(33.03,.16,.37),(33.42,.75,.85),(34.03,1.53,1.07),(34.47,1.35,.85),(34.65,0,0)]],nose)
for s in (-1,1):
    ball((s*.81,-22.89,33.94),(.395,.115,.17),dark,16,-s*.38)
tube([(0,-22.14,33.3),(0,-22.03,32.1)],[.061,.059],dark)
for s in (-1,1):
    for j in range(580):
        a=r(.05,1.63)
        z=r(-.78,.73)
        h=sqrt(1-z*z)
        x=sin(a)*h; y=-cos(a)*h
        pos=V((s*x*8.55,-12+y*7.36,35+7.56*z))
        if pos.z>34 and pos.z<38.14 and x<.72:continue
        if x<.29 and pos.z<36:continue
        N=V((s*x,y,z))
        direction=V((s*r(.28,.88),r(.05,.45),(.81 if pos.z>37 else -.53)+r(-.3,.25)))
        direction-=N*direction.dot(N)*.82
        lock(pos,N,direction,r(.87,2.8),r(.12,.43),coat())
    for j in range(300):
        x=s*r(.01,3.65)
        z=r(38,41.6)
        y=-12-7.36*sqrt(max(0,1-(x/8.55)**2-((z-35)/7.56)**2))
        pos=V((x,y-.14,z))
        N=V((x/8.55,(y+12)/7.36,(z-35)/7.56))
        lock(pos,N,(s*r(.08,.68),N.z*.93,.84),r(.55,1.95),r(.11,.27),coat())
    for j in range(241):
        t=r(.02,1)
        z=r(31.48,34.5)
        p=V((s*(1.62+t*2.58),-20-2.36*sqrt(max(0,1-t*t-((z-32.92)/1.96)**2)),z))
        lock(p,(s*t,-1,0),(s,t*.87,-.41),r(.49,1.65),r(.13,.29),coat())
    for j in range(622):
        z=r(34.55,39.74)
        x=r(.01,1.74+max(0,z-37)*.61)
        y=-22.17+min(1.99,(z-34.4)*.963)+max(0,z-36.56)*.415
        lock((s*x,y+x*x*(.217 if z<37 else .068),z),(s*x*.29,-1,.62),(s*x*.22,.87,1),r(.35,1.28),r(.11,.26),coat())
finish('Head',(0,-9,32))
b.context.view_layer.update()
for o in objects:
    print(o.name, o.dimensions, o.location,len(o.data.polygons))
    o.select_set(True)
points=[o.matrix_world@v.co for o in objects for v in o.data.vertices]
print("Bounds", [(min(p[i] for p in points),max(p[i] for p in points)) for i in range(3)])
assert abs(min(v.z for v in points))<.00001
tris=sum(len(o.data.loop_triangles) for o in objects)
print('Triangles',tris)
assert tris<650000
assert .44<objects[-1].location.z+max(v.co.z for v in objects[-1].data.vertices)<.57
b.ops.export_scene.fbx(filepath=str(root.parent.parent/'Assets/Models/Cat.fbx'),use_selection=True,axis_forward='-Z',axis_up='Y',apply_scale_options='FBX_SCALE_UNITS',bake_anim=False)
scene=b.context.scene
b.ops.mesh.primitive_plane_add(size=200)
floor=b.context.object
floor.data.materials.append(mats[mat("Studio",(.23,.194,.166))])
scene.world=b.data.worlds.new("Studio")
scene.world.color=(.48,.49,.54)
def aim(obj,target):
    obj.rotation_euler=(V(target)-obj.location).to_track_quat('-Z','Y').to_euler()
for pos,w,size,c in [((-.68,-.76,1.23),21,.85,(1,.88,.74)),((.55,.34,.86),32,.47,(.72,.83,1)),((.54,-1,.52),7,.75,(1,.93,.87))]:
    b.ops.object.light_add(type='AREA',location=pos)
    l=b.context.object
    aim(l,(0,0,.25))
    l.data.energy=w;l.data.size=size;l.data.color=c
b.ops.object.camera_add(location=(.42,-1.39,.55))
scene.camera=b.context.object
aim(scene.camera,(.033,-.035,.246))
scene.camera.data.lens=80
scene.render.engine='CYCLES';scene.cycles.samples=10
scene.render.resolution_x=scene.render.resolution_y=880
scene.render.filepath='//preview.png' 
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(root/'Cat.blend'))
b.ops.render.render(write_still=True)


scene.camera.location=(1.4,-.31,.49)
aim(scene.camera,(0,0,.24))
scene.render.filepath='//profile.png'
b.ops.render.render(write_still=True)
