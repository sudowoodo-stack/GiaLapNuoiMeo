# Original procedural model. Run Blender -b -P Art/Cat/study.py [-- --blink] from project root.
import sys
animate="--blink" in sys.argv
spans=[]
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
    if name in ("Pupil","Honey","Amber","Bronze"):p.inputs["Specular IOR Level"].default_value=.105
    if rough>.96:p.inputs["Specular IOR Level"].default_value=.134
    mats.append(m)
    return len(mats)-1
fur=mat("Onyx",(.017,.015,.016))
mat("Slate",(.023,.022,.024))
mat("Smoke",(.039,.034,.033))
mat("Sable",(.024,.018,.014))
dark=mat("Kohl",(.002,.0018,.002))
nose=mat("Nose",(.045,.027,.028),.47)
ear=mat("Ear",(.085,.046,.051))
gold=mat("Amber",(.40,.181,.041),.26)
honey=mat("Honey",(.69,.418,.112),.24)
olive=mat("Bronze",(.107,.048,.013),.29)
pupil=mat("Pupil",(.001,.002,.003),.29)
glint=mat("Catchlight",(.98,.99,1),.12)
silver=mat("Whisker",(.215,.205,.198))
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
    p=V(p)
    D=V(d).normalized()
    # Outer-facing ribbons share a comb direction and separate toward the tip.
    side=N.cross(D).normalized()
    flow=sin(.81*p.x+.32*p.y+.47*p.z)+.46*sin(p.z*1.83+p.x*.76)
    curl=r(-.11,.11)+.084*flow
    bow=r(.082,.194)*length
    for j in range(7):
        guard=j>2
        u=r(-.98,.98) if guard else (j-1)*.52
        lengthScale=r(.83,1.37) if guard else r(.58,1.04)
        width=w*(r(.053,.143) if guard else r(.32,.52))
        start=p+side*w*u-N*(.024+w*.21)
        rise=bow*(r(.93,1.43) if guard else r(.54,.94))
        spread=w*u*.74+length*r(-.04,.04)
        run=D*length*lengthScale
        drift=side*length*(curl+r(-.028,.028))
        drop=V((0,0,.082*length))
        k=len(verts)
        m1=coat() if guard else m
        m2=random.choice((m1,m1,1,2,3)) if guard else m1
        normal=side.cross(D).normalized()
        tilt=r(-.41,.41)
        for t,scale in ((0,1),(.39,.84),(.73,.49),(1,0)):
            q=start+run*t+drift*(sin(t*pi)*.54+t*.35)+side*(spread*t)+N*(rise*(1.57*t-.52*t*t)+w*.23*t)-drop*(t*t)
            if scale:
                right=(side+normal*(tilt+t*curl))*width*scale
                verts.extend((q+right,q-right))
            else:verts.append(q)
        face((k,k+1,k+3,k+2),m1)
        face((k+2,k+3,k+5,k+4),m1)
        face((k+4,k+5,k+6),m2)
def fluff(c,s,count,L,w,style='body'):
    ball(c,s,0,32)
    for i in range(count):
        a=r(0,2*pi); z=r(-.77,1)
        h=sqrt(1-z*z)
        n=V((cos(a)*h,sin(a)*h,z))
        p=V(c)+V([n[k]*s[k] for k in range(3)])
        N=V([n[k]/s[k] for k in range(3)]).normalized()
        if style=='face' and n.y<-.45 and abs(n.x)<.76:continue
        if style=='mane' and n.y<-.45 and z>.43: continue
        d=V((n.x*.46+r(-.22,.22),.32+n.y*.53+r(-.17,.17),-1))
        if style=='face': d=V((n.x,.54,-.47+r(-.32,.25)))
        d-=N*d.dot(N)*.65
        l=L*r(.63,1.14)
        if p.z<1.5:continue
        l=min(l,p.z*.94)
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
    if animate and name in ("Body","Tail"):
        obj.shape_key_add(name="Basis")
        key=obj.shape_key_add(name="Paw" if name=="Body" else "TailCurl")
        key.value=0
        if name=="Body":
            # Flex only the foreleg. Keep the shoulder fixed under the ruff.
            joint=V((5,-10,14))
            def raise_paw(p):
                t=min(1,max(0,(18-p.z)/9))
                weight=t*t*(3-2*t)
                R=Matrix.Rotation(math.radians(-65)*weight,3,'X')
                return joint+R@(p-joint)+V((5,-.15,.97))*weight
            for i in range(paw_start,paw_end):
                key.data[i].co=raise_paw(V(verts[i]))*.01
            print("Paw pad",raise_paw(V(pad))*.01)
        else:
            for j,start,end in plume:
                tangent=(path[min(49,j+1)]-path[max(0,j-1)]).normalized()
                for i in range(start,end):
                    p=V(verts[i])-path[j]
                    t=max(0,min(1.06,(j+p.dot(tangent))/49))
                    amount=max(0,(t-.25)/.75)
                    delta=V((5.3*sin(t*pi)**2+4*t*t,-4*t*t,10.4*amount**2))
                    key.data[i].co+=delta*.01
    if name=="Head" and animate:
        obj.shape_key_add(name="Basis")
        blink=obj.shape_key_add(name="Blink")
        flick=obj.shape_key_add(name="EarFlick")
        blink.value=flick.value=0.0
        for ear_start,lid_start,eye_start,edge_start,end in spans:
            for i in range(ear_start,lid_start):
                p=V(verts[i])
                side=1 if p.x>0 else -1
                center=V((side*5.8,-12,39))
                w=max(0,min(1,(p.z-38)/4))
                R=Matrix.Rotation(.25*w,3,'X') @ Matrix.Rotation(.28*w*side,3,'Y')
                flick.data[i].co+=rot@(R@(p-center)-(p-center))*.01
            for i in range(lid_start,end):
                if eye_start<=i<edge_start:continue
                p=V(verts[i])
                x=abs(p.x)-3.42
                z=p.z-36.55-.058*x
                arc=max(0,1-(x/1.56)**2)
                t=sqrt(arc)*(1-.255*(1-arc))
                upper=z>-.08
                amount=(1.024 if upper else -.881)*t
                weight=max(0,min(1,1-(abs(z)-.85*t)*.43))
                # Upper lid travels farther. Slide both over the curved cornea.
                blink.data[i].co+=rot@V((0,-.45*weight*t,-amount*weight))*.01
    verts.clear();faces.clear();colors.clear()
fluff((0,6,14),(10,15,13),1260,6.84,1.04)
fluff((0,-3,22),(8.6,10,12.8),590,6.34,1)
for s in (-1,1):
    fluff((s*8,4,9),(5.8,10,9),792,4.48,.72)
    ball((s*8.6,-4,2.3),(3.4,7,2.3))
    if s==1:paw_start=len(verts)
    tube([(s*x,y,z) for x,y,z in [(4.5,-12,1),(4.6,-11,5),(5,-10.5,10),(5.3,-9,16),(5,-7,22)]],[2.35,2.48,2.87,3.4,3.8],0,22)
    ball((s*4.5,-13.3,2.49),(3.13,4,2.2))
    for k in range(4):
        ball((s*4.5+(k-1.5)*1.31,-16+.43*abs(k-1.5),1.55),(1.14,2.05,1.55),0,16)
        ball((s*4.5+(k-1.5)*1.31,-16.4+.43*abs(k-1.5),.26),(.56,.78,.26),nose,12)
    pad=(s*4.5,-13.3,.37)
    ball(pad,(1.9,1.39,.37),nose,20)
    for i in range(305):
        a=r(0,2*pi); z=r(.16,.99); h=sqrt(1-z*z)
        N=V((cos(a)*h,sin(a)*h,z))
        pos=V((s*4.5+N.x*3.15,-13.3+N.y*4,2.3+z*2.32))
        lock(pos,N,(N.x,-1,-.38),r(.68,1.69),r(.12,.33),coat())
    for i in range(242):
        a=r(0,pi*2); z=r(5,17)
        N=V((cos(a),sin(a),0))
        lock(V((s*(4.5+.05*z),-12+.16*z,z))+N*(2.05+.079*z),N,(r(-.2,.2),-.18,-1),r(1.2,3),r(.22,.55),coat())
paw_end=len(verts)
fluff((0,-7,26),(10.8,10.4,10.2),1390,8.83,1.13,'mane')
for j in range(2440):
    a=r(0,pi*2)
    z=r(-.79,.53)
    h=sqrt(1-z*z)
    N=V((cos(a)*h,sin(a)*h,z))
    p=V((0,-7,26))+N*10.75
    d=V((N.x*.98+r(-.18,.18),.14+N.y*.67+r(-.12,.12),-.98))
    d-=N*d.dot(N)*.65
    lock(p,N,d,r(4.7,9.68),r(.17,.52),coat())
finish('Body',(0,0,0))
# Curled plume
from mathutils.geometry import interpolate_bezier
path=[]
for pts in [[(0,16,7),(6,28,2.8),(21,24,3.8),(22,5,4)],[(22,5,4),(23,-7,4),(20,-11,3.9),(13.7,-12.5,3.1)]]:
    path.extend(interpolate_bezier(*map(V,pts),26)[:-1])
def radius(t):return (2.7+1.25*sin(pi*t))*min(1,sqrt((1-t)*9))
tube(path,[radius(i/49) for i in range(50)],0,20,1,(0,0,1))
plume=[(j,j*20,(j+1)*20) for j in range(50)]
for i in range(1370):
    j=random.randrange(47); a=r(0,pi*2)
    D=(path[j+1]-path[j]).normalized()
    N=D.cross(V((0,0,1)))*cos(a)+V((0,0,sin(a)))
    if N.z<-.76:continue
    start=len(verts)
    lock(path[j]+N*radius(j/49),N,D+N*r(.16,.36),r(3.11,5.96),r(.32,1),coat())
    plume.append((j,start,len(verts)))
for i in range(1170):
    j=random.randrange(44); a=r(0,pi*2)
    D=(path[j+1]-path[j]).normalized()
    N=D.cross(V((0,0,1)))*cos(a)+V((0,0,sin(a)))
    if N.z<-.72:continue
    start=len(verts)
    lock(path[j]+N*radius(j/49),N,D+N*r(.14,.39),r(4.45,7.66),r(.12,.38),coat())
    plume.append((j,start,len(verts)))
finish('Tail',path[0])
fluff((0,-12,35),(8.55,7.36,7.56),1230,4.51,.65,'face')
ball((0,-18.5,31.05),(3.46,2.72,1.975))
loft([[(w*cos(a),y+d*sin(a),z) for a in circle(22)] for z,w,y,d in [(33,1.4,-19.8,1.85),(34.4,1.74,-20,1.94),(35.6,1.68,-18.96,1.79),(36.7,1.68,-18.4,1.53),(38.5,2.9,-17.75,1.33),(39.6,2.74,-16.47,.77)]],0)
for s in (-1,1):
    ear_start=len(verts)
    # Curved pinna, raised rim
    def pin(t,u,depth=0):
        return V((s*(5.65+2.53*t+u*(2.82+1.33*min(1,t*3))*(1-t)**.81),-12.6+1.62*t+u*2.06*(1-t)-u*u*2.32*(1-t)+depth,38.46+9.54*t-u*1.43*(1-t)))
    for depth in (0,):
        loft([[pin(j/16,i/8-1,depth*(1-j/16)) for i in range(17)]+[pin(j/16,i/8-1,depth*(1-j/16)+.27*(1-j/16)) for i in reversed(range(17))] for j in range(17)],0,s<0)
    for side in (-1,1):
        tube([pin(j/17,side,.59*(1-j/17)) for j in range(18)],[.84*(1-j/17) for j in range(18)],0,10)
    loft([[pin(j/16,i/8-1,(1-j/16)*(2.7-1.7*(i/8-1)**2)) for i in range(17)]+[pin(j/16,i/8-1,(1-j/16)*(2.78-1.7*(i/8-1)**2)) for i in reversed(range(17))] for j in range(17)],0,s<0)
    for i in range(2):
        pts=[pin(j/15,i*2-1,.05) for j in range(16)]
        tube(pts,[.69*(1-j/15)**.6*(.08 if j==0 else 1) for j in range(16)],1,12)
    loft([[pin(.09+j*.058,u/10,-.11) for u in range(-8,9)]+[pin(.09+j*.058,u/10,-.08) for u in reversed(range(-8,9))] for j in range(15)],ear,s<0)
    for j in range(305):
        t=r(.05,.84); u=random.choice((-1,1))*r(.63,1)
        lock(pin(t,u,-.57),(0,-1,.1),(-s*u*.74,-.37,r(.3,1)),r(.81,3.23)*(1-t*.65),r(.08,.29),coat())
    # Fur along both edges and outside of the ear.
    for j in range(264):
        u=random.choice((-1,1))*r(.93,1.06)
        t=r(.015,.91)
        p=pin(t,u,.06)+V((s*u*.52,-.15,.06))*(1-t)**.6
        lock(p,(s*.75*u,-1,.05),(s*(.35+.23*u),.11,1),r(.73,2.09),r(.11,.29),coat())
    for j in range(58):
        lock(pin(.89,r(-1,1)),(0,-1,0),(s*r(.02,.46),r(-.36,.26),1),r(1.97,4.12),r(.04,.22),0)
    # Iris interpolated between the lid opening and pupil.
    def eye(a,t):
        x=cos(a)*1.56
        z=sin(a)*(.847 if sin(a)>0 else 1.027)*(1-.255*cos(a)**2)
        x=x*t+(.796*cos(a)-.029)*(1-t)
        z=z*t+(.895*sin(a)-.031)*(1-t)
        return lens(x,z)
    def lens(x,z):
        return V((s*(3.42+x),-19.63+.275*x+.176*(x*x+z*z),36.55+.058*x+z))
    def rim(a,t):
        p=eye(a,1)
        x=cos(a)
        top=max(0,sin(a))
        p.x+=s*x*t*(1.72+.83*x)
        p.z+=sin(a)*t*2.22
        p.y+=t*(.88+1.09*x+1.13*x*x)-sin(pi*t)*(.452+.255*top)
        return p
    lid_start=len(verts)
    angles=circle(128)
    loft([[rim(a,t) for a in angles] for t in (1.22,.84,.6,.4,.25,.16,.097,.051,0)], [0,0,0,0,0,0,dark,dark],s<0)
    eye_start=len(verts)
    rings=(1,.88,.74,.54,.37,.24,.12,.048,0)
    start=len(colors)
    loft([[eye(a,t) for a in angles] for t in rings],gold,s<0)
    for j,a in enumerate(angles):
        streak=r(0,1)
        for k in range(len(rings)-1):
            light=streak*.68+r(-.19,.34)-max(0,sin(a))*.55+.19*(1-abs(4-k)/4)
            colors[start+128*k+j]=olive if k==0 or (k==7 and streak<.54) or light<.212 else honey if light>.80 or (k==6 and light>.52) else gold
    loft([[lens(.796*t*cos(a)-.029,.895*t*sin(a)-.031) for a in angles] for t in (1,.81,.57,.29,0)],pupil,s<0)
    for x,z,w in [(-.328,.338,.128),(-.126,.417,.062),(.41,-.217,.042)]:
        ball(lens(x*s-.075,z)+V((0,-.019,0)),(w*1.15,.05,w*.943),glint,12)
    edge_start=len(verts)
    for sign in (-1,1):
        tube([rim(sign*j*pi/32,.048) for j in range(33)],[.06+(.135 if sign>0 else .055)*sin(j*pi/32) for j in range(33)],dark,12)
    for i in range(654):
        a=r(0,2*pi)
        t=r(.066,.94)
        p=rim(a,t)
        normal=V((s*(.33+.21*cos(a)),-1,sin(a)*.37))
        direction=V((s*(.74+.49*cos(a)),.18+.39*t,.57*sin(a)+r(-.26,.26)))
        if cos(a)<-.54:direction.x*=.1
        lock(p,normal,direction,r(.8,2.11)*(.5+t),r(.12,.247),coat())
    spans.append((ear_start,lid_start,eye_start,edge_start,len(verts)))
    fluff((s*1.75,-19.94,32.97),(2.9,2.45,1.88),85,1.34,.21,'face')
    for j in range(13):
        x=r(1.44,3.45); z=32.04+1.94*j/12+r(-.22,.22)
        y=-19.94-2.45*sqrt(1-((x-1.75)/2.9)**2-((z-32.97)/1.88)**2)
        ball((s*x,y,z),(.078,.08,.075),dark,8)
        end=r(10,16); bend=(-4.3+7.4*j/12+r(-.55,.55))
        tube([(s*(x+t*end),y+.15-3.2*sin(t*2.1)+t*t*3,z+t*bend+sin(t*pi)*.9) for t in [k/12 for k in range(13)]],[.0465*(1-k/13) for k in range(13)],silver if j%3 else 1,5)
    for j in range(5):
        tube([(s*(3.6+t*(2+j*.82)),-18.46-1.2*sin(t*pi),38+t*(7-j*.65)) for t in [k/10 for k in range(11)]],[.0495*(1-k/10) for k in range(11)],2,5)
    tube([(s*.02,-21.96,32.1),(s*.72,-21.89,31.66),(s*1.67,-21.68,31.54),(s*2.42,-21.37,31.62)],[.077,.094,.066,0],dark)
loft([[(w*cos(a),-22.01+d*sin(a),z) for a in circle(24)] for z,w,d in [(33.31,.12,.54),(33.64,.63,.87),(34.07,1.24,1.02),(34.27,1.32,.953),(34.47,1.16,.85),(34.56,.29,.3),(34.58,0,0)]],nose)
for s in (-1,1):
    ball((s*.753,-22.83,34.034),(.316,.139,.136),dark,16,-s*.33)
tube([(0,-22.14,33.3),(0,-22.03,32.1)],[.061,.059],dark)
for s in (-1,1):
    for j in range(158):
        x=r(.01,3.21)
        z=r(29.51,31.69)
        y=-18.5-2.72*sqrt(max(0,1-(x/3.46)**2-((z-31.05)/1.975)**2))
        lock((s*x,y,z),(s*x*.23,-1,-.34),(s*.51,.28,-1),r(.45,1.44),r(.11,.24),coat())
    # A fan sweeps back from the whisker pads, then dips into the ruff.
    for j in range(604):
        a=r(.61,1.87)
        z=r(-.63,.22)
        h=sqrt(1-z*z)
        N=V((s*sin(a)*h,-cos(a)*h,z))
        if z>-.086 and abs(N.x)<.672:continue
        p=V((8.55*N.x,-12+7.36*N.y,35+7.56*z))
        d=V((s*r(.71,1.17),r(.12,.63),-.44+z*.58+r(-.32,.16)))
        lock(p,N,d,r(2.51,5.36),r(.22,.54),coat())
    for j in range(698):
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
        lock(pos,N,direction,r(1.21,3.22),r(.12,.43),coat())
    for j in range(578):
        x=s*r(.01,4.67)
        z=r(37.78,42.22)
        y=-12-7.36*sqrt(max(0,1-(x/8.55)**2-((z-35)/7.56)**2))
        pos=V((x,y-.14,z))
        N=V((x/8.55,(y+12)/7.36,(z-35)/7.56))
        lock(pos,N,(s*r(.08,.68),N.z*.93,.84),r(1.02,2.18),r(.13,.32),coat())
    for j in range(405):
        t=r(-.44,1)
        z=r(31.48,34.5)
        p=V((s*(1.75+t*2.9),-19.94-2.45*sqrt(max(0,1-t*t-((z-32.97)/1.88)**2)),z))
        lock(p,(s*t,-1,0),(s,t*.87,-.41),r(.59,1.67),r(.10,.23),coat())
    for j in range(535):
        z=r(34.55,39.74)
        x=r(.01,1.47+max(0,z-37)*.66)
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
assert tris<790000
assert .44<objects[-1].location.z+max(v.co.z for v in objects[-1].data.vertices)<.57
b.ops.export_scene.fbx(filepath=str(root/('Blink.fbx' if animate else 'Cat.fbx')),use_selection=True,use_mesh_modifiers=False,axis_forward='-Z',axis_up='Y',apply_scale_options='FBX_SCALE_UNITS',bake_anim=False)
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
scene.render.engine='CYCLES';scene.cycles.samples=5
scene.render.resolution_x=scene.render.resolution_y=880
scene.render.filepath='//study.png' 
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(root/('Blink.blend' if animate else 'study.blend')))
b.ops.render.render(write_still=True)


if animate:
    paw=objects[0].data.shape_keys.key_blocks['Paw']
    curl=objects[1].data.shape_keys.key_blocks['TailCurl']
    paw.value=curl.value=1
    scene.render.filepath='//greeting.png'
    b.ops.render.render(write_still=True)
    paw.value=curl.value=0
scene.camera.location=(.025,-.841,.554)
aim(scene.camera,(0,-.15,.381))
if animate:
    keys=objects[-1].data.shape_keys.key_blocks
    for amount in (0,.5,1):
        keys['Blink'].value=amount
        keys['EarFlick'].value=amount
        scene.render.filepath='//blink%d.png'%int(amount*100)
        b.ops.render.render(write_still=True)
else:
    scene.render.filepath='//portrait.png'
    b.ops.render.render(write_still=True)

