import bpy as b
from pathlib import Path
from math import radians, sin, cos, hypot
from mathutils import Vector
D=Path(__file__).resolve().parent
models=D.parents[1]/'Assets/Models'
for name in ['Hand','LongGrip','LongJug']:
    b.ops.wm.read_factory_settings(use_empty=True)
    src=D/(name+'.fbx')
    if name=='Hand' and not src.exists():
        import shutil
        shutil.copyfile(models/'Hand.fbx',src)
    b.ops.import_scene.fbx(filepath=str(src))
    obj=b.data.objects[name]
    b.ops.object.transform_apply(location=False,rotation=True,scale=True)
    mesh=obj.data
    p=[v.co*1000 for v in mesh.vertices]
    if name=='Hand': rest=p
    print(name,len(p),min(q.y for q in p),mesh.uv_layers.keys(),len(mesh.materials),max((q-r).length for q,r in zip(p,rest) if -15<r.y<23))

    assert len(rest)==len(p) and len(mesh.materials)==9 and mesh.uv_layers.active
    assert max((q-r).length for q,r in zip(p,rest) if -15<r.y<23)<.001
    obj.shape_key_add(name='Basis')
    names=['Index','Middle','Ring','Little','Thumb']
    keys=[obj.shape_key_add(name=n,from_mix=False) for n in names]
    def smooth(t):
        t=max(0,min(1,t))
        return t*t*(3-2*t)
    def rotate(a,b,x,y,deg):
        r=radians(deg)
        return x+(a-x)*cos(r)-(b-y)*sin(r),y+(a-x)*sin(r)+(b-y)*cos(r)
    for i,(x,y,z) in enumerate(rest):
        if y<46:continue
        q=p[i].copy()
        if x<-42 and y<115 and z<-8:
            k=4
            t=smooth((y-54)/31)*smooth((-x-42)/12)
            if name=='Hand':
                q.x,q.y=rotate(x,y,-46,60,-25*t)
                q.z-=9*t
            else:
                q.x,q.z=rotate(q.x,q.z,-36,-12,-26*t)
        else:
            if y<99:continue
            k=min(range(4),key=lambda j:abs(x-[-31,-8,16,36][j]))
            hinge=[121,127,122,109][k]
            t=smooth((y-99)/(hinge-90))
            if name=='Hand':
                # Distal joint first, then proximal. Nail follows the last phalanx.
                q.y,q.z=rotate(y,z,hinge+19,-19,-14*smooth((y-hinge-10)/18))
                q.y,q.z=rotate(q.y,q.z,hinge,-9,-34*t)
            else:
                # Open away from the handle around its transverse axis.
                a=radians(6)
                f=q.x*sin(a)+q.y*cos(a)
                h,q.z=rotate(f,q.z,89,-18,39*t)
                q.x+=(h-f)*sin(a)
                q.y+=(h-f)*cos(a)
        if t:keys[k].data[i].co=q*.001
    out=models/(name.replace('Long','Hand')+'.fbx')
    b.ops.export_scene.fbx(filepath=str(out),use_selection=True,use_mesh_modifiers=False,axis_forward='-Z',axis_up='Y',bake_anim=False)
    b.ops.wm.read_factory_settings(use_empty=True)
    b.ops.import_scene.fbx(filepath=str(out))
    obj=b.data.objects[name]
    b.ops.object.transform_apply(location=False,rotation=True,scale=True)
    mesh=obj.data
    assert len(b.data.objects)==1 and obj.location.length==0 and len(mesh.materials)==9 and mesh.uv_layers.active
    assert len(mesh.vertices)==len(p) and max((v.co*1000-q).length for v,q in zip(mesh.vertices,p))<.001
    blocks=mesh.shape_keys.key_blocks
    assert list(blocks.keys())[1:]==names
    dist=[max((v.co-u.co).length for v,u in zip(key.data,mesh.vertices))*1000 for key in list(blocks)[1:]]
    print(name,'finger travel mm',dist)
    assert min(dist)>8 and max(dist)<55
