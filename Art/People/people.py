# Blender 5.3 -b -P Art/People/people.py
import bpy as b, math, random, shutil
from pathlib import Path
from mathutils import Vector as V
from math import pi,cos,sin,sqrt,exp
root=Path(__file__).resolve().parent
b.ops.wm.read_factory_settings(use_empty=True)
verts=[];faces=[];colors=[];mats={}
def material(n,h,rough=.75):
    m=b.data.materials.new('People_'+n+'_'+h)
    m.use_nodes=True
    p=m.node_tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value=m.diffuse_color=tuple((int(h[i:i+2],16)/255)**2.2 for i in (0,2,4))+(1,)
    p.inputs['Roughness'].default_value=rough
    return m
ink=material('Ink','1B181D')
hair=material('Hair','201B1D',.72)
shine=material('Satin','372E2B',.69)
gold=material('Brass','D6A862',.35)
white=material('Linen','F4EBDB')
dark=material('Pupil','110F12')
brown=material('Iris','58352C',.3)
sole=material('Rubber','C6B59D')
def surface(rows,m,loop=True,flip=False):
    n=len(rows[0]);k=len(verts)
    for row in rows:
        verts.extend(row)
    for j in range(len(rows)-1):
        for i in range(n if loop else n-1):
            a=k+i;c=k+(i+1)%n
            f=(a,c,c+n,a+n)
            faces.append(f[::-1] if flip else f);colors.append(m)
        k+=n
def angles(n):
    return [2*pi*i/n for i in range(n)]
def shape(m,profile,n=28,wrinkle=0):
    rows=[]
    if wrinkle:
        # Sample densely around the diagonal compression folds at the joints.
        profile=[tuple(a+(c-a)*i/steps for a,c in zip(lo,hi)) for lo,hi in zip(profile,profile[1:]) for steps in [max(1,round((hi[0]-lo[0])/1.23))] for i in range(steps)]+[profile[-1]]
    for z,x,y,w,d in profile:
        def point(a):
            q=wrinkle*(sin(7*a+.09*z)+.52*sin(13*a-.17*z))
            if wrinkle:
                if m==pants:
                    u=z+2.2*cos(a)+1.6*sin(2*a)
                    q+=.47*sin(u*1.73)*(exp(-((z-13)/5)**2)+exp(-((z-51)/6)**2))
                elif x:
                    u=z+2.6*cos(a)+1.3*sin(2*a)
                    q+=.52*sin(u*1.69)*(exp(-((z-91)/6)**2)+exp(-((z-111)/6)**2))
                else:
                    u=z+4.4*cos(a)+2.5*sin(3*a)
                    q+=.62*sin(u*1.3)*exp(-((z-101)/8)**2)+.35*sin(.64*u+5*a)*exp(-((z-126)/12)**2)
                    q*=min(1,abs(cos(a))*4)
                    if girl:q+=1.27*exp(-((z-127)/5.84)**2)*max(0,-sin(a))**2
            return (x+(w+q)*cos(a),y+(d+q)*sin(a),z+q*.84)
        rows.append([point(a) for a in angles(n)])
    surface(rows,m)
def ball(m,x,y,z,w,d,h,n=16):
    shape(m,[(z-h*cos(t),x,y,w*sin(t),d*sin(t)) for t in [pi*j/(n//2) for j in range(n//2+1)]],n)
def line(m,pts,r,n=8,flat=1,axis=(0,1,0)):
    rows=[];pts=list(map(V,pts))
    for i,p in enumerate(pts):
        t=(pts[min(i+1,len(pts)-1)]-pts[max(0,i-1)]).normalized()
        u=V(axis).cross(t).normalized()
        if not u.length:u=V((1,0,0)).cross(t).normalized()
        v=t.cross(u)
        radius=r[i] if isinstance(r,list) else r
        rows.append([p+radius*(u*cos(a)+v*flat*sin(a)) for a in angles(n)])
    surface(rows,m)
def part(name,origin,parent=None):
    mesh=b.data.meshes.new(name)
    mesh.from_pydata([(V(p)-V(origin))*scale for p in verts],[],faces)
    ms=list(dict.fromkeys(colors))
    for m in ms:mesh.materials.append(m)
    for f,m in zip(mesh.polygons,colors):
        f.material_index=ms.index(m);f.use_smooth=True
    mesh.update()
    o=b.data.objects.new(name,mesh)
    b.context.collection.objects.link(o);o.select_set(True)
    o.parent=parent
    o.location=V(origin)*scale-(parent.location if parent else V())
    verts.clear();faces.clear();colors.clear()
    return o
def bez(pts,t):
    a,b1,c,d=map(V,pts)
    return (1-t)**3*a+3*t*(1-t)**2*b1+3*t*t*(1-t)*c+t**3*d
def face():
    blink=[]
    # Head cross sections, chin to crown. Sculpt relief continuously across the cheeks.
    profile=[(150,-5,.3,.3),(150.5,-4,2.55,3.05),(152,-2.25,4.6,5.42),(154,-.8,5.78,7.1),(156,.05,6.56,7.94),(159,.3,7.21,8.46),(162,.43,7.3,8.64),(165,.57,7.38,8.88),(168,.83,7.02,8.56),(171,.97,5.32,6.62),(172.6,1,.4,.6)]
    def ring(z):
        j=next(i for i in range(len(profile)-1) if profile[i+1][0]>=z)
        t=(z-profile[j][0])/(profile[j+1][0]-profile[j][0])
        y,w,d=[a+t*(d-a) for a,d in zip(profile[j][1:],profile[j+1][1:])]
        return y,w+(0 if girl else .27)*exp(-((z-154)/3.4)**2),d
    def relief(x,z):
        x=abs(x)
        def g(a,h,w,d):return exp(-((x-a)/w)**2-((z-h)/d)**2)
        return (.63*g(3.1,160.3,2.2,1.37)-.49*g(4,158,2.65,1.44)
                -.52*g(3,162.2,2.9,.73)-.52*g(0,154.4,3,1.56)
                -1.14*g(0,158.8,.96,2.92)-1.72*g(0,156.98,1.02,.86)
                -.94*g(1.04,156.71,.72,.55)-.63*g(0,151.8,2,.96)
                +.15*g(2.54,154.6,.54,.59)+.18*g(0,153.11,1.59,.33)
                -.26*g(3.25,159.29,1.63,.46)+.12*g(5.24,155.6,1.71,1.43))
    def front(x,z):
        y,w,d=ring(z)
        return y-d*sqrt(max(0,1-(x/w)**2))+relief(x,z)
    rows=[]
    for j in range(123):
        z=150+j*22.6/122
        y,w,d=ring(z)
        rows.append([(w*cos(a),y+d*sin(a)+(relief(w*cos(a),z) if sin(a)<0 else 0),z) for a in angles(144)])
    surface(rows,skin)
    for s in (-1,1):
        ball(skin,s*7.22,.12,158.72,1.04,1.34,2.19)
        ball(lip,s*7.75,-.84,158.86,.48,.46,1.29)
        if girl:ball(gold,s*7.55,-.86,157.21,.35,.35,.36)
        ball(mouth,s*.84,front(.84,156.41)-.02,156.41,.32,.12,.129)
        first=len(verts)
        def eye(t,v):
            x=s*(3.07+t*1.56)
            z=160.15+.19*t+((.68 if girl else .54) if v>=0 else .42)*v*max(0,1-t*t)**.79
            return V((x,front(x,z)-.036-.43*(1-t*t)*(1-v*v),z))
        ts=[i/15-1 for i in range(31)]
        surface([[eye(t,v/8) for t in ts] for v in range(-8,9)],white,False,s<0)
        for rad,m,dy in [(.68,ink,.028),(.59,brown,.047),(.41,dark,.065)]:
            rr=[]
            for j in range(9):
                row=[]
                for a in angles(28):
                    t=rad*cos(a)*j/8/1.56-.037
                    u=.07+rad*sin(a)*j/8
                    v=max(-1,min(1,u/(((.68 if girl else .54) if u>0 else .42)*(1-t*t)**.79)))
                    row.append(eye(t,v)-V((0,dy,0)))
                rr.append(row)
            surface(rr,m,True,s>0)
        ball(white,*tuple(eye(-s*.116,.36)-V((0,.085,0))),.108,.079,.106,10)
        line(lid,[eye(t,-1) for t in ts],.047)
        lash=len(verts)
        line(ink,[eye(t,1) for t in ts],[.035+(.103 if girl else .069)*(1-t*t) for t in ts])
        for i in range(first,len(verts)):
            x,y,z=verts[i]
            t=(s*x-3.07)/1.56
            h=160.15+.19*t-.29*(1-t*t)
            blink.append((i,(x,front(x,h)+(.12 if i<lash else -.087),h+.11*(z-h))))
        for h,m,r in [(.94,lid,.041),(1.91,hair,.32 if not girl else .227)]:
            pts=[]
            for t in ts:
                x=s*(3.29+t*(1.68 if h<1 else 2.15))
                z=159.94+h+.36*(1-t*t)+.19*t-.39*max(0,t-.42)
                pts.append((x,front(x,z)-.066,z))
            line(m,pts,[r*max(.02,1-t*t)**.57 for t in ts],10,.47)
            if h>1:
                for i in range(27):
                    p=V(pts[i+1])
                    line(hair,[p+V((0,-.06,-.22)),p+V((s*.18,-.14,.08)),p+V((s*.54,-.11,.26-.23*i/26))],[.023,.049,.005],4)
    ts=[i/21-1 for i in range(43)]
    def smile(t,v):
        x=2.51*t
        z=154.09+.47*t*t+.076*t+v*(1-t*t)*(.32+.14*sin(abs(t)*7) if v>0 else .49)
        return (x,front(x,z)-.085-.29*(1-t*t)*(1-.79*v*v),z)
    surface([[smile(t,j/6) for t in ts] for j in range(-6,7)],lip,False)
    line(mouth,[smile(t,0) for t in ts],[.032+.046*(1-t*t) for t in ts])
    # Crown, parting and swept tapered locks.
    rows=[]
    for j in range(24):
        row=[]
        for a in angles(72):
            t=(1.96+.7*sin(a))*(1-j/24)
            row.append((8.09*cos(a)*sin(t),.58+9.84*sin(a)*sin(t),162.54+10.91*cos(t)))
        rows.append(row)
    surface(rows,hair)
    def lock(pts,axis,radius):
        ts=[j/12 for j in range(13)]
        path=[bez(pts,t) for t in ts]
        out=V(axis).normalized()
        for j,t in enumerate(ts):
            path[j]+=out*(sin(t*pi)*.23*sin(11*t+.81*i))
        line(hair,path,[radius*(1-t**3)+.01 for t in ts],6,.68,axis)
        # Break the silhouette with fine, individually tapered guard strands.
        a=random.uniform(.76,1.34)
        line(shine if i%3==0 else ink,[p+out*(a*radius*(.76-.48*t*t)+.17*sin(8*t+i)) for p,t in zip(path,ts)],[.062*(1-t)+.006 for t in ts],3,1,axis)
    for i in range(110):
        a=-.62+i/109*(pi+1.24)
        q=random.uniform(-.37,.37)
        h=(143 if girl else 154)+random.uniform(-1.6,1.32)+(3 if girl else 9)*max(0,-sin(a))
        w=(9.8 if girl else 7.4)+.47*sin(a*12)
        pts=[(4*cos(a),.5+5*sin(a),171.56),(10*cos(a),.83+12.41*sin(a),168),(w*cos(a)*1.23,1+11*sin(a),h+3.2),(w*cos(a)+q,2+9*sin(a),h)]
        lock(pts,(cos(a),sin(a),0),.96+q*.68)
    for s in (-1,1):
        for i in range(46):
            t=i/45
            q=random.uniform(-.26,.26)
            if girl:
                pts=[(-1.84,.8-7*t,172.86-t*3.1),(s*7,-5.9-4*t,173.4-t*4),(s*(10.53+q),-3.7-t*5,161),(s*(8.2+1.3*sin(8*t)),.88-t*8,144+11*t+q*4)]
            else:
                pts=[(2.51,.88-6.8*t,172.86-t*2.4),(s*5.4,-7.4-3*t,175.19+q-4*t),(s*(10-6*t+q),-4-7.3*t,168-3*t),(s*(7.3-4*t*t+q),-1-8.7*t,157+5*t+3*abs(s+1)*t+q*4)]
            lock(pts,(s*.43,-1,.26),.66+q)
    # Follow the scalp from the hairline to the crown, lifting locks into the side part.
    for i in range(126):
        a=-pi+.024*i
        phi=1.96+.7*sin(a)+random.uniform(-.1,.052)
        phase=random.uniform(-.18,.18)
        ts=[j/11 for j in range(12)]
        path=[]
        for t in ts:
            h=phi*(1-t)+t*.34
            u=a+phase*sin(pi*t)+(.29 if girl else -.49)*sin(pi*t)
            p=V((8.14*cos(u)*sin(h),.58+9.94*sin(u)*sin(h),162.54+10.95*cos(h)))
            p.z+=.34*sin(pi*t)
            path.append(p)
        line(shine if i%7==0 else hair,path,[.026+.21*sin(t*pi)**.45 for t in ts],4,.74)
    head=part('Head',(0,0,151))
    head.shape_key_add(name='Basis')
    key=head.shape_key_add(name='Blink')
    for i,p in blink:key.data[i].co=(V(p)-V((0,0,151)))*scale
    key.value=0
def body():
    shape(skin,[(135,0,0,6,5),(144,0,.5,5.72,5.74),(148,0,.9,4.38,4.9),(152,0,1,4.22,5.18),(157,0,1,5.3,5.7)])
    ball(pants,0,.35,90,17.8,11.2,9.58,32)
    w=16 if girl else 19
    profiles=[(86,18.41,12.69),(86.6,19.11,13.1),(90,19.36,13.09),(95,18.76,11.93),(96,19.21,12.06),(99,18.3,11.84),(106,16.65,10.8),(116,16.56,11.03),(126,w+.55,12.87),(132,w+.82,13.03),(139,w+1.44,10.83),(142,w+.18,9.77),(144,15.5,8.58),(146,8,6.8),(146.7,5.23,5.69)]
    profiles=[(z,x-(2.36 if girl else .87)*exp(-((z-109)/10)**2),d) for z,x,d in profiles[:10]]+[(136,w+1.5,11.96),(139,w+.88,11.21),(141,w-.42,10.34),(143,w-3,9.17),(145,10,7.83),(146.7,5.29,5.79)]
    shape(fabric,[(z,0,0,x,d) for z,x,d in profiles],56,.24)
    shape(trim,[(145.2,0,.05,6.72,6.59),(147.54,0,.05,6.35,6.06),(147.72,0,.05,6.21,5.97),(147.06,0,.49,4.26,4.35)],36)
    if girl:
        line(gold,[(6*cos(a),-4.07*sin(a)-6.97,146-6*sin(a)) for a in [i*pi/24 for i in range(25)]],.094)
        ball(gold,0,-11.14,139.74,.62,.23,.9)
    else:
        line(trim,[(0,-d-.16,z) for z,x,d in profiles],1.31,12,.26)
        for z in range(90,143,8):
            j=next(i for i,p in enumerate(profiles) if p[0]>z)
            z0,_,d=profiles[j-1];z1,_,d1=profiles[j]
            ball(white,0,-d-(d1-d)*(z-z0)/(z1-z0)-.59,z,.47,.18,.47)
        for s in (-1,1):
            surface([[(s*1,-7,147),(s*8,-5.5,146)],[(s*5,-10.68,141),(s*10,-8.85,142.6)]],trim,False,s>0)
        line(trim,[(x,-13*sqrt(1-(x/20)**2)-.32,130) for x in range(5,15)],.41)
    part('Body',(0,0,0))
    for s,side in [(1,'L'),(-1,'R')]:
        def limb(m,rows,q=.09):
            shape(m,[(z,s*x,y,w,d) for z,x,y,w,d in rows],32,q)
        x=w+5
        limb(fabric,[(104,x,0,.4,.5),(106,x,0,4.8,5),(110,x,0,5.81,6.12),(112,x,0,6.32,6.49),(114,x,0,5.81,6.03),(121,x-.54,0,6.12,6.48),(132,w+2.44,0,6.67,7.52),(136,w+1.7,0,6.45,7.31),(139,w+.58,0,6.35,7.14),(141,w-.39,0,5.38,6.21),(142.6,w-1.49,0,4.38,5.08),(143.43,w-2.19,0,2.46,3.56),(143.92,w-3.18,0,.16,.15)])
        arm=part('Arm'+side,(s*w,0,141))
        limb(fabric,[(84,x+1,-4,4.63,4.84),(87,x+1,-3.57,5.58,5.47),(88,x+.83,-3.61,4.94,5.45),(92,x+1,-3,5.54,5.78),(101,x+.15,-1.6,5.91,6.38),(106,x,-.39,6.09,6.25),(110,x,0,5.69,5.86),(113,x,0,4.55,4.61),(115,x,0,.42,.4)])
        limb(trim,[(81,x+1,-4.35,3.81,4.48),(81.37,x+1,-4.35,4.13,4.55),(85,x+1,-4,4.79,5.1),(85.5,x+1,-4,4.61,4.9)],0)
        x+=1
        limb(skin,[(69,x,-5,.82,2.57),(70,x,-5,1.43,3.64),(75,x,-5,1.94,4.13),(80,x,-4.5,2.51,3.56),(86,x,-4,3,3.59)],0)
        for i,L in enumerate((6.54,7.53,6.96,5.4)):
            y=-7.66+1.78*i
            pts=[(s*x,y,72),(s*(x+.14),y,69),(s*(x-.47),y+.07,69-.52*L),(s*(x-1.78),y+.15,69-L)]
            line(skin,pts,[.94,.86,.78,.64],10)
            ball(skin,*pts[-1],.66,.64,.65,10)
        line(skin,[(s*x,-7.24,77),(s*(x-1),-9.29,74.12),(s*(x-2.25),-9.64,70.84)],[1.45,1.23,.86],10)
        ball(skin,s*(x-2.25),-9.64,70.84,.84,.8,.87)
        if s==-1:
            limb(ink,[(77.6,x,-4.58,2.91,3.94),(80,x,-4.58,2.94,3.94)],0)
            ball(gold,s*(x+2.93),-4.53,78.72,.53,1.97,1.97)
            ball(ink,s*(x+3.19),-4.53,78.72,.34,1.69,1.69)
        # Relax the wrist, shorten the forearm without moving the elbow pivot.
        for i,(px,py,pz) in enumerate(verts):
            t=min(1,max(0,(110-pz)/28))
            verts[i]=(px+s*(.71*t-1.53*max(0,(82-pz)/20)),py-1.62*t*t,pz+4.46*t)
        part('Forearm'+side,(s*(x-1),0,110),arm)
        limb(pants,[(43,9,-1,.55,.47),(45,9,-1,5.31,6.04),(49,9,-1,6.98,7.15),(53,9,-1.27,7.41,7.66),(55,9,-.98,7.09,7.32),(69,9,0,8.18,9.26),(82,9,0,8.67,10.04),(90,9,.13,7.71,8.82),(96,9,0,5.52,6.36),(99,9,0,.43,.42)])
        leg=part('Leg'+side,(s*9,0,90))
        limb(pants,[(8,9,0,5.45,5.95),(9,9,0,6.34,6.5),(13,9,0,6.21,6.18),(14,9,0,6.47,6.62),(16,9,0,5.89,6.21),(31,9,1.3,6.92,7.55),(43,9,-.49,6.68,7.27),(47,9,-1,7.2,7.24),(50,9,-1,6.9,7.1),(54,9,-1,5.08,5.22),(55,9,-1,.45,.41)])
        part('Shin'+side,(s*9,-1,49),leg)
        limb(sole,[(0,9,-6,4.84,11.92),(.51,9,-6,5.55,12.94),(2.24,9,-6,5.55,13.02),(2.55,9,-6,5.42,12.74)],0)
        limb(white,[(2.45,9,-6,5.52,12.91),(4.1,9,-6,5.37,12.87),(5.65,9,-5.72,5.23,12.08),(7.33,9,-2.23,4.96,8.71),(10.52,9,.14,4.83,6.26),(11.13,9,0,4,5.8)],0)
        for i in range(4):
            line(sole,[(9*s+j,-12.91+i*1.32+.32*abs(j),6.82+.63*i-.071*j*j) for j in range(-3,4)],.24)
        part('Shoe'+side,(s*9,0,0))
for girl,name in enumerate(('An','Linh')):
    random.seed(289+girl)
    scale=.01*(164/174 if girl else 1)
    skin=material(name+'Skin','EBB99B' if girl else 'D69B76')
    lip=material(name+'Lip','AC5656' if girl else 'A75F50')
    lid=material(name+'Lid','CB8D77' if girl else 'AA6B54')
    mouth=material(name+'Smile','682F2B')
    pants=material(name+'Trousers','493940' if girl else '293342')
    fabric=material(name+'Shirt','B9593E' if girl else '456D91')
    trim=material(name+'Trim','9C4834' if girl else '6687A6')
    b.ops.object.select_all(action='DESELECT')
    face();body()
    objs=[o for o in b.context.scene.objects if o.select_get()]
    assert len(objs)==12
    b.context.view_layer.update()
    height=max((o.matrix_world@v.co).z for o in objs for v in o.data.vertices)
    triangles=sum(len(o.data.loop_triangles) for o in objs)
    print(name,height,triangles)
    assert triangles<150000 and any(o.data.shape_keys and 'Blink' in o.data.shape_keys.key_blocks for o in objs)
    assert abs(height-(1.64 if girl else 1.74))<.025
    b.ops.export_scene.fbx(filepath=str(root/(name+'.fbx')),use_selection=True,object_types={'MESH'},axis_forward='-Z',axis_up='Y',apply_scale_options='FBX_SCALE_UNITS',bake_anim=False,use_mesh_modifiers=False)
    for o in objs:
        if not o.parent:o.location.x+=.39 if girl else -.39
scene=b.context.scene
scene.world=b.data.worlds.new('Studio')
scene.world.color=(.51,.56,.66)
scene.render.engine='CYCLES';scene.cycles.samples=4
def aim(o,p):
    o.rotation_euler=(V(p)-o.location).to_track_quat('-Z','Y').to_euler()
for pos,power,size in [((-1,-2.5,3),108,2),((1.7,.85,2.58),145,1)]:
    b.ops.object.light_add(type='AREA',location=pos)
    light=b.context.object;light.data.energy=power;light.data.size=size;aim(light,(0,0,1.1))
b.ops.mesh.primitive_plane_add(size=50)
b.ops.object.camera_add(location=(.48,-3.5,1.14))
scene.camera=b.context.object;scene.camera.data.lens=63
for name,target,w,h in [('Pair',(0,0,.89),1000,1024),('Faces',(0,0,1.52),1312,578)]:
    if name=='Faces':scene.camera.location=(.06,-1.87,1.58)
    aim(scene.camera,target)
    scene.render.resolution_x=w;scene.render.resolution_y=h
    scene.render.filepath=str(root/(name+'.png'))
    b.ops.render.render(write_still=True)
for name in ['An.fbx','Linh.fbx','Faces.png']:
    shutil.copyfile(root/name,root.parents[1]/'Assets'/'Models'/name)

