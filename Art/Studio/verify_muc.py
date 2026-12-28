"""blender -b Art/Studio/Muc.blend --python-exit-code 1 -P Art/Studio/verify_muc.py"""
import bpy as b
from mathutils import Vector

scene=b.context.scene
rig=scene.objects['Muc_Rig']
face=scene.objects['Head']
cat=b.data.collections['Char_Muc']
tracks=rig.animation_data.nla_tracks
steps={'Cat_Idle_Breathing':(121,46),'Cat_Walk_Cycle':(37,6),'Cat_Sit_And_LookUp':(90,72),
       'Cat_Stretch':(100,53),'Cat_Playful_Pounce':(75,40)}
assert scene.render.fps==30 and scene.render.fps_base==1
assert (rig.location-Vector((0,.4,0))).length<1e-5
assert len(tracks)==len(steps) and sum(not t.mute for t in tracks)==1
assert len([bone for bone in rig.data.bones if bone.name.startswith('tail.')])==8
assert len([c for bone in rig.pose.bones for c in bone.constraints if c.type=='IK'])==4
assert len(face.data.shape_keys.animation_data.drivers)==9
coat=[o for o in cat.objects if o.type=='CURVES']
assert len(coat)==7 and sum(len(o.data.curves) for o in coat)==684214
print('Rig',len(rig.data.bones),'bones, 4 IK, 9 expressions, 684214 strands')
for t in tracks:
    end,sample=steps[t.name]
    assert len(t.strips)==1
    a=t.strips[0].action
    assert a.name==t.name and a.use_fake_user and tuple(a.frame_range)==(1,end)
    channels=a.layers[0].strips[0].channelbags[0].fcurves
    assert all(k.interpolation=='BEZIER' for c in channels for k in c.keyframe_points)
    if end in (121,37):
        assert all(abs(c.evaluate(1)-c.evaluate(end))<1e-5 for c in channels)
    for tr in tracks:tr.mute=tr!=t
    rig.update_tag()
    scene.frame_set(sample)
    dg=b.context.evaluated_depsgraph_get()
    zmin=1.
    for obj in cat.objects:
        if obj.type!='MESH':continue
        data=obj.evaluated_get(dg)
        zmin=min(zmin,min((data.matrix_world@Vector(x)).z for x in data.bound_box))
    for obj in coat:
        data=obj.evaluated_get(dg)
        assert len(data.data.curves)==len(obj.data.curves)
        guide=obj.data.attributes['Guide'].data[10].value
        delta=obj.data.attributes['Fiber'].data[10].vector
        actual=data.data.position_data[10].vector
        expected=obj.parent.evaluated_get(dg).data.vertices[guide].co+delta
        assert (actual-expected).length<1e-5,(obj.name,actual,expected)
    print(a.name,end,sample,'min Z',round(zmin,5),flush=True)
    assert zmin>=-.0011
    if sample==46:assert rig['Expr_Blink_L']>.98
    if sample==72:assert scene.objects['Muc_Mouth'].data.shape_keys.key_blocks['Meow'].value>.8
    if sample==53:assert scene.objects['Muc_Mouth'].data.shape_keys.key_blocks['Yawn'].value>.9
    if sample==40:assert zmin>.07
for track in tracks:track.mute=True
scene.frame_set(1)
keys=face.data.shape_keys
for name in rig.keys():
    if name.startswith('Expr_'):rig[name]=0.
rig.update_tag()
b.context.view_layer.update()
for key in keys.key_blocks:
    if not key.name.startswith('Expr_'):continue
    rig[key.name]=1.
    rig.update_tag()
    b.context.view_layer.update()
    assert key.value>.99,key.name
    rig[key.name]=0.
    rig.update_tag()
    b.context.view_layer.update()
    assert key.value<.01,key.name
assert all(d.driver.is_valid for d in keys.animation_data.drivers)
print('PASS',b.data.filepath,flush=True)
