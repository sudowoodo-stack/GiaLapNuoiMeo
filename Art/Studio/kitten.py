"""Fit Mực's existing meshes to 1.jpeg–4.jpeg. Coordinates in study.py centimetres."""
from pathlib import Path
from math import radians
from mathutils import Matrix, Euler
import bpy
import numpy as np

folder = Path(__file__).resolve().parent
colors = dict(Onyx=(.011,.009,.0095), Slate=(.017,.015,.016), Smoke=(.034,.029,.026),
              Sable=(.021,.015,.011), Ear=(.071,.038,.036), Nose=(.022,.016,.018),
              Amber=(.209,.185,.108), Honey=(.41,.358,.217), Bronze=(.055,.047,.024),
              Pupil=(.003,.0032,.005), Whisker=(.68,.642,.58), Milk=(.725,.69,.615))

def smooth(v,a,b):
    t=np.clip((v-a)/(b-a),0,1)
    return t*t*(3-2*t)

def read(points):
    a=np.empty(3*len(points),'f')
    points.foreach_get('co',a)
    return a.reshape(-1,3)

def guides(mesh):
    # Each tapered lock ribbon consists of two quads and a triangle.
    n=np.empty(len(mesh.polygons),'i')
    mesh.polygons.foreach_get('loop_total',n)
    ids=np.flatnonzero(n==3)
    loops=np.empty(len(mesh.loops),'i')
    mesh.loops.foreach_get('vertex_index',loops)
    start=n.cumsum()[ids]-11
    start=start[start>=0]
    base=loops[start]
    for j,k in enumerate([0,1,3,2,2,3,5,4,4,5,6]):
        valid=loops[start+j]==base+k
        start,base=start[valid],base[valid]
    assert len(base)%7==0 and len(base)
    return base

def material(name):
    key='Coon_'+name
    m=bpy.data.materials.get(key) or bpy.data.materials.new(key)
    m.use_nodes=True
    bs=m.node_tree.nodes.get('Principled BSDF')
    c=colors[name]
    bs.inputs['Base Color'].default_value=m.diffuse_color=(*c,1)
    bs.inputs['Roughness'].default_value=.19 if name in ('Pupil','Amber','Honey','Bronze') else .43 if name=='Nose' else .91
    bs.inputs['Specular IOR Level'].default_value=.13 if name not in ('Nose','Pupil') else .25
    return m

def rotate(a):return np.array(Matrix.Rotation(a,3,'X'))
yaw=np.array(Matrix.Rotation(.48,3,'Z'))
turn=np.array(Euler((.382,-.217,.52)).to_matrix())
def headspace(p,pose):
    if pose=='Nap':
        return ((p@yaw-(-10,-6,10.95))@turn)@rotate(radians(-10))+(0,-12,35)
    return p@rotate(radians(-10)+(.16 if pose=='Walk' else 0))+(0,-9,32)

def unhead(p,pose):
    if pose=='Nap':
        return ((p-(0,-12,35))@rotate(radians(-10)).T@turn.T+(-10,-6,10.95))@yaw.T
    return (p-(0,-9,32))@rotate(radians(-10)+(.16 if pose=='Walk' else 0)).T

def face(p,ears,whiskers):
    x,y,z=p.copy().T
    ax=np.abs(x)
    # Wide-set pinnae. Keep the roots in place and fold the long lynx tufts down.
    for offset,muzzle,sign in zip(ears,whiskers,(-1,1)):
        ear=slice(43967+offset,77100+offset)
        rise=z[ear]-38.35
        t=np.maximum(0,rise)
        u=ax[ear]-5.65
        p[ear,0]=sign*(ax[ear]+.512*t-.105*u)
        p[ear,1]+=.084*t
        p[ear,2]=38.35+rise*.608-.458*u-.43*np.maximum(0,t-9.35)
        # Round the aperture, without scaling the tear line, nose or brow.
        ids=slice(77100+offset,113134+offset)
        u=ax[ids]-3.42
        v=z[ids]-36.55-.058*u
        w=1-smooth(np.hypot(u,v),1.52,3.16)
        p[ids,0]+=sign*w*(.145-.045*u)
        p[ids,1]-=.106*w
        p[ids,2]+=w*(v*np.where(v>0,.53,.32)+.07-.023*u)
        for start,rings,iris in [(78252,[1,.88,.74,.54,.37,.24,.12,.048,0],True),
                                  (79404,[1,.81,.57,.29,0],False)]:
            zone=slice(start+offset,start+offset+128*len(rings))
            angle=np.arange(128)*np.pi/64
            c,s=np.cos(angle),np.sin(angle)
            t=np.array(rings)[:,None]
            u=(.756*c-.045)
            v=.862*s-.027
            if iris:
                u=t*(1.56*.955*c)+(1-t)*u
                v=t*(s*np.where(s>0,1.296,1.356)*(1-.255*c*c))+(1-t)*v
            else:
                u=.756*c*t-.045
                v=.862*s*t-.027
            u,v=u.ravel(),v.ravel()
            p[zone,0]=sign*(3.565+u)
            p[zone,1]=-19.736+.278*u+.18*(u*u+v*v)-(.001 if not iris else 0)
            p[zone,2]=36.62+.035*u+v
        for j,(u,v) in enumerate([(-.37,.414),(-.17,.514),(.39,-.218)]):
            g=slice(80044+offset+84*j,80128+offset+84*j)
            p[g]-=p[g].mean(0)
            u=u*sign-.075
            p[g]+=(sign*(3.565+u),-19.76+.278*u+.18*(u*u+v*v),36.62+.035*u+v)
        # Hooded inner and outer eye corners ease into the orbital fur.
        def taper(g,scale):
            rings=p[g].reshape(-1,5,3)
            centers=rings.mean(1,keepdims=True)
            rings[:]=centers+(rings-centers)*scale
        offset=muzzle
        for j in range(5):
            g=slice(117983+offset+55*j,118038+offset+55*j)
            t=np.repeat(np.linspace(0,1,11),5)
            taper(g,.31+.09*(j%2))
            p[g,0]+=sign*((j-2)*.166+(j-1.92)*t*.91)
            p[g,1]+=t*(.6*np.sin(j+sign))+.34-1.36*t*t
            p[g,2]+=t*(1.9*np.sin(t*2.63)-.51*j+.66*np.sin(j*3+sign))-.43
        for j in range(13):
            g=slice(116658+offset+105*j,116723+offset+105*j)
            t=np.repeat(np.linspace(0,1,13),5)
            taper(g,.39+.18*np.cos(7*j+sign))
            p[g,0]-=sign*t*(1.97+1.08*np.cos(3*j))
            p[g,1]+=.58*(1-t)+.87*t*np.cos(1.79*j)
            p[g,2]-=t*t*(2.6+1.27*np.cos(2*j)-j*.144)
    return p

def fit(o,pose):
    me=o.data
    name=o.name
    ishead=name in ('Head','NapBody')
    tail=name=='Tail'
    off=np.array(o.location)*100 if name!='Head' else np.zeros(3)
    if pose=='Nap':off=np.array((0,0,8.2))
    base=read(me.vertices).astype(float)*100+off
    roots=guides(me)
    index=roots[:,None]+np.arange(7)
    ref=base.copy()
    # The sitting FBX has a different number of cheek and crown tufts.
    head_count=464731 if pose=='Cat' else 466397
    ears=(294,74368) if pose=='Cat' else (0,74319)
    whiskers=(49,74074) if pose=='Cat' else (0,74319)
    if ishead:
        ref[:head_count]=headspace(base[:head_count],pose)
    if pose=='Nap':ref[head_count:]=base[head_count:]@yaw
    x,y,z=ref.T
    ax=np.abs(x)
    badge=np.zeros(len(x),bool)
    silver=np.zeros(len(x),bool)
    trim=np.ones(len(x))
    wav=.19*np.sin(6*x+.79*y)+.14*np.sin(4*y-2*z)+.15*np.sin(2.4*x+1.7*z)
    if ishead:
        assert len(x)>=head_count
        h=np.arange(len(x))<head_count
        chin=(z<31.49+wav-.046*ax)&(y<-14.2)&(ax<4.6+wav+.36*(31-z))
        fleck=((x+.68)/.68)**2+((z-31.97)/.52)**2<1+.73*wav
        badge=h&(chin|(fleck&(y<-21.38)))
        trim[h]=.79+.21*smooth(ax[h],5,2)
        for i in whiskers:
            silver[117983+i:118258+i]=True
            for j in range(13):
                silver[116658+i+105*j:116723+i+105*j]=True
        if pose=='Nap':
            paw=(z<4.35+wav)&(y<-9.3)&(x>-10.5)&(x<5.4)
            badge|=(~h)&paw&(np.arange(len(x))<max(roots[roots<len(x)-95000]))
    elif name=='Body':
        if pose=='Cat':
            width=(3.1+.97*np.cos(.63*z)+.64*np.sin(1.09*z)+.06*(z-15))
            badge|=(ax<width+wav+.3)&(y<-11)&(z>10+wav)&(z<33.5)
            badge|=(z<4.31+.42*(x>0)+wav)&(y<-10.1)
            badge|=(z<3.65+wav)&(y<-7)&(ax>6.4)
            trim[:]=1-.39*smooth(z,12,22)*smooth(y,1,-9)
        else:
            width=2.93+.96*np.cos(.69*z)+.43*np.sin(.69*z+y*.9)
            badge|=(ax<width+wav+.55)&(y<-17.9)&(z>10.7+wav)&(z<26)
            badge|=(ax<3.7+.97*np.sin(.93*y)+wav)&(z<14.35+wav)&(y>-13)&(y<1.8+wav)
            badge|=(ax<3.64-.42*abs(y-12)+wav)&(z<16)&(y>6.3)
            trim[:]=.93-.33*smooth(y,-4,-17)
    elif not tail:
        top=4.46+.37*(x>0)+.42*np.sin(x*1.32)+wav
        if name.startswith('Rear'):top+=1.15
        badge=z<top
        trim[:]=.80
    else:
        trim[:]=.78
    # Color each lock from its root to retain ragged borders through all poses.
    badge[index]=badge[roots,None]
    if ishead:
        inset=np.logical_or.reduce([(roots>=46377+i)&(roots<61322+i) for i in ears])
        badge[index[inset]]=False
        silver[index[inset & (np.sin(roots*.76)>.888)]]=True
    corners=np.empty(len(me.loops),'i')
    me.loops.foreach_get('vertex_index',corners)
    first=np.empty(len(me.polygons),'i')
    me.polygons.foreach_get('loop_start',first)
    ids=corners[first]
    slots=np.empty(len(me.polygons),'i')
    me.polygons.foreach_get('material_index',slots)
    if np.any(badge):
        me.materials.append(material('Milk'))
        slots[(slots<4)&badge[ids]]=len(me.materials)-1
    if ishead:slots[silver[ids]]=12
    me.polygons.foreach_set('material_index',slots)
    def fit_points(points):
        a=read(points).astype(float)*100+off
        anchor=(a[roots]+a[roots+1])*.5
        a[index]=anchor[:,None]+(a[index]-anchor[:,None])*trim[roots,None,None]
        if ishead:
            for k in [0,2,4]:
                pair=index[inset,k:k+2]
                middle=a[pair].mean(axis=1,keepdims=True)
                a[pair]=middle+.32*(a[pair]-middle)
            a[:head_count]=unhead(face(headspace(a[:head_count],pose),ears,whiskers),pose)
        if pose=='Nap':a[:,2]=np.maximum(a[:,2],0)
        if name=='Body':
            if pose=='Walk':
                a[:,0]*=1-.133*smooth(y,-6,-16)
                a[:,1]+=.97*smooth(y,-14,-22)
            else:
                a[:,0]*=1-.174*smooth(z,12,21)*smooth(y,5,-7)
        result=((a-off)*.01).astype('f')
        assert np.isfinite(result).all()
        points.foreach_set('co',result.ravel())
    fit_points(me.vertices)
    if me.shape_keys:
        for k in me.shape_keys.key_blocks:fit_points(k.data)
        if name=='Head' and 'Expr_Pupil_Dilate' in me.shape_keys.key_blocks:
            pupil=me.shape_keys.key_blocks['Expr_Pupil_Dilate'].data
            a=headspace(read(pupil)*100,pose)
            for i,s in [(0,-1),(74319,1)]:
                pupil_zone=slice(78252+i,80044+i)
                weight=np.repeat([0,.12,.26,.46,.63,.76,.88,.952,1,1,1,1,1,1],128)
                u=s*a[pupil_zone,0]-3.565
                v=a[pupil_zone,2]-36.62-.035*u
                du=np.clip(u+.045,-.756,.756)*.58*weight
                dv=np.clip(v+.027,-.862,.862)*.28*weight
                a[pupil_zone,0]+=s*du
                a[pupil_zone,1]+=.278*du+.18*(2*u*du+2*v*dv)
                a[pupil_zone,2]+=dv+.035*du
            pupil.foreach_set('co',(unhead(a,pose)*.01).astype('f').ravel())
            me.shape_keys.key_blocks['Expr_Pupil_Dilate'].slider_min=-1
            o.parent.id_properties_ui('Expr_Pupil_Dilate').update(min=-1.,max=1.)
    me.update()
    print(pose,name,len(roots),'locks, white faces:',badge[ids].sum(),flush=True)

def update(pose):
    for key in colors:
        if key!='Milk':material(key)
    for o in list(bpy.context.scene.objects):
        if o.type=='MESH':fit(o,pose)

if __name__=='__main__':
    assert Path(bpy.data.filepath).name=='03_Muc_Actions.blend'
    update('Walk')
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(folder/'04_Muc.blend'),compress=True)
