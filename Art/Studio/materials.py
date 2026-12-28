import bpy
import numpy as np


def complexion(name):
    obj=bpy.data.objects[name+'_Body']
    mesh=obj.data
    p=np.array([v.co[:] for v in mesh.vertices])
    x,y,z=(p-p[132]).T
    def zone(cx,cz,w,h):
        return np.exp(-((abs(x)-cx)/w)**2-((z-cz)/h)**2-((y+.004)/.045)**2)
    lips=obj.vertex_groups['lips'].index
    lip=np.array([max((a.weight for a in v.groups if a.group==lips),default=0) for v in mesh.vertices])
    tzone=np.maximum(zone(0,-.025,.016,.042),zone(0,.038,.045,.026))
    tone=(.48,.255,.154) if name=='An' else (.663,.389,.251)
    color=np.ones((len(p),4),'f')
    color[:,:3]=tone
    color[:,:3]+=zone(.04,-.023,.028,.021)[:,None]*[.04,-.024,-.015]
    color[:,:3]*=1-.16*zone(.032,.002,.021,.012)[:,None]
    color[:,:3]+=lip[:,None]*([-.11,-.146,-.072] if name=='An' else [-.13,-.24,-.134])
    color[:,3]=.53-.15*tzone-.09*lip
    data=mesh.color_attributes.new(name='Complexion',type='FLOAT_COLOR',domain='POINT')
    data.data.foreach_set('color',color.ravel())


def shade(mat):
    name,label,*_=mat.name.split('_')
    mat.use_nodes=True
    tree=mat.node_tree
    tree.nodes.clear()
    link=tree.links.new
    def node(kind,x,y):
        n=tree.nodes.new('ShaderNode'+kind)
        n.location=(x,y)
        return n
    output=node('OutputMaterial',400,200)
    if label in ('Hair','Brows','Lashes'):
        hair=node('BsdfHairPrincipled',0,200)
        hair.parametrization='COLOR'
        hair.inputs['Color'].default_value=mat.diffuse_color
        hair.inputs['Roughness'].default_value=.38
        link(hair.outputs[0],output.inputs[0])
        return
    shader=node('BsdfPrincipled',0,200)
    link(shader.outputs[0],output.inputs[0])
    s=shader.inputs
    def tint(color):
        s['Base Color'].default_value=mat.diffuse_color=(*color,1)
    if label=='Cornea':
        tint((1,1,1))
        s['IOR'].default_value=1.376
        s['Transmission Weight'].default_value=1
        s['Roughness'].default_value=.018
        mat.diffuse_color=(1,1,1,.08)
        bpy.data.objects[mat.name].visible_shadow=False
        return
    coords=node('TexCoord',-1450,100)
    noise=node('TexNoise',-790,-220)
    noise.inputs['Detail'].default_value=3
    if label=='Eye':
        tint((.75,.72,.68))
        vec=node('VectorMath',-1200,130)
        vec.operation='SUBTRACT'
        vec.inputs[1].default_value=(.5,0,.507)
        link(coords.outputs['Generated'],vec.inputs[0])
        length=node('VectorMath',-950,200)
        length.operation='LENGTH'
        link(vec.outputs[0],length.inputs[0])
        norm=node('VectorMath',-980,-150)
        norm.operation='NORMALIZE'
        link(vec.outputs[0],norm.inputs[0])
        link(norm.outputs[0],noise.inputs[0])
        noise.inputs['Scale'].default_value=26
        ramp=node('ValToRGB',-720,220)
        r=ramp.color_ramp.elements
        r[0].color=(.001,.0008,.0007,1)
        r[1].color=(.8,.74,.7,1)
        for u,c in [(.077,(.002,.001,.001)),(.082,(.095,.036,.011)),
                    (.134,(.142,.061,.021)),(.184,(.061,.022,.009)),
                    (.20,(.012,.006,.004)),(.215,(.018,.009,.007)),(.224,(.7,.63,.59))]:
            r.new(u).color=(*c,1)
        link(length.outputs['Value'],ramp.inputs[0])
        multiply=node('MixRGB',-330,160)
        multiply.blend_type='MULTIPLY'
        multiply.inputs[0].default_value=.75
        link(ramp.outputs[0],multiply.inputs[1])
        link(noise.outputs[0],multiply.inputs[2])
        link(multiply.outputs[0],s['Base Color'])
        s['Roughness'].default_value=.32
        return
    skin=label=='Skin'
    link(coords.outputs['Object'],noise.inputs[0])
    noise.inputs['Scale'].default_value=1950 if skin else 1120
    bump=node('Bump',-450,-240)
    bump.inputs['Strength'].default_value=.19 if skin else .31
    bump.inputs['Distance'].default_value=.00013 if skin else .00034
    link(noise.outputs[0],bump.inputs['Height'])
    link(bump.outputs[0],s['Normal'])
    if skin:
        complexion(name)
        mat.diffuse_color=(.48,.255,.154,1) if name=='An' else (.663,.389,.251,1)
        colors=node('VertexColor',-420,140)
        colors.layer_name='Complexion'
        link(colors.outputs[0],s['Base Color'])
        link(colors.outputs[1],s['Roughness'])
        shader.subsurface_method='RANDOM_WALK'
        s['Subsurface Weight'].default_value=.24
        s['Subsurface Scale'].default_value=.003
        s['Subsurface Radius'].default_value=(1,.42,.21)
    else:
        tint(dict(Tshirt=(.83,.84,.84),Knit=(.72,.565,.393),Jeans=(.245,.43,.603),
                  Chinos=(.013,.023,.052),Sneaker=(.84,.817,.781),Sole=(.64,.61,.565),
                  Seam=(.55,.52,.46))[label])
        s['Roughness'].default_value=.72
        s['Sheen Weight'].default_value=.18 if label not in ('Sneaker','Sole') else .025


for mat in list(bpy.data.materials):
    if mat.name.startswith(('An_','Linh_')):
        shade(mat)
        print('Material',mat.name)

# Bridge the knit across the chest, allowing the cloth to hang towards the waist.
mesh=bpy.data.objects['Linh_Knit'].data
for vertex in mesh.vertices:
    x,y,z=vertex.co
    if y<-.065 and 1.02<z<1.27:
        front=np.interp(z,[1.02,1.06,1.12,1.166,1.19,1.22,1.27],
                          [-.158,-.169,-.174,-.183,-.176,-.151,-.094])
        limit=front+.012*((x-.6)/.11)**6
        vertex.co.y=limit if abs(x-.6)<.11 and 1.08<z<1.24 else min(y,limit)
mesh.update()
