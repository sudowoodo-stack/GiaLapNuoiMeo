"""Sub-fibers follow the evaluated coat, including eyelids, whiskers and IK."""
import bpy
import numpy as np
from kitten import guides,read

def shader():
    m=bpy.data.materials.new('Muc_Undercoat')
    m.use_nodes=True
    m.diffuse_color=(.019,.015,.014,1)
    n=m.node_tree.nodes
    link=m.node_tree.links.new
    n.clear()
    strand=n.new('ShaderNodeBsdfHairPrincipled')
    strand.parametrization='COLOR'
    strand.inputs['Roughness'].default_value=.48
    strand.location=(360,0)
    out=n.new('ShaderNodeOutputMaterial')
    out.location=(650,0)
    link(strand.outputs[0],out.inputs[0])
    a=n.new('ShaderNodeAttribute')
    a.attribute_name='Ivory'
    a.location=(-460,200)
    info=n.new('ShaderNodeHairInfo')
    info.location=(-465,-120)
    palette=n.new('ShaderNodeValToRGB')
    palette.location=(-220,-120)
    ramp=palette.color_ramp
    ramp.elements[0].color=(.005,.004,.004,1)
    ramp.elements[1].color=(.106,.087,.072,1)
    ramp.elements.new(.65).color=(.016,.012,.01,1)
    ramp.elements.new(.97).color=(.033,.027,.022,1)
    link(info.outputs['Random'],palette.inputs[0])
    mix=n.new('ShaderNodeMixRGB')
    mix.location=(110,70)
    mix.inputs[2].default_value=(.732,.682,.588,1)
    link(palette.outputs[0],mix.inputs[1])
    link(a.outputs['Fac'],mix.inputs[0])
    link(mix.outputs[0],strand.inputs['Color'])
    return m

def follow(h,source):
    g=bpy.data.node_groups.new('Fur • '+source.name,'GeometryNodeTree')
    for label in ('INPUT','OUTPUT'):g.interface.new_socket(name='Geometry',in_out=label,socket_type='NodeSocketGeometry')
    def node(t,x,y):
        n=g.nodes.new(t)
        n.location=(x,y)
        return n
    def field(name,kind,x,y):
        n=node('GeometryNodeInputNamedAttribute',x,y)
        n.data_type=kind
        n.inputs['Name'].default_value=name
        return n.outputs['Attribute']
    link=g.links.new
    base=node('NodeGroupInput',-90,290)
    src=node('GeometryNodeObjectInfo',-600,200)
    src.inputs['Object'].default_value=source
    sample=node('GeometryNodeSampleIndex',-303,80)
    sample.data_type='FLOAT_VECTOR'
    link(src.outputs['Geometry'],sample.inputs['Geometry'])
    link(node('GeometryNodeInputPosition',-610,-60).outputs[0],sample.inputs['Value'])
    link(field('Guide','INT',-600,-190),sample.inputs['Index'])
    deform=node('GeometryNodeSetPosition',143,25)
    link(base.outputs['Geometry'],deform.inputs['Geometry'])
    link(sample.outputs['Value'],deform.inputs['Position'])
    link(field('Fiber','FLOAT_VECTOR',-100,-150),deform.inputs['Offset'])
    link(deform.outputs['Geometry'],node('NodeGroupOutput',352,80).inputs[0])
    h.modifiers.new('Live grooming','NODES').node_group=g

def groom(cat):
    mat=shader()
    rng=np.random.default_rng(427)
    total=0
    for obj in list(cat.objects):
        if obj.type!='MESH':continue
        mesh=obj.data
        x=read(mesh.vertices)
        root=guides(mesh)
        slots=np.empty(len(mesh.polygons),'i')
        mesh.polygons.foreach_get('material_index',slots)
        starts=np.empty(len(mesh.polygons),'i')
        mesh.polygons.foreach_get('loop_start',starts)
        vert=np.empty(len(mesh.loops),'i')
        mesh.loops.foreach_get('vertex_index',vert)
        pale=np.zeros(len(x),'f')
        pale[vert[starts]]=np.isin(slots,[i for i,m in enumerate(mesh.materials) if m.name.endswith(('Milk','Whisker'))])
        half=(x[root]-x[root+1])*.5
        along=x[root+6]-.5*(x[root]+x[root+1])
        normal=np.cross(half,along)
        normal/=np.maximum(1e-9,np.linalg.norm(normal,axis=1,keepdims=True))
        count=np.where(np.linalg.norm(half,axis=1)>.00097,6,3)
        n=count.sum()
        idx=np.repeat(np.arange(len(root)),count)
        ids=root[idx,None]+np.array([0,2,4,6])
        centers=(x[ids]+x[ids+[1,1,1,0]])*.5
        length=np.linalg.norm(along[idx],axis=1)
        side=half[idx]/np.maximum(1e-8,np.linalg.norm(half[idx],axis=1,keepdims=True))
        spread=np.minimum(.006,length*.128)[:,None]
        t=np.array([0,.39,.73,1.])[None,:,None]
        def noise(scale):return rng.normal(0,scale,(n,1))
        start=half[idx]*noise(.89)+side*spread*noise(.26)
        drift=(side*noise(.65)+normal[idx]*noise(.58))*spread
        extra=along[idx]*np.clip(noise(.131)+.04,-.24,.52)
        curl=(side*noise(.22)+normal[idx]*noise(.24))*spread
        p=centers+start[:,None,:]*(1-t*.62)+drift[:,None,:]*t**1.62+extra[:,None,:]*t
        p+=curl[:,None,:]*np.sin(t*4.65)+normal[idx,None,:]*spread[:,None,:]*np.sin(t*2.4)*.63
        if obj.name.startswith(('Rear','Front')):
            p[:,:,2]=np.maximum(p[:,:,2],-obj.location.z+.00005)
        radius=rng.uniform(.000058,.000138,(n,1))*np.array([.68,1,.72,.075])
        ivory=pale[root[idx]]
        if obj.name.startswith(('Front','Rear')):
            # Velvet over toes and cuffs, leaving the actual paw pads clear.
            first=vert[starts]
            height=x[first,2]+obj.location.z
            area=np.empty(len(starts),'f')
            mesh.polygons.foreach_get('area',area)
            pick=np.flatnonzero((first<root[0])&(height<.069)&(height>.002)&(slots!=4)&(area>1e-9))
            count=15500
            faces=rng.choice(pick,count,p=area[pick].astype(float)/area[pick].sum(dtype=float))
            corners=vert[starts[faces,None]+np.arange(4)]
            a,b,c,d=x[corners].transpose(1,0,2)
            u,v=rng.random((2,count,1))
            base=(1-u)*((1-v)*a+v*d)+u*((1-v)*b+v*c)
            norm=np.cross(b-a,d-a)
            norm/=np.maximum(np.linalg.norm(norm,axis=1,keepdims=True),1e-9)
            direction=norm*.65+np.array((0,-.53,-.94))+rng.normal(0,.25,norm.shape)
            span=rng.uniform(.003,.0075,(count,1,1))
            q=base[:,None,:]+span*(t*direction[:,None,:]+np.sin(2.45*t)*norm[:,None,:]*.21)
            q[:,:,2]=np.maximum(q[:,:,2],-obj.location.z+.00007)
            p=np.concatenate((p,q))
            ids=np.vstack((ids,np.repeat(corners[:,0,None],4,axis=1)))
            radius=np.vstack((radius,rng.uniform(.00008,.000135,(count,1))*np.array([.78,1,.78,.14])))
            ivory=np.concatenate((ivory,pale[corners[:,0]]))
            n+=count
        if obj.name=='Head':
            # Short velvety fur on the eye sockets and outside of the pinnae.
            for add,s in [(0,-1),(74319,1)]:
                count=6000
                a=rng.uniform(-1.95,-.38,count) if s==1 else rng.uniform(-2.76,-1.19,count)
                phi=rng.uniform(-1.21,.67,count)
                ca,sa=np.cos(a),np.sin(a)
                cp,sp=np.cos(phi),np.sin(phi)
                mu=np.stack((s*1.75+2.9*cp*ca,-19.94+2.45*cp*sa,32.97+1.88*sp),axis=1)
                guide=113134+add+32*np.rint((phi+np.pi/2)*16/np.pi).astype(int)+np.rint(a*16/np.pi).astype(int)%32
                base=(mu-(0,-9,32))*.01
                base[:,1:]=base[:,1:]@np.array([[.999895,-.01453],[.01453,.999895]])
                assert np.linalg.norm(base-x[guide],axis=1).max()<.005
                direction=np.stack((s*.74+ca*.36,.19+sa*.31,sp*.32-.50),axis=1)
                direction+=rng.normal(0,.15,direction.shape)
                q=base[:,None,:]+rng.uniform(.002,.006,(count,1,1))*(t*direction[:,None,:]+np.sin(2.82*t)*np.array([0,-.16,.04]))
                p=np.concatenate((p,q))
                ids=np.vstack((ids,np.repeat(guide[:,None],4,axis=1)))
                radius=np.vstack((radius,rng.uniform(.000055,.000103,(count,1))*np.array([.85,1,.75,.08])))
                dot=((mu[:,0]+.68)/.65)**2+((mu[:,2]-31.97)/.51)**2<rng.uniform(.5,1.35,count)
                ivory=np.concatenate((ivory,dot))
                n+=count
                for lid in (True,False):
                    count=12300 if lid else 9700
                    if lid:
                        angle=rng.integers(0,128,count)
                        ring=rng.integers(1,7,count)
                        guide=add+77100+128*ring+angle
                        angle=angle*np.pi/64
                        u=np.cos(angle)
                        v=np.sin(angle)
                        base=x[guide]+rng.normal(size=(count,3))*(.00077,.00031,.00073)
                        direction=np.stack((s*(.44+.65*u),.23+.58*u,.71*v),axis=1)
                        normal=np.array([0,-1,0])
                    else:
                        j=rng.integers(0,15,count)
                        k=rng.integers(1,16,count)
                        guide=add+43967+578+360+34*j+33-k
                        base=x[guide]+rng.normal(size=(count,3))*(.0016,.00054,.00126)
                        direction=np.stack((s*(.9+.21*(k-8)/8),.01+.09*k/15,.36+.015*j),axis=1)
                        normal=np.array([0,1,0])
                    direction+=rng.normal(0,.18,direction.shape)
                    span=rng.uniform(.003,.008 if lid else .013,(count,1,1))
                    q=base[:,None,:]+span*(t*direction[:,None,:]+np.sin(2.67*t)*normal*.27)
                    p=np.concatenate((p,q))
                    ids=np.vstack((ids,np.repeat(guide[:,None],4,axis=1)))
                    radius=np.vstack((radius,rng.uniform(.000046,.000092,(count,1))*np.array([.73,1,.7,.08])))
                    ivory=np.concatenate((ivory,np.zeros(count)))
                    n+=count
        coat=bpy.data.hair_curves.new('Muc_Fur_'+obj.name)
        coat.add_curves([4]*int(n))
        coat.position_data.foreach_set('vector',p.astype('f').ravel())
        def attr(name,kind,data):
            a=coat.attributes.new(name,kind,'POINT')
            a.data.foreach_set('vector' if kind=='FLOAT_VECTOR' else 'value',data.astype('i' if kind=='INT' else 'f').ravel())
        attr('Guide','INT',ids)
        attr('Fiber','FLOAT_VECTOR',p-x[ids])
        attr('radius','FLOAT',radius)
        attr('Ivory','FLOAT',np.repeat(ivory,4))
        h=bpy.data.objects.new(coat.name,coat)
        cat.objects.link(h)
        h.parent=obj
        coat.materials.append(mat)
        follow(h,obj)
        total+=n
        print(h.name,n,flush=True)
    assert total>480000
    print('Total native hair',total,flush=True)
