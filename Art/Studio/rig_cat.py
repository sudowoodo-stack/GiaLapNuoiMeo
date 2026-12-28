"""Run with Blender 5.3 in background on 00_Muc.blend."""
from pathlib import Path
import math
import bpy
import numpy as np
from mathutils import Vector

ctx = bpy.context
src = Path(bpy.data.filepath)
assert src.name == "00_Muc.blend"
meshes = list(ctx.scene.objects)
assert {o.name for o in meshes} == {"Head","Body","Tail","FrontL","FrontR","RearL","RearR"}

def positions(o):
    a = np.empty(len(o.data.vertices)*3, np.float32)
    o.data.vertices.foreach_get("co", a)
    m = np.array(o.matrix_world)
    return a.reshape(-1,3) @ m[:3,:3].T + m[:3,3]

original = {o.name: positions(o) for o in meshes}
data = bpy.data.armatures.new("Muc_Rig")
rig = bpy.data.objects.new(data.name, data)
ctx.collection.objects.link(rig)
rig.show_in_front = True
data.display_type = 'OCTAHEDRAL'
bpy.ops.object.select_all(action='DESELECT')
ctx.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")

def bone(name, a, b, parent="root", deform=True):
    e = data.edit_bones.new(name)
    e.head, e.tail = a, b
    if parent:
        e.parent = data.edit_bones[parent]
        e.use_connect = deform and parent != "root" and (e.parent.tail-e.head).length < 1e-6
    e.use_deform = deform
    e.align_roll(Vector((1,0,0)).cross(e.tail-e.head))
    return name

bone("root",(0,0,0),(0,.105,0),None,False)
points = [(0,.202,.23),(0,.095,.234),(0,-.024,.242),(0,-.135,.247),(0,-.194,.291),(0,-.287,.291)]
spine = ["spine.01","spine.02","spine.03","neck","head"]
for i,n in enumerate(spine):
    bone(n,points[i],points[i+1],spine[i-1] if i else "root")
bone("jaw",(0,-.232,.268),(0,-.299,.257),"head")
curve = [(0,.216,.222),(.006,.259,.266),(.011,.281,.315),(.016,.292,.365),(.013,.295,.417),(.011,.287,.468),(.004,.266,.514),(-.009,.231,.551),(-.014,.201,.59)]
tails = []
for a,b in zip(curve,curve[1:]):
    tails.append(bone(f"tail.{len(tails)+1:02}",a,b,tails[-1] if tails else spine[0]))

legs = {}
for side,s in [('L',1),('R',-1)]:
    bone("ear."+side,(s*.049,-.196,.332),(s*.09,-.177,.436),"head")
    for part,z in [('upper',.313),('lower',.294)]:
        bone("lid_"+part+"."+side,(s*.034,-.249,.303),(s*.034,-.268,z),"head")
    for part,y,knee,ankle,d,base in [('front',-.133,-.108,-.135,1,spine[2]),('rear',.163,.12,.168,-1,spine[0])]:
        suffix = part+"."+side
        x = .05*s
        hip = (x,y,.235)
        mid = (x,knee,.137)
        foot = (x,ankle,.043)
        upper = bone("upper_"+suffix,hip,mid,base)
        lower = bone("lower_"+suffix,mid,foot,upper)
        paw = bone("paw_"+suffix,foot,(x,ankle-.061,.022),lower)
        target = bone("foot_ik_"+suffix,foot,(x,ankle+.055,.043),"root",False)
        pole = bone("pole_"+suffix,(x,knee+d*.22,.137),(x,knee+d*.22+.038,.137),"root",False)
        bone("orientation_"+suffix,foot,(x,ankle-.061,.022),target,False)
        legs[part.title()+side] = (upper,lower,paw,target,pole,base)
bpy.ops.object.mode_set(mode="OBJECT")
pb = rig.pose.bones
for n in pb:
    n.rotation_mode = 'XYZ'
    if not n.bone.use_deform:
        n.bone.color.palette = 'THEME04'
for upper,lower,paw,target,pole,_ in legs.values():
    ik = pb[lower].constraints.new("IK")
    ik.target = ik.pole_target = rig
    ik.subtarget, ik.pole_subtarget = target,pole
    ik.chain_count = 2
    ik.use_stretch = False
    rot = pb[paw].constraints.new("COPY_ROTATION")
    rot.target,rot.subtarget = rig,"orientation_"+target[8:]
    def error(angle):
        ik.pole_angle = angle
        ctx.view_layer.update()
        return (pb[lower].head-data.bones[lower].head_local).length
    ik.pole_angle = min([0,math.pi/2,-math.pi/2,math.pi],key=error)
    ctx.view_layer.update()
    assert error(ik.pole_angle)<1e-4
    pb[target].location.z = .024
    ctx.view_layer.update()
    assert (pb[lower].tail-pb[target].head).length < .001
    pb[target].location.z = 0
ctx.view_layer.update()

def ramp(v,lo,hi):
    t = np.clip((v-lo)/(hi-lo),0,1)
    return t*t*(3-2*t)

def chain(names,v,joins,width):
    prev = 1
    for n,j in zip(names,joins):
        w = ramp(v,j-width,j+width)
        yield n,prev-w
        prev = w
    yield names[-1],prev

def weights(o,p):
    x,y,z = p.T
    if o.name in legs:
        a,b,c,_,_,base = legs[o.name]
        return dict(chain([c,b,a,base],z,[.049,.137,.235],.035))
    if o.name == "Body":
        return dict(chain(spine[:4],-y,[-.095,.024,.15],.06))
    if o.name == "Tail":
        # Project onto the sampled tail axis, smoothing across neighboring joints.
        length = 0
        dist = np.full(len(p),np.inf)
        u = np.zeros(len(p))
        joins = []
        for a,b in zip(curve,curve[1:]):
            delta = np.subtract(b,a)
            size = np.linalg.norm(delta)
            t = np.clip(((p-a)@delta)/size**2,0,1)
            r = np.sum((p-a-t[:,None]*delta)**2,axis=1)
            u = np.where(r<dist,length+t*size,u)
            dist = np.minimum(dist,r)
            length += size
            joins.append(length)
        return dict(chain(tails,u,joins[:-1],.031))
    w = {"jaw": ramp(-y,.24,.285)*ramp(-z,-.271,-.257)*ramp(-abs(x),-.045,-.019)}
    rim = np.zeros(len(p),bool)
    rim[[i for f in o.data.polygons if f.material_index==4 for i in f.vertices]] = True
    for side,s in [('L',1),('R',-1)]:
        w["ear."+side] = ramp(s*x,.015,.05)*ramp(z,.326,.371)
        eye = rim*ramp(s*x,.011,.019)*ramp(z,.282,.293)
        top = ramp(z,.301,.306)
        w["lid_upper."+side] = eye*top
        w["lid_lower."+side] = eye*(1-top)
    w["head"] = 1-sum(w.values())
    return w

for o in meshes:
    o.parent = rig
    groups = weights(o,original[o.name])
    assert np.allclose(sum(groups.values()),1)
    for name,w in groups.items():
        assert w.min() >= -1e-6 and w.max() > 0, name
        g = o.vertex_groups.new(name=name)
        # Batch equal weights at 10-bit precision to avoid per-vertex RNA calls.
        q = np.rint(w*1024).astype(np.int32)
        order = q.argsort(kind="stable")
        for ids in np.split(order,np.flatnonzero(np.diff(q[order]))+1):
            if q[ids[0]]:
                g.add(ids.tolist(),float(q[ids[0]])/1024,'REPLACE')
    mod = o.modifiers.new("Muc_Rig","ARMATURE")
    mod.object = rig
    mod.use_deform_preserve_volume = True
rig.location.y = .4
ctx.view_layer.update()
dg = ctx.evaluated_depsgraph_get()
for o in meshes:
    err = np.max(np.abs(positions(o.evaluated_get(dg))-original[o.name]-(0,.4,0)))
    print(o.name, "rest error",err)
    assert err < .0001,(o.name,err)
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(src.with_name("01_Muc_Rig.blend")),compress=True)
