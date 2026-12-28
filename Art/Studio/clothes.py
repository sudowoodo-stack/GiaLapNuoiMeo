"""Quad clothing for the MPFB base topology in metres, facing -Y."""
from math import sin, cos, tau
import bpy
import numpy as np


def dress(body, collection, prefix):
    assert prefix in ('An', 'Linh')
    male = prefix == 'An'
    points = np.array([v.co[:] for v in body.data.vertices])
    assert len(points) == 13380
    height = points[:, 2].max()
    faces = np.array([f.vertices[:] for f in body.data.polygons])
    neighbours = [set() for _ in points]
    edge_faces = {}
    for index, face in enumerate(faces.tolist()):
        for i, a in enumerate(face):
            b = face[i-1]
            neighbours[a].add(b)
            neighbours[b].add(a)
            edge_faces.setdefault(tuple(sorted((a, b))), []).append(index)

    def loop(a, b):
        result = [a]
        while b != result[0]:
            result.append(b)
            blocked = faces[edge_faces[tuple(sorted((a, b)))]].flatten()
            c, = neighbours[b].difference(blocked)
            a, b = b, c
        return np.array(result)

    def make(label, material, vertices, quads, thick=0, seam=()):
        name = prefix+'_'+label
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(vertices, [], quads)
        assert not mesh.validate() and all(len(p.vertices) == 4 for p in mesh.polygons)
        obj = bpy.data.objects.new(name, mesh)
        collection.objects.link(obj)
        for key in ([material, 'Seam'] if seam else [material]):
            key = prefix+'_'+key
            mesh.materials.append(bpy.data.materials.get(key) or bpy.data.materials.new(key))
        for i in seam:
            mesh.polygons[i].material_index = 1
        for poly in mesh.polygons:
            poly.use_smooth = True
        sub = obj.modifiers.new('Drape', 'SUBSURF')
        sub.levels = sub.render_levels = 2
        if thick:
            mod = obj.modifiers.new('Fabric', 'SOLIDIFY')
            mod.thickness = thick
            mod.offset = 1
        return obj

    def garment(top, seed, cuts, label):
        rings = [loop(*cut) for cut in cuts]
        boundaries = {tuple(sorted((a,b))) for ring in rings for a,b in zip(ring, np.roll(ring,1))}
        todo = [int(np.flatnonzero((faces == seed).any(axis=1))[0])]
        selected = set()
        while todo:
            i = todo.pop()
            if i in selected:
                continue
            selected.add(i)
            for a,b in zip(faces[i], np.roll(faces[i],1)):
                edge = tuple(sorted((a,b)))
                if edge not in boundaries:
                    todo.extend(edge_faces[edge])
        ids, local = np.unique(faces[sorted(selected)].flatten(), return_inverse=True)
        quads = local.reshape(-1,4)
        # Smooth small anatomical features before adding fabric allowance.
        src = points[ids]
        p = src.copy()
        a = quads.flatten()
        b = np.roll(quads,1,axis=1).flatten()
        degree = np.bincount(a)
        fixed = np.isin(ids, np.concatenate(rings))
        for _ in range(9):
            mean = np.column_stack([np.bincount(a, weights=c[b])/degree for c in p.T])
            p[~fixed] += .38*(mean-p)[~fixed]
        normals = np.zeros_like(p)
        q = p[quads]
        area = np.cross(q[:,2]-q[:,0], q[:,3]-q[:,1])
        np.add.at(normals, a, area.repeat(4,axis=0))
        normals /= np.linalg.norm(normals, axis=1)[:,None]
        x,y,z = p.T / height
        if top:
            ease = .012 + (.021 if male else .025)*np.clip(((.73 if male else .75)-z)*8,0,1)
            folds = .003*np.sin(102*z + 23*x + np.sin(59*x))*np.exp(-((z-.62)/.08)**2)
        else:
            ease = .012 + .016*np.clip((.30-z)*5,0,1)
            folds = .004*np.sin(171*z + 39*abs(x))*(np.exp(-((z-.28)/.05)**2)+np.exp(-((z-.10)/.04)**2))
        inset = ((src-p)*normals).sum(axis=1)
        p += normals*(ease + folds + np.maximum(inset,0))[:,None]
        # Build turned hems directly into the open borders, with narrow raised stitching.
        verts = p.tolist()
        output = quads.tolist()
        stitches = []
        directed = set(zip(a,b))
        for j, ring in enumerate(rings):
            rim = np.searchsorted(ids,ring)
            if (rim[0],rim[1]) not in directed:
                rim = rim[::-1]
            centre = p[rim].mean(axis=0)
            if j == 0:
                axis = [0,0,1]
                width = .014 if top else .033
            elif top and j == 1:
                axis = [0,0,-1]
                width = .018
            elif top:
                axis = [.69*np.sign(centre[0]),0,-.72]
                width = .019
            else:
                axis = [0,0,-1]
                width = .009
            prev = rim
            for t, rise in ((.06,0),(.14,.0018),(.22,.0018),(.29,.0007),(.90,.001), (1,.001)):
                row = p[rim] + np.array(axis)*width*t + normals[rim]*rise
                new = np.arange(len(rim))+len(verts)
                verts.extend(row.tolist())
                if t == .22:
                    stitches.extend(range(len(output),len(output)+len(rim)))
                output.extend(zip(prev, np.roll(prev,-1), np.roll(new,-1), new))
                prev = new
        make(label, label, verts, output, .0024 if top else .003, stitches)

    garment(True, 3979, [(1460,1461), (4209,4210) if male else (4108,4113),
                         (1711,1717), (8383,8389)], 'Tshirt' if male else 'Knit')
    garment(False, 11126, [(4189,4190) if male else (4035,4037),
                           (4798,4799), (11416,11417)], 'Chinos' if male else 'Jeans')

    for side, suffix in ((-1, 'R'), (1, 'L')):
        foot = points[(points[:,0]*side > 0) & (points[:,2]<.065)]
        cx = (foot[:,0].min()+foot[:,0].max())/2
        front = foot[:,1].min()-.024
        back = foot[:,1].max()+(.012 if male else .023)
        length = back-front
        radius = np.ptp(foot[:,0])*.5+.013
        angles = np.arange(32)*tau/32
        u, v = [np.sign(a)*np.abs(a)**.57 for a in (np.cos(angles), np.sin(angles))]

        def loft(label, material, rows, thick=0):
            n = len(rows[0])
            quads = [(i+j, i+(j+1)%n, i+(j+1)%n+n, i+j+n)
                     for i in range(0,(len(rows)-1)*n,n) for j in range(n)]
            vertices = np.vstack(rows).tolist()
            if label == 'Sole':
                centre = len(vertices)
                vertices.append(rows[0].mean(0).tolist())
                quads.extend((centre, (j+2)%n, j+1, j) for j in range(0,n,2))
            return make('Sneaker'+label+'_'+suffix, material, vertices, quads, thick)

        def profile(z, toe, heel, width):
            t = (toe+heel)/2+(heel-toe)*v/2
            toe_lift = .009*np.maximum(1-t*4,0)**2
            return np.column_stack((cx+radius*width*u*(1.04-.17*t),front+t*length,z+toe_lift))

        # Rolling toe, moulded rubber welt and recessed line around the sole.
        loft('Sole', 'Sole', [profile(z, .5-.5*w, .5+.5*w, w) for z,w in
            [(-.021,.005),(-.021,.9),(-.021,.982),(-.018,1),(-.012,1),(-.010,.99),
             (-.008,1),(.005,1),(.008,.998),(.009,.97),(.009,.93)]], .001)
        shoe = loft('', 'Sneaker', [profile(*params) for params in
            [(.006,.009,.99,.97),(.019,.01,.99,.97),(.041,.023,.99,.965),
             (.052,.086,.987,.95),(.056,.25,.983,.94),(.071,.39,.968,.92),
             (.093,.49,.947,.885),(.101,.515,.94,.866),(.104,.535,.926,.81),
             (.101,.542,.917,.78),(.089,.54,.92,.78)]], .002)
        # Seat each lace on the evaluated vamp, tucking both ends into the upper.
        upper = shoe.evaluated_get(bpy.context.evaluated_depsgraph_get())
        for i in range(5):
            t = .30+i*.047
            row = []
            for a in (-1,-.97,-.65,0,.65,.97,1):
                y = front+length*(t+.019*a*(-1)**i)
                x = cx+a*radius*.55
                hit, point, normal, _ = upper.ray_cast((x,y,.2),(0,0,-1))
                assert hit
                z = point.z + .0022 - .005*a**14
                row.append([(x, y+.0035*cos(b), z+.0016*sin(b)-normal.y*.0035*cos(b)/normal.z)
                            for b in angles[::4]])
            loft('Lace'+str(i+1), 'Seam', row)
