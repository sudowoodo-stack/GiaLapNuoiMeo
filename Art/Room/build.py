"""Original geometry generated in Blender 5.3. Run blender -b -P Art/Room/build.py from repo root."""
import bpy,bmesh,random,sys
from math import *
from mathutils import Vector as V, Euler
from pathlib import Path
from functools import cache
root=Path(__file__).resolve().parent
bpy.ops.wm.read_factory_settings(use_empty=True)
random.seed(819)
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
def grid(m,n,k,fn,double=False):
    pts=[fn(i/n,j/k) for j in range(k+1) for i in range(n+1)]
    faces=[(a,a+1,a+n+2,a+n+1) for a in range((n+1)*k) if a%(n+1)<n]
    mesh(m,pts,faces,True)
    if double:mesh(m,pts,[face[::-1] for face in faces],True)
def trim(m,fn,n,r):
    last=fn(0)
    for i in range(1,n+1):
        p=fn(i/n)
        rod(m,last,p,r,n=5)
        last=p
def pillow(m,x,y,z,w,d,h,rx,rz):
    R=Euler((rx,0,rz)).to_matrix()
    def panel(a,b,t):
        u=2*a-1;v=2*b-1
        dist=(1-u**2)*(1-v**2)
        X=u*(w-.016*(1-v*v))
        Y=v*(d-.012*(1-u*u))
        pleat=(sin(13*u+v*3)**8+sin(11*v-4*u)**8)*exp(-dist*10)
        Z=t*h*(dist**.39)*(1-.39*pleat)+.007*sin(5*u+v)*cos(v*7)+.012*u*v
        return R@V((X,Y,Z))+V((x,y,z))
    grid(m,32,24,lambda a,b:panel(a,b,1))
    grid(m,32,24,lambda a,b:panel(1-a,b,-1))
    for t in [0,1]:
        trim(m,lambda a:panel(t,a,0),24,.0027)
        trim(m,lambda a:panel(a,t,0),32,.0027)
def linen(a,b):
    u=2*a-1
    side=max(0,(abs(u)-.82)/.18)
    foot=max(0,1-b/.102)
    X=.826*u-.1*copysign(side**1.5,u)+.031*u
    Y=.318+1.653*b+.061*foot**1.4
    Z=.56-.156*(side**2+foot**2)**.7
    X+=.008*sin(Y*25+u)*side
    Y+=.014*sin(12*X)*foot+.034*u*b
    Z+=.009*sin(X*11+Y*3)+.006*cos(19*Y-X*21)+.003*sin(32*Y+8*X)
    Z-=.012*(sin(12*X+.72*sin(Y*5))**14+sin(Y*11+X*3)**12)*(.38+.62*abs(u))
    return V((-1.67+X,Y,Z))
def bedcover():
    grid('92A784',72,82,linen,True)
    for t in [0,1]:
        trim('92A784',lambda a:linen(a,t),72,.006)
        trim('92A784',lambda a:linen(t,a),82,.006)
    def cuff(a,b):
        p=linen(a,.845+b*.158)
        p.z+=.018+.015*sin(b*pi)
        p.x+=.006*(2*a-1)
        return p
    grid('607D66',72,12,cuff,True)
    for t in [0,1]:trim('607D66',lambda a:cuff(a,t),72,.009)
    def throw(a,b):
        u=2*a-1
        p=linen(a,.078+.291*b+.018*u)
        p.x+=.014*u
        p.z+=.015+.006*cos(b*9+u*3)-.069*max(0,(abs(u)-.93)/.07)**2
        return p
    grid('E4C7A4',72,32,throw,True)
    for t in [0,1]:
        trim('E4C7A4',lambda a:throw(a,t),72,.005)
        for b in [.072,.11,.182]:
            grid(rose,72,1,lambda a,k:throw(a,abs(t-b)+.013*k)+V((.001*(a-.5),0,.0025)),True)
        for j in range(54):
            start=throw(t,j/54)
            rod(ivory,start,start+V(((t-.5)*.033,U(-.006,.006),U(-.084,-.045))),.003,n=5)
oak='AF784C'; birch='DBB181'; dark='70472F'; ivory='FAEFDA'; flax='DBC8AB'; ink='293439'; metal='948980'; gold='CB924C'; moss='617D66'; sage='93A88E'; pine='32554B'; rose='BC6243'; sea='467485'; blue='233D58'; light='Glow_FFDE9E'
books=[oak,rose,ivory,flax,moss,sea,blue,dark]
# Architecture and staggered oak boards
B(dark,0,0,-.055,5,6,.055)
for i in range(32):
    x=(i-15.5)*5/32
    y=-3
    while y<2.999:
        l=min(3-y,U(1.24,1.95) if y>-3 else U(.25,1.9))
        B(C(['C08F64','CD9E73','C79669','D2A57C','C49267']),x,y+l/2,-.015,.1556,l-.001,.03,.0014)
        y+=l
wall='F2EADC'
B('F8F1E4',0,0,2.86,5,6,.12)
for s in [-1,1]:
    B(wall,2.56*s,0,1.4,.12,6,2.8)
    B(birch,2.49*s,0,.045,.022,6,.09,.004)
    B(wall,s*2.14,3.06,1.4,.72,.12,2.8)
    B(wall,s*1.51,-3.06,1.4,2,.12,2.8)
    B(birch,s*1.51,-2.99,.045,2,.022,.09)
B(wall,0,-3.06,2.49,1.04,.12,.62)
B(wall,0,3.06,.28,3.56,.12,.56)
B(wall,0,3.06,2.67,3.56,.12,.26)
B(oak,0,-3,1.09,1.02,.072,2.18,.009)
for i in range(-3,4): B(dark,i*.14,-2.963,1.09,.003,.002,2.15)
for s in [-1,1]: B(dark,.52*s,-2.97,1.1,.065,.1,2.2,.004)
B(dark,0,-2.97,2.2,1.1,.1,.065,.004)
rod(ink,(-.39,-2.96,.98),(-.39,-2.9,.98),.037)
rod(ink,(-.39,-2.9,.98),(-.24,-2.9,.98),.013)
B(pine,0,-2.59,.007,1.04,.62,.014,.006)
for i in range(10): B(moss,0,-2.84+i*.055,.014,1,.008,.002)
# Window
for x in [-1.78,-.9,0,.9,1.78]:B(ink,x,3,1.55,.044,.095,1.98,.003)
for z in [.56,2.17,2.54]:B(ink,0,3,z,3.59,.095,.042,.003)
B(birch,0,2.95,.55,3.68,.31,.055,.006)
rod(dark,(-2.23,2.8,2.63),(2.23,2.8,2.63),.019)
for s in [-1,1]:
    side='Left' if s<0 else 'Right'
    for j in range(10):rod('Rings'+side+'_'+gold,(s*(1.51+j*.07-2.23),0,.05),(s*(1.51+j*.07-2.23),0,-.05),.009)
    def curtain(i,j):
        u=i/96; v=j/20
        return (s*(-.78+.78*u+.08*sin(v*pi)*(1-u)),-.005+.044*cos(u*tau*9+v*.6)+.018*sin(v*9+u*20),-.02-v*(2.49+.015*cos(u*21)))
    pts=[curtain(i,j) for j in range(21) for i in range(97)]
    faces=[(j*97+i,j*97+i+1,j*97+i+98,j*97+i+97) for i in range(96) for j in range(20)]
    mesh('Curtain'+side+'_EAD9BB',pts,faces,True)
    mesh('Curtain'+side+'_EAD9BB',pts,[f[::-1] for f in faces],True)
# Balcony
B('92999A',0,3.58,-.13,5,1.1,.2)
B(ink,0,4.04,1.02,5,.078,.065,.006)
for i in range(-16,17):B(ink,i*.15,4.04,.49,.0234,.0234,1)
# Glazed pots and branching rubber trees
def plant(x,y,z,h):
    rng=random.Random(round((x+2*y)*121))
    rand=rng.uniform
    pot='D3966D' if h>.6 else ivory
    base=V((x,y,z))
    lathe(pot,base,[(i*h,j*h) for i,j in [(0,.107),(.011,.133),(.024,.133),(.026,.106),(.036,.096),(.212,.136),(.217,.144),(.242,.144),(.247,.139),(.247,.129),(.216,.129)]],32)
    lathe('483C2C',base,[(.217*h,.127*h),(.224*h,.123*h)],32)
    for j in range(18):
        t=rand(0,tau);r=rand(.03,.115)*h
        rod(rng.choice([oak,dark,flax]),(x+r*cos(t),y+r*sin(t),z+.222*h),(x+r*cos(t),y+r*sin(t),z+.227*h),h*rand(.002,.009),n=5)
    for j in range(5):
        a=j*tau/3.71
        direction=V((cos(a),sin(a),0))
        stem=base+h*(.018*direction+V((0,0,.22)))
        reach=rand(.107,.16) if j!=3 else .033
        top=rand(.53,.801) if j!=3 else .907
        for i in range(8):
            u=(i+1)/8
            node=base+h*(reach*(u+.095*sin(u*7))*direction+V((.014*sin(i*1.4),0,.22+(top-.22)*u)))
            rod('635637',stem,node,h*(.008-.005*u),h*(.007-.005*u),n=7)
            stem=node
            if i<1:continue
            a+=2.41
            out=V((cos(a),sin(a),0))
            across=V((-sin(a),cos(a),rand(-.34,.34)))
            start=node+h*(.049*out+V((0,0,.042)))
            rod('647446',node,start,.0027*h,n=6)
            slope=.064+.141*u
            length=rand(.167,.237)
            width=length*rand(.256,.365)
            def blade(t,b):
                bend=sin(t*pi)**.723
                side=2*b-1
                Z=slope*t-.161*t*t+.014*abs(side)*bend+.004*sin(9*t+2*side)*bend
                return start+h*(out*length*t+across*width*bend*side+V((0,0,Z)))
            grid(rng.choice([pine,'577142','789453','44663B']),10,4,blade,True)
            if h>.6:
                trim('8F9F5B',lambda t:blade(t,.5)+V((0,0,.001)),10,h*.00096)
                for t in [.24,.44,.64]:
                    for sign in [-1,1]:
                        trim('8F9F5B',lambda k:blade(t+k*.145,.5+k*sign*.43)+V((0,0,.001)),3,.00054)
plant(-.54,2.56,0,1.29)
plant(.8,2.94,.578,.35)
plant(1.16,2.94,.578,.22)
# Low platform bed, linen, folded blanket
for x in [-2.27,-1.07]:
    for y in [.52,2.42]:B(dark,x,y,.094,.1,.1,.188,.012)
B(oak,-1.67,1.47,.2,1.5,2.16,.16,.022)
B(dark,-1.67,2.53,.44,1.5,.064,.8,.016)
for i in range(20): B(oak,-2.38+i*.075,2.49,.56,.064,.03,.5,.008)
B('FBF0DD',-1.67,1.47,.387,1.446,2.04,.226,.049)
B('FBF0DD',-1.67,1.47,.463,1.452,2.045,.014,.007)
bedcover()
for x,a in [(-2,-.052),(-1.32,.09)]:pillow('FBF0DD',x,2.239,.61,.342,.228,.104,.21,a)
pillow('CA855D',-1.947,2.087,.711,.212,.202,.083,1.216,.12)
pillow(flax,-1.499,2.047,.653,.221,.131,.081,1.06,-.075)
# Framed mountain prints
def print_art(y,z,w,h):
    B(dark,-2.466,y,z,.048,w,h,.005)
    B(ivory,-2.44,y,z,.01,w-.034,h-.034)
    B('EBD6AD',-2.43,y,z,.012,w*.8,h*.84)
    rod(rose,(-2.42,y+.105*w,z+.138*h),(-2.419,y+.105*w,z+.138*h),w*.154,n=48)
    for j,m in enumerate([sage,moss,pine,blue]):
        pts=[]
        for i in range(41):
            u=i/40
            yy=y+(u-.5)*w*.8; x=-2.418+j*.001
            pts.extend([(x,yy,z-.42*h),(x,yy,z+h*(.028-.102*j+.051*cos(7*u+j*4+y)+.014*cos(u*16+y)+U(-.009,.009)))])
        mesh(m,pts,[(i,i+2,i+3,i+1) for i in range(0,80,2)])
print_art(.984,1.56,.74,.94)
print_art(-.099,1.54,.46,.57)
# Paper lamps
rod(dark,(-2.5,2.04,1.26),(-2.27,2.04,1.26),.026)
ball('Bed'+light,-2.27,2.04,1.26,.144,.144,.162)
rod(ink,(0,0,2.8),(0,0,2.48),.009)
rod(oak,(0,0,2.765),(0,0,2.8),.088,n=32)
ball('Paper'+light,0,0,2.47,.319,.319,.148,.87)
for i in range(-10,11):
    t=asin(i/11)
    r=.32*cos(t)**.87
    z=2.47+.148*copysign(abs(sin(t))**.87,t)
    lathe(birch,(0,0,z),[(-.001,r),(.001,r),(.001,r-.002),(-.001,r-.002)],48)
# Handwoven low rug, border and diamond motif
B('D8B990',0,-.18,.006,1.69,2.18,.012,.006)
for s in [-1,1]:
    for a,w,m in [(.038,.007,dark),(.065,.024,ivory),(.094,.01,oak)]:
        B(m,s*(.845-a),-.18,.012, w,2.12,.001)
        B(m,0,-.18+s*(1.09-a),.012,1.6,w,.001)
    for i in range(148):rod(flax,(-.825+i*.0112,-.18+s*1.085,.006),(-.825+i*.0112,-.18+s*U(1.114,1.14),.004),.003,n=5)
    for j in range(6):
        x=(j-2.5)*.223
        for k in [-1,1]:
            for a in [-1,1]:B(ivory,x+k*.052,-.18+s*.88+a*.05,.013,.145,.014,.001,0,(0,0,-a*k*pi/4))
# Desk and workstation
B(birch,2.08,1.58,.722,.79,1.85,.056,.011)
for x in [1.79,2.38]:
    for y in [.74,2.41]:
        B(dark,x,y,.352,.066,.066,.704,.008)
    B(oak,x,1.58,.639,.049,1.75,.11,.006)
B(pine,1.998,1.54,.754,.508,.926,.008,.003)
# Thin bezels and independent clamped gas-spring arms
black='171A1F';alloy='424850'
def display(x,y,w,h,angle,mount,elbow):
    a=radians(angle)
    R=Euler((0,0,a)).to_matrix()
    def point(u,v,z):return V((x,y,1.12))+R@V((u,v,z))
    def panel(m,u,v,z,d,l,k,b=.002):
        B(m,*point(u,v,z),d,l,k,b,(0,0,a))
    panel(black,.013,0,-.002,.022,w+.018,h+.022,.006)
    panel('192D42',.0015,0,0,.003,w,h,.001)
    panel(alloy,.03,0,0,.016,w*.78,h*.72,.007)
    panel(metal,-.0001,0,-h*.5-.006,.002,.039,.002)
    panel(light,-.0001,-w*.45,-h*.5-.006,.002,.003,.0016)
    panel(black,.042,0,0,.008,.127,.127,.003)
    for k in [-1,1]:
        for j in [-1,1]:
            rod(metal,point(.046,.05*k,.05*j),point(.049,.05*k,.05*j),.004)
        for j in range(10):panel(black,.039,k*(.069+j*.005),.056,.003,.002,.027,.0007)
    # Edge clamp, threaded spindle and tension handle
    B(black,2.429,mount,.757,.112,.082,.014,.004)
    B(black,2.482,mount,.709,.012,.076,.103,.003)
    B(black,2.45,mount,.659,.076,.076,.012,.003)
    rod(metal,(2.444,mount,.624),(2.444,mount,.693),.006)
    rod(black,(2.444,mount,.684),(2.444,mount,.694),.023)
    rod(black,(2.444,mount-.033,.627),(2.444,mount+.033,.627),.006)
    lathe(black,(2.417,mount,.764),[(0,.037),(.014,.037),(.021,.024),(.106,.024)])
    end=point(.093,0,0)
    joint=V((2.339,elbow,1.02))
    base=V((2.417,mount,.861))
    up=V((0,0,1))
    for node in [base,joint,end]:
        lathe(black,node,[(-.031,.027),(.031,.027)],24)
        lathe(alloy,node,[(.031,.023),(.035,.022)],24)
        rod(metal,node+.035*up,node+.037*up,.006,n=6)
        lathe(gold,node,[(-.022,.0275),(-.019,.0275)])
    rod(black,point(.043,0,0),end,.026)
    rod(metal,point(.06,-.031,0),point(.06,.031,0),.011)
    for start,finish in [(base,joint),(joint,end)]:
        delta=finish-start
        rot=delta.to_track_quat('X','Z').to_euler()
        mid=(start+finish)*.5
        B(alloy,*mid,delta.length,.036,.044,.007,rot)
        B(black,*(mid+.022*up),delta.length*.77,.026,.009,.004,rot)
        rod(black,start-.028*up,mid-.028*up,.009)
        rod(metal,mid-.028*up,finish-.028*up,.005)
        for k in [.32,.7]:B(black,*(start+delta*k-.012*up),.013,.044,.069,.004,rot)
    cable=[point(.037,-.055,-.048),point(.065,-.055,-.088),end-.048*up,joint-.048*up,base-.048*up,V((2.49,mount,.786)),V((2.49,mount,.598)),V((2.445,mount,.571))]
    for u,v in zip(cable,cable[1:]):rod(black,u,v,.004,n=8)
display(2.2,1.57,.69,.388125,0,1.224,1.474)
display(2.126,2.103,.3375,.6,22,2.322,2.019)
# Keep the original furniture colour sequence after removing the procedural wallpaper
for _ in range(231):random.random()
# One baked mesh for key legends. Local right is -Y, up is +X.
key_rows=[
    "Ctrl Win Alt Fn _ _ _ _ _ _ _ Alt < v >",
    "Shift Z X C V B N M , . / Shift ^ Fn End",
    "Caps A S D F G H J K L ; ' Enter Ins PgD",
    "Tab Q W E R T Y U I O P [ ] | PgU",
    "Esc 1 2 3 4 5 6 7 8 9 0 - = Del Home",
]
font=bpy.data.curves.new('Legends','FONT')
font.align_x='CENTER'
font.align_y='CENTER'
font.resolution_u=3
font.extrude=.00014
font.offset=.00012
label=bpy.data.objects.new('Legends',font)
scene.collection.objects.link(label)
for i,row in enumerate(key_rows):
    assert len(row.split())==15
    for j,text in enumerate(row.split()):
        if text=='_':continue
        font.body=text
        font.size=.016 if len(text)==1 else .008
        glyph=label.to_mesh()
        assert glyph.polygons,text
        mesh('282825',[(1.855+.026*i+v.co.y,1.769-.026*j-v.co.x,.80325+v.co.z) for v in glyph.vertices],[tuple(f.vertices) for f in glyph.polygons])
        label.to_mesh_clear()
bpy.data.objects.remove(label,do_unlink=True)
bpy.data.curves.remove(font)
B(ink,1.907,1.587,.775,.144,.413,.023,.007)
for i in range(5):
    for j in range(15):
        if i==0 and 4<=j<=10:continue
        B(rose if (i,j)==(4,14) else C([flax,ivory]),1.855+.026*i,1.405+.026*j,.795,.023,.023,.016,.003)
B(flax,1.855,1.587,.795,.023,.18,.016,.003)
ball(ink,1.922,1.273,.782,.061,.037,.024,.75)
B(metal,1.947,1.273,.806,.025,.004,.004)
for x,y in [(2.264,1.109),(1.965,2.312)]:
    B(dark,x,y,.86,.131,.117,.22,.008)
    for z,r in [(.824,.045),(.916,.022)]:
        rod(ink,(x-.064,y,z),(x-.069,y,z),r,n=32)
        rod(metal,(x-.069,y,z),(x-.072,y,z),r*.4,n=24)
rod(ink,(1.796,2.398,.75),(1.796,2.398,.77),.087,n=32)
rod(gold,(1.796,2.398,.77),(1.796,2.398,1.29),.009)
rod(gold,(1.796,2.398,1.29),(1.770,2.387,1.29),.01)
lathe(pine,(1.770,2.387,1.18),[(0,.095),(.091,.037),(.121,.031)])
ball('Desk'+light,1.770,2.387,1.18,.071,.071,.029)
lathe(ivory,(1.824,2.157,.75),[(0,.038),(.102,.047),(.104,.042),(.094,.041)])
rod(dark,(1.824,2.157,.843),(1.824,2.157,.846),.041,n=24)
for j in range(12):
    def handle(i):return (1.824,2.116-.035*sin(i*pi/12),.806+.03*cos(i*pi/12))
    rod(ivory,handle(j),handle(j+1),.006)
# Chair
for i in [-1,1]:
    for j in [-1,1]:rod(dark,(1.38+i*.241,1.56+j*.23,.002),(1.38+i*.164,1.56+j*.173,.44),.018,.026)
    rod(oak,(1.192,1.56+i*.216,.384),(1.099,1.56+i*.216,.92),.019)
ball(moss,1.38,1.56,.45,.254,.27,.062,.33)
ball(oak,1.107,1.56,.827,.044,.278,.117,.37)
# Bookcase
for y in [-.21,.59]:B(oak,2.32,y,1,.36,.035,2,.004)
for i in range(6):
    z=.04+i*.39
    B(oak,2.32,.19,z,.36,.82,.036,.004)
    y=-.171
    if i==0:
        for k in range(2):
            yy=.005+k*.369
            B(flax,2.31,yy,.192,.298,.354,.264,.009)
            B(birch,2.31,yy,.312,.308,.361,.037,.006)
            B(oak,2.156,yy,.213,.014,.12,.043,.004)
            B(ivory,2.146,yy,.213,.007,.1,.031)
        continue
    if i==2:
        for k in range(5):
            B(C(books),2.319+U(-.011,.011),.026+U(-.01,.01),z+.042+k*.044,.232,.311,.043,.005)
            B(flax,2.313,.025,z+.042+k*.044,.247,.291,.029)
        y=.211
    while y<.486 and i<5:
        h=U(.178,.316); w=U(.025,.064)
        if i==3 and y>.07:break
        x=U(2.288,2.344)
        col=C(books)
        B(col,x,y+w/2,z+.019+h/2,.246,w,h,.0035)
        B(flax,x+.008,y+w/2,z+.018+h/2,.219,w*.866,h+.003)
        mark=ivory if col in (dark,blue,pine,sea) else dark
        for a in [.033,.046,h-.027]:B(gold,x-.124,y+w/2,z+.019+a,.003,w*.81,.003)
        if U(0,1)>.32:
            for j in range(4): B(mark,x-.124,y+w/2,z+h-.033-j*.009,.003,w*U(.31,.71),.003)
        else:B(mark,x-.124,y+w/2,z+h-.068,.003,w*.58,.069,.001)
        y+=w+.002
plant(2.294,.37,1.228,.294)
plant(2.29,.12,2.008,.485)
# Entry storage, ceramic vase and mirror
B(dark,-1.53,-2.8,.455,1.65,.373,.786,.012)
B(birch,-1.53,-2.8,.842,1.668,.39,.036,.006)
for i in range(4):
    x=-2.14+i*.407
    B(oak,x,-2.611,.45,.399,.026,.731,.006)
    for j in range(12):B(birch,x-.18+j*.0325,-2.595,.45,.014,.012,.721,.004)
    rod(ink,(x,-2.58,.68),(x,-2.551,.68),.017)
    B(dark,x,-2.8,.046,.31,.3,.092)
rod(gold,(-1.52,-3,1.59),(-1.52,-2.936,1.59),.506,n=64)
rod('AABCC2',(-1.52,-2.935,1.59),(-1.52,-2.929,1.59),.488,n=64)
plant(-2.104,-2.783,.861,.639)
lathe(sea,(-.987,-2.78,.86),[(0,.065),(.08,.096),(.144,.098),(.21,.041),(.29,.034)])
for i in range(6):
    p=V((-.987,-2.78,1.13)); q=p+V((U(-.174,.174),U(-.064,.064),U(.18,.431)))
    rod(dark,p,q,.002,n=6)
    ball(C([rose,ivory,flax]),*q,.044,.038,.034)
# Freestanding walnut frame, ivory mat and inset gold fillet
B(dark,-1.448,-2.709,.978,.172,.016,.236,.004)
B(ivory,-1.448,-2.6985,.978,.154,.005,.218,.001)
for side in [-1,1]:
    B(oak,-1.448+.0815*side,-2.7,.978,.009,.018,.236,.0015)
    B(oak,-1.448,-2.7,.978+.1135*side,.154,.018,.009,.0015)
    B(gold,-1.448+.065*side,-2.696,.978,.002,.0016,.196,.0004)
    B(gold,-1.448,-2.696,.978+.097*side,.128,.0016,.002,.0004)
B(dark,-1.448,-2.757,.925,.047,.009,.147,.003,(-.53,0,0))
# Kitchen, zellige tile backsplash
B(dark,2.18,-1.63,.45,.6,2.62,.79)
B('B7B5A5',2.18,-1.63,.874,.64,2.64,.052,.006)
for j in range(5):
    for k in range(22):
        B(C(['CBD9CA','C7D2C6','D4DBCE']),2.485,-2.879+k*.119,.96+.12*j,.029,.117,.118,.002)
for i in range(5):
    y=-2.678+i*.524
    B(sage,1.878,y,.46,.036,.514,.761,.005)
    for s in [-1,1]:
        B(moss,1.857,y+s*.221,.46,.014,.052,.741,.004)
        B(moss,1.857,y,.46+s*.343,.014,.402,.055,.004)
    B(gold,1.83,y,.725,.036,.164,.016,.005)
    B(birch,2.316,y,1.973,.36,.514,.871,.005)
    B(oak,2.133,y,1.973,.029,.5,.859,.004)
    B(gold,2.103,y-.17,1.684,.034,.013,.148,.003)
B(light,2.246,-1.63,1.532,.031,2.581,.015)
# Induction hob, kettle
B(ink,2.171,-2.47,.912,.497,.63,.023,.009)
for y in [-2.611,-2.317]:
    rod(metal,(2.2,y,.923),(2.2,y,.924),.125,n=40)
    rod(ink,(2.2,y,.924),(2.2,y,.925),.121,n=40)
lathe(rose,(2.2,-2.611,.925),[(0,.093),(.028,.12),(.096,.115),(.146,.071),(.16,.062)])
ball(ink,2.2,-2.611,1.1,.025,.025,.019)
rod(rose,(2.2,-2.54,1.014),(2.2,-2.421,1.092),.046,.021)
for i in range(16):
    def arc(i):return (2.2+.107*cos(i*pi/16),-2.611,1.038+.15*sin(i*pi/16))
    rod(ink,arc(i),arc(i+1),.012)
# Sink, tap, chopping board
B(metal,2.139,-.91,.904,.413,.636,.013,.006)
B(ink,2.139,-.91,.912,.373,.596,.007,.003)
B('677378',2.139,-.91,.916,.32,.545,.003)
rod(metal,(2.14,-.91,.918),(2.14,-.91,.921),.046,n=24)
rod(metal,(2.39,-.91,.9),(2.39,-.91,1.177),.023)
rod(metal,(2.39,-.91,1.177),(2.2,-.91,1.177),.018)
rod(metal,(2.2,-.91,1.177),(2.2,-.91,1.12),.018)
B(oak,2.411,-1.97,1.124,.035,.286,.453,.016,(0,.156,0))
B(birch,2.141,-1.6,.916,.348,.43,.032,.01)
lathe(ivory,(2.141,-1.6,.932),[(0,.065),(.04,.114),(.096,.142),(.096,.133),(.01,.064)])
for j in range(5):ball(C([rose,'EAA444','B9C06E']),2.141+.071*cos(j*2.4),-1.6+.071*sin(j*2.4),1.018,.046,.046,.048)
ball(rose,2.141,-1.6,1.079,.047,.047,.05)
plant(2.307,-.456,.9,.324)
# Wall switch, hooks, hanging tote
for y in [-2.72,-.352]:
    B(ivory,2.459,y,1.242,.031,.094,.121,.004)
    B(flax,2.437,y,1.242,.021,.052,.069,.004)
B(birch,1.18,-2.974,1.755,1.043,.049,.098,.008)
for i in range(5):rod(dark,(.77+i*.21,-2.96,1.736),(.77+i*.21,-2.862,1.794),.016)
for s in [-1,1]:rod(flax,(.981,-2.883,1.807),(.981+.126*s,-2.829,1.447),.015)
ball('D4B387',.981,-2.833,1.278,.209,.061,.226,.31,-.029)
B(pine,.981,-2.77,1.255,.185,.008,.136,.003)
B(oak,.981,-2.764,1.305,.181,.008,.011,.002)
# Notebook, pencil, floating display shelf above the bed
B(blue,2.15,1.59,.763,.26,.183,.026,.006)
B(ivory,2.148,1.59,.763,.261,.173,.015)
rod(gold,(2.097,1.599,.783),(2.237,1.635,.783),.005)
B(birch,-2.397,1.481,2.189,.206,1.657,.046,.007)
for y in [.777,2.162]:
    B(oak,-2.479,y,2.08,.037,.032,.202,.006)
    rod(oak,(-2.47,y,2.006),(-2.302,y,2.161),.013)
plant(-2.399,1.96,2.212,.425)
for i in range(7):
    h=U(.18,.258)
    B(C(books),-2.402,.854+i*.038,2.212+.5*h,.147,.036,h,.002)
    B(gold,-2.327,.854+i*.038,2.268,.005,.03,.007)
for y,h,m in [(1.439,.206,sea),(1.615,.153,rose)]:
    lathe(m,(-2.389,y,2.212),[(0,.038),(.024,.058),(.073,.074),(.101,.067),(h*.781,.031),(h,.027)])
# Wall clock above PC
rod(oak,(2.5,1.473,1.996),(2.425,1.473,1.996),.223,n=48)
rod(ivory,(2.425,1.473,1.996),(2.421,1.473,1.996),.208,n=48)
for j in range(12):
    a=j*pi/6
    rod(ink,(2.42,1.473+.169*sin(a),1.996+.169*cos(a)),(2.42,1.473+.19*sin(a),1.996+.19*cos(a)),.005)
clock_center=V((2.412,1.473,1.996))
for hand,offset,length,radius in [('HourHand',0,hypot(.097,.059),.008),('MinuteHand',-.001,hypot(.131,.082),.006)]:
    rod(hand,(offset,0,0),(offset,0,length),radius)
# Timber wainscot, brass joint, reading light bracket
B(dark,-2.478,1.384,.612,.04,2.08,.984,.008)
for j in range(37):
    B(oak,-2.442,.381+j*.055,.605,.031,.044,.964,.003)
B(birch,-2.451,1.384,1.089,.099,2.094,.035,.004)
rod(gold,(-2.5,2.04,1.26),(-2.451,2.04,1.26),.084,n=32)
rod(gold,(-2.27,2.04,1.119),(-2.27,2.04,1.091),.04,n=24)
# Air conditioner, door latch, light control
B(ivory,0,-2.868,2.487,.998,.257,.311,.035)
B(flax,0,-2.746,2.446,.922,.025,.038,.009)
B(ink,0,-2.763,2.383,.912,.038,.085,.011)
for j in range(3):B('F8F1E4',0,-2.734,2.358+j*.022,.89,.058,.008,.002,(.181,0,0))
for j in range(15):B(metal,-.421+j*.06,-2.748,2.386,.005,.024,.067)
B(metal,.327,-2.739,2.52,.072,.005,.016,.002)
rod(gold,(0,-2.97,1.59),(0,-2.935,1.59),.019,n=24)
rod(ink,(0,-2.935,1.59),(0,-2.931,1.59),.011)
B(ivory,.669,-2.979,1.246,.118,.042,.148,.007)
for i in [-1,1]:B(flax,.669+.025*i,-2.955,1.246,.039,.027,.093,.005)
# Three pinned travel postcards near the monitor, pen cup
rod(dark,(2.438,.778,1.591),(2.438,2.346,1.591),.003)
for i in range(6):
    y=.913+i*.253
    B(ivory,2.448,y,1.484,.011,.184,.208,.004)
    B([sea,flax,sage,blue,'EBD6AD',pine][i],2.441,y,1.492,.006,.161,.161)
    rod([gold,rose,ivory][i%3],(2.438,y-.022,1.522),(2.435,y-.022,1.522),.029,n=24)
    for j in range(2):
        pts=[]
        for k in range(24):
            u=k/23
            pos=y-.08+.16*u
            xx=2.434-j*.001
            pts.extend([(xx,pos,1.412),(xx,pos,1.472-.027*j+.013*cos(u*7+i+j*2)+.004*cos(u*17))])
        mesh([moss,pine][j],pts,[(k,k+1,k+3,k+2) for k in range(0,46,2)])
    B(oak,2.43,y,1.582,.015,.014,.052,.002)
lathe(moss,(2.374,1.876,.75),[(0,.039),(.098,.051),(.099,.044),(.022,.039)])
for i in range(6):
    x=2.374+.046*cos(i*2.4);y=1.876+.046*sin(i*2.4)
    rod([oak,gold,rose][i%3],(2.374,1.876,.778),(x,y,.919+i*.008),.005)
# Cups, salt and tea jars, soap bottle
for i in range(3):
    y=-1.431-.142*i
    z=1.034+.031*i
    lathe([flax,ivory,sea][i],(2.397,y,.9),[(0,.052),(.009,.061),(z-.916,.061),(z-.9,.053)])
    rod(oak,(2.397,y,z),(2.397,y,z+.019),.057,n=24)
    B(ivory,2.336,y,.973,.003,.068,.032,.001)
    B(dark,2.334,y,.973,.002,.046,.004)
lathe(moss,(2.369,-.654,.9),[(0,.039),(.117,.043),(.147,.015)])
rod(ink,(2.369,-.654,1.047),(2.369,-.654,1.077),.012)
rod(ink,(2.369,-.654,1.077),(2.309,-.654,1.077),.005)
# Bake by colour to limit renderers
for name,(vs,fs,sm) in data.items():
    is_hand=name in ('HourHand','MinuteHand')
    if is_hand:
        mat=bpy.data.materials['Room_'+ink]
    else:
        rgb=[int(name[-6:][i:i+2],16)/255 for i in range(0,6,2)]
        rgb=tuple(c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4 for c in rgb)+(1,)
        mat=bpy.data.materials.new('Room_'+name)
    
        mat.diffuse_color=rgb
        bs=mat.node_tree.nodes.get('Principled BSDF')
        bs.inputs['Base Color'].default_value=rgb
        bs.inputs['Roughness'].default_value=.32 if name in (metal,gold,ink) else .73
        if name.startswith('Glow'):
            bs.inputs['Emission Color'].default_value=rgb
            bs.inputs['Emission Strength'].default_value=2.5
    geo=bpy.data.meshes.new(name if is_hand else mat.name)
    geo.from_pydata(vs,[],fs)
    geo.update()
    assert not geo.validate(),name
    geo.polygons.foreach_set('use_smooth',sm)
    # Metric box projection, planar axes selected by face normal.
    uv=geo.uv_layers.new(name="UVMap")
    coords=[]
    for face in geo.polygons:
        a,b,c=map(abs,face.normal)
        for vi in face.vertices:
            x,y,z=vs[vi]
            coords.extend((x,y) if c>=max(a,b) else (y,z) if a>b else (x,z))
    uv.data.foreach_set("uv",coords)
    geo.materials.append(mat)
    ob=bpy.data.objects.new(geo.name,geo)
    if is_hand:ob.location=clock_center
    if name.startswith(('Rings','Curtain')):ob.location=(-2.23 if 'Left' in name else 2.23,2.8,2.6)
    scene.collection.objects.link(ob)
print('MATERIALS',len(data),'TRIANGLES',sum(len(f)-2 for _,fs,_ in data.values() for f in fs),flush=True)
bpy.ops.export_scene.fbx(filepath=str(root/'Room.fbx'),object_types={'MESH'},axis_forward='-Z',axis_up='Y',bake_anim=False,add_leaf_bones=False)
def addlight(pos,power,color,size,target):
    bpy.ops.object.light_add(type='AREA',location=pos)
    ob=bpy.context.object
    ob.data.energy=power
    ob.data.color=color
    ob.data.size=size
    ob.rotation_euler=(V(target)-V(pos)).to_track_quat('-Z','Y').to_euler()
addlight((0,3.35,1.84),380,(.82,.913,1),2.8,(0,0,.2))
addlight((0,0,2.29),88,(1,.755,.474),.72,(0,0,0))
addlight((-2.27,2.04,1.062),9,(1,.62,.32),.26,(-2.46,2.04,.55))
addlight((1.770,2.387,1.14),6,(1,.685,.395),.137,(1.770,2.387,.7))
addlight((2.246,-1.63,1.5),18,(1,.81,.6),1.21,(2.246,-1.63,.91))
scene.world=bpy.data.worlds.new('Day')
scene.world.color=(.9,1.21,1.67)
if scene.world.node_tree:scene.world.node_tree.nodes.get('Background').inputs['Color'].default_value=(.9,1.21,1.67,1)
scene.render.engine='CYCLES'
scene.cycles.samples=5
scene.cycles.use_denoising=True
scene.render.resolution_x=1024
scene.render.resolution_y=672
scene.render.resolution_percentage=100
bpy.ops.object.camera_add()
cam=bpy.context.object
scene.camera=cam
def aim(pos,target,lens):
    cam.location=pos
    cam.data.lens=lens
    cam.rotation_euler=(V(target)-V(pos)).to_track_quat('-Z','Y').to_euler()
aim((.02,-2.72,1.51),(0,1.22,1.03),20)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(root/'Room.blend'))
def render(name):
    if '--no-preview' in sys.argv:return
    scene.render.filepath=str(root/(name+'.png'))
    bpy.ops.render.render(write_still=True)
aim((-1.355,-1.995,1.123),(-1.448,-2.696,.978),38)
render('Picture')
aim((1.308,1.56,1.256),(2.18,1.64,1.056),19)
render('Monitors')
aim((1.775,1.587,1.192),(1.907,1.587,.79),29)
render('Keyboard')
aim((.02,-2.72,1.51),(0,1.22,1.03),20)
render('Room')
aim((-1.1,1.15,1.56),(.71,-1.61,1.184),17)
render('Kitchen')

