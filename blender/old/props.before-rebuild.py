# Original pedestrians and trees. blender -b --factory-startup -P props.py -- out.glb preview.png
import bpy, math, sys, random
from mathutils import Vector as Ve, noise
OUT, PRE = sys.argv[sys.argv.index('--')+1:][:2]
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; pi=math.pi; random.seed(11)
def lin(h): return tuple(((h>>s&255)/255)**2.2 for s in (16,8,0))
mat=bpy.data.materials.new('Paint'); mat.use_nodes=True
bs=next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED'); vc=mat.node_tree.nodes.new('ShaderNodeVertexColor'); vc.layer_name='Col'
mat.node_tree.links.new(vc.outputs[0],bs.inputs['Base Color']); bs.inputs['Roughness'].default_value=.85
parts=[]; W=(1,1,1)   # pure white = tinted per person in the page
def mesh(V,F,col,wob=0,paint=.12):
    me=bpy.data.meshes.new('m'); me.from_pydata(V,[],F); o=bpy.data.objects.new('m',me); sc.collection.objects.link(o)
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode='OBJECT')
    at=me.color_attributes.new('Col','FLOAT_COLOR','POINT')
    for v in me.vertices:
        c=col(v.co,v.normal) if callable(col) else col; b=1 if tuple(c)==W else 1+paint*noise.noise(v.co*9)
        at.data[v.index].color=(*[max(0,min(1,x*b)) for x in c],1)
    for p in me.polygons: p.use_smooth=True
    me.materials.append(mat); parts.append(o); return o
def loft(R,col,n=10,**k):
    V=[];F=[];C=[Ve(r[0]) for r in R]
    for i,(c,rx,ry) in enumerate(R):
        d=(C[min(i+1,len(C)-1)]-C[max(i-1,0)]).normalized(); X=Ve((1,0,0)); X=(X-d*X.dot(d)); X=X.normalized() if X.length>.05 else Ve((0,1,0)); Y=d.cross(X)
        for j in range(n): a=2*pi*j/n; V.append(C[i]+X*math.cos(a)*rx+Y*math.sin(a)*ry)
    for i in range(len(R)-1):
        for j in range(n): F.append((i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j))
    F.append(tuple(range(n))); F.append(tuple((len(R)-1)*n+j for j in range(n))); return mesh(V,F,col,**k)
def done(name):
    bpy.ops.object.select_all(action='DESELECT')
    for o in parts: o.select_set(True)
    bpy.context.view_layer.objects.active=parts[0]; bpy.ops.object.join(); o=bpy.context.object; o.name=name; print(name,sum(len(p.vertices)-2 for p in o.data.polygons)); parts.clear(); return o
HAIR=lin(0x1a1418); SHOE=lin(0x3a2a24)
def head(skin,h=0,long=False):
    loft([((0,0,1.40+h),.05,.052),((0,-.005,1.50+h),.045,.05)],skin,8)
    loft([((0,-.03,1.475+h),.03,.035),((0,-.02,1.51+h),.058,.07),((0,-.012,1.57+h),.073,.09),((0,-.006,1.63+h),.074,.09),((0,0,1.68+h),.052,.064),((0,0,1.70+h),.012,.015)],skin,14)
    for x in (1,-1): loft([((.03*x,-.088,1.60+h),.016,.006),((.03*x,-.092,1.592+h),.017,.008),((.03*x,-.088,1.584+h),.012,.005)],lin(0x1c1214),6)
    loft([((0,.03,1.52+h),.06,.062),((0,.028,1.60+h),.083,.085),((0,.012,1.67+h),.08,.094),((0,.006,1.712+h),.05,.06),((0,.006,1.722+h),.01,.01)],HAIR,12)
    loft([((0,-.095,1.565+h),.006,.006),((0,-.112,1.545+h),.013,.012),((0,-.10,1.535+h),.012,.008)],skin,6)
    if long: loft([((0,.09,1.60+h),.045,.03),((0,.115,1.56+h),.05,.04),((0,.10,1.50+h),.035,.03)],HAIR,8)
def arms(skin,sl,cut,w=1):
    for x in (1,-1):
        P=[(.135,0,1.375),(.185,0,1.335),(.225,.01,1.15),(.232,.0,1.06),(.235,-.03,.92),(.237,-.045,.84),(.236,-.055,.77)]; r=[.03,.05,.044,.037,.033,.027,.02]
        loft([((a*x*w,b,c),q*(1 if c>.9 else .8),q*1.1) for (a,b,c),q in zip(P,r)],lambda p,n:(sl if p.z>cut else skin),8)
def legs(col,shoe,top=.9):
    for x in (1,-1):
        loft([((.075*x,0,top),.085,.095),((.085*x,-.004,.6),.07,.078),((.088*x,-.004,.45),.06,.066),((.09*x,.01,.25),.055,.062),((.09*x,.012,.06),.05,.058)],col,9)
        loft([((.092*x,.06,.035),.035,.03),((.094*x,.02,.045),.045,.045),((.096*x,-.06,.04),.046,.036),((.098*x,-.14,.025),.03,.02)],shoe,8)
def man():
    s=lin(0x8e5636); legs(lin(0x3d4152),SHOE)
    loft([((0,0,.84),.15,.115),((0,0,.92),.152,.118),((0,0,1.05),.148,.108),((0,0,1.22),.175,.115),((0,0,1.34),.18,.105),((0,0,1.40),.13,.08),((0,0,1.43),.065,.06)],lambda p,n:(lin(0x2a2220) if p.z<.86 else W),14)
    arms(s,W,1.16); head(s); loft([((.16,.14,1.30),.02,.05),((.12,.17,1.28),.12,.06),((.10,.175,1.0),.13,.07),((.10,.15,.96),.1,.04)],lin(0x4a3b34),8); return done('Man')
def kurta():
    s=lin(0x7a452c); legs(lin(0xd9cdb6),lin(0x6b4028),.7)
    loft([((0,0,.50),.20,.16),((0,0,.62),.19,.15),((0,0,.85),.165,.13),((0,0,1.05),.155,.115),((0,0,1.22),.175,.115),((0,0,1.34),.18,.105),((0,0,1.40),.13,.08),((0,0,1.44),.06,.058)],lambda p,n:(lin(0xb88a3a) if p.z<.525 or (n.y<-.7 and abs(p.x)<.02 and p.z>1.1) else W),14)
    arms(s,W,.87); head(s,.0); return done('Kurta')
def saree():
    s=lin(0x9a6040); G=lin(0xd9a53a); B=lin(0x7c2440)
    def drape(p,n): return G if p.z<.07 or abs((p.z-1.0)*.8+p.x*.9+.02)<.0 else W
    loft([((0,0,.03),.215,.20),((0,0,.10),.205,.185),((0,0,.35),.175,.155),((0,0,.62),.165,.145),((0,0,.86),.168,.14),((0,0,.98),.148,.118),((0,0,1.06),.132,.10)],drape,18)
    loft([((0,0,1.02),.13,.098),((0,0,1.12),.135,.10),((0,-.012,1.25),.155,.12),((0,0,1.35),.16,.095),((0,0,1.40),.11,.075)],lambda p,n:(W if p.x*.75+(p.z-1.2)*.55>-.04 else (s if p.z<1.11 else B)),14)
    V=[];F=[]
    for i in range(12):
        t=i/11
        for j in range(5): u=j/4; V.append((.16-.05*u*2+.02*math.sin(t*6),.06+.055*math.sin(min(1,t*3)*pi/2)+.05*t+.012*math.sin(u*9),1.40-.78*t-(0 if t else .0)))
    for i in range(11):
        for j in range(4): a=i*5+j; F.append((a,a+1,a+6,a+5))
    mesh(V,F,lambda p,n:(G if p.z<.67 else W)); arms(s,B,1.22,.93); head(s,-.02,True); return done('Saree')
def tube(P,r,col,n=8): loft([(p,q,q) for p,q in zip(P,r)],col,n)
def palm():
    P=[(.25*(t/9)**2*2.2,0,9.2*t/9) for t in range(10)]
    tube(P,[.24,.18,.165,.155,.15,.145,.14,.135,.13,.12],lambda p,n:tuple(q*(.75 if (p.z*1.1)%1<.5 else 1) for q in lin(0x8a7562)),8)
    T=Ve(P[-1])
    for k in range(19):
        a=2*pi*k/19*2.02+random.uniform(-.12,.12); up=random.uniform(.15,1.15); L=random.uniform(3.0,3.8); D=Ve((math.cos(a),math.sin(a),0)); S=Ve((-D.y,D.x,0)); C=[]
        for i in range(10): t=i/9; C.append(T+D*L*(t-.12*t*t)+Ve((0,0,L*(up*.62*t-(.55+.35*up)*t*t))))
        V=[];F=[]; 
        for i,c in enumerate(C):
            t=i/9; w=.46*math.sin(pi*min(1,.12+t*.9))**.6*(1.05 if i%2 else .55)
            V+=[c+S*w-Ve((0,0,w*.75)),c,c-S*w-Ve((0,0,w*.75))]
        for i in range(9):
            for j in (0,1): q=i*3+j; F.append((q,q+1,q+4,q+3))
        g=random.uniform(.8,1.15); mesh(V,F,lambda p,n,g=g:tuple(x*g*(.75+.5*min(1,(p-T).length/3)) for x in lin(0x5f9440)))
    for k in range(6): a=k*pi/3; c=T+Ve((math.cos(a)*.2,math.sin(a)*.2,-.22)); tube([c+Ve((0,0,-.15)),c,c+Ve((0,0,.14))],[.03,.14,.03],lin(0x9a7a35),7)
    return done('Palm')
def blob(c,r,flat,col):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3,radius=1); o=bpy.context.object; V=[v.co.copy() for v in o.data.vertices]; F=[tuple(p.vertices) for p in o.data.polygons]; bpy.data.objects.remove(o)
    off=Ve((random.random()*50,)*3); Q=[]
    for v in V: k=1+.30*noise.noise(v*1.7+off)+.24*noise.noise(v*4.5+off)+.12*noise.noise(v*9+off); Q.append(Ve((c[0]+v.x*r*k,c[1]+v.y*r*k,c[2]+v.z*r*flat*k)))
    mesh(Q,F,col,paint=.5)
def rain():
    bark=lin(0x5b4638); tube([(0,0,-.2),(.05,0,.7),(.0,.05,1.6),(.1,0,2.5)],[.42,.28,.24,.22],bark,9)
    for k in range(5): a=2*pi*k/5+.3; e=(math.cos(a)*1.9,math.sin(a)*1.9,4.0); tube([(.08,0,2.2),(e[0]*.45,e[1]*.45,3.15),e],[.17,.11,.05],bark,6)
    def leaf(p,n): k=max(0,min(1,.5+.5*n.z)); return tuple(a*(1-k)+b*k for a,b in zip(lin(0x24502f),lin(0x86ae45)))
    for k in range(8): a=2*pi*k/8; R=random.uniform(1.9,2.5); blob((math.cos(a)*R,math.sin(a)*R,random.uniform(4.0,4.6)),random.uniform(1.15,1.5),.62,leaf)
    for k in range(3): a=2*pi*k/3; blob((math.cos(a)*.9,math.sin(a)*.9,5.1),1.45,.62,leaf)
    return done('Rain')
objs=[man(),kurta(),saree(),palm(),rain()]
bpy.ops.object.select_all(action='SELECT')
bpy.ops.export_scene.gltf(filepath=OUT,export_format='GLB',use_selection=True,export_vertex_color='MATERIAL',export_yup=True)
for o,(x,y) in zip(objs,((-1.1,-5),(-.3,-5),(.5,-5),(5,6),(-4.5,5))): o.location=(x,y,0); o.rotation_euler=(0,0,-.4)
sc.render.engine='BLENDER_EEVEE' if 'BLENDER_EEVEE' in [i.identifier for i in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items] else 'CYCLES'
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.35,.3,.45,1)
l=bpy.data.lights.new('s','SUN'); l.energy=3.5; l.color=(1,.85,.65); o=bpy.data.objects.new('s',l); o.rotation_euler=(.8,.1,-.5); sc.collection.objects.link(o)
cd=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cd); sc.collection.objects.link(co); sc.camera=co; cd.lens=32; co.location=(0,-8.6,1.5); co.rotation_euler=(pi/2+.12,0,0)
sc.render.resolution_x=1200; sc.render.resolution_y=700; sc.view_settings.view_transform='Standard'; sc.render.filepath=PRE; bpy.ops.render.render(write_still=True)
