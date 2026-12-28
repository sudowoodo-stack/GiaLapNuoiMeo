import bpy
import numpy as np
from mathutils.bvhtree import BVHTree


def groom(body, collection, prefix):
    if prefix not in ('An','Linh') or len(body.data.vertices)!=13380:
        raise ValueError("Expected An or Linh with MPFB HM08 body topology")
    long=prefix=='Linh'
    rng=np.random.default_rng(954 if long else 731)
    v=np.array([p.co[:] for p in body.data.vertices])
    skin=BVHTree.FromPolygons(v,[f.vertices[:] for f in body.data.polygons])
    top=v[881,2]
    eye=v[6785]
    h=top-eye[2]
    center=np.array([0,(v[5320,1]+v[962,1])/2,eye[2]+.09*h])
    axes=np.array([abs(v[5399,0]),center[1]-v[5320,1],top-center[2]])
    brown=(.037,.016,.010,1) if long else (.012,.009,.008,1)

    def strands(label,points,radius):
        n,k,_=points.shape
        assert np.isfinite(points).all() and np.min(radius)>0
        name=prefix+'_'+label
        curves=bpy.data.hair_curves.new(name)
        curves.add_curves([k]*n)
        curves.position_data.foreach_set('vector',np.ascontiguousarray(points,'f').ravel())
        radii=curves.attributes.new('radius','FLOAT','POINT')
        radii.data.foreach_set('value',np.ascontiguousarray(radius,'f').ravel())
        obj=bpy.data.objects.new(name,curves)
        collection.objects.link(obj)
        mat=bpy.data.materials.new(name)
        mat.diffuse_color=brown if label!='Lashes' else (.009,.006,.005,1)
        curves.materials.append(mat)
        curves.update_tag()

    # Radial distances on the actual head. Interpolate the same map for every lock.
    def direction(a,b):
        return np.stack((np.sin(a)*np.sin(b),-np.cos(a)*np.sin(b),np.cos(b)),axis=-1)
    step=np.pi/128
    grid=direction(*np.meshgrid(np.arange(257)*step,np.arange(107)*step))*axes
    dist=np.array([skin.ray_cast(center,d)[3]/np.linalg.norm(d) for d in grid.reshape(-1,3)]).reshape(grid.shape[:2])

    dist=np.minimum(dist,1.31)  # Stop downward rays that reach the torso.
    def scalp(a,b):
        u=(a%(2*np.pi))/step
        w=np.clip(b/step,0,105.99)
        i,j=u.astype(int),w.astype(int)
        u,w=u-i,w-j
        m=(1-w)*((1-u)*dist[j,i]+u*dist[j,i+1])+w*((1-u)*dist[j+1,i]+u*dist[j+1,i+1])
        return center+direction(a,b)*axes*m[...,None]

    # Vary length and bend coherently across small groups of neighbouring fibres.
    n=52000 if long else 45000
    rand=lambda: rng.random((n,1))
    a=(rand()*2-1)*np.pi
    limit=np.interp(abs(a),[0,.29,.59,.78,.94,1.11,1.20,1.29,1.48,1.73,2.11,2.6,np.pi],
                    [1.01,.99,1.04,1.14,1.22,1.58,1.70,1.39,1.32,1.37,1.98,2.20,2.24])
    limit+=.018*np.sin(19*a)+.035*(rand()-.5)
    b=np.arccos(1-rand()*(1-np.cos(limit)))
    x,y,z=direction(a,b).transpose(2,0,1)
    lock=np.sin(x*42+y*28)+.45*np.cos(67*y-27*x)
    phase=rand()*6.28
    fluff=(.7+.6*rand()+.16*lock)*(1+(rand()<.013)*rand())
    if long:
        # Off-centre part, sweep round the temples then release into waves.
        side=np.where(x+.125+.026*np.sin(y*8)+.02*(rand()-.5)>0,1,-1)
        end=side*(1.52+.98*y+.10*lock+.085*(rand()-.5))
        end=np.where(abs(a)>2.26,a+.08*lock,end)
        end=a+(end-a+np.pi)%(2*np.pi)-np.pi
        t=np.linspace(0,1,13)
        q=t*(2-t)
        angle=a+(end-a)*q
        tilt=b+(np.maximum(1.54,b+.07)-b)*t**1.28
        points=scalp(angle,tilt)
        lift=(.019+.011*z)*fluff*(1-np.exp(-5*t))-.0005
        points+=direction(angle,tilt)*lift[...,None]
        u=np.linspace(0,1,17)[1:]
        length=points[:,-1:,2]-top+h*(2.72+.12*lock+.32*(rand()-.5))
        wave=.009*np.sin(8*u+4*end+lock)+.001*np.sin(17*u+phase)
        tail=points[:,-1:]+direction(end+u*.14,np.ones_like(u+end)*np.pi/2)*((.019+wave)*np.sin(u*2)+.012*u)[...,None]
        tail[:,:,2]-=length*u
        points=np.concatenate((points,tail),axis=1)
    else:
        t=np.linspace(0,1,10)
        crest=np.clip((z-.18)*1.55,0,1)*np.clip(.95-y,0,1)
        travel=(.22+.58*crest)*(.73+.52*rand()+.115*lock)*t
        sweep=np.where(x<-.52,-.33,.75)+.13*lock
        dx=x+travel*sweep*crest
        dy=y+travel*(.56+.2*lock)
        dz=z-travel*(1-crest)
        angle=np.arctan2(dx,-dy)
        tilt=np.arctan2(np.hypot(dx,dy),dz)
        lift=fluff*((.004+.011*crest)*np.sin(2.65*t)+(.003+.005*crest)*t)-.0005
        points=scalp(angle,tilt)+direction(angle,tilt)*lift[...,None]
    t=np.linspace(0,1,points.shape[1])
    points[:,:,0]+=.00085*t*np.sin(9*t+phase)
    points[:,:,1]+=.00072*t*np.cos(11*t+phase)
    assert np.abs(points[:,:,0]).max()<.2
    strands('Hair',points,(.000065+.000065*rand())*(1-.94*t**2))

    brows=[]
    lashes=[]
    for sign in (-1,1):
        # HM08 eyelid rim, medial to lateral.
        for upper,indices in [(True,[60,57,54,1,0,6,9,12,15,18,21]),(False,[53,50,47,44,41,36,33,30,27])]:
            rim=v[np.array(indices)+(6784 if sign>0 else 0)]
            n=143 if upper else 69
            u=(np.arange(n)[:,None]+rand())/n
            s=np.linspace(0,1,len(rim))
            root=np.stack([np.interp(u,s,c) for c in rim.T],axis=-1)
            t=np.linspace(0,1,6)
            length=(.004+.004*rand())*(1 if upper else .51)*(.55+.54*np.sin(np.pi*u*.81))
            if long:length*=1.16
            offset=np.stack([sign*(u-.3+.26*(rand()-.5))*t,-np.sin(1.5*t)+0*u,
                             (1 if upper else -1)*(.17*t+.64*t*t)+.13*t*(rand()-.5)],axis=-1)
            lashes.append(root+offset*length[...,None])
        n=620
        u=np.clip(rand()+.024*rng.standard_normal((n,1)),-.06,1.02)
        t=np.linspace(0,1,6)
        width=(.059 if long else .077)*h
        x=sign*eye[0]*(.39+1.20*u+.05*t+.115*u*t+.025*rng.standard_normal((n,1)))
        density=np.minimum(1,.51+3*np.maximum(0,u))*(1-.68*u*u)
        z=eye[2]+h*(.103+.065*np.sin(2.92*u)-.025*u**4)+width*(rand()-.5)*density
        z=z+h*(.045-.074*u+.016*(rand()-.5))*t
        y=np.array([skin.ray_cast((xx,-.4,zz),(0,1,0))[0][1] for xx,zz in zip(x.flat,z.flat)]).reshape(x.shape)
        brows.append(np.stack((x,y-.0002-.00085*np.sin(t*2.4),z),axis=-1))
    for label,parts in [('Brows',brows),('Lashes',lashes)]:
        points=np.concatenate(parts)
        n=len(points)
        strands(label,points,(.000038+.000041*rand())*(1-.94*t**1.6))


