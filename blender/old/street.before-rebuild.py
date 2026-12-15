# Original street furniture for the Mumbai scene. blender -b --factory-startup -P street.py -- out.glb preview.png
import os
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'props.py')).read()
exec(src[:src.index("HAIR=lin(")])
GLOW=(1,.60,.22)   # lit surfaces: the page makes this colour shine after dark
WOOD,DARK,STEEL,TYRE,CREAM=map(lin,(0x7a5236,0x2b2a33,0x9aa0a8,0x1b1b20,0xe9dcc0))
FR=[lin(c) for c in (0xe8772e,0xd83a34,0xf0c23c,0x6ea644,0xb8405e,0xe9b44c)]
def prism(prof,w,col,x=0,**k):
    n=len(prof); V=[(x-w/2,y,z) for y,z in prof]+[(x+w/2,y,z) for y,z in prof]
    o=mesh(V,[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],col,**k)
    for p in o.data.polygons: p.use_smooth=False
    return o
def box(x,y,z,a,b,c,col): return prism([(y-b/2,z-c/2),(y+b/2,z-c/2),(y+b/2,z+c/2),(y-b/2,z+c/2)],a,col,x=x)
def ball(x,y,z,r,col,n=7):
    loft([((x,y,z-r*.97),r*.2,r*.2),((x,y,z-r*.55),r*.84,r*.84),((x,y,z),r,r),((x,y,z+r*.55),r*.84,r*.84),((x,y,z+r*.97),r*.2,r*.2)],col,n)
def tube(P,r,col,n=6): loft([(p,r,r) for p in P],col,n)
def wheel(x,y,r,w,spoke=False):
    n=16;V=[];F=[];pr=[(-w/2,r*.80),(-w/2,r*.96),(0,r),(w/2,r*.96),(w/2,r*.80)]
    for a,q in pr:
        for j in range(n): t=2*pi*j/n; V.append((x+a,y+math.cos(t)*q,r+math.sin(t)*q))
    m=len(pr)
    for i in range(m):
        for j in range(n): F.append((i*n+j,i*n+(j+1)%n,((i+1)%m)*n+(j+1)%n,((i+1)%m)*n+j))
    mesh(V,F,TYRE)
    for k in range(4 if spoke else 3):
        t=pi*k/(4 if spoke else 3); d=(math.cos(t)*r*.82,math.sin(t)*r*.82); tube([(x,y-d[0],r-d[1]),(x,y+d[0],r+d[1])],.012 if spoke else .03,STEEL,5)
def awning(w,y0,z0,y1,z1,k=9):
    for i in range(k):
        c=W if i%2==0 else CREAM; x=-w/2+w*(i+.5)/k
        prism([(y0,z0),(y0,z0+.04),(y1,z1+.04),(y1-.01,z1-.20),(y1+.02,z1-.20),(y1+.02,z1)],w/k,c,x=x)
def shopframe():
    for x in (-1.75,1.75): box(x,-.28,1.5,.16,.56,3.0,CREAM)
    box(0,-.30,3.05,3.66,.60,.14,CREAM); box(0,-.36,.09,3.5,.75,.18,lin(0x8d8078)); box(0,-.60,3.46,3.6,.10,.70,DARK)
def shop():
    shopframe(); box(0,-.03,1.6,3.36,.04,2.8,GLOW)
    random.seed(5)
    for z in (1.15,1.62,2.09):
        box(0,-.17,z,3.3,.28,.04,WOOD); x=-1.55
        while x<1.55:
            w=random.uniform(.09,.2); h=random.uniform(.16,.36); box(x+w/2,-.17,z+.02+h/2,w*.9,.18,h,random.choice(FR+[CREAM,lin(0x3f78a8),lin(0x4c9a8a)])); x+=w
    box(.35,-.62,.62,2.6,.42,.88,WOOD); box(.35,-.64,1.08,2.7,.5,.05,CREAM)
    for i in range(5): box(-.65+i*.48,-.66,1.2,.34,.34,.18,FR[i]); 
    for x in (-.8,.8): tube([(x,-.45,2.98),(x,-.45,2.72)],.008,DARK,4); ball(x,-.45,2.66,.07,GLOW)
    awning(3.7,-.62,3.08,-1.65,2.62); return done('Shop')
def shutter():
    shopframe(); box(0,-.12,1.58,3.36,.10,2.8,lin(0x6d7178))
    for i in range(26): box(0,-.19,.25+i*.108,3.36,.05,.088,W)
    box(0,-.26,.30,.5,.05,.07,STEEL); box(1.45,-.50,.45,.4,.35,.55,lin(0x8a6a48)); return done('Shutter')
def cart():
    for x in (-.5,.5):
        for y in (-.62,.62): wheel(x,y,.33,.05,True)
        tube([(x,-.62,.33),(x,-.62,.74)],.02,STEEL); tube([(x,.62,.33),(x,.62,.74)],.02,STEEL)
    box(0,0,.79,1.16,2.0,.07,WOOD)
    for x in (-.57,.57): box(x,0,.86,.03,2.0,.10,lin(0x3f7f86))
    for y in (-.99,.99): box(0,y,.86,1.16,.03,.10,lin(0x3f7f86))
    for k,(y,c) in enumerate(((-.68,FR[0]),(-.02,FR[1]),(.64,FR[2]))):
        for lv,q in enumerate((4,3,2)):
            for i in range(q):
                for j in range(q): ball((i-(q-1)/2)*.19,y+(j-(q-1)/2)*.15,.91+lv*.12,.088,c,6)
    tube([(.42,.1,.8),(.42,.1,2.5)],.022,STEEL); V=[(.42,.1,2.66)];n=16
    for j in range(n): a=2*pi*j/n; r=1.28*(1 if j%2==0 else .95); V.append((.42+math.cos(a)*r,.1+math.sin(a)*r,2.22))
    o=mesh(V,[(0,1+j,1+(j+1)%n) for j in range(n)],W); 
    ball(-.4,.1,1.0,.05,GLOW); return done('Cart')
def tea():
    box(0,0,.5,1.7,.75,.95,lin(0x3d7f8c)); box(0,0,1.0,1.85,.9,.06,STEEL); box(0,-.39,.55,1.4,.02,.5,W)
    for x in (-.85,.85): tube([(x,.35,0),(x,.35,2.2)],.025,STEEL); tube([(x,-.35,1),(x,-.35,2.3)],.025,STEEL)
    awning(2.1,.5,2.35,-.75,2.15,7)
    loft([((-.35,0,1.04),.17,.17),((-.35,0,1.2),.19,.19),((-.35,0,1.32),.10,.10),((-.35,0,1.38),.03,.03)],STEEL,12); tube([(-.2,0,1.2),(-.05,0,1.32)],.025,STEEL)
    for i in range(6): loft([((.1+.1*(i%3),-.2+.12*(i//3),1.03),.026,.026),((.1+.1*(i%3),-.2+.12*(i//3),1.12),.034,.034)],lin(0xb9743a),7)
    for i in range(3): loft([((.62,-.25+.22*i,1.03),.07,.07),((.62,-.25+.22*i,1.25),.07,.07),((.62,-.25+.22*i,1.27),.075,.075),((.62,-.25+.22*i,1.31),.06,.06)],FR[i],9)
    ball(0,-.2,2.08,.07,GLOW); box(-1.35,-.2,.42,.35,1.0,.05,WOOD)
    for y in (-.6,.2): box(-1.35,y,.2,.3,.05,.4,WOOD)
    return done('Tea')
def scooter():
    wheel(0,-.62,.235,.09); wheel(0,.60,.235,.10)
    prism([(-.42,.26),(.30,.24),(.36,.34),(-.40,.34)],.36,DARK)
    loft([((0,.18,.42),.13,.12),((0,.34,.52),.19,.17),((0,.62,.55),.20,.17),((0,.86,.60),.12,.10),((0,.95,.63),.04,.04)],W,12)
    loft([((0,.10,.72),.10,.05),((0,.25,.765),.15,.06),((0,.55,.775),.155,.06),((0,.85,.80),.09,.05)],DARK,10)
    loft([((0,-.36,.30),.19,.04),((0,-.43,.55),.21,.05),((0,-.49,.82),.15,.06),((0,-.50,.93),.10,.07),((0,-.50,.98),.04,.03)],W,12)
    loft([((0,-.86,.40),.05,.03),((0,-.74,.50),.08,.045),((0,-.58,.515),.085,.045),((0,-.44,.45),.06,.03)],W,8)
    tube([(-.34,-.42,.98),(-.12,-.49,.96),(.12,-.49,.96),(.34,-.42,.98)],.018,DARK); ball(0,-.565,.90,.062,GLOW,9); box(0,.955,.60,.12,.04,.07,lin(0xd8322a)); box(0,.97,.46,.22,.015,.12,CREAM)
    for x in (-.25,.25): tube([(x,-.43,.99),(x*1.15,-.42,1.12)],.008,STEEL,5); box(x*1.2,-.41,1.16,.10,.02,.07,DARK)
    return done('Scooter')
def bench():
    for x in (-.75,.75): box(x,0,.21,.10,.42,.42,lin(0x77706c)); box(x,.2,.62,.08,.07,.5,lin(0x77706c))
    for i in range(4): box(0,-.17+i*.11,.45,1.9,.085,.045,WOOD)
    for i in range(3): box(0,.17+i*.015,.62+i*.13,1.9,.035,.09,WOOD)
    return done('Bench')
def binn():
    loft([((0,0,.12),.17,.17),((0,0,.15),.21,.21),((0,0,.80),.25,.25),((0,0,.83),.27,.27),((0,0,.90),.20,.20),((0,0,.95),.05,.05)],lin(0x2f7d55),12); tube([(-.3,0,0),(-.3,0,.7)],.02,STEEL); tube([(.3,0,0),(.3,0,.7)],.02,STEEL); tube([(-.3,0,.6),(.3,0,.6)],.015,STEEL); return done('Bin')
def rail():
    for x in (-1.2,0): box(x,0,.5,.07,.07,1.0,lin(0xe0b23a))
    for z in (.22,.90): box(0,0,z,2.4,.04,.05,lin(0x2c3140))
    for i in range(12): box(-1.1+i*.2,0,.56,.025,.025,.66,lin(0x2c3140))
    return done('Rail')
objs=[shop(),shutter(),cart(),tea(),scooter(),bench(),binn(),rail()]
bpy.ops.object.select_all(action='SELECT')
bpy.ops.export_scene.gltf(filepath=OUT,export_format='GLB',use_selection=True,export_vertex_color='MATERIAL',export_yup=True)
for o,(x,y,a) in zip(objs,((-3.6,2,0),(.2,2,0),(-3.9,-2.2,.7),(3.6,.6,-.3),(-1.6,-2.4,.9),(1.0,-1.6,-.3),(2.3,-2.0,0),(4.6,-2.2,-.2))): o.location=(x,y,0); o.rotation_euler=(0,0,a)
sc.render.engine='BLENDER_EEVEE' if 'BLENDER_EEVEE' in [i.identifier for i in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items] else 'CYCLES'
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.35,.3,.45,1)
l=bpy.data.lights.new('s','SUN'); l.energy=3.5; l.color=(1,.85,.65); o=bpy.data.objects.new('s',l); o.rotation_euler=(.8,.1,-.5); sc.collection.objects.link(o)
cd=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cd); sc.collection.objects.link(co); sc.camera=co; cd.lens=34; co.location=(0,-10,2.7); co.rotation_euler=(pi/2-.11,0,0)
sc.render.resolution_x=1300; sc.render.resolution_y=650; sc.view_settings.view_transform='Standard'; sc.render.filepath=PRE; bpy.ops.render.render(write_still=True)
