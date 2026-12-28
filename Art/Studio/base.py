from pathlib import Path
import bpy, numpy as np, math, bmesh
from mathutils import Vector
from bl_ext.blender_org.mpfb.services.humanservice import HumanService, TargetService
here=Path(__file__).resolve().parent

def base(name):
    guy=name=='An'
    params=TargetService.get_default_macro_info_dict()
    params.update(gender=1.0 if guy else 0.0,age=.51 if guy else .48,muscle=.65 if guy else .45,
                  weight=.46 if guy else .4,proportions=.61 if guy else .57)
    params["race"].update(asian=.93,african=.015,caucasian=.055)
    raw=HumanService.create_human(macro_detail_dict=params)
    raw.modifiers[0].show_viewport=False
    bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get()
    full=raw.evaluated_get(dg).data
    joints={}
    for g in raw.vertex_groups:
        if g.name.startswith('joint-l-') and ('finger' not in g.name or g.name.endswith(('-1','-4'))):
            points=[v.co.copy() for v in full.vertices if any(a.group==g.index for a in v.groups)]
            if points:joints[g.name]=sum(points,Vector())/len(points)
    raw.modifiers[0].show_viewport=True
    bpy.context.view_layer.update()
    mesh=bpy.data.meshes.new_from_object(raw.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg)
    raw.shape_key_clear()
    raw.modifiers.clear()
    raw.data=mesh
    raw.name=mesh.name=name+'_Body'
    mesh.materials.clear()
    minz=min(v.co.z for v in mesh.vertices)
    height=max(v.co.z for v in mesh.vertices)-minz
    for v in mesh.vertices:
        v.co.z-=minz
        v.co*=(1.718 if guy else 1.598)/height
    for k,p in joints.items():
        p.z-=minz;p*=(1.718 if guy else 1.598)/height
        raw[k]=tuple(p)
        print(k,tuple(round(a,5) for a in p))
    mesh.update()
    print('MPFB',name,len(mesh.vertices),len(mesh.polygons),set(len(f.vertices) for f in mesh.polygons),[(g.name,g.index) for g in raw.vertex_groups if not g.name.startswith(('helper','joint'))])
    xyz=np.array([v.co[:] for v in mesh.vertices])
    print('bounds',xyz.min(0),xyz.max(0))
    for x in (.18,.24,.3,.4,.48,.55,.59,.62,.66,.70,.74):
        vs=xyz[abs(xyz[:,0]-x)<.012]
        if len(vs):print(x,np.round(vs.mean(0),4),np.round(vs[:,2].min(),4),np.round(vs[:,2].max(),4))
    return raw

if __name__=='__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    b=base('An')
    b.hide_render=True
    bpy.ops.wm.save_as_mainfile(filepath=str(here/'fit_An.blend'))
