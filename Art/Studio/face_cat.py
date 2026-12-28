import bpy, numpy as np
from pathlib import Path
ctx = bpy.context
rig = bpy.data.objects["Muc_Rig"]
head = bpy.data.objects["Head"]
mesh = head.data
matrix = np.array(rig.matrix_world.inverted() @ head.matrix_world)
basis = np.empty(len(mesh.vertices)*3,np.float32)
mesh.vertices.foreach_get("co",basis)
basis = basis.reshape(-1,3)
p = basis @ matrix[:3,:3].T + matrix[:3,3]
x,y,z = p.T
mat = np.full(len(p),-1)
for f in mesh.polygons:
    mat[list(f.vertices)] = f.material_index

src = Path(bpy.data.filepath)
assert src.name == '01_Muc_Rig.blend'
def original(name):
    a = np.empty_like(basis)
    mesh.shape_keys.key_blocks[name].data.foreach_get("co",a.ravel())
    return (a-basis) @ matrix[:3,:3].T
names = []
def add(name,d,limit=None):
    name = 'Expr_'+name
    assert np.isfinite(d).all() and np.max(abs(d)) > .001
    key = head.shape_key_add(name=name,from_mix=False)
    coords = (basis + d @ np.linalg.inv(matrix[:3,:3]).T).astype(np.float32)
    key.data.foreach_set('co',coords.ravel())
    rig[name] = 0.0
    rig.id_properties_ui(name).update(min=0.,max=1.,default=0.)
    names.append(name)
    drv = key.driver_add("value").driver
    for label,prop in [('v',name),('other',limit)]:
        if prop:
            var = drv.variables.new()
            var.name = label
            var.type = 'SINGLE_PROP'
            var.targets[0].id = rig
            var.targets[0].data_path = '["'+prop+'"]'
    drv.expression = "v*(1-other)" if limit else "v"

def ramp(v,a,b):
    t = np.clip((v-a)/(b-a),0,1)
    return t*t*(3-2*t)

ax = abs(x)
rim = (mat==4)&(z>.29)
eye = (mat>=7)&(mat<=11)
arch = np.clip(1-((ax-.0345)/.018)**2,0,1)
blink = original("Blink")
for side,sign in [('L',1),('R',-1)]:
    add('Blink_'+side,blink*(x*sign>0)[:,None],'Expr_Squint_Happy')
happy = blink.copy()
happy[rim,2] += .002*arch[rim]
happy[:,2] += .0025*(mat<4)*ramp(-y,.215,.26)*ramp(ax,.013,.032)*ramp(ax,.086,.05)*ramp(z,.245,.285)*ramp(z,.295,.286)
add('Squint_Happy',happy)
d = np.zeros_like(p)
pupil = mat==10
d[pupil,0] = .38*(ax[pupil]-.034)*np.sign(x[pupil])
d[pupil,1] = .29*d[pupil,0]*np.sign(x[pupil])-.00015
add('Pupil_Dilate',d)

ear = ramp(ax,.012,.043)*ramp(z,.318,.373)*ramp(y,-.27,-.222)
add("Ears_Twitch",original("EarFlick"),"Expr_Ears_Back")
def ears_back(angle,spread):
    a = ear*angle
    d = np.zeros_like(p)
    d[:,0] = spread*ear*np.sign(x)
    d[:,1] = (y+.197)*(np.cos(a)-1)-(z-.333)*np.sin(a)
    d[:,2] = (y+.197)*np.sin(a)+(z-.333)*(np.cos(a)-1)
    add('Ears_Back',d)
ears_back(-.94,.027)

# The source mouth consists of two tapered Kohl tubes with seven points per ring.
lip = np.r_[118258:118286,192577:192605]
assert np.all(mat[lip]==4) and z[lip].max()<.261
chin = (mat<4)*ramp(-y,.235,.284)*ramp(ax,.048,.018)*ramp(z,.264,.247)*ramp(z,.17,.232)
for name,gap,width in [('Mouth_Meow',.012,.011),('Mouth_Yawn',.032,.021)]:
    d = np.zeros_like(p)
    d[:,2] = -gap*chin
    d[:,1] = .24*gap*chin
    for ring in lip.reshape(-1,7):
        dz = z[ring]-z[ring].mean()
        lower = ramp(dz,.0005,-.0005)
        span = np.sqrt(max(0,1-(ax[ring].mean()/width)**2))
        d[ring,2] = -gap*span*lower
        d[ring,1] = -.004*span+.14*gap*span*lower
    add(name,d,'Expr_Mouth_Yawn' if gap<.02 else None)
whisker = mat==12
d = np.zeros_like(p)
length = np.maximum(ax[whisker]-.021,0)
d[whisker,0] = np.sign(x[whisker])*length*(np.cos(.39)-1)
d[whisker,1] = -length*np.sin(.39)
add('Whiskers_Forward',d)

def update():
    rig.update_tag()
    ctx.view_layer.update()
    return head.evaluated_get(ctx.evaluated_depsgraph_get())
def coords():
    a = np.empty_like(basis)
    update().data.vertices.foreach_get('co',a.ravel())
    return a
rest = coords()
for name in names:
    rig[name] = 1.
    v = coords()
    assert mesh.shape_keys.key_blocks[name].value == 1. and np.isfinite(v).all()
    assert abs(v-rest).max()>.001,name
    if 'Blink' in name:
        moving = eye & (x*(1 if name.endswith('L') else -1)>0)
        assert np.allclose(v[moving]-rest[moving],(0,0,0),atol=1e-5)
    rig[name] = 0.
assert np.allclose(coords(),rest,atol=1e-6)
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(src.with_name("02_Muc_Face.blend")),compress=True)
