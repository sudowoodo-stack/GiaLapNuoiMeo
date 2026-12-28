"""Original koi garden. Shared mesh builders only, no Room scene generation."""
from pathlib import Path
src=Path(__file__).resolve().parents[1]/'Room/build.py'
exec(src.read_text(encoding='utf-8-sig').split('def pillow(')[0])
random.seed(581)
add_mesh=mesh
def mesh(m,v,f,s=False):
    if len(f)>1 and set(f[0])==set(f[-1]):
        add_mesh(m,v,[f[0]],s)
        add_mesh(m,v,f[1:],s)
    else:add_mesh(m,v,f,s)
Z=V((0,0,1))
def finish(name,origin=(0,0,0)):
    vs=[];fs=[];sm=[];indices=[];mats=[]
    for key,(v,f,s) in data.items():
        idx='Park_'+key
        mat=bpy.data.materials.get(idx)
        if not mat:
            mat=bpy.data.materials.new(idx)
            rgb=tuple((c/255)**2.2 for c in bytes.fromhex(key[-6:]))+(1,)
            mat.diffuse_color=rgb
            bs=mat.node_tree.nodes.get('Principled BSDF')
            bs.inputs['Base Color'].default_value=rgb
            bs.inputs['Roughness'].default_value=.68
            if key.startswith('Water'):
                bs.inputs['Alpha'].default_value=.33
                bs.inputs['Roughness'].default_value=.16
            if key.startswith('Glow'):
                bs.inputs['Emission Color'].default_value=rgb
                bs.inputs['Emission Strength'].default_value=3
        n=len(vs)
        vs.extend(v);fs.extend(tuple(i+n for i in face) for face in f)
        sm.extend(s);indices.extend([len(mats)]*len(f));mats.append(mat)
    geo=bpy.data.meshes.new(name)
    geo.from_pydata(vs,[],fs);geo.update()
    assert not geo.validate(),name
    for m in mats:geo.materials.append(m)
    geo.polygons.foreach_set('material_index',indices)
    geo.polygons.foreach_set('use_smooth',sm)
    uv=geo.uv_layers.new(name='UVMap')
    coords=[]
    for face in geo.polygons:
        a,b,c=map(abs,face.normal)
        for vi in face.vertices:
            x,y,z=vs[vi]
            coords.extend((x,y) if c>=max(a,b) else (y,z) if a>b else (x,z))
    uv.data.foreach_set('uv',coords)
    obj=bpy.data.objects.new(name,geo)
    scene.collection.objects.link(obj)
    obj.location=origin
    data.clear()
    print(name,len(geo.loop_triangles))
    return obj
def oval(c,pos,s,rot=(0,0,0),n=7,l=4,rough=0):
    pts=[];faces=[]
    Q=Euler(rot).to_matrix()
    for i in range(l):
        a=pi*((i+.16)/(l-.68)-.5)
        for j in range(n):
            t=tau*j/n
            d=1+U(-rough,rough)
            pts.append(V(pos)+Q@V((s[0]*cos(t)*cos(a)*d,s[1]*sin(t)*cos(a)*d,s[2]*sin(a)*d)))
            if i:
                k=i*n+j;h=i*n+(j+1)%n
                faces.append((k-n,h-n,h,k))
    faces.extend([list(reversed(range(n))),list(range(len(pts)-n,len(pts)))])
    mesh(c,pts,faces,True)
# Each carp is local to its own centreline. Head points toward positive Y.
from runpy import run_path
swim=run_path(str(root.parent/'Tank/swim.py'))['swim']
def koi(i,x,y):
    red=C(['D94821','ED6020','E99316','F1AE2B'])
    white='F9EFD5'
    black='22242D'
    fins='EBC998'
    n=22
    count=36
    pts=[]
    scale=U(.86,1.15)
    phase=U(0,9)
    for k in range(count+1):
        u=k/count
        t=pi*u
        r=.043*(.18+.91*sin(t*.88)**1.4)*(1-.78*max(0,(u-.83)/.17)**1.7)
        for j in range(n):
            a=tau*j/n
            pts.append((r*cos(a),-.159+.33*u,r*.89*sin(a)))
        if not k:continue
        for j in range(n):
            p=k*n+j;q=k*n+(j+1)%n
            a=(j+.5)*tau/n
            v=sin(phase+u*17+cos(a)*1.1)+.53*cos(phase+4*cos(a)+8*u)+U(-.19,.19)
            col=white if sin(a)<-.5 else red if v>.06 else black if v<-.89 and i%3 else white
            mesh(col,[pts[p-n],pts[p],pts[q],pts[q-n]],[(0,1,2,3)],True)
    mesh(white,pts[-n:],[list(reversed(range(n)))])
    for sign in [-1,1]:
        for ty,xx in [(.057,.085),(-.037,.061)]:
            p=[(sign*.021,ty,-.006),(sign*xx,ty-.042,-.012),(sign*xx*.92,ty-.062,-.014),(sign*.042,ty-.063,-.005)]
            mesh(fins,p,[(0,1,2,3),(3,2,1,0)])
            for j in range(3):
                rod(white,p[0],V(p[1]).lerp(V(p[2]),j*.47),.001,n=4)
        oval(black,(sign*.025,.139,.014),(.0058,.006,.005),n=10)
        oval(white,(sign*.026,.141,.018),(.002,.002,.002))
        rod(fins,(sign*.014,.16,0),(sign*.032,.174,-.008),.001,n=4)
        tail=[(0,-.13,0),(0,-.176,sign*.034),(0,-.228,sign*.049),(0,-.206,0)]
        mesh(red if i%2 else fins,tail,[(0,1,2,3),(3,2,1,0)])
    mesh(fins,[(0,.054,.03),(.002,.022,.058),(.005,-.087,.024),(0,-.073,.014)],[(0,1,2,3),(3,2,1,0)])
    for vs,_,_ in data.values():
        for j,p in enumerate(vs):vs[j]=V(p)*scale
    swim(finish('Koi%02d'%i,(x,y,U(.235,.282))),.402*scale,.047*scale)
for i,(x,y) in enumerate([(6.94,.96),(7.08,1.48),(7.49,.63),(7.5,1.96),(7.9,2.46),(8.35,1.36),(7.7,-.22),(8.1,.45),(8.33,-.78),(8.62,2.13),(8.99,1.2),(7.87,3.1)]):koi(i+1,x,y)
def ellipse(a,t,z):
    return (8+1.7*t*cos(a),1+3*t*sin(a),z)
mesh('Water_479B92',[ellipse(i*tau/128,.954,.345) for i in range(128)],[tuple(range(128))])
finish('PondWater')
stones=['938B7E','B1AB9D','999180','ADA392','7A766D']
mesh('33675B',[ellipse(i*tau/128,.955,.045) for i in range(128)],[tuple(range(128))])
for i in range(56):
    a=i*tau/56;d=tau/56
    vs=[]
    for t,z in [(.945,.01),(1.05,.01),(1.05,.339),(1.045,.369),(1.027,.38),(.933,.38),(.915,.366),(.915,.343),(.945,.331),(.945,.01)]:
        for j in range(4):vs.append(ellipse(a+d*(j/3*.986+.007),t,z))
    fs=[]
    for j in range(9):
        for k in range(3):
            p=4*j+k;fs.append((p,p+1,p+5,p+4))
    fs+=[tuple(range(0,36,4)),tuple(reversed(range(3,36,4)))]
    mesh(C(stones),vs,fs)
for i in range(840):
    a=U(0,tau);t=sqrt(U(0,.88));r=U(.027,.128)
    oval(C(['48665F','749183','36544B','66887B']),ellipse(a,t,.063),(r,r*.72,r*.46),(0,0,a),6,3,.18)
finish('StonePool')
greens=['3B773E','508F45','679A47','86AE51','38623A']
def leaf(c,p,d,w,bend):
    side=d.cross(Z).normalized()*w
    mid=p+d*.5+Z*bend
    pts=[p,mid+side,mid+Z*(w*.32),mid-side,p+d]
    fs=[(0,1,2),(0,2,3),(1,4,2),(2,4,3)]
    mesh(c,pts,fs,True);mesh(c,pts,[f[::-1] for f in fs],True)
def flower(p,r,colors):
    for i in range(9):
        a=i*tau/9
        leaf(C(colors),p,V((r*cos(a),r*sin(a),r*U(.4,.85))),r*.27,-.16*r)
    oval('F1B42D',p+Z*.29*r,(r*.31,r*.31,r*.22))
for a in [-1.75,-1.18,-.15,.57,1.37,1.94,2.36]:
    p=V(ellipse(a,.768,.349))
    for i in range(7):
        q=p+V((U(-.16,.16),U(-.21,.21),U(0,.007)))
        r=U(.064,.154)
        pts=[q]
        t=U(0,tau)
        for k in range(25):
            z=k*.249+t
            pts.append(q+V((r*cos(z),r*sin(z),.008+.005*sin(5*z))))
        mesh(C(greens),pts,[(0,j,j+1) for j in range(1,25)],True)
    rod(greens[0],p,p+Z*.063,.006)
    flower(p+Z*.063,.095,['FBDFDF','F8BDC4','FA92A8'])
for a in [-1.7,-.44,-.12,.41,1.22,1.71,2.02]:
    p=V(ellipse(a,1.078,0))
    for j in range(11):
        q=p+V((U(-.11,.11),U(-.16,.16),0))
        for k in range(11):
            leaf(C(greens),q,V((U(-.2,.2),U(-.2,.2),U(.18,.65))),.018,.13)
finish('Lotus')
# Slatted bench front toward negative Y
iron='283538'
wood=['AD6332','B86E37','AE6939']
for i in range(7):
    B(wood[i%3],3.65,3.611+.074*i,.438,1.88,.066,.044,.008)
for i in range(5):
    B(wood[i%3],3.65,4.072+i*.014,.544+i*.082,1.88,.041,.074,.006,(-.17,0,0))
for x in [2.93,4.37]:
    for s in [-1,1]:
        q=(x,3.84+s*.25,.018)
        rod(iron,q,(x,3.84+s*.15,.426),.033,.028)
        B(iron,*q,.114,.138,.03,.01)
    B(iron,x,3.84,.397,.065,.553,.05,.008)
    rod(iron,(x,4.076,.37),(x,4.175,.925),.027)
    rod(iron,(x,3.673,.404),(x,3.673,.663),.021)
    B(iron,x,3.872,.65,.054,.49,.04,.018)
    B(wood[1],x,3.872,.68,.061,.491,.03,.012)
    for i in range(5):
        rod('C29659',(x,4.043+i*.014,.544+i*.082),(x,4.068+i*.014,.544+i*.082),.007,n=8)
finish('Bench')
for x,y in [(2.04,4.13),(5.17,4.20),(8.76,-2.35)]:
    lathe(iron,(x,y,0),[(0,.168),(.095,.17),(.109,.13),(.22,.103),(.56,.089),(.59,.066),(2.74,.046),(2.83,.152),(2.876,.149)])
    lathe('Glow_FFDEA3',(x,y,2.87),[(0,.134),(.35,.199),(.37,.184)],8)
    for i in range(8):
        a=tau*i/8
        rod(iron,(x+.138*cos(a),y+.138*sin(a),2.85),(x+.207*cos(a),y+.207*sin(a),3.241),.012,n=6)
    lathe(iron,(x,y,3.23),[(0,.238),(.039,.245),(.137,.085),(.172,.052),(.251,.009)],8)
    for h in [.55,2.75]:
        rod('BD8D43',(x,y,h),(x,y,h+.022),.086)
finish('Lanterns')
for x,y,w,d in [(3.68,4.76,2.83,.74),(8.18,4.97,2.55,.87),(9.97,1.41,.42,2.75)]:
    B('746A5A',x,y,.175,w,d,.35,.05)
    B('B7AD9B',x,y,.37,w+.05,d+.05,.09,.034)
    B('513B2A',x,y,.413,w-.066,d-.076,.03)
    for i in range(74):
        p=V((x+w*U(-.45,.45),y+d*U(-.4,.4),.42))
        q=p+V((U(-.07,.07),U(-.07,.07),U(.1,.33)))
        rod('396031',p,q,.004,n=4)
        for j in range(6):
            leaf(C(greens),p,V((U(-.17,.17),U(-.17,.17),U(.02,.21))),.04,.067)
        if i%2:flower(q,.065,C([['F9D486','ECB438'],['F7F0D8'],['DE685B','F58774']]))
finish('Planters')
def tree(x,y,index):
    bark=['624638','6E5543','574238']
    p=V((x,y,0))
    trunk=p+V((U(-.28,.28),U(-.18,.18),1.78))
    rod(bark[0],p,trunk,.213,.141)
    for i in range(8):
        a=tau*i/8
        rod(C(bark),p+V((.32*cos(a),.32*sin(a),.004)),p.lerp(trunk,.38),.112,.047,n=7)
    for i in range(8):
        a=2.39996*i
        axis=V((cos(a),sin(a),0))
        start=trunk+axis*.053
        mid=start+axis*U(.41,.89)+Z*U(.57,1.48)
        rod(C(bark),start,mid,.102,.053,n=7)
        for j in range(4):
            end=mid+axis*U(.15,.91)+Z*U(.43,1.48)+V((U(-.49,.49),U(-.53,.53),0))
            rod(C(bark),mid,end,.046,.012,n=6)
            palette=['366342','527741','729345','89AD4D'] if index!=2 else ['924627','BE5B27','D68031','E89743']
            for k in range(8):
                tip=end+V((U(-.67,.67),U(-.68,.64),U(-.32,.46)))
                rod(bark[2],end,tip,.014,.004,n=4)
                for _ in range(17):
                    q=tip+V((U(-.39,.39),U(-.41,.41),U(-.32,.36)))
                    theta=U(0,tau)
                    r=U(.12,.285)
                    c=palette[max(0,min(3,int((q.z-tip.z)*3+U(.48,3.29))))]
                    u=V((r*cos(theta),r*sin(theta),U(-.19,.11)))
                    v=V((-u.y,u.x,U(-.18,.17)))*.48
                    points=[q-u*.54,q+v,q+u,q-v]
                    mesh(c,points,[(0,3,2,1),(1,2,3,0)])
    finish('Tree'+str(index))
for i,(x,y) in enumerate([(1.19,5.11),(6.56,5.16),(9.36,4.64),(9.95,-2.37)]):tree(x,y,i)
bpy.ops.export_scene.fbx(filepath=str(root/'Park.fbx'),object_types={'MESH'},axis_forward='-Z',axis_up='Y',bake_anim=False,add_leaf_bones=False)
scene.world=bpy.data.worlds.new('Day')
scene.world.color=(.68,.83,1.0)
bpy.ops.object.light_add(type='SUN',location=(0,-2,7))
sun=bpy.context.object
sun.data.energy=2.6
sun.data.angle=.17
sun.rotation_euler=(.46,-.55,-.31)
bpy.ops.object.camera_add(location=(1,-7,5))
cam=scene.camera=bpy.context.object
scene.render.engine='CYCLES'
scene.cycles.samples=5
scene.cycles.use_denoising=True
scene.render.resolution_x=1024
scene.render.resolution_y=672
scene.render.resolution_percentage=100
bpy.context.preferences.filepaths.save_version=0
def preview(name,loc,target,lens):
    cam.location=loc
    cam.data.lens=lens
    cam.rotation_euler=(V(target)-cam.location).to_track_quat('-Z','Y').to_euler()
    scene.render.filepath=str(root/(name+'.png'))
    bpy.ops.render.render(write_still=True)
cam.rotation_euler=(V((5.8,1.8,1.85))-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.lens=26
bpy.ops.wm.save_as_mainfile(filepath=str(root/'Park.blend'))
# Ground preview only. Unity supplies the actual ground.
bpy.ops.mesh.primitive_plane_add(size=65)
bpy.context.object.data.materials.append(bpy.data.materials['Park_999180'])
preview('overview',(1,-7,5),(5.8,1.8,1.85),26)
preview('feeding',(5.7,1,1.54),(7.3,1,.32),29)


