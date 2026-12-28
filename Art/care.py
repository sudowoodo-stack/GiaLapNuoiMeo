import bpy as b, math, random
from pathlib import Path
from math import pi,cos,sin
b.ops.wm.read_factory_settings(use_empty=True)
root=Path(__file__).resolve().parents[1]
random.seed(6)
def mat(name,c,r=.55):
 m=b.data.materials.new(name);m.use_nodes=True
 p=m.node_tree.nodes.get("Principled BSDF")
 p.inputs["Base Color"].default_value=m.diffuse_color=(*c,1)
 p.inputs['Roughness'].default_value=r
 return m
clay=mat('Jade',(.13,.34,.31),.23); rim=mat('Porcelain',(.91,.79,.6),.21)
food=[mat('Pellet'+str(i),c) for i,c in enumerate([(.21,.061,.019),(.4,.15,.05),(.32,.085,.026)])]
sand=mat('Sand',(.53,.44,.29)); wood=mat('Bamboo',(.52,.29,.14))
def obj(name,v,f,m):
 mesh=b.data.meshes.new(name);mesh.from_pydata(v,[],f);mesh.update()
 ob=b.data.objects.new(name,mesh);b.context.collection.objects.link(ob);mesh.materials.append(m)
 return ob
def dish(name,x,y,curve,m):
 v=[];f=[]
 for j,(r,z) in enumerate(curve):
  for i in range(64):
   a=2*pi*i/64;v.append((x+r*cos(a),y+r*sin(a),z))
   if j:
    k=(j-1)*64+i;l=(j-1)*64+(i+1)%64;f.append((k,l,l+64,k+64))
 o=obj(name,v,f,m)
 for poly in o.data.polygons:poly.use_smooth=True
 return o
def box(name,x,y,z,w,d,h,bv,m):
 b.ops.mesh.primitive_cube_add(size=1,location=(x,y,z));o=b.context.object;o.name=name;o.dimensions=w,d,h
 b.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(m)
 mod=o.modifiers.new('Round','BEVEL');mod.width=bv;mod.segments=5
box('Tray',-1.8,-.86,.027,.36,.68,.05,.022,wood)
for y in [-.71,-1.01]:
 dish('Ceramic',-1.8,y,[(0,.052),(.088,.052),(.1,.06),(.114,.113),(.115,.13),(.111,.133),(.105,.131),(.091,.09),(.072,.081),(0,.081)],clay)
 dish('Glaze',-1.8,y,[(.115,.124),(.1155,.13),(.111,.134),(.105,.132),(.104,.129)],rim)
dish('Water',-1.8,-1.01,[(.102,.118),(.099,.116),(0,.116)],mat('Spring',(.15,.4,.46),.07))
def pellets(name,x,y,z,n,w,d,m):
 v=[];f=[]
 for i in range(n):
  a=random.random()*pi*2;r=random.random()**.5;px=x+w*r*cos(a);py=y+d*r*sin(a)
  pz=z+.023*(1-r)+random.random()*.01;k=len(v)
  for h in [-.004,.004]:
   for j in range(6):
    u=a+pi*j/3;v.append((px+.01*cos(u),py+.008*sin(u),pz+h))
  f.append(tuple(range(k+6,k+12)))
  for j in range(6):
   l=k+(j+1)%6;f.append((k+j,l,l+6,k+j+6))
 o=obj(name,v,f,m)
for i in range(3):pellets('Meal'+str(i),-1.8,-.71,.111,52,.092,.092,food[i])
x=-2.02;y=-1.93
box('Sand',x,y,.075,.57,.59,.13,.012,sand)
for k in [-1,1]:
 box('Box',x+k*.285,y,.11,.036,.63,.22,.017,rim)
 box('Box',x,y+k*.3,.11,.59,.033,.22,.016,rim)
def swatch(group,code):
 return mat(group+'_'+code,tuple((int(code[i:i+2],16)/255)**2.2 for i in (0,2,4)),.85)
def batch(name,colors,v,faces,indices,center):
 ob=obj(name,v,faces,colors[0])
 for m in colors[1:]:ob.data.materials.append(m)
 ob.data.polygons.foreach_set('material_index',indices)
 assert not ob.data.validate()
 ob.location=center
 return ob
from math import exp,tau
u=random.uniform
palette=[swatch('Sand',c) for c in ('D9CBAD','E8DECA','B9A68B','C5B799','958A79','F1ECDC')]
# Shallow raked bed over a closed base. Keep the depression visible after lifting.
def height(a,d):
 r=math.hypot((a-.01)*.78,d)
 return (.161+.005*sin(27*a+11*d)*sin(33*d)+.003*cos(55*d-9*a)+.002*sin(32*a+19*d)
     -.023*exp(-(r/.034)**2)+.006*exp(-((r-.049)/.014)**2)
     +.003*cos(263*d+11*a)*exp(-((a-.084)/.115)**2-(d/.066)**2))
v=[];faces=[];indices=[]
n=104
for j in range(n+1):
 for i in range(n+1):
  a=(i/n-.5)*.539+u(-.0013,.0013);d=(j/n-.5)*.572+u(-.0013,.0013)
  v.append((a,d,height(a,d)+u(-.0013,.0013)))
  if i*j:
   q=len(v)-1
   faces.extend([(q-n-2,q-n-1,q),(q-n-2,q,q-1)])
   indices.extend(random.choices([0,1,3],[.72,.09,.19],k=2))
def grit(a,d,h,r,k,full=False):
 base=len(v);turn=u(0,tau)
 for i in range(5):
  t=turn+i*tau/5
  v.append((a+r*cos(t)*u(.75,1.23),d+sin(t)*r*u(.74,1.21),h+r*u(-.25,.2)))
 v.append((a+r*.15,d-r*.13,h+r*u(.75,1.2)))
 if full:v.append((a,d,h-r))
 for i in range(5):
  faces.append((base+i,base+(i+1)%5,base+5));indices.append(k)
  if full:faces.append((base+(i+1)%5,base+i,base+6));indices.append(k)
for i in range(7800):
 a=u(-.266,.266);d=u(-.282,.282)
 size=u(.001,.0036)*(.91+.2*cos(43*a-27*d))
 grit(a,d,height(a,d)-.00022,size,random.choices(range(6),weights=[22,23,14,22,5,14])[0])
batch('Grain',palette,v,faces,indices,(x,y,0))
v=[];faces=[];indices=[]
dirtyMats=[swatch('Clump',c) for c in ['674935','543B30','90714E','A28968','BCAB8B']]
for a,d,h,w,l,r in [(0,0,-.003,.029,.022,.017),(-.016,.007,.004,.016,.014,.012),(.017,-.009,.003,.015,.013,.011)]:
 def point(t,f):
  scale=1+.068*sin(5*t+f)*cos(4*f)
  return (a+scale*w*cos(t)*cos(f),d+scale*l*sin(t)*cos(f),h+scale*r*sin(f))
 start=len(v)
 for i in range(13):
  for j in range(22):
   v.append(point(j*tau/22,(i/12-.5)*(pi-.01)))
   if i:
    q=start+(i-1)*22+j; nxt=start+(i-1)*22+(j+1)%22
    faces.append((q,nxt,nxt+22,q+22));indices.append(random.choice([0,0,0,1]))
 for i in range(96):
  grit(*point(u(0,tau),u(-1,1.46)),u(.0013,.0031),random.choice([0,1,2,2,3,4]),True)
dirty=batch('Dirty',dirtyMats,v,faces,indices,(x+.01,y,.164))
assert .065<dirty.dimensions.x<.083 and dirty.dimensions.y<.061
# Open cylindrical bin. Curves wind from the underside towards the inner liner.
bx,by=-1.96,-2.405
body=swatch('Bin','526B62');steel=swatch('Bin','948980');bag=swatch('Bin','222527')
dish('BinBody',bx,by,[(0,.002),(.094,.002),(.099,.007),(.102,.021),(.115,.226),(.115,.244),(.11,.246)],body)
dish('BinBase',bx,by,[(.099,.004),(.102,.006),(.103,.013),(.101,.016)],steel)
dish('BinRim',bx,by,[(.115,.236),(.118,.238),(.118,.247),(.115,.25),(.108,.25),(.106,.247),(.106,.24)],steel)
v=[];faces=[]
for j,(r,z) in enumerate([(.117,.207),(.117,.212),(.116,.242),(.106,.246),(.105,.217),(.091,.028),(.002,.019)]):
 for i in range(144):
  a=i*tau/144
  wave=.0009*sin(31*a+j*.32)+.0005*cos(15*a-2*j)
  drop=(.007*sin(9*a)+.006*cos(4*a)+.002*sin(42*a)) if j<2 else 0
  v.append(((r+wave)*cos(a),(r+wave)*sin(a),z+drop))
  if j:
   k=(j-1)*144+i;l=(j-1)*144+(i+1)%144
   faces.append((k,l,l+144,k+144))
liner=obj('Liner',v,faces,bag);liner.location=(bx,by,0)
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(root/'Art/Care.blend'))
b.ops.export_scene.fbx(filepath=str(root/'Assets/Models/Care.fbx'),axis_forward='-Z',axis_up='Y',apply_scale_options='FBX_SCALE_UNITS',bake_anim=False)
