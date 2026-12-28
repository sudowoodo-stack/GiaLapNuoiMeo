"""Extend only the proximal 100 mm of the sleeve. Blender 5.3."""
import bpy as b
from pathlib import Path
D=Path(__file__).resolve().parent
for pose in ['Grip','Jug']:
    b.ops.wm.read_factory_settings(use_empty=True)
    b.ops.import_scene.fbx(filepath=str(D/f'Hand{pose}.fbx'))
    obj=b.data.objects['Hand'+pose]
    obj.name=obj.data.name='Long'+pose
    b.ops.object.transform_apply(location=False,rotation=True,scale=True)
    old=[v.co.copy() for v in obj.data.vertices]
    start=min(v.y for v in old)
    seam=start+.10
    for v in obj.data.vertices:
        if v.co.y<seam:
            v.co.y=seam+(v.co.y-seam)*(seam+.72)/.10
    obj.data.update()
    filename=str(D/f'Long{pose}.fbx')
    b.ops.export_scene.fbx(filepath=filename,use_selection=True,axis_forward='-Z',axis_up='Y',bake_anim=False)
    b.ops.wm.read_factory_settings(use_empty=True)
    b.ops.import_scene.fbx(filepath=filename)
    obj=b.data.objects['Long'+pose]
    b.ops.object.transform_apply(location=False,rotation=True,scale=True)
    tip=min(v.co.y for v in obj.data.vertices)
    drift=max((v.co-p).length for v,p in zip(obj.data.vertices,old) if p.y>=seam)
    print(obj.name,start,seam,tip,drift,len(obj.data.materials),obj.data.uv_layers.keys())
    assert abs(tip+.72)<1e-6 and drift<1e-6 and obj.location.length==0 and len(obj.data.materials)==9 and obj.data.uv_layers.active
