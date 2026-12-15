# Original Mumbai rooftop kit. blender -b --factory-startup -P roof.py -- out.glb preview.png
import os
_s=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'street.py')).read()
_here=os.path.dirname(os.path.abspath(__file__))
exec(_s[:_s.index("def shopframe()")].replace("os.path.dirname(os.path.abspath(__file__))","_here"))
CONC=lin(0xa79e94); BLK=lin(0x24252b); BRK=lin(0xa4563f); TIN=lin(0x8b9299); BAM=lin(0xb08a52); RUST=lin(0x8a4f33)
def tank():   # ribbed plastic water tank on a brick base, with its pipe
    for x in (-.55,.55): box(x,0,.2,.28,1.4,.4,BRK)
    box(0,0,.45,1.7,1.7,.1,CONC)
    R=[((0,0,.5),.80,.80)]
    for i in range(5): z=.56+i*.25; R+=[((0,0,z),.86,.86),((0,0,z+.13),.86,.86),((0,0,z+.17),.82,.82),((0,0,z+.21),.82,.82)]
    R+=[((0,0,1.84),.84,.84),((0,0,2.02),.62,.62),((0,0,2.10),.30,.30),((0,0,2.20),.29,.29),((0,0,2.22),.05,.05)]
    loft(R,W,14); tube([(.84,.1,.7),(1.02,.1,.7),(1.02,.1,.06),(1.5,.1,.06)],.035,STEEL); return done('Tank')
def tower():  # concrete tank on columns, with ladder
    for x in (-1.3,1.3):
        for y in (-.9,.9): box(x,y,1.1,.26,.26,2.2,CONC)
    box(0,0,2.28,3.3,2.5,.16,CONC); box(0,0,3.1,3.1,2.3,1.5,W); box(0,0,3.91,3.3,2.5,.12,CONC); box(.8,.4,4.02,.7,.7,.12,TIN)
    for x in (-.2,.2): tube([(x-.7,-1.35,0),(x-.7,-1.22,4.2)],.025,RUST,5)
    for i in range(11): tube([(-.9,-1.34+i*.011,.3+i*.35),(-.5,-1.34+i*.011,.3+i*.35)],.018,RUST,4)
    tube([(1.62,.4,3),(1.75,.4,3),(1.75,.4,.05)],.05,BLK); return done('Tower')
def tarp():   # monsoon tarpaulin sagging between bamboo poles
    for x in (-2,0,2):
        tube([(x,-1.5,0),(x,-1.5,2.05)],.04,BAM,5); tube([(x,1.5,0),(x,1.5,2.5)],.04,BAM,5)
    nx,ny=12,8;V=[];F=[]
    for k in (0,1):
        for j in range(ny+1):
            for i in range(nx+1):
                u=i/nx;v=j/ny; sag=.26*abs(math.sin(u*2*pi))*math.sin(v*pi)+.05*math.sin(u*17+v*5)
                V.append((-2.25+4.5*u,-1.8+3.6*v,2.0+.6*v-sag-k*.04-(.16 if j==0 else 0)))
    m=(nx+1)*(ny+1)
    for k in (0,1):
        for j in range(ny):
            for i in range(nx): a=k*m+j*(nx+1)+i; F.append((a,a+1,a+nx+2,a+nx+1) if k==0 else (a,a+nx+1,a+nx+2,a+1))
    mesh(V,F,W); 
    for x,y in ((-1.2,.2),(.9,-.4),(1.7,.9)): box(x,y,2.36,.28,.2,.12,BRK)
    box(-1.1,.7,.35,1.2,.7,.7,WOOD); box(.8,.9,.25,.8,.6,.5,lin(0x3c6f94)); return done('Tarp')
def shed():   # corrugated lean-to room
    box(0,.1,1.05,3.6,2.5,2.1,W); box(-.9,-1.17,.95,.8,.06,1.8,lin(0x2f6f78)); box(.75,-1.17,1.3,1.0,.05,.8,GLOW)
    for x in (.25,.75,1.25): box(x,-1.21,1.3,.05,.05,.84,DARK)
    box(.75,-1.21,.86,1.16,.1,.06,DARK)
    V=[];F=[];n=44
    for y,z in ((-1.65,2.06),(1.55,2.62)):
        for i in range(n+1): V.append((-2.05+4.1*i/n,y,z+(.045 if i%4<2 else -.045)))
    for i in range(n): F.append((i,i+1,n+2+i,n+1+i))
    mesh(V,F,lambda p,nn:tuple(a*(1-.4*max(0,noise.noise(p*1.3)))+b*.4*max(0,noise.noise(p*1.3)) for a,b in zip(TIN,RUST)))
    for x,y,z in ((-1.3,-.6,2.36),(.4,.5,2.56),(1.4,-.9,2.3)): box(x,y,z,.3,.2,.13,BRK)
    return done('Shed')
def line():   # washing lines
    for x in (-2.4,2.4): tube([(x,0,0),(x,0,2.1)],.035,RUST,5); box(x,0,2.0,.05,1.3,.05,RUST)
    random.seed(8); cols=[lin(c) for c in (0xd9483b,0xf2ead8,0x3f78a8,0xe9b23a,0x4c9a7a,0xb04a7e,0xf2ead8,0xe87f3a)]
    for y in (-.55,.55):
        tube([(-2.4,y,2.02),(-1.2,y,1.94),(0,y,1.91),(1.2,y,1.94),(2.4,y,2.02)],.01,CREAM,4); x=-2.15
        while x<1.9:
            w=random.choice((.45,.6,.9,1.2)); w=min(w,2.2-x); h=random.uniform(.6,1.45); c=random.choice(cols); V=[];F=[];n=8
            for r in range(5):
                for i in range(n+1): V.append((x+w*i/n*(1-.04*r),y+.05*math.sin(i*1.7+r*.7)*r/4,1.94-h*r/4))
            for r in range(4):
                for i in range(n): a=r*(n+1)+i; F.append((a,a+1,a+n+2,a+n+1))
            mesh(V,F,c); x+=w+random.uniform(.08,.3)
    return done('Line')
def dish():
    tube([(0,0,0),(0,0,.75)],.035,STEEL); box(0,0,.04,.4,.4,.08,CONC); d=Ve((0,-.72,.69)).normalized(); c=Ve((0,-.05,.85)); X=Ve((1,0,0)); Y=d.cross(X); V=[];F=[];n=16
    for r in range(5):
        q=.5*r/4
        for j in range(n): a=2*pi*j/n; V.append(c+X*math.cos(a)*q+Y*math.sin(a)*q+d*(q*q*.55))
    for r in range(4):
        for j in range(n): F.append((r*n+j,r*n+(j+1)%n,(r+1)*n+(j+1)%n,(r+1)*n+j))
    mesh(V,F,lin(0xc9ccd0)); tube([c+Y*-.45+d*.1,c+d*.5],.012,STEEL,4); box(*(c+d*.5),.07,.09,.07,DARK); return done('Dish')
def solar():  # solar water heater
    prism([(-.9,.25),(-.9,.32),(.7,1.25),(.7,1.18)],1.9,lin(0x1f3358))
    for i in range(9): tube([(-.8+i*.2,-.9,.35),(-.8+i*.2,.7,1.28)],.022,lin(0x7fa3c9),4)
    loft([((-1.1,.85,1.4),.05,.05),((-1.05,.85,1.4),.24,.24),((1.05,.85,1.4),.24,.24),((1.1,.85,1.4),.05,.05)],lin(0xdcdfe2),12)
    for x in (-.85,.85): tube([(x,.85,0),(x,.85,1.2)],.03,STEEL,5); tube([(x,-.85,0),(x,-.85,.3)],.03,STEEL,5)
    return done('Solar')
def pots():
    random.seed(4)
    for i in range(7):
        x=-1.5+i*.5+random.uniform(-.06,.06); y=random.uniform(-.12,.12); h=random.uniform(.24,.36); blue=i in(2,5)
        loft([((x,y,0),.11,.11),((x,y,h-.04),.16,.16),((x,y,h),.18,.18),((x,y,h+.01),.14,.14)],lin(0x3d74a8) if blue else lin(0xb5603c),9)
        g=lin(random.choice((0x4f8f45,0x6da548,0x3c7a4a)))
        for k in range(8):
            a=k*pi/4+random.random(); L=random.uniform(.22,.4); z=h+random.uniform(.3,.65)
            mesh([(x,y,h),(x+math.cos(a-.35)*L*.6,y+math.sin(a-.35)*L*.6,z),(x+math.cos(a)*L,y+math.sin(a)*L,z+.05),(x+math.cos(a+.35)*L*.6,y+math.sin(a+.35)*L*.6,z-.04)],[(0,1,2,3)],g)
        if i in(1,4): 
            for k in range(3): ball(x+random.uniform(-.15,.15),y+random.uniform(-.15,.15),h+.6,.045,random.choice((lin(0xe0552f),lin(0xe85a9a))),6)
    return done('Pots')
def cot():    # rope cot, plastic chair and a crate
    for x in (-.45,.45):
        for y in (-.95,.95): tube([(x,y,0),(x,y,.5)],.04,WOOD,6)
        tube([(x,-.95,.42),(x,.95,.42)],.035,WOOD,6)
    for y in (-.95,.95): tube([(-.45,y,.42),(.45,y,.42)],.035,WOOD,6)
    box(0,0,.43,.84,1.84,.03,CREAM); box(0,.15,.48,.8,1.5,.06,W); box(0,-.72,.52,.6,.3,.12,CREAM)
    R=lin(0xb8322e); box(1.25,-.2,.42,.46,.46,.05,R); box(1.25,.04,.72,.46,.05,.55,R)
    for x in (1.05,1.45):
        for y in (-.4,0): box(x,y,.21,.05,.05,.42,R)
    return done('Cot')
def hut():    # stair-head room with door, bulb and water pipe
    box(0,0,1.3,2.7,3.5,2.6,W); box(0,-.12,2.68,3.1,4.0,.16,CONC); box(0,-1.78,1.0,.95,.08,2.0,lin(0x3d6a5c)); box(.3,-1.83,1.0,.06,.05,.12,STEEL)
    ball(0,-1.88,2.25,.09,GLOW); box(1.37,.4,1.6,.06,.9,.7,GLOW); box(1.41,.4,1.6,.05,.06,.7,DARK); box(0,-2.0,.08,1.4,.5,.16,CONC)
    tube([(-1.42,1.2,0),(-1.42,1.2,2.7)],.05,BLK); tube([(1,1.2,2.7),(1,1.2,4.6)],.03,STEEL,5)
    for z,w in ((4.5,1.0),(4.25,.8),(4.0,.6)): tube([(1-w/2,1.2,z),(1+w/2,1.2,z)],.015,STEEL,4)
    return done('Hut')
def junk():
    random.seed(2)
    for r in range(3):
        for i in range(5-r): box(-.7+i*.24+r*.12,-.2,.06+r*.12,.22,.45,.11,BRK)
    for i,x in enumerate((.55,.72,.63)): tube([(x,-1.1,.06+(i==2)*.1),(x,1.1,.06+(i==2)*.1)],.055,STEEL,7)
    loft([((1.2,.3,.02),.26,.26),((1.2,.3,.2),.3,.3),((1.2,.3,.55),.27,.27),((1.2,.3,.6),.29,.29),((1.2,.3,.61),.2,.2)],lin(0x3f78a8),10)
    prism([(.45,0),(.5,0),(.95,1.3),(.9,1.3)],1.3,WOOD,x=-.4); return done('Junk')
objs=[tank(),tower(),tarp(),shed(),line(),dish(),solar(),pots(),cot(),hut(),junk()]
bpy.ops.object.select_all(action='SELECT')
bpy.ops.export_scene.gltf(filepath=OUT,export_format='GLB',use_selection=True,export_vertex_color='MATERIAL',export_yup=True)
for o,(x,y,a) in zip(objs,((-6.5,-1,0),(-6.5,4,0),(-2.2,3.5,0),(3,4,0),(-2.6,-1.6,0),(.8,-2,.5),(3,-1.2,0),(-5.8,-4.2,0),(-1,-4.6,0),(7.4,3,0),(6.2,-2.6,0))): o.location=(x,y,0); o.rotation_euler=(0,0,a)
PRV=_s[_s.index("sc.render.engine="):].replace("co.location=(0,-10,2.7); co.rotation_euler=(pi/2-.11,0,0)","co.location=(0,-17,7.5); co.rotation_euler=(pi/2-.4,0,0)")
bpy.ops.mesh.primitive_plane_add(size=80)
exec(PRV)
