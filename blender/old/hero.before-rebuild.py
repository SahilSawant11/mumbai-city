# Original Mumbai rooftop hero. Run: blender -b --factory-startup -P hero.py -- out.glb preview.png
import bpy, math, sys
from mathutils import Vector as Ve, Matrix, noise
OUT, PRE = sys.argv[sys.argv.index('--')+1:][:2]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; pi = math.pi
def lin(h): return tuple(((h>>s&255)/255)**2.2 for s in (16,8,0))
INK,COAT,SAFF,TROU,SKIN,HAIR,BRASS,LEATH,SOLE = map(lin,(0x18203e,0x2f4187,0xf58a1f,0x565064,0x9a5c3a,0x17121b,0xc9973f,0x6b3a26,0xe2d3b8))
mat = bpy.data.materials.new('Paint'); mat.use_nodes = True
bs = next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
vc = mat.node_tree.nodes.new('ShaderNodeVertexColor'); vc.layer_name='Col'
mat.node_tree.links.new(vc.outputs[0], bs.inputs['Base Color']); bs.inputs['Roughness'].default_value=.75
glow = bpy.data.materials.new('Visor'); glow.use_nodes=True
gb = next(n for n in glow.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
gb.inputs['Base Color'].default_value=(1,.62,.2,1); gb.inputs['Emission Color'].default_value=(1,.55,.15,1); gb.inputs['Emission Strength'].default_value=1.2

J = dict(hips=((0,0,.95),(0,0,1.08)), spine=((0,0,1.08),(0,0,1.28)), chest=((0,0,1.28),(0,0,1.48)), head=((0,0,1.53),(0,-.01,1.80)))
PAR = dict(spine='hips', chest='spine', head='chest')
for s,x in (('L',1),('R',-1)):
    J['thigh'+s]=((.095*x,0,.93),(.105*x,-.012,.51)); J['shin'+s]=((.105*x,-.012,.51),(.11*x,.015,.10)); J['foot'+s]=((.11*x,.015,.10),(.12*x,-.15,.03))
    J['arm'+s]=((.185*x,0,1.435),(.275*x,.012,1.165)); J['fore'+s]=((.275*x,.012,1.165),(.335*x,-.03,.93)); J['hand'+s]=((.335*x,-.03,.93),(.355*x,-.05,.80))
    PAR.update({'thigh'+s:'hips','shin'+s:'thigh'+s,'foot'+s:'shin'+s,'arm'+s:'chest','fore'+s:'arm'+s,'hand'+s:'fore'+s})
SC={'sc%d'%i:((0.05,.115+.03*i,1.45-.17*i),(0.05,.115+.03*(i+1),1.45-.17*(i+1))) for i in range(4)}
J.update(SC); PAR.update(sc0='chest',sc1='sc0',sc2='sc1',sc3='sc2')
arm = bpy.data.armatures.new('Rig'); rig = bpy.data.objects.new('Hero',arm); sc.collection.objects.link(rig)
bpy.context.view_layer.objects.active=rig; bpy.ops.object.mode_set(mode='EDIT')
for n,(a,b) in J.items():
    e=arm.edit_bones.new(n); e.head=a; e.tail=b
for n,p in PAR.items(): arm.edit_bones[n].parent=arm.edit_bones[p]
bpy.ops.object.mode_set(mode='OBJECT')

parts=[]
def segd(p,a,b):
    a,b=Ve(a),Ve(b); d=b-a; t=max(0,min(1,(p-a).dot(d)/d.length_squared)); return (p-a-d*t).length
def finish(name,V,F,col,bones,sub=1,wr=0,m=None,power=7,thick=0):
    me=bpy.data.meshes.new(name); me.from_pydata(V,[],F); ob=bpy.data.objects.new(name,me); sc.collection.objects.link(ob)
    bpy.context.view_layer.objects.active=ob; bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode='OBJECT')
    if thick:
        k=ob.modifiers.new('t','SOLIDIFY'); k.thickness=thick; bpy.ops.object.modifier_apply(modifier='t')
    if sub:
        k=ob.modifiers.new('s','SUBSURF'); k.levels=sub; bpy.ops.object.modifier_apply(modifier='s')
    me=ob.data
    if wr:
        N=[v.normal.copy() for v in me.vertices]
        for v,n in zip(me.vertices,N):
            p=v.co; v.co=p+n*wr*(noise.noise(Ve((p.x*9,p.y*9,p.z*26)))+.5*noise.noise(p*38))
    me.update()
    at=me.color_attributes.new('Col','FLOAT_COLOR','POINT')
    for v in me.vertices:
        p,n=v.co,v.normal; c=Ve(col(p,n) if callable(col) else col)
        br=1+.16*noise.noise(Ve((p.x*14,p.y*14,p.z*45)))+.12*noise.noise(p*55)
        br*=.80+.20*max(0,n.z*.6+.6)
        c=c*br; at.data[v.index].color=(*[max(0,min(1,x)) for x in c],1)
    for b in bones: ob.vertex_groups.new(name=b)
    for v in me.vertices:
        w=[(1/(segd(v.co,*J[b])+.012)**power,b) for b in bones]; w=sorted(w,reverse=True)[:4]; t=sum(x for x,_ in w)
        for x,b in w:
            if x/t>.01: ob.vertex_groups[b].add([v.index],x/t,'REPLACE')
    me.materials.append(m or mat)
    for p in me.polygons: p.use_smooth=True
    parts.append(ob); return ob
def loft(name,rings,col,bones,n=20,capa=True,capb=True,sup=1,**k):
    """rings: (centre, rx, ry) swept along their own path"""
    V=[];F=[];C=[Ve(r[0]) for r in rings]
    for i,(c,rx,ry) in enumerate(rings):
        d=(C[min(i+1,len(C)-1)]-C[max(i-1,0)]).normalized(); X=Ve((1,0,0)); X=(X-d*X.dot(d)).normalized(); Y=d.cross(X)
        for j in range(n):
            a=2*pi*j/n; ca,sa=math.cos(a),math.sin(a); f=lambda q: math.copysign(abs(q)**sup,q)
            V.append(C[i]+X*f(ca)*rx+Y*f(sa)*ry)
    for i in range(len(rings)-1):
        for j in range(n): F.append((i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j))
    if capa: V.append(C[0]); F+= [(len(V)-1,(j+1)%n,j) for j in range(n)]
    if capb:
        V.append(C[-1]); o=(len(rings)-1)*n; F+=[(len(V)-1,o+j,o+(j+1)%n) for j in range(n)]
    return finish(name,V,F,col,bones,**k)

# --- coat: fitted chest, flared split skirt, saffron piping and hem
def coatc(p,n):
    if p.z<.705: return SAFF
    if n.y<-.2 and abs(p.x-.035-.02*(p.z-1))<.011: return SAFF
    if 1.035<p.z<1.085: return LEATH
    return tuple(a*.75+b*.25 for a,b in zip(COAT,INK)) if p.z<1.03 else COAT
loft('Coat',[((0,.012,.68),.215,.175),((0,.01,.71),.212,.172),((0,.005,.82),.185,.15),((0,0,.95),.165,.128),((0,0,1.03),.146,.108),((0,0,1.09),.142,.104),((0,0,1.18),.156,.112),((0,-.004,1.28),.178,.122),((0,0,1.37),.19,.118),((0,.004,1.435),.178,.10),((0,.006,1.475),.125,.082),((0,.004,1.51),.07,.066)],
     coatc,['hips','spine','chest','thighL','thighR'],n=36,capa=False,wr=.006,power=5,sup=.92)
loft('Buckle',[((-.0,-.112,1.06),.03,.022),((0,-.122,1.06),.028,.02)],BRASS,['hips','spine'],n=12,sub=1)
loft('Neck',[((0,.004,1.46),.06,.062),((0,-.002,1.56),.052,.056),((0,-.01,1.62),.05,.055)],SKIN,['chest','head'],n=16)
for s,x in (('L',1),('R',-1)):
    loft('Leg'+s,[((.07*x,0,.97),.07,.085),((.085*x,0,.86),.078,.088),((.097*x,-.004,.76),.082,.088),((.10*x,-.008,.70),.079,.084),((.105*x,-.016,.54),.064,.07),((.105*x,-.008,.47),.061,.066),((.108*x,.012,.36),.066,.074),((.11*x,.014,.27),.07,.074)],
        TROU,['hips','thigh'+s,'shin'+s],n=20,wr=.007)
    def bootc(p,n):
        if p.z<.028: return SOLE
        if p.z>.325: return SAFF
        return tuple(q*.5 for q in LEATH) if (p.z*22)%1<.16 and n.y<0 and p.z>.09 else LEATH
    loft('Shaft'+s,[((.11*x,.014,.06),.052,.058),((.11*x,.014,.13),.05,.055),((.11*x,.012,.2),.058,.064),((.11*x,.01,.29),.073,.079),((.11*x,.01,.335),.08,.086),((.11*x,.01,.355),.076,.08)],bootc,['shin'+s,'foot'+s],n=20)
    V=[];F=[];m=24;prof=[(0,1.06),(.026,1.08),(.03,1.0),(.06,.98),(.088,.82),(.108,.5)]
    for z,k in prof:
        for j in range(m):
            a=2*pi*j/m; y=math.sin(a); V.append((.113*x+math.cos(a)*.05*k*(1+.12*max(0,-y)), -.045+y*.128*k*(.95 if y<0 else .85)+(.03 if z>.07 else 0), z*(1-.28*max(0,-y))))
    for i in range(len(prof)-1):
        for j in range(m): F.append((i*m+j,i*m+(j+1)%m,(i+1)*m+(j+1)%m,(i+1)*m+j))
    F.append(tuple(range(m))); F.append(tuple((len(prof)-1)*m+j for j in range(m)))
    finish('Foot'+s,V,F,bootc,['foot'+s])
    A,E,W=map(Ve,(J['arm'+s][0],J['arm'+s][1],J['fore'+s][1])); L=lambda a,b,t:a+(b-a)*t
    loft('Sleeve'+s,[(A+Ve((-.045*x,0,.012)),.045,.05),(A+Ve((.0,0,.0)),.066,.07),(L(A,E,.25),.06,.064),(L(A,E,.6),.052,.055),(L(A,E,.92),.047,.05),(L(E,W,.12),.047,.05),(L(E,W,.35),.05,.053)],COAT,['chest','arm'+s,'fore'+s],n=18,wr=.007)
    wrap=lambda p,n:(SAFF if p.z>1.075 or p.z<.955 else LEATH)
    loft('Gaunt'+s,[(L(E,W,.28),.054,.057),(L(E,W,.34),.057,.06),(L(E,W,.6),.047,.05),(L(E,W,.95),.036,.04),(L(E,W,1.04),.037,.04)],wrap,['fore'+s,'hand'+s],n=18)
    H=(Ve(J['hand'+s][1])-W).normalized()
    loft('Palm'+s,[(W-H*.005,.026,.033),(W+H*.035,.023,.043),(W+H*.075,.02,.044),(W+H*.092,.016,.038)],LEATH,['hand'+s],n=14)
    for k in range(4):
        b=W+H*.08+Ve((0,-.032+.021*k,0)); l=(.062,.072,.068,.052)[k]
        loft('Fin%s%d'%(s,k),[(b,.0105,.0105),(b+H*l*.5+Ve((-.004*x,0,0)),.0105,.0105),(b+H*l+Ve((-.016*x,0,0)),.008,.008)],SKIN,['hand'+s],n=8)
    b=W+H*.025+Ve((0,-.035,0)); loft('Thumb'+s,[(b,.013,.013),(b+H*.035+Ve((-.006*x,-.02,0)),.012,.012),(b+H*.065+Ve((-.012*x,-.025,0)),.009,.009)],SKIN,['hand'+s],n=8)
    loft('Pad'+s,[(A+Ve((.0*x,0,.075)),.03,.035),(A+Ve((.018*x,0,.062)),.062,.07),(A+Ve((.036*x,0,.02)),.078,.085),(A+Ve((.046*x,0,-.025)),.074,.08)],lambda p,n:(BRASS if p.z<1.425 else INK),['arm'+s,'chest'],n=18,capb=False,thick=.006)
# --- head: jaw-to-crown loft with a mask, brass visor and swept hair
def headc(p,n):
    if p.z<1.665 and p.y<.02: return INK
    if p.z<1.672 and p.y<.02: return SAFF
    return SKIN
loft('Head',[((0,-.045,1.575),.03,.032),((0,-.035,1.595),.052,.060),((0,-.022,1.635),.068,.083),((0,-.014,1.685),.077,.094),((0,-.008,1.735),.080,.097),((0,-.002,1.785),.074,.09),((0,.004,1.82),.05,.062),((0,.006,1.834),.018,.022)],headc,['head'],n=28)
loft('Nose',[((0,-.108,1.712),.008,.008),((0,-.116,1.685),.013,.012),((0,-.112,1.665),.015,.01)],lambda p,n:(INK if p.z<1.67 else SKIN),['head'],n=10)
for x in (1,-1): loft('Ear%d'%x,[((.076*x,.0,1.67),.006,.012),((.085*x,.003,1.70),.009,.02),((.082*x,.006,1.728),.006,.014)],SKIN,['head'],n=10)
def band(name,z0,z1,r,col,a0,a1,m=None,th=.006):
    V=[];F=[];K=28
    for i in range(K+1):
        a=a0+(a1-a0)*i/K
        for z in (z0,z1): V.append((math.sin(a)*.080*r,-.010-math.cos(a)*.097*r,z-.012*abs(math.sin(a))*(z==z0)*(-1)))
    for i in range(K): F.append((2*i,2*i+2,2*i+3,2*i+1))
    finish(name,V,F,col,['head'],m=m,thick=th,sub=1)
band('Visor',1.697,1.738,1.10,SAFF,-1.25,1.25,m=glow)
band('VisTop',1.737,1.747,1.12,BRASS,-1.4,1.4); band('VisBot',1.688,1.698,1.12,BRASS,-1.4,1.4); band('Strap',1.70,1.735,1.05,LEATH,1.3,2*pi-1.3)
import random; random.seed(4)
loft('Hair',[((0,.022,1.70),.079,.083),((0,.02,1.76),.087,.096),((0,.006,1.81),.079,.09),((0,.0,1.845),.052,.062),((0,0,1.856),.015,.02)],HAIR,['head'],n=24,wr=.008)
for i in range(46):
    a=random.uniform(-pi,pi); r=random.uniform(.2,1); b=Ve((math.sin(a)*.068*r,.0-math.cos(a)*.078*r,1.845-.045*r*r))
    d=Ve((math.sin(a)*.03+random.uniform(-.02,.02),.045+random.uniform(0,.035),.035*(1.1-r*.6))); w=random.uniform(.010,.017)
    loft('Lock%d'%i,[(b-d*.35,w,w*.8),(b+d*.35+Ve((0,0,.008)),w,w*.7),(b+d*.85,w*.6,w*.5),(b+d*1.2-Ve((0,0,.008)),.002,.002)],lambda p,n:tuple(q*(1+.9*max(0,n.z)) for q in HAIR),['head'],n=7)
# --- scarf: wrapped roll plus a long tail on its own bones
V=[];F=[];K,M=30,12
for i in range(K):
    a=2*pi*i/K
    for j in range(M):
        b=2*pi*j/M; t=.034+.008*math.sin(3*a+1); rr=.078+t*math.cos(b)
        V.append((math.sin(a)*rr*1.08,-math.cos(a)*rr-.002,1.512+t*1.15*math.sin(b)+.012*math.sin(2*a)-.018*math.cos(a)))
for i in range(K):
    for j in range(M): F.append((i*M+j,((i+1)%K)*M+j,((i+1)%K)*M+(j+1)%M,i*M+(j+1)%M))
finish('Wrap',V,F,SAFF,['chest'],wr=.012)
for q,(x,l) in enumerate(((.05,.68),(-.01,.52))):
    V=[];F=[]
    for i in range(15):
        t=i/14
        for j in range(6): u=j/5-.5; V.append((x+u*(.085+.06*t),.108+.03*q+.12*t+.012*math.sin(u*9+t*5),1.49-l*t))
    for i in range(14):
        for j in range(5): a=i*6+j; F.append((a,a+1,a+7,a+6))
    finish('Tail%d'%q,V,F,lambda p,n,l=l:(INK if 1.49-l+.05<p.z<1.49-l+.075 else SAFF),list(SC),thick=.006,sub=1,power=4)

bpy.ops.object.select_all(action='DESELECT')
for o in parts: o.select_set(True)
bpy.context.view_layer.objects.active=parts[0]; bpy.ops.object.join(); body=bpy.context.object; body.name='HeroMesh'
print('VERTS',len(body.data.vertices),'TRIS',sum(len(p.vertices)-2 for p in body.data.polygons))
body.parent=rig; k=body.modifiers.new('Armature','ARMATURE'); k.object=rig

# --- animation: angles are about armature axes (x = pitch; + tips the upper body forward, - lifts a limb forward)
for pb in rig.pose.bones: pb.rotation_mode='QUATERNION'
from mathutils import Euler
def pose(f,P,dz=0):
    for pb in rig.pose.bones:
        M=pb.bone.matrix_local.to_3x3(); R=Euler(P.get(pb.name,(0,0,0)),'XYZ').to_matrix()
        pb.rotation_quaternion=(M.inverted()@R@M).to_quaternion(); pb.keyframe_insert('rotation_quaternion',frame=f)
        if pb.name=='hips': pb.location=M.inverted()@Ve((0,0,dz)); pb.keyframe_insert('location',frame=f)
def action(name,n,fn,step=2):
    rig.animation_data_create(); a=bpy.data.actions.new(name); rig.animation_data.action=a
    for f in range(0,n+1,step): P,dz=fn(2*pi*f/n); pose(f+1,P,dz)
    rig.animation_data.action=None; t=rig.animation_data.nla_tracks.new(); t.name=name; t.strips.new(name,1,a); t.mute=True
def tail(P,lift,ph,w=.12):
    for i in range(4): P['sc%d'%i]=(lift*(.5 if i else 1)+w*math.sin(ph-i*.9),0,w*.5*math.sin(ph*1-i))
    return P
def idle(p):
    s=math.sin(p); return tail(dict(spine=(.02+.012*s,0,0),chest=(.015*s,0,0),head=(-.02-.01*s,0,.10*s),armL=(.03,-.06-.015*s,0),armR=(.03,.06+.015*s,0),foreL=(-.28,0,0),foreR=(-.28,0,0),thighL=(-.05,-.05,0),thighR=(.03,.06,0),shinL=(.08,0,0),shinR=(.04,0,0)),.06,p,.05),-.004+.004*s
def gait(A,K,arms,elb,lean,bob,lift):
    def fn(p):
        P=dict(hips=(lean*.3,0,.12*A*math.sin(p)),spine=(lean*.4,0,-.12*A*math.sin(p)),chest=(lean*.5,0,-.28*A*math.sin(p)),head=(-lean*.8,0,.2*A*math.sin(p)))
        for s,o,x in (('L',0,1),('R',pi,-1)):
            f=math.sin(p+o); r=max(0,math.cos(p+o))
            P['thigh'+s]=(-A*f-.15*A,0,0); P['shin'+s]=(.12+K*r**1.3,0,0); P['foot'+s]=(.35*A*max(0,-f)-.2*A*max(0,f),0,0)
            P['arm'+s]=(arms*f,-.10*x,0); P['fore'+s]=(-elb-.25*arms*max(0,-f),0,0)
        return tail(P,lift,p*2,.16),bob*abs(math.cos(p))-bob*.8
    return fn
def jump(p):
    s=math.sin(p); return tail(dict(spine=(.12,0,0),chest=(.08,0,0),head=(-.1,0,0),thighL=(-1.05+.05*s,0,0),shinL=(1.25,0,0),thighR=(.18,0,0),shinR=(.75+.06*s,0,0),footL=(.4,0,0),footR=(.5,0,0),armL=(-.5,-.75,0),armR=(.45,.8,0),foreL=(-.6,0,0),foreR=(-.7,0,0)),.9,p*2,.18),0
def swing(p):
    s=math.sin(p); return tail(dict(spine=(-.12+.04*s,0,0),chest=(-.1,0,0),head=(.05,0,0),armR=(-2.95,0,0),foreR=(-.08,0,0),armL=(.35,-.45,0),foreL=(-.55,0,0),thighL=(-.75+.08*s,0,0),shinL=(1.0,0,0),thighR=(.2+.08*s,0,0),shinR=(.45,0,0),footL=(.5,0,0),footR=(.6,0,0)),1.0,p*2,.18),0
def hover(p):
    s=math.sin(p); return tail(dict(spine=(-.04,0,0),chest=(-.05+.02*s,0,0),head=(.06,0,0),armL=(-.12,-.55-.06*s,0),armR=(-.12,.55+.06*s,0),foreL=(-.45,0,0),foreR=(-.45,0,0),thighL=(-.42+.05*s,-.04,0),shinL=(.75,0,0),thighR=(.06-.05*s,.04,0),shinR=(.30,0,0),footL=(.55,0,0),footR=(.6,0,0)),.45,p,.14),0
def fly(p):
    s=math.sin(p); return tail(dict(spine=(-.10,0,0),chest=(-.14+.015*s,0,0),head=(-.62,0,0),armL=(.30+.02*s,-.34,0),armR=(.30-.02*s,.34,0),foreL=(-.10,0,0),foreR=(-.10,0,0),thighL=(.10+.04*s,-.03,0),thighR=(.16-.04*s,.03,0),shinL=(.10,0,0),shinR=(.22,0,0),footL=(.75,0,0),footR=(.75,0,0)),.10,p*2,.16),0
action('Hover',60,hover,5); action('Fly',24,fly,3); action('Idle',80,idle,5); action('Walk',32,gait(.52,.75,.45,.3,.05,.025,.2)); action('Run',20,gait(1.0,1.55,.95,1.45,.32,.06,1.1),1); action('Jump',24,jump,3); action('Swing',32,swing,4)
bpy.ops.object.select_all(action='DESELECT'); rig.select_set(True); body.select_set(True); bpy.context.view_layer.objects.active=rig
for pb in rig.pose.bones: pb.rotation_quaternion=(1,0,0,0); pb.location=(0,0,0)
sc.render.fps=30
bpy.ops.export_scene.gltf(filepath=OUT,export_format='GLB',use_selection=True,export_animation_mode='NLA_TRACKS',export_vertex_color='MATERIAL',export_yup=True)

# --- preview sheet: front, back, run, swing
sc.render.engine=next(e for e in ('BLENDER_EEVEE','BLENDER_EEVEE_NEXT','CYCLES') if e in [i.identifier for i in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items] or e=='CYCLES')
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.25,.2,.36,1)
for e,r,c in ((3.5,(.9,0,.7),(1,.8,.6)),(2,(1.0,0,3.6),(.7,.5,1))):
    l=bpy.data.lights.new('s','SUN'); l.energy=e; l.color=c; o=bpy.data.objects.new('s',l); o.rotation_euler=r; sc.collection.objects.link(o)
cd=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cd); sc.collection.objects.link(co); sc.camera=co; cd.type='ORTHO'; cd.ortho_scale=2.15
sc.render.resolution_x=480; sc.render.resolution_y=720; sc.view_settings.view_transform='Standard'
for i,(act,f,a) in enumerate((('Idle',1,.45),('Idle',1,pi-.5),('Run',6,1.2),('Swing',9,2.2))):
    for t in rig.animation_data.nla_tracks: t.mute=t.name!=act
    sc.frame_set(f); co.location=(math.sin(a)*5,-math.cos(a)*5,1.15); co.rotation_euler=(pi/2-.04,0,a)
    sc.render.filepath=PRE.replace('.png','%d.png'%i); bpy.ops.render.render(write_still=True)
