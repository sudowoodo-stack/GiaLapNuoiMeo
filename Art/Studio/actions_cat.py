"""Blender 5.3 -b 02_Muc_Face.blend -P actions_cat.py"""
import bpy
from math import sin, cos, pi, radians
from mathutils import Vector, Quaternion
from pathlib import Path

src = Path(bpy.data.filepath)
assert src.name == '02_Muc_Face.blend'
ctx = bpy.context
scene = ctx.scene
scene.render.fps = 30
scene.render.fps_base = 1
rig = bpy.data.objects['Muc_Rig']
pb = rig.pose.bones
ad = rig.animation_data_create()
assert not ad.action and not ad.nla_tracks
expr = [k for k in rig.keys() if k.startswith('Expr_')]
assert len(expr)==9
feet = [part+'.'+side for part in ('front','rear') for side in 'LR']
tails = [f'tail.{i:02}' for i in range(1,9)]
spines = ['spine.01','spine.02','spine.03']
for n in tails:
    pb[n].rotation_mode='QUATERNION'

def key(n,path,v):
    b = pb[n]
    setattr(b,path,v)
    b.keyframe_insert(data_path=path,frame=f,group=n)

def rotate(n,x=0,y=0,z=0):
    key(n,'rotation_euler',tuple(map(radians,(x,y,z))))

def foot(n,y=0,z=0,x=0,pitch=0):
    key('foot_ik_'+n,'location',(x,y,z))
    rotate('foot_ik_'+n,pitch)

def body(dz=0,p=(0,0,0),look=0,yaw=0,tilt=0,dx=0,dy=0,sway=0,roll=0,breath=0):
    key(spines[0],'location',pb[spines[0]].bone.matrix_local.to_3x3().transposed() @ Vector((dx,dy,dz)))
    for n,a,w in zip(spines,p,(1,-1.45,.45)):
        rotate(n,a,w*roll,w*sway)
    key(spines[2],'scale',(1+breath,1,1+breath*.18))
    rotate('neck',.42*(look-sum(p)),0,-yaw*.32)
    rotate('head',.58*(look-sum(p)),tilt,-yaw*.68)

def face(**values):
    for k in expr:
        rig[k] = float(values.get(k[5:],0))
        rig.keyframe_insert(data_path='["'+k+'"]',frame=f,group='Expressions')

def tail(t,amp=1,curve=0,wrap=0,pelvis=0):
    # Parallel transport along the wrap so the tail doesn't twist at the rump.
    directions = [(1,-.04,-.555),(1,-.27,-.4),(.76,-.68,-.27),(.36,-.95,-.08),
                  (.03,-1,0),(-.12,-1,-.02),(-.33,-1,-.02),(-.55,-1,-.07)]
    parent = Quaternion((1,0,0),radians(pelvis))
    for i,n in enumerate(tails):
        b = pb[n].bone
        rest = b.matrix_local.to_quaternion()
        wave = Quaternion((0,0,1),radians(amp*(6+1.25*i)*sin(t-.76*i)))
        q = wave @ Quaternion((1,0,0),radians(amp*2*cos(t-.61*i)-curve*(10 if i<4 else -4)))
        if wrap:
            base = parent @ rest
            turn = (base @ Vector((0,1,0))).rotation_difference(Vector(directions[i]).normalized())
            local = base.inverted() @ turn @ base
            parent = turn @ parent
            q = q.slerp(local,wrap)
        key(n,'rotation_quaternion',q)

def peak(a,b,c):
    return max(0,min((f-a)/(b-a),(c-f)/(c-b),1))

def idle():
    phase = (f-1)*2*pi/120
    air = (1-cos(phase*2))*.5
    body(-.003+air*.0015,(0,0,-air*.65),-1.4*air,2*sin(phase),breath=.019*air)
    tail(phase,.72)
    face(Blink_L=peak(35,46,57),Blink_R=peak(36,46,58),Ears_Twitch=peak(82,86,94))

def walk():
    phase = (f-1)*2*pi/36
    body(-.009+.0025*cos(2*phase),(.6*cos(phase*2),0,-1.2*cos(phase*2)),
         .55*cos(2*phase),1.4*sin(phase),dx=.005*sin(phase),sway=3.4*cos(phase),roll=2*sin(phase))
    for n,offset in zip(feet,(9,27,0,18)):
        u = ((f-1-offset)%36)/36
        if u<.39:
            v = u/.39
            foot(n,.046*cos(pi*v),.038*sin(pi*v)**2,pitch=-8*sin(2*pi*v)*sin(pi*v)**2)
        else:
            foot(n,.046*(2*(u-.39)/.61-1))
    tail(phase,.48)
    face(Whiskers_Forward=.18)

def sit():
    a = min(1,max(0,(f-8)/36))
    up = min(1,max(0,(f-38)/25))
    meow = peak(62,72,84)
    body(-.0855*a,(-11*a,-5*a,0),-22*up,9*up,5*up,dy=-.009*a)
    for n in feet:
        front = n.startswith('front')
        slide = min(1,max(0,(f-23)/20 if front else (f-9)/21))
        foot(n,(.005 if front else -.109)*slide,.023*peak(9,18,30) if not front else .018*peak(23,32,43))
    tail(f*.04,.55,wrap=min(1,max(0,(f-10)/47)),pelvis=-11)
    face(Mouth_Meow=.92*meow,Whiskers_Forward=.56*up,Ears_Twitch=peak(48,53,59),Pupil_Dilate=.36*up)

def stretch():
    a = max(0,min((f-6)/30,(94-f)/28,1))
    yawn = peak(33,53,74)
    body(-.001*a,(0,6.5*a,6.5*a),9*a-18*yawn,tilt=-3*yawn,dy=.013*a)
    for n in feet:
        if n.startswith('front'):
            foot(n,-.103*a,.019*(peak(7,19,33)+peak(68,81,94)),(.014 if n.endswith('L') else -.014)*a)
    tail(f*.056,.61,.86*a)
    face(Mouth_Yawn=yawn,Squint_Happy=.97*yawn,Ears_Back=.28*yawn)

def pounce():
    low = peak(1,25,34)
    air = peak(30,40,52)
    land = peak(47,55,74)
    wiggle = low*sin((f-1)*pi/5)
    travel = min(1,max(0,(f-28)/24))
    key('root','location',(0,-.31*travel,.103*(4*travel*(1-travel))))
    body(-.028*low-.029*land-.009*air,(1.6*low,-2.4*air+3*land,2*low),
         7*low-9*air+9*land,dx=.013*wiggle,dy=.017*low,sway=4*wiggle)
    for n in feet:
        front = n.startswith('front')
        reach = peak(25,39,50) if front else peak(31,42,54)
        foot(n,(-.102 if front else .088)*reach,.052*reach, pitch=(11 if front else -15)*reach)
    tail(f*.12,.87,1.35*air)
    face(Pupil_Dilate=min(1,low+peak(15,34,71)),Whiskers_Forward=min(1,low+air),Ears_Back=.55*air,
         Blink_L=peak(50,54,59),Blink_R=peak(50,54,59))

specs = [('Cat_Idle_Breathing',121,idle,5,[35,36,46,57,58,82,86,94]),
         ('Cat_Walk_Cycle',37,walk,2,[10,28]),
         ('Cat_Sit_And_LookUp',90,sit,4,[8,18,30,32,38,43,44,48,53,57,59,62,63,72,84]),
         ('Cat_Stretch',100,stretch,5,[6,7,19,33,36,53,66,68,74,81,94]),
         ('Cat_Playful_Pounce',75,pounce,2,[28,30,34,40,42,50,52,54,74])]
for name,end,pose,step,extra in specs:
    action = bpy.data.actions.new(name)
    action.use_fake_user = True
    ad.action = action
    for f in sorted(set(range(1,end,step))|set(extra)|{end}):
        if f==1:
            key('root','location',(0,0,0))
            for n in feet:
                foot(n)
        pose()
    slot = ad.action_slot
    bag = action.layers[0].strips[0].channelbag(slot)
    for fc in bag.fcurves:
        for k in fc.keyframe_points:
            k.interpolation = 'BEZIER'
            k.handle_left_type = k.handle_right_type = 'AUTO_CLAMPED'
        fc.update()
        if pose in (idle,walk):
            assert abs(fc.evaluate(1)-fc.evaluate(end))<1e-5
            if len(fc.keyframe_points)>2:
                fc.modifiers.new('CYCLES')
                fc.update()
    ad.action = None
    track = ad.nla_tracks.new()
    track.name = name
    strip = track.strips.new(name,1,action)
    strip.action_slot = slot
    strip.extrapolation = 'HOLD_FORWARD'
    track.mute = True

def select(name):
    for track in ad.nla_tracks:
        track.mute = track.name != name
    rig.update_tag()

assert len(ad.nla_tracks)==5
for name,end,pose,_,_ in specs:
    frames = range(1,end+1)
    worst,lowest = 0,0
    select(name)
    for f in frames:
        scene.frame_set(f)
        dg = ctx.evaluated_depsgraph_get()
        r = rig.evaluated_get(dg)
        bones = r.pose.bones
        err = max((bones['paw_'+n].head-bones['foot_ik_'+n].head).length for n in feet)
        z = {o.name:round(min((o.matrix_world @ Vector(v)).z for v in o.evaluated_get(dg).bound_box),4) for o in scene.objects if o.type=='MESH'}
        if pose==sit and f>=57:
            assert abs(z['Tail'])<.001
        worst = max(err,worst)
        lowest = min(min(z.values()),lowest)
        assert bones['head'].head.z>.12
    print(name,worst,lowest)
    assert worst < .001 and lowest >= -.001
select(specs[0][0])
scene.frame_start,scene.frame_end = 1,120
scene.frame_set(1)
ctx.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(src.with_name("03_Muc_Actions.blend")),compress=True)
