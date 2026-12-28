import bpy as b
from pathlib import Path
from mathutils import Vector as V
root=Path(__file__).resolve().parent
b.ops.wm.read_factory_settings(use_empty=True)
c=b.context.scene
c.unit_settings.system="METRIC"
c.render.fps=30
src=root.parent/"Cat/Walk.fbx"
b.ops.import_scene.fbx(filepath=str(src),use_anim=False)
for ob in c.objects:
    print(ob.name,ob.type,tuple(round(i,4) for i in ob.location),tuple(round(i,3) for i in ob.dimensions))
    if ob.type=='MESH':
        print(len(ob.data.vertices),[x.name for x in ob.data.uv_layers],[m.name for m in ob.data.materials],[k.name for k in ob.data.shape_keys.key_blocks] if ob.data.shape_keys else "None")
        print("bounds",[(round(min((ob.matrix_world@V(v))[j] for v in ob.bound_box),4),round(max((ob.matrix_world@V(v))[j] for v in ob.bound_box),4)) for j in range(3)])
assert len(c.objects)==7
b.ops.wm.save_as_mainfile(filepath=str(root/'00_Muc.blend'),compress=True)
