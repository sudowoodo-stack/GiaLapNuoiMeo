"""Original geometry generated in Blender 5.3. Run blender -b -P Art/Shop/build.py from repo root."""
import bpy,bmesh,random,sys
from math import *
from mathutils import Vector as V, Euler
from pathlib import Path
from functools import cache
root=Path(__file__).resolve().parent
bpy.ops.wm.read_factory_settings(use_empty=True)
random.seed(804)
U=random.uniform
C=random.choice
scene=bpy.context.scene
data={}
def mesh(m,v,f,s=False):
    vs,fs,sm=data.setdefault(m,([],[],[]))
    n=len(vs)
    vs.extend(v)
    fs.extend(tuple(i+n for i in face) for face in f)
    sm.extend([s]*len(f))
@cache
def cube(x,y,z,b):
    bm=bmesh.new()
    bmesh.ops.create_cube(bm,size=1)
    for v in bm.verts: v.co=V((v.co.x*x,v.co.y*y,v.co.z*z))
    if b: bmesh.ops.bevel(bm,geom=list(bm.edges),offset=min(b,min(x,y,z)*.48),segments=3,affect='EDGES')
    bm.verts.index_update()
    return [v.co.copy() for v in bm.verts],[tuple(v.index for v in f.verts) for f in bm.faces]
def B(m,x,y,z,w,d,h,b=0,r=(0,0,0)):
    v,f=cube(w,d,h,b)
    a=Euler(r).to_matrix()
    mesh(m,[a@p+V((x,y,z)) for p in v],f)
def lathe(m,p,profile,n=24,axis=(0,0,1)):
    q=V(axis).to_track_quat('Z','Y')
    pts=[q@V((r*cos(t*tau/n),r*sin(t*tau/n),z))+V(p) for z,r in profile for t in range(n)]
    last=len(pts)-n
    fs=[(i+j,i+(j+1)%n,i+(j+1)%n+n,i+j+n) for i in range(0,last,n) for j in range(n)]
    mesh(m,pts,fs,True)
    mesh(m,pts[:n]+pts[-n:],[range(n-1,-1,-1),range(n,n*2)])
def rod(m,p,q,r,r2=None,n=12):
    d=V(q)-V(p)
    lathe(m,p,[(0,r),(d.length,r2 or r)],n,d)
def ball(m,x,y,z,w,d,h,k=1,t=0):
    def powr(a):return copysign(abs(a)**k,a)
    pts=[]
    for i in range(15):
        a=pi*(i/14-.5)*.999
        for j in range(28):
            u=j*tau/28
            X=w*powr(cos(a)*cos(u))
            Y=d*powr(cos(a)*sin(u))
            if k<.5 and w>.32:
                X+=.007*sin(19*Y+3*a)*sin(u+1)**2
                Y+=.008*cos(21*X-3*a)
                dz=.006*(sin(13*X+Y*5)+.48*cos(25*(X+Y)))*sin(2*a)
            else:dz=0
            pts.append((x+X*cos(t)-Y*sin(t),y+Y*cos(t)+X*sin(t),z+h*powr(sin(a))+dz))
    mesh(m,pts,[(i+j,i+(j+1)%28,i+(j+1)%28+28,i+j+28) for i in range(0,392,28) for j in range(28)]+[tuple(range(27,-1,-1)),tuple(range(392,420))],True)
# Vietnamese open-front grocery, world metres. Local front -Y.
forest='1B4740';turq='427565';jade='6B9781';cream='F6E9C9';ochre='D9AA62';gold='DCA351';white='FFF5DD'
terra='B44932';red='DD5738';charcoal='242C2B';wood='A36842';oak='C6925D';walnut='74482F';steel='89918B'
lemon='E8BE52';blue='467C92';green='64924B';glow='Glow_FFE5AF';glass='Glass_B3DEDC';black='15282C'
font=bpy.data.fonts.load('C:/Windows/Fonts/arialbd.ttf')
curve=bpy.data.curves.new('Typography','FONT')
curve.font=font
curve.align_x='CENTER';curve.align_y='CENTER';curve.resolution_u=3
curve.extrude=.003
label=bpy.data.objects.new('Typography',curve)
scene.collection.objects.link(label)
def text(m,x,y,z,body,h,w):
    curve.body=body
    curve.size=1
    tmp=label.to_mesh()
    v=[p.co[:] for p in tmp.vertices]
    fs=[tuple(p.vertices) for p in tmp.polygons]
    assert len(v),body
    xmin=min(p[0] for p in v);xmax=max(p[0] for p in v)
    zmin=min(p[1] for p in v);zmax=max(p[1] for p in v)
    scale=min(h/(zmax-zmin),w/(xmax-xmin))
    mesh(m,[(x+(i-(xmin+xmax)/2)*scale,y-k,z+(j-(zmin+zmax)/2)*scale) for i,j,k in v],fs)
    label.to_mesh_clear()
def icon(m,x,y,z,w,h,n=24):
    mesh(m,[(x+w*cos(j*tau/n),y,z+h*sin(j*tau/n)) for j in range(n)],[range(n)])
def kitty(x,y,z,r,fur):
    def dot(m,u,v,a,b,layer):
        icon(m,x+u*r,y-layer*.00088,z+v*r,a*r,b*r)
    for s in [-1,1]:
        mesh(fur,[(x+r*s*u,y-.0008,z+r*v) for u,v in [(.18,.3),(.88,.17),(.81,1.12)]],[range(3)[::s]])
        mesh('E99776',[(x+r*s*u,y-.0015,z+r*v) for u,v in [(.29,.45),(.75,.21),(.727,.923)]],[range(3)[::s]])
    dot(fur,0,0,1,.79,2)
    dot(cream,0,-.32,.54,.387,3)
    for s in [-1,1]:
        dot(black,s*.394,.09,.093,.13,4)
        dot(white,s*.376,.141,.028,.04,5)
        dot(terra,s*.625,-.167,.143,.066,4)
        dot(black,s*.115,-.295,.128,.145,4)
        dot(cream,s*.115,-.261,.126,.136,5)
        for j in [-1,1]:
            rod(black,(x+s*.69*r,y-.004,z-r*(.267+j*.058)),(x+s*1.189*r,y-.004,z-r*(.28+j*.15)),r*.018,n=6)
    dot(black,0,-.17,.105,.073,6)
def planter(x,y,z,s):
    lathe(terra,(x,y,z),[(0,.105*s),(.21*s,.141*s),(.216*s,.154*s),(.246*s,.154*s),(.25*s,.138*s)],20)
    rod(walnut,(x,y,z+.25*s),(x,y,z+.257*s),.131*s,n=20)
    for i in range(23):
        t=i*2.406
        out=V((cos(t),sin(t),0));side=V((-sin(t),cos(t),0));up=V((0,0,1))
        q=V((x,y,z))+s*(out*U(.01,.072)+up*.248)
        l=U(.17,.38);h=U(.19,.71)
        pts=[]
        for j in range(7):
            a=j/6
            center=q+s*(out*(l*a*a)+up*(a*h-.21*a**3))
            for k in [-1,0,1]:
                pts.append(center+s*sin(a*pi)**.6*(side*k*.048-up*.019*abs(k)))
        fs=[(j,j+1,j+4,j+3) for j in range(18) if j%3!=2]
        color=C([forest,turq,'6F953B','44713E'])
        mesh(color,pts,fs,True);mesh(color,pts,[f[::-1] for f in fs],True)
# Structure, shop tiles and recessed wall
cx=-4.525
B('D7BA89',cx,5.978,3.91,8.55,.21,7.82)
B('D8BE96',cx,4.93,.047,8.55,2.14,.094,.018)
B('D6B27C',cx,5,3.154,8.55,2,.192)
for i in range(19):
    for j in range(5):
        B(C(['C6B9A1','D2C4AB','CDBFA5']),-8.575+i*.45,4.07+j*.417,.099,.446,.412,.012,.002)
for x in [-8.67,-.38]:
    B('D8AF69',x,4.956,3.934,.26,2.086,7.868,.01)
    B(forest,x,3.904,1.535,.276,.216,3.07,.018)
    for z in [.17,.365,2.722,2.967]: B(turq,x,3.884,z,.296,.251,.073,.008)
    B(ochre,x,3.786,1.544,.057,.015,2.25,.005)
# Fascia, awning with canvas scallops
B(forest,cx,3.989,3.547,8.53,.24,.93,.024)
for z in [3.156,3.938]:B(gold,cx,3.849,z,8.34,.032,.027,.003)
for s in [-1,1]:
    B(gold,cx+s*4.157,3.849,3.547,.028,.032,.788,.003)
    for k in [0,1,2]:
        icon(gold,cx+s*(1.70+k*.145),3.841,3.55,.021,.021)
text(white,cx,3.819,3.575,'TIỆM MỰC',.607,3.16)
text(cream,-1.604,3.818,3.59,'TRÁI CÂY',.208,1.65)
text(gold,-1.604,3.817,3.322,'TƯƠI MỖI NGÀY',.115,1.59)
icon(ochre,-7.89,3.839,3.55,.332,.332,48)
kitty(-7.89,3.834,3.525,.237,cream)
text(cream,-6.91,3.816,3.602,'TẠP HÓA',.162,1.064)
text(gold,-6.91,3.816,3.361,'06:00 - 22:00',.089,1.081)
B(walnut,cx,3.928,2.994,8.54,.119,.136,.009)
for j in range(33):
    x=cx+(j-16)*.257
    c=cream if j%2 else terra
    B(c,x,3.551,2.853,.257,.91,.036,.004,(.311,0,0))
    B(c,x,3.124,2.635,.257,.042,.18,.008)
    icon(c,x,3.101,2.549,.1284,.089)
    rod(ochre,(x-.127,3.103,2.546),(x-.127,3.103,2.707),.003,n=5)
rod(charcoal,(-8.752,3.177,2.681),(-.298,3.177,2.681),.023)
for x in [-8.522,-6.03,-3.122,-.491]:
    rod(charcoal,(x,3.15,2.666),(x,4.066,2.967),.022)
    rod(charcoal,(x,3.3,2.716),(x,3.944,2.358),.016)
# Upstairs stucco, window lintels, shutters and balcony
B('D6A758',cx,4.892,5.864,8.49,.235,3.88)
for z,w,depth in [(4.076,.13,.964),(7.371,.098,.55),(7.554,.154,.64),(7.802,.154,.88)]:
    B(cream,cx,4.581,z,8.56,depth,w,.014)
for x in [-7.205,-4.525,-1.845]:
    B('FAE5AF',x,4.707,5.697,1.725,.23,2.323,.009)
    B(walnut,x,4.561,5.681,1.498,.116,2.163,.012)
    B('34494E',x,4.488,5.687,1.393,.038,2.054)
    B(glass,x,4.444,5.687,1.392,.018,2.05)
    for s in [-1,1]:
        for j in range(6):
            B('CBBEA4',x+s*(.445+j*.038),4.457,5.586,.04,.017,1.838,.004)
        xx=x+s*1.004
        B(forest,xx,4.543,5.68,.452,.093,2.152,.012)
        for j in range(23):
            B(C([turq,'4A7767','436E62']),xx,4.486,4.704+j*.085,.382,.066,.066,.004,(.32,0,0))
    for j in range(-2,3):B(cream,x+j*.348,4.413,5.696,.039,.072,2.125,.003)
    for j in range(-2,3):B(cream,x,4.411,5.686+j*.526,1.443,.074,.036,.002)
    B(cream,x,4.529,4.566,1.844,.537,.128,.013)
    B(cream,x,4.56,6.903,1.938,.436,.132,.008)
    B(terra,x,4.48,7.012,1.977,.57,.088,.009,(.168,0,0))
    for j in range(16):
        xx=x+(j-7.5)*.122
        rod('AD4F32',(xx,4.162,7.006),(xx,4.775,7.102),.043,n=9)
for i in range(53):
    x=-8.654+i*.159
    B(forest,x,4.047,4.612,.024,.024,1.024)
    if i%2==0:
        for s in [-1,1]:
            B(forest,x+.079,4.047,4.615+s*.143,.018,.022,.325,0,(0,.493*s,0))
for z in [4.223,4.992,5.126]:B(forest,cx,4.047,z,8.441,.056,.056,.005)
for x,s in [(-8.384,1.24),(-7.789,.827),(-5.981,1.45),(-2.72,.866),(-1.477,1.29),(-.83,.99)]:
    planter(x,4.322,4.141,s)
# Rainwater downpipes and address plate
for x in [-8.675,-.37]:
    rod('8A826A',(x,4.051,4.091),(x,4.051,7.725),.054,n=18)
    for z in [4.273,5.523,6.644,7.23]:rod(steel,(x,4.051,z),(x,4.051,z+.052),.062)
B(blue,-.38,3.755,1.956,.229,.03,.177,.006)
text(white,-.38,3.731,1.956,'28',.104,.169)
# Grocery shelving in the shade, bottles, tins and pantry stock
palette=[terra,forest,red,'677EA0',cream,blue,lemon,turq,'D78167','8F5135','8CA65B']
for sx in [-7.56,-5.571,-3.582,-1.593]:
    B(walnut,sx,5.77,1.357,1.963,.123,2.477,.014)
    for s in [-1,1]:B(oak,sx+s*.951,5.533,1.355,.057,.527,2.471,.004)
    for row in range(6):
        z=.188+.451*row
        B(wood,sx,5.525,z,1.964,.518,.046,.004)
        B(oak,sx,5.259,z,1.969,.028,.05,.003)
        if row==5:continue
        for i in range(12):
            x=sx+(i-5.5)*.151
            if i%3==0:
                color=C(palette);h=U(.22,.363)
                B(white,x,5.241,z,.099,.009,.037)
                B(charcoal,x,5.235,z,.059,.003,.009)
            if row in [1,3]:
                lathe(color,(x,5.371,z+.025),[(0,.057),(h*.694,.057),(.82*h,.032),(.928*h,.027)],9)
                rod(gold,(x,5.371,z+.928*h+.025),(x,5.371,z+h+.025),.031,n=9)
                rod(cream,(x,5.371,z+.08),(x,5.371,z+.15),.059,n=9)
                icon(color,x,5.31,z+.113,.021,.025,9)
            else:
                B(color,x,5.402,z+.024+h*.5,.136,.181,h)
                B(cream,x,5.309,z+h*.59,.105,.009,.101)
                icon(C([turq,red,ochre]),x,5.302,z+h*.64,.029,.029,10)
                B(walnut,x,5.302,z+h*.488,.074,.008,.009)
                B(gold,x,5.309,z+h*.956,.131,.008,.013)
    B(forest,sx,5.527,2.642,1.972,.458,.219,.008)
for x,name in [(-7.56,'CHĂM SÓC THÚ CƯNG'),(-5.571,'ĐỒ KHÔ'),(-3.582,'NƯỚC GIẢI KHÁT'),(-1.593,'GIA VỊ')]:
    text(white,x,5.279,2.652,name,.127,1.583)
# Pendant lights
for x in [-7.651,-6.16,-4.525,-2.89,-1.399]:
    rod(charcoal,(x,4.329,2.37),(x,4.329,3.057),.009)
    lathe(forest,(x,4.329,2.213),[(0,.234),(.037,.231),(.128,.116),(.151,.063),(.202,.047)],32)
    rod(gold,(x,4.329,2.211),(x,4.329,2.23),.235,n=32)
    ball(glow,x,4.329,2.209,.182,.182,.046)
# Slatted counters and shelf tags
def counter(x,w,h):
    B(walnut,x,4.258,h*.5,w,.786,h,.017)
    count=round(w/.119)
    for j in range(count):
        xx=x+w*((j+.5)/count-.5)
        B(C([wood,'985C3A','A66A45']),xx,3.858,h*.536,w/count-.005,.039,h*.89,.004)
    for z in [.149,h-.113]:
        B(oak,x,3.832,z,w,.038,.046,.004)
        for s in [-1,1]:rod(charcoal,(x+s*(w*.5-.06),3.803,z),(x+s*(w*.5-.06),3.826,z),.008)
    B(oak,x,4.246,h-.028,w+.029,.911,.056,.009)
    B(wood,x,4.246,h-.069,w,.889,.036,.005)
counter(-6.724,3.596,.924)
counter(-2.299,3.409,.94)
counter(-4.464,.864,1.072)
for x,z,line in [(-6.724,.551,'HẠT CHO MÈO'),(-2.299,.558,'HOA QUẢ TƯƠI')]:
    B(cream,x,3.813,z,1.996,.039,.389,.017)
    B(forest,x,3.783,z,1.958,.026,.348,.012)
    text(cream,x,3.761,z,line,.191,1.709)
# Cash register and till
B(black,-4.443,4.239,1.135,.571,.45,.123,.013)
B(steel,-4.443,4.008,1.138,.441,.029,.052,.007)
B(black,-4.443,4.303,1.324,.081,.057,.277,.007)
B(charcoal,-4.443,4.284,1.548,.621,.059,.372,.014)
B(blue,-4.443,4.249,1.548,.593,.011,.339,.005)
text(cream,-4.443,4.237,1.587,'XIN CHÀO!',.069,.493)
text(white,-4.443,4.237,1.478,'TIỆM MỰC',.045,.39)
for z,name in [(.733,'THANH TOÁN'),(.552,'TIỀN MẶT / QR')]:
    B(black,-4.464,3.802,z,.726,.059,.165,.007)
    text(white,-4.464,3.762,z,name,.088,.616)
# Handheld merchandise collected by material then merged with a shared pivot.
pickups={}
def take(name,pos,fn):
    global data
    old=data;data={}
    fn()
    pickups[name]=(pos,data)
    data=old
def pack(x,y,z,body,rich):
    B(body,x,y,z,.212,.114,.299,.025)
    B(body,x,y,z+.146,.216,.058,.037,.016)
    B(cream,x,y-.058,z+.005,.191,.005,.216,.002)
    B(forest,x,y,z+.166,.22,.049,.018,.005)
    B(gold,x,y-.058,z-.118,.169,.004,.009)
    icon(forest,x,y-.062,z+.021,.073,.072)
    if rich:
        kitty(x,y-.063,z+.018,.052,ochre)
        text(forest,x,y-.067,z-.082,'HẠT MÈO',.026,.162)
        text(white,x,y-.058,z+.129,'MỰC',.019,.091)
    else:
        icon(ochre,x,y-.065,z+.019,.053,.046,12)
        B(forest,x,y-.061,z-.075,.146,.006,.015)
def sign(x,y,z,product,price):
    B(wood,x,y,z,.473,.036,.226,.012)
    B(black,x,y-.021,z,.448,.011,.198,.005)
    text(white,x,y-.035,z+.046,product,.052,.37)
    text(lemon,x,y-.035,z-.043,price,.062,.387)
for i in range(14):
    x=-8.218+i*.2418
    for j in range(3):
        y=3.938+.259*j;z=1.074+.153*j
        if j>0:B(oak,x,y,.926+.0765*j,.242,.258,.153*j)
        if not j and i in [9,10,11]:continue
        pack(x,y,z,[red,forest,blue,ochre,terra][(i//3+j)%5],j==0 or i%4==0)
take('TakeBag',(-5.8,3.9,1.08),lambda:pack(-5.8,3.9,1.08,terra,True))
for x in [-5.563,-6.037]:pack(x,3.93,1.074,turq,True)
for x,name,price in [(-7.751,'VỊ GÀ','49.000 đ'),(-6.735,'CÁ NGỪ','58.000 đ'),(-5.802,'CÁ HỒI','65.000 đ')]:
    sign(x,3.78,.797,name,price)
# Open crates of citrus, apples and limes
def fruit(x,y,z,r,c,leaf=False):
    lathe(c,(x,y,z),[(r*h,r*w) for h,w in [(-.91,.17),(-.73,.649),(-.41,.927),(0,1),(.43,.93),(.741,.692),(.936,.28),(.869,.097)]],18 if leaf else 10)
    rod(walnut,(x,y,z+r*.85),(x+.002,y,z+r*1.034),r*.081,n=6)
    if leaf:
        pts=[(x+r*i,y+r*j,z+r*k) for i,j,k in [(0,0,.98),(.473,-.219,1.151),(.985,.126,1.169),(.361,.256,1.16),(.482,.016,1.209)]]
        fs=[(0,1,4),(1,2,4),(2,3,4),(3,0,4)]
        mesh(green,pts,fs);mesh(green,pts,[f[::-1] for f in fs])
for x,color,name,price in [(-3.55,'A6B842','LÊ XANH','35.000 đ'),(-2.756,'C23827','TÁO ĐỎ','48.000 đ'),(-1.962,'F48121','CAM SÀNH','32.000 đ'),(-1.168,'6B983B','CHANH','25.000 đ')]:
    B(walnut,x,4.235,.956,.781,.775,.031,.004)
    for s in [-1,1]:
        B(wood,x+s*.379,4.238,1.023,.021,.818,.142,.007)
        for j in range(2):B(oak,x,4.238+s*.397,.97+j*.046,.774,.017,.04,.003)
    for row in range(6):
        for col in range(6):
            xx=x-.307+col*.122+U(-.008,.008)
            yy=3.925+row*.122+U(-.009,.009)
            if name=='CAM SÀNH' and row==0 and col in [1,2]:continue
            fruit(xx,yy,1.025,U(.053,.063),color,C([True,False,False]))
    for row in range(4):
        for col in range(5):
            fruit(x-.246+col*.121+U(-.006,.006),4.108+row*.121,1.111+U(-.006,.006),.059,C([color,color,'DF7220' if name=='CAM SÀNH' else color]),col==1)
    sign(x,3.782,.802,name,price)
B(oak,-2.1,3.92,.992,.172,.114,.047,.008)
take('TakeOrange',(-2.1,3.9,1.08),lambda:fruit(-2.1,3.9,1.08,.067,'FF9124',True))
# Hanging produce signs
for x,name in [(-6.711,'GÓC MÈO'),(-2.316,'TRÁI CÂY')]:
    B(forest,x,4.061,1.935,1.54,.073,.346,.013)
    text(white,x,4.011,1.953,name,.201,1.291)
    for s in [-1,1]:
        rod(gold,(x+s*.653,4.061,2.075),(x+s*.653,4.061,3.09),.009)
        B(ochre,x,4.021,1.935+s*.139,1.49,.009,.012)
bpy.data.objects.remove(label,do_unlink=True)
bpy.data.curves.remove(curve)
@cache
def material(name):
    mat=bpy.data.materials.new('Shop_'+name)
    rgb=tuple((int(name[-6:][i:i+2],16)/255)**2.2 for i in (0,2,4))+(1,)
    mat.diffuse_color=rgb
    bs=mat.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=rgb
    bs.inputs['Roughness'].default_value=.61
    if name.startswith('Glow'):
        bs.inputs['Emission Color'].default_value=rgb
        bs.inputs['Emission Strength'].default_value=3
    if name.startswith('Glass'):
        bs.inputs['Alpha'].default_value=.13
    return mat
def bake(name,pivot,parts):
    vs=[];fs=[];smooth=[];idx=[]
    for j,(v,f,s) in enumerate(parts.values()):
        fs.extend(tuple(i+len(vs) for i in face) for face in f)
        vs.extend(V(p)-V(pivot) for p in v)
        smooth.extend(s);idx.extend([j]*len(f))
    geo=bpy.data.meshes.new(name)
    geo.from_pydata(vs,[],fs)
    for m in parts:geo.materials.append(material(m))
    geo.polygons.foreach_set('use_smooth',smooth)
    geo.polygons.foreach_set('material_index',idx)
    geo.update()
    assert not geo.validate(),name
    uv=geo.uv_layers.new(name='UVMap')
    coords=[]
    for face in geo.polygons:
        a,b,c=map(abs,face.normal)
        for vi in face.vertices:
            x,y,z=vs[vi]
            coords.extend((x,y) if c>=max(a,b) else (y,z) if a>b else (x,z))
    uv.data.foreach_set('uv',coords)
    ob=bpy.data.objects.new(name,geo)
    scene.collection.objects.link(ob);ob.location=pivot
for key,value in data.items():bake('Shop_'+key,(0,0,0),{key:value})
for name,(pivot,parts) in pickups.items():bake(name,pivot,parts)
print('Triangles',sum(len(f.vertices)-2 for ob in scene.objects for f in ob.data.polygons),flush=True)
bpy.ops.export_scene.fbx(filepath=str(root/'Shop.fbx'),object_types={'MESH'},axis_forward='-Z',axis_up='Y',apply_scale_options='FBX_SCALE_UNITS',bake_anim=False,add_leaf_bones=False)
def light(x,y,z,power,size,target):
    bpy.ops.object.light_add(type='AREA',location=(x,y,z))
    ob=bpy.context.object
    ob.data.energy=power;ob.data.size=size;ob.data.color=(1,.84,.63)
    ob.rotation_euler=(V(target)-ob.location).to_track_quat('-Z','Y').to_euler()
light(-7,-2,7,780,4,(-4,4,3))
light(-4.5,2.56,2.109,101,6,(-4.5,4,1))
for x in [-7.651,-6.16,-4.525,-2.89,-1.399]:
    light(x,4.329,2.13,26,.48,(x,4.7,1.01))
scene.world=bpy.data.worlds.new('Day')
scene.world.color=(.6,.71,.9)
scene.render.engine='CYCLES';scene.cycles.samples=3;scene.cycles.use_denoising=True
scene.render.resolution_x=1000;scene.render.resolution_y=780;scene.render.resolution_percentage=100
bpy.ops.object.camera_add()
cam=bpy.context.object;scene.camera=cam
def aim(pos,target,lens):
    cam.location=pos
    cam.data.lens=lens
    cam.rotation_euler=(V(target)-V(pos)).to_track_quat('-Z','Y').to_euler()
aim((-4.73,-7.34,3.42),(-4.52,4,3.88),38)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(root/'Shop.blend'))
for view in ['Shop','Counter']:
    if view=='Counter':aim((-4.922,.235,1.681),(-4.547,4,1.295),16)
    scene.render.filepath=str(root/(view+'.png'))
    bpy.ops.render.render(write_still=True)
