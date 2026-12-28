"""Original apartment lift. Blender 5.3 -b -P Art/Lift/build.py. Metres, Blender +Y faces doors."""
from pathlib import Path
src=(Path(__file__).resolve().parents[1]/'Shop/build.py').read_text(encoding='utf8')
exec(src[:src.index('def icon(')])
exec(src[src.index('@cache\ndef material'):src.index('for key,value in data.items():bake')].replace('Shop_', 'Lift_'))
font=bpy.data.fonts.load('C:/Windows/Fonts/arialbd.ttf')
curve.font=font
def finish(name,pivot):
    bake(name,pivot,data)
    data.clear()
def disk(m,x,y,z,r,h=.003):
    lathe(m,(x,y,z),[(0,r),(.67*h,r),(h,r-.0004)],32,(0,-1,0))

steel='Inox_C3C2B9';rim='Inox_757978';dark='Inox_434A4B';brass='Brass_C9A667'
coal='Graphite_151D22';light='Glow_FFF1D5';led='Glow_FFA849';milk='Linen_F2EAD7'
wood=['Walnut_7E442D','Walnut_814931','Walnut_894E33','Walnut_76402B']
for s,name in [(-1,'DoorL'),(1,'DoorR')]:
    x=s*.31
    B(steel,x,1.2,1.06,.613,.052,2.118,.005)
    B(dark,.0036*s,1.201,1.06,.007,.036,2.117,.001)
    for z in [.189,1.636,1.652]:
        B(rim,x,1.1738,z,.601,.001,.003)
    for z in [.197,1.644]:
        B(brass,x,1.173,z,.6,.002,.006)
    for k in range(2):
        B(rim,s*(.545+.008*k),1.1738,1.06,.002,.001,2.10)
    finish(name,(x,1.2,1.06))

for digit in range(1,6):
    text(led,0,1.116,2.248,str(digit),.117,.083)
    finish('Floor'+str(digit),(0,1.116,2.248))

for i in range(1,7):
    x=.809+.135*((i-1)%2);z=1.08+.12*((i-1)//2)
    disk(rim,x,1.094,z,.043,.007)
    disk(led if i in (1,5) else steel,x,1.087,z,.038,.005)
    disk(coal,x,1.082,z,.034,.007)
    text(milk,x,1.074,z,str(i),.035,.034)
    if i==1:
        mesh(brass,[(x-.058-r*sin(j*pi/5),1.091,z+r*cos(j*pi/5)) for j,r in enumerate([.011,.005]*5)],[tuple(range(10))])
    for dot in ['1','12','14','145','15','124'][i-1]:
        col,row=divmod(int(dot)-1,3)
        disk(milk,x+.005*(col-.5),1.074,z-.021-.005*row,.0015,.001)
    finish('Button'+str(i),(x,1.075,z))

# Inlaid floor, recessed runner and thresholds.
B(dark,0,0,-.033,2.31,2.46,.043)
for j in range(4):
    for k in range(4):
        B(C(['Stone_D8CDB8','Stone_DCD1BE']),-.69+.46*j,-.735+.49*k,-.012,.458,.488,.024,.001)
for s in (-1,1):
    B(dark,s*1.02,0,-.012,.198,2.31,.024)
    B(dark,0,s*1.066,-.012,1.84,.17,.024)
    B(brass,s*.946,0,0,.008,2.01,.001)
    B(brass,0,s*1.005,0,1.898,.009,.001)
B(rim,0,1.184,-.008,1.237,.128,.016)
for j in range(6):B(dark,0,1.132+.019*j,0,1.228,.007,.001)

# Walnut veneer and recessed brass reveals, repeated on the rear panel.
for side in (-1,0,1):
    def wall(m,u,d,z,w,th,h,b=0):
        if side:B(m,side*(1.124-d),u,z,th,w,h,b)
        else:B(m,u,-1.207+d,z,w,th,h,b)
    wall(coal,0,-.017,1.226,2.415,.034,2.465)
    for i in range(6):
        p=(i-2.5)*.371
        wall(steel,p,.011,1.22,.367,.022,2.426,.003)
        for k in range(14):
            wall(C(wood),p+(k-6.5)*.0258,.023,1.31,.02582,.005,1.972)
        for u in [-.175,.175]:wall(brass,p+u,.026,1.31,.004,.002,1.98)
    for z,h,m in [(.089,.137,rim),(.262,.014,brass),(.334,.013,dark),(2.289,.014,brass),(2.399,.047,rim)]:
        wall(m,0,.028,z,2.225,.012,h,.002)
    def rail(u,d,z=.916):
        return (side*(1.124-d),u,z) if side else (u,-1.207+d,z)
    for u in [-.88,0,.88]:
        rod(rim,rail(u,.023),rail(u,.046),.04)
        rod(steel,rail(u,.046),rail(u,.107),.016)
    rod(steel,rail(-.97,.106),rail(.97,.106),.025,n=32)
    for i in [-1,1]:
        rod(brass,rail(i*.957,.106),rail(i*.966,.106),.026,n=32)
        ball(steel,*rail(i*.97,.106),.024,.024,.024)

for s in (-1,1):
    B(steel,s*.862,1.15,1.222,.504,.045,2.44,.005)
    B(rim,s*.612,1.147,1.06,.03,.049,2.12,.004)
    B(brass,s*.653,1.125,1.22,.009,.006,2.427)
    B(brass,s*1.074,1.125,1.22,.009,.006,2.427)
    B(wood[1],s*.696,1.126,1.22,.046,.006,2.425)
B(steel,0,1.15,2.28,1.223,.046,.326,.004)
B(dark,0,1.126,2.12,1.25,.005,.022,.002)
B(brass,0,1.125,2.248,.395,.009,.189,.004)
B(coal,0,1.12,2.248,.383,.006,.177,.002)
text(milk,-.124,1.116,2.249,'TẦNG',.022,.085)
for z in [2.211,2.286]:B(brass,.12,1.116,z,.063,.003,.004)
text(milk,.12,1.116,2.247,'A',.04,.04)

# Etched safety placard and crossed-out cigarette.
B(rim,-.867,1.12,1.469,.306,.016,.484,.007)
B(milk,-.867,1.111,1.469,.29,.004,.466,.002)
red='Safety_B93826'
for i,(t,z,h,col) in enumerate([('AN TOÀN',1.665,.028,red),('Không sử dụng',1.599,.022,coal),('thang máy khi',1.562,.022,coal),('có hỏa hoạn',1.525,.022,coal),('CẤM HÚT THUỐC',1.273,.021,red)]):
    text(col,-.867,1.108,z,t,h,.25)
disk(red,-.867,1.107,1.391,.073)
disk(milk,-.867,1.103,1.391,.063)
B(coal,-.867,1.098,1.38,.085,.003,.012)
for x in [-.83,-.842]:B(coal,x,1.098,1.406,.005,.003,.03)
B(red,-.867,1.095,1.391,.139,.003,.011,0,(0,.76,0))

# Controls, speaker, status, capacity, emergency and door buttons.
B(dark,.875,1.115,1.243,.292,.029,1.287,.006)
B(coal,.875,1.099,1.243,.278,.012,1.268,.005)
for x in [.759,.99]:
    for z in [.642,1.841]:
        disk(steel,x,1.093,z,.005)
        B(dark,x,1.089,z,.006,.001,.001)
for i in range(11):
    for j in range(4):disk(rim,.875+.014*(i-5),1.092,1.75+.013*j,.0034,.001)
text(milk,.875,1.092,1.662,'CHUNG CƯ',.024,.209)
text(brass,.875,1.092,1.585,'AN BÌNH',.043,.213)
text(milk,.875,1.092,1.491,'750 kg   /   10 người',.018,.218)
for z in [1.445,.988,.818]:B(brass,.875,1.092,z,.226,.002,.002)
for x,txt in [(.809,'<|>'),(.944,'>|<')]:
    disk(rim,x,1.092,.904,.039,.01)
    disk(coal,x,1.081,.904,.034,.003)
    text(milk,x,1.077,.904,txt,.026,.053)
disk(brass,.875,1.092,.729,.037,.01)
text(coal,.875,1.081,.729,'SOS',.021,.052)

# Indirect perimeter lighting and downlights.
B(rim,0,0,2.479,2.31,2.47,.058)
B(milk,0,0,2.443,1.541,2.01,.025,.008)
for s in [-1,1]:
    B(light,.811*s,0,2.432,.063,2.132,.017,.003)
    B(light,0,1.036*s,2.432,1.57,.06,.017,.003)
    for y in [-.81,0,.81]:
        lathe(dark,(s*.968,y,2.422),[(0,.074),(.03,.081)],32)
        lathe(light,(s*.968,y,2.42),[(0,.056),(.003,.057)],32)
for i in range(23):
    B(coal,(i-11)*.029,-.899,2.43,.011,.106,.003,.001)
finish('Cabin',(0,0,0))

# Small landing visible through the opened doors.
teal='Enamel_235250'
for n in [1,5]:
    text(milk,.428,3.56,1.545,str(n),.342,.304)
    text(milk,.428,3.56,1.258,'SẢNH' if n==1 else 'CĂN HỘ',.047,.289)
    finish('Lobby'+str(n),(.428,3.56,1.545))
B(rim,0,2.47,-.04,3.9,2.44,.044)
for i in range(6):
    for j in range(4):
        B(C(['Stone_D8CDB8','Stone_DCD1BE']),.64*(i-2.5),1.552+.604*j,-.012,.637,.601,.024,.001)
B(milk,0,3.655,1.36,3.9,.09,2.72)
B(milk,0,2.47,2.73,3.9,2.44,.06)
for s in [-1,1]:
    B(milk,s*1.915,2.47,1.36,.061,2.44,2.72)
    B(teal,s*1.886,2.47,.482,.031,2.44,.964)
    B(brass,s*1.862,2.47,.966,.023,2.44,.025)
    B(milk,s*1.275,1.287,1.34,1.34,.068,2.68)
    lathe(light,(s*.669,2.29,2.676),[(0,.113),(.03,.116)],32)
B(milk,0,1.287,2.405,1.22,.068,.568)
B(teal,0,3.596,.47,3.81,.03,.94)
B(brass,0,3.579,.95,3.81,.021,.024)
B(dark,0,3.574,.057,3.81,.043,.114)
for i in range(15):
    B(wood[i%4],.195+.043*i,3.576,1.408,.04,.024,2.592,.002)
B(brass,.428,3.566,1.528,.448,.003,.867,.001)
B(teal,.428,3.563,1.528,.423,.003,.848,.001)
text(brass,.428,3.56,1.861,'TẦNG',.059,.247)
for z in [1.333,1.778]:B(brass,.428,3.56,z,.278,.002,.006)
# Paneled corridor door, lever and lock.
B(wood[3],-.532,3.556,1.116,1.16,.09,2.232,.009)
B(coal,-.532,3.504,1.064,1.026,.02,2.128)
B(wood[1],-.532,3.491,1.059,1.006,.022,2.106,.005)
for z,h in [(.436,.534),(1.411,1.087)]:
    B(wood[2],-.532,3.473,z,.741,.025,h,.01)
    B(wood[0],-.532,3.459,z,.691,.019,h-.052,.008)
disk(brass,-.532,3.448,1.535,.017)
disk(coal,-.532,3.443,1.535,.01)
B(dark,-.137,3.464,1.008,.069,.035,.286,.012)
rod(brass,(-.137,3.45,1.043),(-.137,3.375,1.043),.018)
rod(brass,(-.137,3.375,1.043),(-.264,3.375,1.043),.016)
disk(brass,-.137,3.445,.943,.017)
B(coal,-.137,3.44,.943,.003,.007,.018)
B(rim,-.532,3.045,.006,1.14,.68,.012,.004)
B(dark,-.532,3.045,.013,1.074,.61,.005,.002)
for j in range(31):B(rim,-.532,2.758+.019*j,.016,1.035,.006,.002)
# Ceramic planter and arched leaves.
lathe('Pot_BE643E',(.814,3.062,.002),[(0,.148),(.021,.154),(.362,.211),(.378,.222),(.413,.222),(.421,.196)],48)
lathe(wood[3],(.814,3.062,.424),[(0,.193),(.008,.193)],32)
for j in range(41):
    a=j*2.399
    sideways=V((-sin(a),cos(a),0))
    out=V((cos(a),sin(a),0))
    stem=V((.814,3.062,.432))+out*U(.025,.109)
    spread=U(.089,.437)
    high=1.05-spread+U(-.125,.158)
    pts=[];fs=[]
    for k in range(12):
        t=k/11
        mid=stem+t**1.5*spread*out+V((0,0,high*(t-.81*t**4*spread)))
        w=.064*sin(pi*t)**.77+.002
        pts.extend([mid-sideways*w,mid+out*w*.54,mid+sideways*w])
        if k:
            for q in [3*k-3,3*k-2]:fs.append((q,q+1,q+4,q+3))
    leaf=C(['Leaf_35563A','Leaf_608148','Leaf_4F7139'])
    mesh(leaf,pts,fs,True)
    mesh(leaf,pts,[f[::-1] for f in fs],True)
finish('Landing',(0,0,0))
bpy.data.objects.remove(label,do_unlink=True)
for mat in bpy.data.materials:
    if mat.name.startswith(('Lift_Inox','Lift_Brass')):
        bs=mat.node_tree.nodes.get('Principled BSDF')
        bs.inputs['Metallic'].default_value=.64
        bs.inputs['Roughness'].default_value=.39
assert len(scene.objects)==17 and all(ob.data.uv_layers.active for ob in scene.objects)
print('Lift triangles',sum(len(p.vertices)-2 for ob in scene.objects for p in ob.data.polygons))
bpy.ops.export_scene.fbx(filepath=str(root.parents[1]/'Assets/Models/Lift.fbx'),object_types={'MESH'},axis_forward='-Z',axis_up='Y',apply_scale_options='FBX_SCALE_UNITS',bake_anim=False,add_leaf_bones=False)
for n in range(1,5):scene.objects['Floor'+str(n)].hide_render=True
scene.objects['Lobby1'].hide_render=True
scene.render.engine='CYCLES'
scene.cycles.samples=4
scene.cycles.use_denoising=True
scene.render.resolution_x=1152
scene.render.resolution_y=648
scene.render.resolution_percentage=100
bpy.ops.object.light_add(type='AREA',location=(0,0,2.36))
bulb=bpy.context.object.data
bulb.energy=58
bulb.size=1.55
bulb.color=(1,.89,.75)
bpy.ops.object.camera_add()
cam=bpy.context.object
scene.camera=cam
for name,pos,target,lens in [('Front',(0,-.52,1.54),(0,1.2,1.33),15),('Panel',(.54,.45,1.43),(.875,1.12,1.36),19),('Open',(0,-.52,1.54),(0,1.2,1.33),16)]:
    if name=='Open':
        scene.objects['DoorL'].location.x-=.62
        scene.objects['DoorR'].location.x+=.62
        bpy.ops.object.light_add(type='AREA',location=(0,2.11,2.61))
        bpy.context.object.data.energy=83
    cam.location=pos
    cam.data.lens=lens
    cam.rotation_euler=(V(target)-V(pos)).to_track_quat('-Z','Y').to_euler()
    scene.render.filepath=str(root/(name+'.png'))
    bpy.ops.render.render(write_still=True)
