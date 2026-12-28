"""Original geometry. blender -b -P Art/Street/build.py"""
from pathlib import Path
import shutil
source=(Path(__file__).resolve().parents[1]/'Shop/build.py').read_text(encoding='utf8')
exec(source.split('# Structure, shop')[0])
random.seed(243)
wood='Wood_AF784C'
wall='Wall_F2EADC'
iron='364442'
slate='45656A'
def lobby():
    # Recessed lift visible through the two glazed entrance leaves.
    B(wall,0,3.36,1.5,4.5,1.28,3)
    B('B5A79C',0,1.28,.016,2.32,2.88,.032)
    B(iron,0,2.64,1.16,1.74,.17,2.32)
    B(glow,0,1.42,2.96,1.24,.34,.036)
    B(black,0,2.695,2.49,.35,.07,.18)
    text(glow,0,2.65,2.49,'1',.11,.14)
    for s in (-1,1):
        B(steel,.388*s,2.55,1.12,.765,.06,2.16)
        B(wall,1.685*s,1.5,1.5,1.13,3,3)
        B(iron,1.685*s,-.06,1.22,1.13,.13,2.44)
        for j in range(12):
            B(wood,s*(1.167+.091*j),-.142,1.22,.079,.05,2.44)
        for edge in (.026,1.09):
            B(iron,s*edge,-.08,1.19,.05,.105,2.38)
        for z,h in ((.08,.16),(2.33,.1)):
            B(iron,s*.56,-.08,z,1.12,.105,h)
        B(glass,s*.56,-.08,1.22,1.04,.015,2.15)
        B(cream,s*.56,-.092,1.42,1.04,.006,.042)
        for z in (.79,1.27):
            rod(gold,(s*.124,-.08,z),(s*.124,-.218,z),.014)
        rod(gold,(s*.124,-.218,.72),(s*.124,-.218,1.34),.018)
        B(iron,s*1.7,-.21,2.06,.16,.12,.34)
        B(glow,s*1.7,-.277,2.06,.096,.026,.27)
    B(forest,0,-.12,2.68,4.46,.28,.6)
    B(gold,0,-.27,2.416,4.42,.023,.026)
    text(white,0,-.271,2.69,'SẢNH AN BÌNH',.341,3.41)
    B(iron,0,-.51,2.99,4.48,1.04,.094)
    B(glow,0,-.79,2.938,3.78,.028,.018)
    B(blue,1.51,-.19,1.63,.36,.062,.225,.01)
    text(white,1.51,-.227,1.63,'12',.14,.29)
    B(black,1.32,-.19,1.27,.178,.068,.334,.012)
    for j in range(4):
        B(steel,1.32,-.226,1.36-.016*j,.105,.006,.006)
    rod(gold,(1.32,-.224,1.2),(1.32,-.245,1.2),.04,n=16)
    B(iron,-1.65,-.196,1.24,.84,.132,.92)
    for i in range(4):
        z=.91+.22*i
        for x in (-1.85,-1.45):
            B(steel,x,-.267,z,.389,.028,.208)
            B(black,x,-.285,z+.052,.314,.01,.028)
            B(cream,x-.063,-.285,z-.036,.141,.01,.047)
            icon(iron,x+.127,-.289,z-.036,.019,.019,10)

def row(x,y,angle,floors,paint,trim,home=False,near=False):
    global data
    previous=data
    data={}
    height=3*floors+.39
    base=3 if home else 0
    B(paint,0,2,(height+base)/2,4.5,4,height-base)
    if not home:B(trim,0,-.035,.223,4.49,.075,.446)
    for s in [-1,1]:
        B(cream,2.17*s,-.049,height/2,.15,.1,height)
    B(cream,0,1.88,height,4.62,4.48,.15)
    B(trim,0,-.134,height-.187,4.5,.28,.084)
    if random.random()<.63:
        lathe(steel,(.87,1.1,height),[(.08,.48),(.23,.54),(1.31,.54),(1.39,.47)],20)
        for j in range(5):
            rod(slate,(.87,1.1,height+.26+j*.25),(.87,1.1,height+.3+j*.25),.548,n=20)
    def window(a,z,w,h,door=False):
        B(trim,a,-.056,z,w+.14,.143,h+.14,.015 if near else 0)
        B(('E6AD65' if z>12 and a<0 else slate) if home else C([slate,'729499',ochre]),a,-.134,z,w,.024,h)
        B(trim,a,-.16,z,.046,.043,h)
        B(trim,a,-.16,z+.21*h,w,.043,.045)
        if near:
            for s in [-1,1]:
                B(trim,a+s*w*.24,-.151,z,.022,.03,h)
                B(trim,a,-.151,z+s*h*.348,w,.03,.023)
        if not door:B(cream,a,-.139,z-h/2-.082,w+.28,.329,.09)
    for level in range(1,floors):
        z=level*3+.13
        balcony=near or random.random()<.49
        B(cream,0,-.09,z,4.51,.2,.165)
        for a in [-.9,.9]:
            window(a,z+(1.16 if balcony else 1.49),1.18,2.16 if balcony else 1.49,balcony)
        if balcony:
            B(paint,0,-.45,z,3.95,.91,.18)
            B(trim,0,-.459,z+.079,4,.94,.062)
            for s in [-1,1]:
                B(cream,s*1.88,-.45,z+.502,.156,.8,.88)
            for i in range(23):
                B(iron,(i-11)*.168,-.832,z+.548,.028,.035,.917)
            for r in [.235,.82,1.009]:
                B(iron,0,-.832,z+r,3.864,.062,.05)
            if near and (not home or level==4):
                for i in range(3):
                    planter(C([-1,1])*1.4 if i==0 else (i-1.5)*1.29,-.55,z+.11,U(.96,1.65))
                for side in [-1,1]:
                    B(terra,side*1.29,-.958,z+.912,.76,.244,.226,.025)
                    for j in range(11):
                        ax=side*1.29+U(-.36,.36)
                        rod(C([green,turq]),(ax,-.96,z+1),(ax,-1.09,z+U(1.12,1.24)),.074,.042,6)
                        if j%2==0:rod(C(['D44269','F88691',white]),(ax,-1.114,z+1.152),(ax,-1.15,z+1.213),.05,.061,7)
    if home:
        lobby()
    elif near:
        for s in [-1,1]:
            window(s*1.43,1.46,.82,1.246)
            for edge in [-1,1]:
                for j in range(14):
                    B(trim,s*1.43+.6*edge,-.101,.87+j*.094,.193,.123,.082,0,(.34,0,0))
        B(walnut,0,-.075,1.157,1.355,.151,2.314,.022)
        for s in [-1,1]:
            a=s*.302
            B(wood,a,-.153,1.139,.586,.042,2.193,.013)
            for h,k in [(.46,.547),(1.52,1.205)]:
                B(walnut,a,-.184,h,.458,.03,k,.008)
                B(wood if h<1 else 'AA7048',a,-.201,h,.402,.024,k-.061,.01)
            B(gold,s*.077,-.233,1.028,.033,.058,.291,.013)
        B(steel,0,-.251,.046,1.53,.501,.092,.014)
        B(trim,0,-.122,2.57,1.847,.18,.446,.035)
        for s in [-1,1]:
            B(gold,0,-.218,2.57+s*.178,1.76,.018,.014)
            B(gold,s*.876,-.218,2.57,.014,.018,.363)
            B(iron,s*.813,-.15,2.033,.098,.31,.051)
            lathe(glow,(s*.813,-.251,1.787),[(0,.072),(.19,.098)],8)
            lathe(iron,(s*.813,-.251,1.97),[(0,.129),(.076,.037)],8)
        text(white,0,-.225,2.57,C(['HƯƠNG TRÀ','TIỆM MAY','HẺM HOA','TÓC MÂY']),.26,1.59)
        for j in range(33):
            a=(j-16)*.133
            rod(C([terra,'A64429','CB6442']),(a,-.025,2.974),(a,-.639,2.832),.078,n=9)
        for s in [-1,1]:
            planter(1.81*s,-.344,0,1.42)
        rod(steel,(2.023,-.093,.02),(2.023,-.093,height-.3),.051)
        B(blue,.816,-.098,1.56,.243,.062,.157,.007)
        text(white,.816,-.134,1.56,str(int(12+x*2+y*3+18)),.1,.201)
    else:
        window(0,1.33,2.93,2.51,True)
    R=Euler((0,0,angle)).to_matrix()
    for m,(vs,fs,sm) in data.items():
        points,faces,smooth=previous.setdefault(m,([],[],[]))
        n=len(points)
        points.extend(R@V(v)+V((x,y,0)) for v in vs)
        faces.extend(tuple(i+n for i in f) for f in fs)
        smooth.extend(sm)
    data=previous

B('Paving_D0D0D0',.6,2.6,-.12,21,14.8,.24)
palette=[('E9B96C',forest),('A2C5BA',slate),('DD946F',walnut),(wall,turq),('E4CEAA',blue)]
for i in range(-2,3):
    row(i*4.5,-4.3,pi,[3,2,5,4,2][i+2],*( (wall,forest) if not i else palette[i+2]),not i,True)
    row(i*4.5,9.76,0,C([2,3,4]),*C(palette))
for s,a in [(-9.28,pi/2),(10.78,-pi/2)]:
    for i in range(3):
        row(s,-2.05+i*4.5,a,C([2,3,4]),*C(palette),near=s<0 and i<2)
# Drain covers and granite edging
for y in [-2.57,2.59]:
    B('91867B',-1.52,y,.003,15.3,.236,.006)
    for j in range(31):
        x=-8.94+j*.495
        if j%6==2:
            B(black,x,y,.008,.48,.208,.008)
            for k in range(12): B(iron,x+(k-5.5)*.04,y,.012,.021,.214,.008)
        else:
            B(C(['B5A79C','C0B2A7','A69B91']),x,y,.007,.487,.215,.006)
for i in range(104):
    x=U(-8.68,6.05)
    y=C([-1,1])*U(.03,3.51)
    a=U(0,tau)
    half=V((cos(a),sin(a),0))*U(.033,.094)
    side=V((-half.y,half.x,0))*.39
    p=V((x,y,.018))
    mesh(C([ochre,terra,green,lemon]),[p-half,p-side,p+half,p+side,p+V((0,0,.011))],[(j,(j+1)%4,4) for j in range(4)])
for x,y in [(-8.39,-2.96),(-8.39,3.09),(6.47,-2.99)]:
    lathe(iron,(x,y,0),[(0,.154),(.092,.154),(.14,.112),(.45,.096),(.51,.064),(2.91,.045),(2.97,.192),(3.01,.192)],16)
    lathe(glow,(x,y,3),[(0,.149),(.417,.21)],8)
    lathe(iron,(x,y,3.417),[(0,.284),(.04,.284),(.178,.092),(.271,.034)],8)
    for j in range(8):
        dx=cos(j*pi/4);dy=sin(j*pi/4)
        rod(iron,(x+.151*dx,y+.151*dy,3),(x+.214*dx,y+.214*dy,3.42),.014,n=6)
    for h in [.51,2.84,3.039,3.39]:rod(gold,(x,y,h),(x,y,h+.027),.075 if h<3 else (.16 if h<3.1 else .21),n=16)
for j in range(5):
    def wire(t):
        return (-9.32+t*20.19,-2.98+.054*j+.2*sin(t*pi),6.31+.13*j-(1.24+j*.102)*sin(t*pi))
    for i in range(32):
        rod(iron,wire(i/32),wire((i+1)/32),.011,n=6)
# City bicycle
def bike(x,y):
    def tube(a,b,r=.019,m=turq):
        rod(m,(x+a[0],y,.33+a[1]),(x+b[0],y,.33+b[1]),r,n=8)
    for dx in [-.519,.519]:
        def rim(i,r):return (dx+cos(i*tau/36)*r,sin(i*tau/36)*r)
        for i in range(36):
            tube(rim(i,.306),rim(i+1,.306),.024,black)
            tube(rim(i,.279),rim(i+1,.279),.009,steel)
            if i%2:tube((dx,0),rim(i,.278),.0026,steel)
        rod(steel,(x+dx,y-.056,.33),(x+dx,y+.056,.33),.03)
    seat=(-.179,.476);rear=(-.519,0);crank=(-.094,-.016);stem=(.394,.418)
    for a,b in [(rear,seat),(seat,crank),(rear,crank),(crank,stem),(seat,stem),((.519,0),(.347,.629))]:tube(a,b)
    ball(walnut,x-.179,y,.845,.119,.078,.039,.65)
    rod(steel,(x+.347,y-.231,.96),(x+.347,y+.231,.96),.014)
    for s in [-1,1]:
        rod(walnut,(x+.347,y+s*.153,.96),(x+.347,y+s*.25,.96),.023)
        rod(iron,(x-.094,y+s*.055,.314),(x-.094,y+s*.055,.314+.134*s),.012)
        B(black,x-.094,y+s*.1,.314+.134*s,.058,.093,.027)
    rod(iron,(x-.094,y-.046,.314),(x-.094,y+.046,.314),.088)
    lathe(oak,(x+.553,y,.683),[(0,.12),(.209,.166),(.23,.169)],16)
    for i in range(7):rod(walnut,(x+.553,y,.693+i*.032),(x+.553,y,.702+i*.032),.127+i*.007,n=16)
bike(-1.71,-3.924)
exec(source[source.index('bpy.data.objects.remove(label'):source.index('for key,value in data.items():bake')].replace('Shop_','Street_'))
for m,v in data.items():bake('Street_'+m,(0,0,0),{m:v})
assert all(bpy.data.objects['Street_'+m].data.uv_layers.active for m in (wall,wood,glass,'Paving_D0D0D0'))
assert max(v.co.z for v in bpy.data.objects['Street_'+wall].data.vertices)>15
print('Triangles',sum(len(f.vertices)-2 for ob in scene.objects for f in ob.data.polygons))
fbx=root/'Street.fbx'
bpy.ops.export_scene.fbx(filepath=str(fbx),object_types={'MESH'},axis_forward='-Z',axis_up='Y',apply_scale_options='FBX_SCALE_UNITS',bake_anim=False,add_leaf_bones=False)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(root/'Street.blend'))
shutil.copyfile(fbx,root.parents[1]/'Assets/Models/Street.fbx')
