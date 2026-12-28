# Blender 5.3 -b --factory-startup -P Art/Cat/lod.py
from array import array
from pathlib import Path

import bpy
import numpy as np
import sys
from io_scene_fbx import parse_fbx, encode_bin

models = Path(__file__).resolve().parents[2] / "Assets/Models"
if "--stage" in sys.argv:
    models=Path(__file__).resolve().parents[1]/"Studio/Game"


def child(node, name):
    return next(e for e in node.elems if e.id == name)


def read(node, name):
    return np.asarray(child(node, name).props[0])


def replace(node, name, values):
    props = child(node, name).props
    data = array(props[0].typecode)
    data.frombytes(values.astype(np.asarray(props[0]).dtype).tobytes())
    props[0] = data


def thin(mesh):
    xyz = read(mesh, b'Vertices').reshape(-1, 3)
    loops = read(mesh, b'PolygonVertexIndex')
    ids = np.where(loops < 0, ~loops, loops)
    # study.py lock() builds seven separate ribbons, each two quads and a triangle.
    starts = np.flatnonzero(loops < 0) - 10
    starts = starts[starts >= 0]
    pattern = [0, 1, 3, 2, 2, 3, 5, 4, 4, 5, 6]
    match = np.ones(len(starts), bool)
    for i, delta in enumerate(pattern):
        match &= (ids[starts+i] == ids[starts]+delta) & ((loops[starts+i] < 0) == (i in (3, 7, 10)))
    roots = ids[starts[match]].reshape(-1, 7)
    assert np.all(np.diff(roots, axis=1) == 7)
    # Keep both flank ribbons and the longest guard hair in every lock.
    lengths = np.linalg.norm(xyz[roots+6] - xyz[roots], axis=2)
    drop = np.ones(roots.shape, bool)
    drop[:, [0, 2]] = False
    drop[np.arange(len(drop)), 3 + lengths[:, 3:].argmax(axis=1)] = False
    keep = np.ones(len(xyz), bool)
    keep[roots[drop, None] + np.arange(7)] = False
    # Unity assigns submeshes in first polygon occurrence order.
    materials = child(mesh, b'LayerElementMaterial')
    slots = read(materials, b'Materials')
    _, first = np.unique(slots, return_index=True)
    first_vertices = ids[np.flatnonzero(loops < 0)[first]]
    for vertex in np.r_[xyz.argmin(axis=0), xyz.argmax(axis=0), first_vertices]:
        if not keep[vertex]:
            start = roots.ravel()[roots.ravel().searchsorted(vertex, side='right')-1]
            keep[start:start+7] = True
    remap = keep.cumsum()-1
    corners = keep[ids]
    ends = loops < 0
    faces = corners[ends]
    assert np.array_equal(corners, np.repeat(faces, np.diff(np.r_[-1, np.flatnonzero(ends)])))
    replace(mesh, b'Vertices', xyz[keep])
    indices = remap[ids[corners]]
    indices[ends[corners]] ^= -1
    replace(mesh, b'PolygonVertexIndex', indices)
    edges = read(mesh, b'Edges')
    replace(mesh, b'Edges', (corners.cumsum()-1)[edges[corners[edges]]])
    assert faces[first].all()
    replace(materials, b'Materials', slots[faces])
    normals = child(mesh, b'LayerElementNormal')
    normal = read(normals, b'Normals').reshape(-1, 3)
    replace(normals, b'Normals', normal[read(normals, b'NormalsIndex')[keep]])
    replace(normals, b'NormalsIndex', np.arange(keep.sum()))
    before = len(loops)-2*len(faces)
    after = len(indices)-2*faces.sum()
    print(mesh.props[1], before, after, 'locks', len(roots), flush=True)
    assert .55 <= (before-after)/(35*len(roots)) <= .70
    return keep, remap


def encode(node):
    # Preserve FBX metadata, transforms, materials and blend shape connections verbatim.
    result = encode_bin.FBXElem(node.id)
    types = dict(C='char', S='string', R='bytes', I='int32', L='int64', D='float64',
                 F='float32', B='bool', i='int32_array', d='float64_array', f='float32_array')
    for kind, value in zip(node.props_type, node.props):
        getattr(result, 'add_'+types[chr(kind)])(value)
    result.elems.extend(encode(e) for e in node.elems)
    return result


def inspect(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=str(path))
    return {o.name: (o.data.name, tuple(o.data.materials.keys()),
                     tuple(o.data.shape_keys.key_blocks.keys()) if o.data.shape_keys else (),
                     np.array(o.matrix_world), np.array(o.bound_box))
            for o in bpy.data.objects}


for name in ('Cat', 'Walk', 'Nap'):
    src = models / (name+'.fbx')
    dst = models / (name+'Mid.fbx')
    root, version = parse_fbx.parse(str(src))
    for geo in child(root, b'Objects').elems:
        if geo.id != b'Geometry':
            continue
        if geo.props[-1] == b'Mesh':
            keep, remap = thin(geo)
        else:
            # Blender exports each shape immediately after its owning mesh.
            assert geo.props[-1] == b'Shape'
            ids = read(geo, b'Indexes')
            active = keep[ids]
            replace(geo, b'Indexes', remap[ids[active]])
            for field in (b'Vertices', b'Normals'):
                replace(geo, field, read(geo, field).reshape(-1, 3)[active])
    encode_bin.write(str(dst), encode(root), version)
    original, reduced = inspect(src), inspect(dst)
    assert original.keys() == reduced.keys()
    for part, old in original.items():
        new = reduced[part]
        assert old[:3] == new[:3]
        for i in (3, 4):
            np.testing.assert_allclose(old[i], new[i], atol=1e-6)
        print('Verified', part, new[2], flush=True)
