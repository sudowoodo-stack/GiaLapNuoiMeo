"""Peeled orange segment in metres, using the shop's mesh and material helpers."""
from pathlib import Path
src=Path(__file__).with_name('build.py').read_text(encoding='utf8')
exec(src[:src.index('# Vietnamese')])
exec(src[src.index('@cache\ndef material'):src.index('for key,value in data.items():bake')])

def surface(t,a):
    h=sin(t)**1.2
    r=h*(1+.025*sin(17*t+3*a)+.016*cos(27*t-a))
    return V((-.039*cos(t),.012*r*cos(a)*(1-.36*sin(a)),.012-.013*h+.016*r*sin(a)))

count=32
points=[surface(.014+(pi-.028)*i/64,tau*j/count) for i in range(65) for j in range(count)]
faces=[]
for j in range(count):
    for i in range(64):
        p=i*count+j
        q=i*count+(j+1)%count
        faces.append((p,q,q+count,p+count))
faces.extend([tuple(reversed(range(count))),tuple(range(64*count,65*count))])
mesh('F78D1C',points,faces,True)
bake('Segment',(0,0,0),data)
data={}
# Juice vesicles just beneath the membrane, with fine pith along the edges.
for row in range(7):
    for i in range(28):
        t=.36+(i+U(-.21,.21))*.089
        a=2.22+row*.29+U(-.08,.08)
        p=surface(t,a)
        d=surface(t+.025,a+.12)-surface(t-.025,a-.12)
        r=U(.00072,.00118)*sin(t)
        lathe(C(['FD971E','FFB640','FC8B11','FFAC2A']),p-d*.5,[(0,r*.16),(.23*d.length,r),(.76*d.length,.95*r),(d.length,.11*r)],7,d)
for a in [1.77,2.02,3.92,4.1,4.65]:
    for j in range(42):
        t=.21+.064*j
        def thread(u):return surface(u,a+.09*sin(8*u+a)+.034*sin(31*u))
        rod('FFE4B0',thread(t),thread(t+.064),U(.00016,.00041),n=6)
bake('Pulp',(0,0,0),data)
assert len(scene.objects)==2
bpy.ops.export_scene.fbx(filepath=str(root.parents[1]/'Assets/Models/Slices.fbx'),object_types={'MESH'},axis_forward='-Z',axis_up='Y',apply_scale_options='FBX_SCALE_UNITS',bake_anim=False,add_leaf_bones=False)
