# Run Blender -b -P Art/Nap/build.py. Geometry in cm until final export.
from pathlib import Path
from mathutils import Euler
root=Path(__file__).resolve().parent
src=(root.parent/'Cat/study.py').read_text()
# Reuse the existing procedural coat and face without executing its FBX exporter.
exec(src[:src.index('\nfluff((')])
animate=True
exec(src[src.index('fluff((0,-12,35)'):src.index('b.context.view_layer.update()')])
head=objects.pop()
for k in head.data.shape_keys.key_blocks[1:]:
    k.value=1 if k.name=='Blink' else .43
b.context.view_layer.update()
geo=head.evaluated_get(b.context.evaluated_depsgraph_get()).data
turn=Euler((.382,-.217,.52)).to_matrix()
orig=Matrix.Rotation(math.radians(-10),3,'X')@V((0,-3,3))
verts.extend(turn@(p.co*100-orig)+V((-10,-6,10.95)) for p in geo.vertices)
for p in geo.polygons:
    face(p.vertices[:],mats.index(head.data.materials[p.material_index]))
b.data.objects.remove(head,do_unlink=True)
random.seed(192)
for j in range(568):
    a=r(0,pi*2);z=r(.693,1);h=sqrt(1-z*z)
    N=V((cos(a)*h,sin(a)*h,z))
    p=V((8.55*N.x,7.36*N.y,7.56*z))
    D=V((N.x*.54+r(-.24,.24),1,-.3))
    D-=N*D.dot(N)*.93
    R=turn@Matrix.Rotation(math.radians(-10),3,'X')
    lock(R@p+V((-10,-6,10.95)),R@N,R@D,r(1.46,3.26),r(.18,.43),coat())
random.seed(168)
# Relaxed C curve, wool combed down around the flank.
def haunch(c,s,n,L):
    ball(c,s,0,36)
    for j in range(n):
        a=r(0,pi*2)
        z=r(-.75,1)
        h=sqrt(1-z*z)
        u=V((cos(a)*h,sin(a)*h,z))
        N=V([u[i]/s[i] for i in range(3)]).normalized()
        p=V(c)+V([u[i]*s[i] for i in range(3)])
        if p.z<1:continue
        d=V((.54+r(-.23,.22),-.14-.062*p.x+r(-.16,.16),-.84))
        d-=N*d.dot(N)*.91
        lock(p,N,d,r(.69,1.42)*L,r(.22,.81),coat())
haunch((2.5,6.5,8.5),(15.2,10.4,9.7),2180,4.74)
haunch((10,-1,8.3),(10,11,9.55),1580,4.12)
haunch((-10.4,2.4,8.9),(9.97,11.42,9.24),1720,5.07)
haunch((7,-8,5.32),(8,6.72,6.14),820,3.86)
for i in range(2):
    c=(-5.8+i*5,-12.85+i*1.33,2.54)
    haunch(c,(4.6,3.11,2.8),270,1.57)
    for k in range(4):
        ball((c[0]+3.15,c[1]-1.8+1.13*k,2.2),(1.68,1.11,1.69),0,12)
from mathutils.geometry import interpolate_bezier
path=[]
for pts in [[(14,3,6),(23,-4,4),(18,-16,4),(7,-17.9,4)],[(7,-17.9,4),(-4,-19,5.5),(-5,-16.9,7),(-12,-14.6,6.2)]]:
    path.extend(interpolate_bezier(*map(V,pts),29)[:-1])
def width(t):return (3.18+.87*sin(pi*t))*min(1,sqrt(11*(1-t)))
tube(path,[width(i/55) for i in range(56)],0,24,1,(0,0,1))
for j in range(2260):
    i=random.randrange(54)
    a=r(0,pi*2)
    d=(path[i+1]-path[i]).normalized()
    N=d.cross(V((0,0,1)))*cos(a)+V((0,0,sin(a)))
    if N.z<-.78:continue
    lock(path[i]+N*width(i/55),N,d+N*r(.13,.26),r(2.22,5.73),r(.19,.85),coat())
yaw=Matrix.Rotation(.48,3,'Z')
for i,v in enumerate(verts):
    v=yaw@V(v)
    v.z=max(0,v.z)
    verts[i]=v
finish('NapBody',(0,0,8.2))
cat=objects[-1]
cat.location=V((-1.44,1.49,.642))
b.context.view_layer.update()
print('Pivot',cat.location,'size',cat.dimensions,'triangles',len(cat.data.loop_triangles))
assert len(cat.data.loop_triangles)<790000
assert max(p.co.y+cat.location.y for p in cat.data.vertices)<1.85
b.ops.export_scene.fbx(filepath=str(root/'Nap.fbx'),object_types={'MESH'},axis_forward='-Z',axis_up='Y',bake_anim=False,add_leaf_bones=False)
scene=b.context.scene
b.ops.mesh.primitive_plane_add(size=50,location=(-1.44,1.49,.56))
b.context.object.data.materials.append(mats[mat('Linen',(.268,.347,.227))])
scene.world=b.data.worlds.new('Studio')
scene.world.color=(.49,.48,.47)
def aim(o):
    o.rotation_euler=(cat.location-o.location).to_track_quat('-Z','Y').to_euler()
for offset,w,c in [((-.46,-.47,.89),14,(1,.87,.75)),((.09,.61,.95),27,(.8,.9,1)),((.84,-.57,.5),8,(1,.93,.83))]:
    b.ops.object.light_add(type='AREA',location=cat.location+V(offset))
    l=b.context.object
    aim(l)
    l.data.energy=w;l.data.size=.57;l.data.color=c
b.ops.object.camera_add(location=cat.location+V((.68,-.93,.73)))
scene.camera=b.context.object
aim(scene.camera)
scene.camera.data.lens=77
scene.render.engine='CYCLES';scene.cycles.samples=6
scene.render.resolution_x=960
scene.render.resolution_y=768
scene.render.filepath=str(root/'preview.png')
b.ops.render.render(write_still=True)


