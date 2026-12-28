"""Append Mực's complete character collection to the staged portrait of An and Linh."""
from pathlib import Path
import bpy
from mathutils import Vector
root=Path(__file__).resolve().parent
assert Path(bpy.data.filepath).name=='13_Studio.blend'
scene=bpy.context.scene
with bpy.data.libraries.load(str(root/'Muc.blend'),link=False) as (src,dst):
    dst.collections=['Char_Muc']
cat=dst.collections[0]
scene.collection.children.link(cat)
scene.render.fps=30
scene.render.fps_base=1
scene.frame_start,scene.frame_end=1,90
rig=cat.objects['Muc_Rig']
assert (rig.location-Vector((0,.4,0))).length<1e-5
assert len(rig.animation_data.nla_tracks)==5
assert len(cat.objects['Head'].data.shape_keys.animation_data.drivers)==9
assert sum(o.type=='CURVES' for o in cat.objects)==7
for t in rig.animation_data.nla_tracks:
    t.strips[0].action.use_fake_user=True
    t.mute=t.name!='Cat_Sit_And_LookUp'
rig.update_tag()
scene.frame_set(61)
for a in bpy.context.screen.areas:
    if a.type=='VIEW_3D':
        a.spaces.active.region_3d.view_perspective='CAMERA'
        a.spaces.active.overlay.show_overlays=False
        a.spaces.active.shading.color_type='MATERIAL'
for c in scene.collection.children:
    print(c.name, c.all_objects.keys(),flush=True)
scene.render.filepath='//An_Linh_Muc.png'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(root/'An_Linh_Muc.blend'),compress=True)
scene.cycles.samples=22
bpy.ops.render.render(write_still=True)
