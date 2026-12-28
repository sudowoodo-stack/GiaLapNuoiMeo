from pathlib import Path
import numpy as np, bpy as b, math
from math import sin,cos,pi
root=Path(__file__).resolve().parent
out=root.parents[1]/'Assets/Surface'
b.ops.wm.read_factory_settings(use_empty=True)
src=b.data.images.load(str(root/'sunset_jhbcentral_8k.hdr'))
w,h=src.size
pixels=np.empty(w*h*4,np.float32)
src.pixels.foreach_get(pixels)
rgb=pixels.reshape(h,w,4)[:,:,0:3]
# South-facing half of the rooftop panorama, centred on the cloud break.
rgb=np.take(rgb[850:3350],np.arange(1910-2048,1910+2048)%w,axis=1).copy()
print('radiance',np.percentile(rgb,[5,25,50,75,90,98]))
for name,gain,tint in [('Evening',1.35,[1.05,.935,.88]),('Night',.035,[.43,.6,1]),('Morning',2.7,[.93,1,1.06])]:
 a=np.ones((2500,4096,4),np.float32)
 light=rgb*gain*np.array(tint,np.float32)
 a[:,:,:3]=light/(light+.77)
 if name=='Night':
  lamps=(rgb[:,:,0]>rgb[:,:,2]*1.5)&(rgb[:,:,0]>.24)&(np.arange(2500)[:,None]<1330)
  a[lamps,:3]=np.array([1,.53,.17])*np.minimum(rgb[lamps,0,None]*2.3,1)
 img=b.data.images.new(name,4096,2500,float_buffer=True)
 img.pixels.foreach_set(a.ravel())
 img.file_format='PNG';img.filepath_raw=str(out/(name+'.png'))
 img.save()
 b.data.images.remove(img)
v=[];f=[]
for j in range(41):
 lat=(j/40*2500+850-2048)*pi/4096
 for i in range(81):
  az=(i/80-.5)*pi
  v.append((68*sin(az),68*cos(az),1.47+68*math.tan(lat)))
  if i and j:
   k=len(v)-1;f.append((k-82,k-81,k,k-1))
geo=b.data.meshes.new('Rooftops');geo.from_pydata(v,[],f);geo.update()
uv=geo.uv_layers.new(name="UVMap")
for l in geo.loops:
 i=l.vertex_index;uv.data[l.index].uv=(i%81/80,i//81/40)
ob=b.data.objects.new('Rooftops',geo);b.context.scene.collection.objects.link(ob)
b.ops.export_scene.fbx(filepath=str(out/'Rooftops.fbx'),axis_forward='-Z',axis_up='Y',bake_anim=False)

