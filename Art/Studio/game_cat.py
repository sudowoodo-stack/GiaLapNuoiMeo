"""Export staged Unity meshes without replacing the source FBX or the studio rig."""
import sys, bpy
from pathlib import Path
import numpy as np
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root))
from kitten import update
art=root.parent
stage=root/'Game'
stage.mkdir(exist_ok=True)
for pose,src in [('Cat','Cat/Blink'),('Walk','Cat/Walk'),('Nap','Nap/Nap')]:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=str(art/(src+'.fbx')),use_anim=False,use_custom_normals=False)
    objs=list(bpy.context.scene.objects)
    def profile():
        return {o.name:(len(o.data.vertices),len(o.data.polygons),o.data.shape_keys.key_blocks.keys() if o.data.shape_keys else [],tuple(round(v,5) for v in o.location)) for o in bpy.context.scene.objects}
    before=profile()
    print(before,flush=True)
    assert all(np.allclose(o.scale,(1,1,1)) for o in objs)
    update(pose)
    for o in objs:
        o.data.polygons.foreach_set('use_smooth',np.ones(len(o.data.polygons),bool))
    dst=str(stage/(pose+'.fbx'))
    bpy.ops.export_scene.fbx(filepath=dst,object_types={'MESH'},axis_forward='-Z',axis_up='Y',apply_scale_options='FBX_SCALE_UNITS' if pose!='Nap' else 'FBX_SCALE_NONE',use_mesh_modifiers=False,bake_anim=False)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=dst,use_anim=False)
    assert before==profile(),profile()
    print('Verified',pose,flush=True)
