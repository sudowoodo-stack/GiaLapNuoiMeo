"""Pose the original Hand.blend. Wrist-local millimetres for deformation."""
import bpy as b
from math import *
from mathutils import Vector as V
from pathlib import Path
D=Path(__file__).resolve().parent
b.ops.wm.open_mainfile(filepath=str(D/'Hand.blend'))
scene=b.context.scene
source=scene.objects['Hand']
angle=radians(84)
u=V((sin(angle),-cos(angle),0))
v=V((cos(angle),sin(angle),0))
w=V((0,0,1))
origin=(-58*u+70*v-25*w)*.001
def smooth(t):
    t=max(0,min(1,t))
    return t*t*(3-2*t)
digits=[(-28,87,77,-12,-2,27),(-7,90,83,-2,1,32),(13.5,86,78,6,0,35),(31,79,65,13,-4,32)]
def bend(p,jug):
    x,y,z=p
    a,h=p.dot(u),p.dot(v)
    if y<24:return p
    if x<-17 and y<116:
        # Curl the opposing thumb around the lower inside edge of the grip.
        t=smooth((y-32)/42)*smooth((24-hypot(x-max(-64,-37-.69*(y-49)),z+10+.49*(y-49)))/10)
        s=y-49
        theta=min(2.48,max(0,s/21))
        advance=max(0,s-21*2.52)
        dx=x-max(-64,-37-.69*s)
        dz=z+10+.49*s
        c=V((-33-20*sin(theta)+.75*advance,47+5*sin(theta),-10-17*(1-cos(theta))-.57*advance))
        thumb=c+V((-dx*sin(theta),-dz,dx*cos(theta)))
        thumbpos=p.lerp(thumb,t)
        if t>.0:return thumbpos
        a,h=p.dot(u),p.dot(v)
    if h<68:return p
    i=min(range(4),key=lambda i: abs(x-digits[i][0]-digits[i][3]*max(0,(y-digits[i][1])/digits[i][2])))
    x0,y0,L,spread,z0,drop=digits[i]
    t=max(0,(y-y0)/L)
    # Uncurl the stroked pose before closing the fingers.
    weight=smooth((h-94)/24)
    z+=drop*(.23*t+.77*max(0,(t-.4)/.6)**1.42)*weight
    a-=weight*(spread-.105*L)*t
    radius=22
    start=68
    arc=min(pi/2,(h-start)/radius)
    f=start+radius*sin(arc)
    g=radius*(cos(arc)-1)
    rest=max(0,h-start-radius*pi/2)
    straight=21 if jug else 5
    g-=min(rest,straight)
    rest=max(0,rest-straight)
    r=16 if jug else 18
    alpha=min(2.45,rest/r)
    f-=r*(1-cos(alpha))
    g-=r*sin(alpha)
    arc+=alpha
    tail=max(0,rest-r*2.45)
    f+=tail*cos(arc)
    g-=tail*sin(arc)
    return a*u+(f+z*sin(arc))*v+(g+z*cos(arc))*w
def pose(name):
    obj=source.copy()
    obj.data=source.data.copy()
    scene.collection.objects.link(obj)
    obj.name=obj.data.name=name
    for vertex in obj.data.vertices:vertex.co=bend(vertex.co*1000,name=='HandJug')*.001
    obj.data.update()
    weights=obj.vertex_groups.new(name='ThumbRoot')
    for vertex in source.data.vertices:
        x,y,z=vertex.co*1000
        wt=smooth((-x-22)/15)*smooth((y-28)/18)*smooth((88-y)/15)
        if wt:weights.add([vertex.index],wt,'REPLACE')
    mod=obj.modifiers.new('Thumb','SMOOTH')
    mod.vertex_group=weights.name
    mod.factor=.74
    mod.iterations=58
    b.context.view_layer.objects.active=obj
    b.ops.object.modifier_apply(modifier=mod.name)
    b.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    b.context.view_layer.objects.active=obj
    assert obj.location.length==0

    return obj
grip=pose('HandGrip')
cup=pose('HandJug')
source.hide_render=True
with b.data.libraries.load(str(D.parent/'Tools/Tools.blend')) as (data_in,data_out):
    data_out.objects=[n for n in data_in.objects if n in ('Jug','Scoop','Sieve','Ceramic','Liquid','SlottedShovel','Measure','Kibble')]
for obj in data_out.objects:
    scene.collection.objects.link(obj)
    if obj.parent is None:
        obj.location=origin
        obj.rotation_euler.z=angle
scene.cycles.samples=3
scene.render.resolution_x=720
scene.render.resolution_y=550
cam=scene.camera
cam.data.ortho_scale=.30
print('tool offset',origin[:])
for tool,view in [('Scoop',(-.36,-.12,.21)),('Jug',(-.30,-.37,.12)),('Sieve',(.25,-.18,-.39))]:
    grip.hide_render=tool=='Jug'
    cup.hide_render=not grip.hide_render
    for obj in data_out.objects:obj.hide_render=(obj.parent or obj).name!=tool
    b.context.view_layer.update()
    from mathutils.bvhtree import BVHTree
    def tree(obj):
        return BVHTree.FromPolygons([obj.matrix_world@v.co for v in obj.data.vertices],[p.vertices[:] for p in obj.data.polygons])
    target=cup if tool=='Jug' else grip
    part=scene.objects[{'Jug':'Ceramic','Scoop':'Measure','Sieve':'SlottedShovel'}[tool]]
    surface=tree(part)
    if tool!='Sieve':
        for vertex in target.data.vertices:
            p=vertex.co
            if not (.035<p.y<.105 and -.070<p.z<-.008):continue
            if tool=='Scoop':
                d=p-origin
                delta=d.dot(v)
                nearest=max(-.0048,min(.0048,delta))
                vec=v*(delta-nearest)+w*d.z
                if vec.length<.00773:
                    vertex.co=p+vec.normalized()*(.00773-vec.length)
                continue
            q,normal,id,dist=surface.find_nearest(p,.008)
            if q is None:continue
            if (p-q).dot(normal)<0 or dist<.00072:
                vertex.co=q+normal*.00072
        for retry in range(8):
            target.data.update()
            overlaps=tree(target).overlap(surface)
            if not overlaps:break
            for i in {idx for t,j in overlaps for idx in target.data.polygons[t].vertices}:
                point=target.data.vertices[i]
                q,n,_,_=surface.find_nearest(point.co)
                point.co+=n*.00024
        target.data.update()
        b.ops.object.select_all(action='DESELECT')
        target.select_set(True)
        b.context.view_layer.objects.active=target
        b.ops.export_scene.fbx(filepath=str(D/(target.name+'.fbx')),use_selection=True,axis_forward='-Z',axis_up='Y',bake_anim=False)
    hit=tree(target).overlap(surface)
    print('intersections',tool,len(hit))
    if hit:
        pts=[target.data.polygons[i].center*1000 for i,j in hit]
        print([(round(min(item[k] for item in pts)),round(max(item[k] for item in pts))) for k in range(3)])
    cam.location=view
    cam.rotation_euler=(V((-.045,.048,-.022))-cam.location).to_track_quat('-Z','Y').to_euler()
    scene.render.filepath=str(D/(tool+'.png'))
    b.ops.render.render(write_still=True)
    if tool=='Jug':
        from mathutils import Matrix
        root=scene.objects['Jug']
        pivot=origin-.135*u+.046*w
        tilt=Matrix.Translation(pivot)@Matrix.Rotation(radians(-50),4,v)@Matrix.Translation(-pivot)
        base=root.matrix_world.copy()
        root.matrix_world=tilt@base
        cup.matrix_world=tilt
        cam.location=(-.41,-.56,.34)
        cam.rotation_euler=(V((-.085,.065,.10))-cam.location).to_track_quat('-Z','Y').to_euler()
        cam.data.ortho_scale=.405
        scene.render.filepath=str(D/'Pour.png')
        b.ops.render.render(write_still=True)
        root.matrix_world=base
        cam.data.ortho_scale=.30





