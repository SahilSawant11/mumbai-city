# Original Mumbai rooftop hero. Run: blender -b --factory-startup -P hero.py -- out.glb preview.png
import bpy, math, sys
from mathutils import Vector as Ve, Matrix, noise
OUT, PRE = sys.argv[sys.argv.index('--')+1:][:2]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; pi = math.pi
def lin(h): return tuple(((h>>s&255)/255)**2.2 for s in (16,8,0))
INK,COAT,SAFF,TROU,SKIN,HAIR,BRASS,LEATH,SOLE = map(lin,(0x101014,0x1b1b20,0x1a1a1f,0x1d1d23,0xa9693f,0x15100f,0x8d9096,0x1a1819,0x101012))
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
SC={'sc%d'%i:((0.135,.115+.03*i,1.45-.17*i),(0.135,.115+.03*(i+1),1.45-.17*(i+1))) for i in range(4)}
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
SKIP=('Coat','Lining','Belt','Buckle','Collar','Btn','Pouch','Flap','Stud','Flask','Gaunt','Sleeve','Pad','Rim','Lens','Bridge','Strap','St','Fr','Tie','Knot','Ring','Wrap','Tail')
def finish(name,V,F,col,bones,sub=1,wr=0,m=None,power=7,thick=0,defo=None):
    if name.startswith(SKIP): return None
    if bones==['head']: V=[Ve(v)+Ve((0,.010,-.046)) for v in V]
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
    if defo:
        me.update(); N=[v.normal.copy() for v in me.vertices]
        for v,n in zip(me.vertices,N): v.co=v.co+defo(v.co.copy(),n)
    me.update()
    at=me.color_attributes.new('Col','FLOAT_COLOR','POINT')
    for v in me.vertices:
        p,n=v.co,v.normal; c=Ve(col(p,n) if callable(col) else col)
        br=1+.07*noise.noise(Ve((p.x*14,p.y*14,p.z*45)))+.05*noise.noise(p*55)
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
TEAL=lin(0x1f7a78); CREAM=lin(0xeadfc6)
def G(x,s): return math.exp(-(x/s)**2)
def coatfold(p,n):
    a=math.atan2(p.x,-p.y); k=max(0,min(1,(1.03-p.z)/.34)); o=n*(.020*k*k*math.cos(a*8+1.1*math.sin(p.z*7))+.004*k*math.sin(a*19+p.z*13))
    for x in (1,-1): o+=n*.0055*math.sin((p.z*1.2-abs(p.x)*1.6+.4*noise.noise(p*6))*62)*G(p.z-1.36,.07)*G(p.x-.15*x,.06)
    o+=n*.0045*math.sin((p.z+.35*abs(p.x)+.02*noise.noise(p*9))*150)*G(p.z-1.125,.045)
    if p.y<0: o+=n*(-.030*k*k*G(p.x-.03,.018))
    o+=n*(-.026*k*k*G(p.x,.018) if p.y>0 else 0)
    return o
def coatc(p,n):
    return tuple(a*.80+b*.20 for a,b in zip(COAT,INK)) if p.z<1.03 else COAT
loft('Coat',[((0,.014,.66),.232,.190),((0,.012,.70),.226,.186),((0,.008,.79),.203,.166),((0,.004,.88),.182,.145),((0,0,.96),.164,.126),((0,0,1.03),.146,.108),((0,0,1.09),.140,.102),((0,0,1.18),.156,.112),((0,-.006,1.27),.180,.124),((0,-.004,1.33),.190,.124),((0,0,1.385),.188,.114),((0,.004,1.435),.168,.097),((0,.006,1.472),.112,.078),((0,.004,1.50),.074,.068)],
     coatc,['hips','spine','chest','thighL','thighR'],n=44,capa=False,power=5,sup=.94,sub=2,defo=coatfold,wr=.002)
loft('Lining',[((0,.014,.668),.222,.180),((0,.008,.79),.194,.157),((0,.004,.90),.170,.134),((0,0,.98),.15,.11)],TEAL,['hips','spine','thighL','thighR'],n=44,capa=False,capb=False,power=5,sup=.94,sub=1,defo=coatfold)
loft('Belt',[((0,0,1.032),.150,.112),((0,0,1.036),.157,.119),((0,0,1.082),.155,.117),((0,0,1.087),.147,.109)],LEATH,['hips','spine'],n=36,sup=.94,capa=False,capb=False)
loft('Buckle',[((0,-.112,1.06),.030,.022),((0,-.126,1.06),.029,.021)],BRASS,['hips','spine'],n=12,sub=1)
loft('Collar',[((0,.004,1.478),.078,.074),((0,.002,1.50),.074,.072),((0,0,1.535),.070,.070),((0,0,1.54),.064,.064)],COAT,['chest','head'],n=24,capa=False,capb=False,thick=.006)
for k in range(5):
    z=1.135+k*.062; x=.066+.10*max(0,z-1.2); y=-.108-.020*G(z-1.28,.08); loft('Btn%d'%k,[((x,y+.008,z),.011,.011),((x,y-.004,z),.011,.011),((x,y-.009,z),.006,.006)],BRASS,['spine','chest'],n=10,sub=1)
def rbox(name,c,h,col,bones,rz=0):
    V=[];F=[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)]
    for z in (-1,1):
        for x,y in ((-1,-1),(1,-1),(1,1),(-1,1)):
            q=Ve((x*h[0],y*h[1],0)); q=Ve((q.x*math.cos(rz)-q.y*math.sin(rz),q.x*math.sin(rz)+q.y*math.cos(rz),z*h[2])); V.append(Ve(c)+q)
    return finish(name,V,F,col,bones,sub=2)
for x,w in ((.155,.052),(-.155,.052)):
    rbox('Pouch%g'%x,(x,.035,1.015),(.034,.062,.062),LEATH,['hips'],0); rbox('Flap%g'%x,(x*1.04,.035,1.052),(.037,.066,.034),tuple(q*.72 for q in LEATH),['hips'],0)
    loft('Stud%g'%x,[((x*1.20,.035,1.035),.004,.009),((x*1.27,.035,1.035),.004,.008)],BRASS,['hips'],n=8)
loft('Flask',[((.06,.128,.985),.020,.020),((.06,.131,.99),.030,.026),((.06,.131,1.05),.030,.026),((.06,.130,1.062),.014,.014),((.06,.130,1.078),.014,.014)],BRASS,['hips'],n=14)
# --- plain black tee, boxy cut, over belted trousers
TEE=lin(0x1b1b20); STEEL=lin(0x8d9096)
def teef(p,n):
    a=math.atan2(p.x,-p.y); k=ss(1.12,.93,p.z); o=n*(.010*k*math.sin(a*5+1.3+p.z*6)+.0035*k*math.sin(a*11+p.z*10))
    for x in (1,-1): o+=n*.0065*math.sin((p.z*1.1-abs(p.x)*1.5+.4*noise.noise(p*6))*58)*G(p.z-1.35,.07)*G(p.x-.15*x,.06)
    o+=n*.0055*math.sin((p.z+.5*p.x+.03*noise.noise(p*7))*78)*G(p.z-1.10,.09)+n*.0040*math.sin((p.z-.4*p.x)*95)*G(p.z-1.0,.05)
    return o
def ss(a,b,x): t=max(0,min(1,(x-a)/(b-a))); return t*t*(3-2*t)
loft('TeeBody',[((0,.004,.915),.165,.126),((0,.004,.93),.171,.131),((0,.003,1.0),.165,.126),((0,0,1.09),.160,.120),((0,-.002,1.18),.168,.123),((0,-.006,1.27),.188,.130),((0,-.004,1.34),.200,.126),((0,.002,1.395),.196,.106),((0,.006,1.43),.156,.088),((0,.008,1.458),.104,.078),((0,.006,1.480),.078,.071),((0,.004,1.488),.070,.063)],
     TEE,['hips','spine','chest'],n=44,power=5,sup=.95,sub=2,defo=teef,wr=.0015)
loft('TeeNeck',[((0,.006,1.472),.081,.073),((0,.005,1.489),.076,.069),((0,.005,1.495),.069,.062)],lin(0x141418),['chest'],n=28,capa=False,capb=False,thick=.004)
loft('Bltt',[((0,0,.945),.146,.110),((0,0,.975),.146,.110)],lin(0x101012),['hips'],n=30,sup=.94)
for s,x in (('L',1),('R',-1)):
    A,E,W=map(Ve,(J['arm'+s][0],J['arm'+s][1],J['fore'+s][1])); L=lambda a,b,t:a+(b-a)*t
    loft('Arm'+s,[(L(A,E,.1),.050,.053),(L(A,E,.35),.050,.055),(L(A,E,.62),.045,.050),(L(A,E,.92),.037,.041),(L(E,W,.08),.038,.042),(L(E,W,.30),.041,.044),(L(E,W,.62),.034,.037),(L(E,W,.95),.025,.030),(L(E,W,1.05),.024,.031)],SKIN,['arm'+s,'fore'+s,'hand'+s],n=20,sub=1,
        defo=lambda p,n:n*(.0035*G(p.z-1.30,.05)*(1 if n.y<0 else .6)+.003*G(p.z-1.09,.04)))
    loft('TeeArm'+s,[(A+Ve((-.075*x,0,-.040)),.030,.045),(A+Ve((-.035*x,0,-.036)),.052,.066),(A+Ve((.004*x,0,-.048)),.060,.072),(L(A,E,.32),.063,.070),(L(A,E,.55),.063,.069),(L(A,E,.66),.064,.069),(L(A,E,.67),.060,.065)],TEE,['chest','arm'+s],n=24,sub=2,wr=.0015,defo=lambda p,n,x=x:n*(.006*math.sin((p.z+.5*x*p.x+.03*noise.noise(p*9))*90)*G(p.z-1.33,.06)))
    if s=='L': loft('Watch',[(L(E,W,.86),.030,.034),(L(E,W,.88),.032,.036),(L(E,W,.96),.031,.035),(L(E,W,.98),.028,.032)],lin(0x101012),['fore'+s],n=16)
# one shirt: body and sleeves fused, then relaxed, so the shoulder runs into the sleeve
T3=[o for o in parts if o.name.startswith(('TeeBody','TeeArm'))]; parts=[o for o in parts if o not in T3]
bpy.ops.object.select_all(action='DESELECT')
for o in T3: o.select_set(True)
bpy.context.view_layer.objects.active=T3[0]; bpy.ops.object.join(); o=bpy.context.object
k=o.modifiers.new('r','REMESH'); k.mode='VOXEL'; k.voxel_size=.0075; bpy.ops.object.modifier_apply(modifier='r')
g=o.vertex_groups.new(name='shz')
for v in o.data.vertices: g.add([v.index],G(v.co.z-1.40,.075)*G(abs(v.co.x)-.175,.07),'REPLACE')
k=o.modifiers.new('q','SMOOTH'); k.factor=.6; k.iterations=26; k.vertex_group='shz'; bpy.ops.object.modifier_apply(modifier='q')
k=o.modifiers.new('q2','SMOOTH'); k.factor=.5; k.iterations=3; bpy.ops.object.modifier_apply(modifier='q2')
V=[tuple(v.co) for v in o.data.vertices]; F=[tuple(p.vertices) for p in o.data.polygons]; bpy.data.objects.remove(o)
finish('Shirt',V,F,TEE,['hips','spine','chest','armL','armR'],sub=0,power=5)
loft('Neck',[((0,.008,1.44),.072,.066),((0,.006,1.49),.060,.060),((0,.004,1.55),.055,.058),((0,-.002,1.60),.050,.055)],SKIN,['chest','head'],n=16)
for s,x in (('L',1),('R',-1)):
    loft('Leg'+s,[((.07*x,0,.97),.07,.085),((.085*x,0,.86),.078,.088),((.097*x,-.004,.76),.082,.088),((.10*x,-.008,.70),.079,.084),((.105*x,-.016,.54),.064,.07),((.105*x,-.008,.47),.061,.066),((.108*x,.012,.36),.064,.072),((.11*x,.014,.24),.061,.069),((.111*x,.013,.15),.062,.071),((.112*x,.010,.105),.066,.076)],
        TROU,['hips','thigh'+s,'shin'+s],n=24,wr=.003,sub=2,defo=lambda p,n:n*(.0075*math.sin((p.z+.25*p.y+.03*noise.noise(p*8))*118)*(G(p.z-.49,.07)*(1 if n.y>-.3 else .5)+G(p.z-.36,.05)+.5*G(p.z-.66,.06))))
    def bootc(p,n):
        if p.z<.028: return SOLE
        if p.z>.325: return tuple(q*.8 for q in LEATH)
        return tuple(q*.5 for q in LEATH) if (p.z*22)%1<.16 and n.y<0 and p.z>.09 else LEATH
    loft('Shaft'+s,[((.11*x,.014,.06),.052,.058),((.11*x,.014,.13),.05,.055),((.11*x,.012,.2),.052,.058)],bootc,['shin'+s,'foot'+s],n=20)
    V=[];F=[];m=24;prof=[(0,1.06),(.026,1.08),(.03,1.0),(.06,.98),(.088,.82),(.108,.5)]
    for z,k in prof:
        for j in range(m):
            a=2*pi*j/m; y=math.sin(a); V.append((.113*x+math.cos(a)*.05*k*(1+.12*max(0,-y)), -.045+y*.128*k*(.95 if y<0 else .85)+(.03 if z>.07 else 0), z*(1-.28*max(0,-y))))
    for i in range(len(prof)-1):
        for j in range(m): F.append((i*m+j,i*m+(j+1)%m,(i+1)*m+(j+1)%m,(i+1)*m+j))
    F.append(tuple(range(m))); F.append(tuple((len(prof)-1)*m+j for j in range(m)))
    finish('Foot'+s,V,F,bootc,['foot'+s])
    A,E,W=map(Ve,(J['arm'+s][0],J['arm'+s][1],J['fore'+s][1])); L=lambda a,b,t:a+(b-a)*t
    loft('Sleeve'+s,[(A+Ve((-.045*x,0,.012)),.045,.05),(A+Ve((.0,0,.0)),.066,.07),(L(A,E,.25),.06,.064),(L(A,E,.6),.052,.055),(L(A,E,.92),.047,.05),(L(E,W,.12),.047,.05),(L(E,W,.35),.05,.053)],COAT,['chest','arm'+s,'fore'+s],n=22,wr=.002,sub=2,defo=lambda p,n:n*(.0062*math.sin((p.z+.5*p.y+.03*noise.noise(p*9))*135)*(G(p.z-1.165,.06)+.55*G(p.z-1.34,.05))))
    wrap=lambda p,n:(SAFF if p.z>1.075 or p.z<.955 else LEATH)
    loft('Gaunt'+s,[(L(E,W,.28),.054,.057),(L(E,W,.34),.057,.06),(L(E,W,.6),.047,.05),(L(E,W,.95),.036,.04),(L(E,W,1.04),.037,.04)],wrap,['fore'+s,'hand'+s],n=18)
    H=(Ve(J['hand'+s][1])-W).normalized()
    loft('Palm'+s,[(W-H*.005,.026,.033),(W+H*.035,.023,.043),(W+H*.075,.02,.044),(W+H*.092,.016,.038)],SKIN,['hand'+s],n=14)
    for k in range(4):
        b=W+H*.08+Ve((0,-.032+.021*k,0)); l=(.062,.072,.068,.052)[k]
        loft('Fin%s%d'%(s,k),[(b,.0105,.0105),(b+H*l*.5+Ve((-.004*x,0,0)),.0105,.0105),(b+H*l+Ve((-.016*x,0,0)),.008,.008)],SKIN,['hand'+s],n=8)
    b=W+H*.025+Ve((0,-.035,0)); loft('Thumb'+s,[(b,.013,.013),(b+H*.035+Ve((-.006*x,-.02,0)),.012,.012),(b+H*.065+Ve((-.012*x,-.025,0)),.009,.009)],SKIN,['hand'+s],n=8)
    loft('Pad'+s,[(A+Ve((-.030*x,0,.060)),.022,.034),(A+Ve((-.008*x,0,.052)),.052,.064),(A+Ve((.014*x,0,.018)),.070,.079),(A+Ve((.026*x,0,-.018)),.073,.080),(A+Ve((.038*x,0,-.058)),.070,.076)],TEAL,['arm'+s,'chest'],n=18,capb=False,thick=.006)
# --- head: jaw-to-crown loft with a mask, brass visor and swept hair
HP=[(1.572,-.048,.016,.020),(1.585,-.045,.034,.042),(1.600,-.039,.047,.060),(1.62,-.030,.0575,.073),(1.645,-.022,.0665,.083),(1.685,-.014,.0765,.0925),(1.735,-.008,.0795,.0965),(1.785,-.002,.074,.09),(1.82,.004,.05,.062),(1.834,.006,.018,.022)]
def prof(z):
    for (z0,*a),(z1,*b) in zip(HP,HP[1:]):
        if z<=z1: t=max(0,(z-z0)/(z1-z0)); t2=t*t*(3-2*t)*.5+t*.5; return [u+(v-u)*t2 for u,v in zip(a,b)]
    return HP[-1][1:]
def ss(a,b,x): t=max(0,min(1,(x-a)/(b-a))); return t*t*(3-2*t)
EZ,EA=1.713,.40
def fd(a,z):
    b=abs(a); d=0
    d-=.0105*G(b-EA,.21)*G(z-EZ,.0155); d+=.0055*G(z-1.738,.0085)*G(b-.36,.34)
    nz=ss(1.742,1.684,z)*ss(1.667,1.677,z); d+=(.0045+.0235*nz)*G(a,.075+.055*nz)*ss(1.75,1.735,z)*ss(1.664,1.672,z)
    d+=.0085*G(b-.165,.055)*G(z-1.679,.0065)
    d+=.0060*G(a,.22)*G(z-1.6535,.0042)+.0075*G(a,.19)*G(z-1.6425,.0052)-.0052*G(a,.27)*G(z-1.6485,.0022)
    d+=.0085*G(a,.26)*G(z-1.602,.013)-.0045*G(a,.24)*G(z-1.629,.006)+.0050*G(b-.66,.24)*G(z-1.692,.018)-.0045*G(b-.78,.22)*G(z-1.645,.02)+.004*G(b-1.15,.25)*G(z-1.612,.016)
    return d
def fp(a,z):
    cy,rx,ry=prof(z); d=fd(a,z); return Ve((math.sin(a)*(rx+d),cy-math.cos(a)*(ry+d),z))
V=[];F=[];NA,NZ=84,74
for i in range(NZ+1):
    z=1.573+(1.833-1.573)*i/NZ
    for j in range(NA):
        u=2*j/NA-1; V.append(fp(pi*(.45*u+.55*u**3),z))
for i in range(NZ):
    for j in range(NA): q=i*NA; F.append((q+j,q+(j+1)%NA,q+NA+(j+1)%NA,q+NA+j))
F.append(tuple(range(NA))); F.append(tuple(NZ*NA+j for j in range(NA)))
LIP=lin(0x8a4038)
def headc(p,n):
    cy,_,_=prof(p.z); a=math.atan2(p.x,-(p.y-cy)); b=abs(a); c=Ve(SKIN)
    lp=G(a,.235)**.6*(G(p.z-1.6535,.0048)+G(p.z-1.6425,.006)) if p.y<-.06 else 0; c=c.lerp(Ve(LIP),min(1,lp*1.1))
    if p.y<-.06: c=c*(1-.55*G(a,.25)*G(p.z-1.6485,.0018)); c=c.lerp(Ve(lin(0x9c4a34)),.35*G(b-.62,.2)*G(p.z-1.688,.016)+.3*G(a,.14)*G(p.z-1.682,.010))
    c=c*(1-.34*G(b-EA,.24)*G(p.z-EZ,.015)); c=c*(1-.22*ss(1.668,1.61,p.z)*ss(1.9,1.2,b)*(1-min(1,lp)))
    if b>1.15 and p.z>1.66 and p.z<1.76: c=c.lerp(Ve(HAIR),.75*ss(1.15,1.5,b))
    return tuple(c)
finish('Head',V,F,headc,['head'],sub=0)
for x in (1,-1):
    c=fp(EA*x,EZ)+Ve((-.002*x,.0098,0)); r=.0150
    def eyec(p,n,c=c,x=x):
        g=c+Ve((.0005*x,-r,-.0006)); d=math.hypot(p.x-g.x,p.z-g.z); return (.004,.003,.003) if d<.0034 else lin(0x6a3c1c) if d<.0072 else lin(0x1c120e) if d<.0080 else lin(0xe9e2d8)
    V=[];F=[];m,k=26,18
    for i in range(k+1):
        t=pi*i/k
        for j in range(m): u=2*pi*j/m; V.append(c+Ve((math.sin(t)*math.cos(u)*r,-math.cos(t)*r,math.sin(t)*math.sin(u)*r)))
    for i in range(k):
        for j in range(m): F.append((i*m+j,i*m+(j+1)%m,(i+1)*m+(j+1)%m,(i+1)*m+j))
    finish('Eye%d'%x,V,F,eyec,['head'],sub=0)
    g=c+Ve((.004,-r-.0002,.0034)); loft('Glint%d'%x,[(g,.0012,.0012),(g-Ve((0,.0006,0)),.0008,.0008)],(1,1,1),['head'],n=6,sub=0)
    up=[];lo=[]
    for i in range(9):
        t=-1+2*i/8; q=c+Ve((t*.0190,-math.sqrt(max(0,.0172**2-(t*.0138)**2)),0)); up.append((q+Ve((0,0,.0088*(1-t*t)+.0012*t*x)),.0017+.0016*(1-t*t),.0030)); lo.append((q+Ve((0,.0008,-.0078*(1-t*t)+.0012*t*x)),.0012+.0010*(1-t*t),.0018))
    loft('LidU%d'%x,up,SKIN,['head'],n=8); loft('LidL%d'%x,lo,tuple(q*.9 for q in SKIN),['head'],n=8)
    loft('Lash%d'%x,[(a+Ve((0,-.0022,-.0016)),.0009,.0011) for a,_,_ in up],(.008,.005,.005),['head'],n=6,sub=0)
    B=[fp(x*(.15+.56*i/7),1.7405+.0075*math.sin(min(1,i/4.6)*pi/2)-.0050*max(0,i/7-.6)*2.5)+Ve((0,-.0012,0)) for i in range(8)]
    loft('Brow%d'%x,[(b,.0034*(1-.75*(i/7)**2)+.0006,.0026) for i,b in enumerate(B)],HAIR,['head'],n=8,wr=.0006)
    loft('Ear%d'%x,[((.0755*x,-.004,1.668),.005,.010),((.083*x,.000,1.685),.009,.015),((.088*x,.006,1.712),.009,.021),((.084*x,.008,1.735),.007,.016),((.079*x,.006,1.742),.003,.008)],lambda p,n:tuple(q*(.6 if abs(n.x)>.8 and 1.685<p.z<1.728 and p.y<.01 else 1) for q in SKIN),['head'],n=14)
    loft('Ring%d'%x,[((.087*x,-.004,1.672),.0035,.0035),((.0885*x,-.004,1.666),.0045,.0045),((.087*x,-.004,1.660),.003,.003)],BRASS,['head'],n=8)
def band(name,z0,z1,r,col,a0,a1,m=None,th=.006):
    V=[];F=[];K=28
    for i in range(K+1):
        a=a0+(a1-a0)*i/K
        for z in (z0,z1): V.append((math.sin(a)*.080*r,-.010-math.cos(a)*.097*r,z-.012*abs(math.sin(a))*(z==z0)*(-1)))
    for i in range(K): F.append((2*i,2*i+2,2*i+3,2*i+1))
    finish(name,V,F,col,['head'],m=m,thick=th,sub=1)
def gogg(a,z,r=1.0): cy,rx,ry=prof(z); return Ve((math.sin(a)*(rx+.011)*r,cy-math.cos(a)*(ry+.012)*r,z))
import random; random.seed(4)
for x in (1,-1):
    c=gogg(.40*x,1.772); d=(c-Ve((0,.0,1.755))).normalized(); X=d.cross(Ve((0,0,1))).normalized(); Y=X.cross(d)
    for nm,prf,cl,mt in (('Rim',[(.026,-.012),(.0285,.002),(.0285,.010),(.0235,.012),(.0225,.006)],BRASS,None),('Pad',[(.024,-.018),(.0275,-.012),(.026,-.004)],LEATH,None),('Lens',[(.0228,.007),(.016,.0098),(.007,.0112),(.0005,.0115)],SAFF,glow)):
        V=[];F=[];m=24
        for r,h in prf:
            for j in range(m): a=2*pi*j/m; V.append(c+X*math.cos(a)*r*1.12+Y*math.sin(a)*r*.92+d*h)
        for i in range(len(prf)-1):
            for j in range(m): F.append((i*m+j,i*m+(j+1)%m,(i+1)*m+(j+1)%m,(i+1)*m+j))
        finish(nm+str(x),V,F,cl,['head'],m=mt,sub=1)
a0=gogg(-.1,1.772,1.03);a1=gogg(.1,1.772,1.03); loft('Bridge',[(a0,.004,.005),((a0+a1)/2+Ve((0,-.002,0)),.004,.005),(a1,.004,.005)],BRASS,['head'],n=8)
band('Strap',1.752,1.780,1.13,LEATH,.62,2*pi-.62)
def hairp(a,t,h): # t 0 hairline .. 1 knot
    b=abs(a); return None
def capc(p,n): return tuple(q*(1+.9*max(0,n.z)) for q in HAIR)
loft('Crop',[((0,.040,1.668),.060,.058),((0,.034,1.70),.0765,.078),((0,.024,1.745),.0835,.0915),((0,.010,1.79),.081,.097),((0,.002,1.825),.064,.080),((0,.002,1.845),.036,.046),((0,.003,1.851),.01,.012)],capc,['head'],n=36,wr=.004)
for i in range(230):
    u=random.random(); a=random.uniform(-pi,pi); f=abs(a)/pi; z=1.735+.112*math.sqrt(u) if f<.75 else 1.70+.14*u
    z=min(1.846,max(z,1.792 if abs(a)<.85 else 1.725 if abs(a)<1.7 else 1.675)); t=ss(1.74,1.85,z); rr=1-.92*max(0,(z-1.79)/.06)**2 if z>1.79 else 1; rr=max(.08,rr)
    b=Ve((math.sin(a)*.083*rr,.008-math.cos(a)*.096*rr,z)); out=Ve((math.sin(a)*(1-t),-math.cos(a)*(1-t),.25+t)).normalized(); fw=Ve((.35,-1,.10)).normalized()
    l=(.020+.034*t)*random.uniform(.7,1.3); d=(out*.55+fw*(.35+.5*t)+Ve([random.uniform(-.35,.35) for _ in range(3)])).normalized()
    loft('Cl%d'%i,[(b-out*.006,.0085,.006),(b+out*.006+d*l*.35,.0095,.0055),(b+out*.004+d*l*.75+Ve((0,0,-.003)),.0062,.004),(b+d*l*1.1+Ve((0,0,-.010*t-.004)),.0007,.0007)],lambda p,n,g=random.uniform(.7,1.8):tuple(q*g*(1+1.1*max(0,n.z)) for q in HAIR),['head'],n=6,sub=0)
K=Ve((0,.098,1.822))
for i in range(120):
    a=-2.35+4.7*i/119+random.uniform(-.03,.03); z=(1.800 if abs(a)<1.0 else 1.800-.075*ss(1.0,1.75,abs(a)))+random.uniform(-.006,.010); z=max(1.70,z-.05*ss(1.9,2.35,abs(a)))
    cy,rx,ry=prof(min(z,1.80)); s0=Ve((math.sin(a)*(rx+.004),cy-math.cos(a)*(ry+.003),z)); e=K+Ve((math.sin(a)*.016,-.012,random.uniform(-.012,.012)))
    P=[];lift=random.uniform(.004,.013)
    for k in range(6):
        t=k/5; q=s0.lerp(e,t); c=Ve((0,.010,1.745)); v=q-c; R0=.101+.006*math.sin(t*pi)+lift*math.sin(t*pi); v=v.normalized()*(R0*(1-t*.0)) if 0<t<1 else v; P.append((c+v,(.0062*math.sin(pi*(.18+.75*t))+.0012),.0045))
    loft('St%d'%i,P,lambda p,n,g=random.uniform(.7,1.7):tuple(q*g*(1+.8*max(0,n.z)) for q in HAIR),['head'],n=6,sub=0)
for i in range(16):
    a=random.uniform(-.9,.9); cy,rx,ry=prof(1.80); b=Ve((math.sin(a)*(rx+.004),cy-math.cos(a)*(ry+.004),1.803)); l=random.uniform(.018,.040)
    loft('Fr%d'%i,[(b+Ve((0,.012,.012)),.005,.004),(b+Ve((math.sin(a)*.012,-.014,.014)),.0055,.004),(b+Ve((math.sin(a)*.024+.006,-.020,.014-l*.6)),.0035,.003),(b+Ve((math.sin(a)*.030+.010,-.017,.012-l)),.0007,.0007)],capc,['head'],n=6,sub=1)
loft('Tie',[(K+Ve((0,-.004,-.001)),.020,.020),(K+Ve((0,.005,.002)),.022,.022),(K+Ve((0,.012,.004)),.019,.019)],SAFF,['head'],n=14)
loft('Knot',[(K+Ve((0,.008,.002)),.014,.014),(K+Ve((0,.020,.008)),.031,.030),(K+Ve((0,.040,.014)),.036,.034),(K+Ve((0,.058,.016)),.026,.025),(K+Ve((0,.066,.016)),.006,.006)],capc,['head'],n=18,wr=.006)
# --- scarf: wrapped roll plus a long tail on its own bones
V=[];F=[];K,M=40,18
for i in range(K):
    a=2*pi*i/K
    for j in range(M):
        b=2*pi*j/M; t=.031+.007*math.sin(3*a+1)+.0045*math.sin(5*b+2*a); rr=.078+t*math.cos(b)
        V.append((math.sin(a)*rr*1.12,-math.cos(a)*rr-.002,1.503+t*1.15*math.sin(b)+.012*math.sin(2*a)-.018*math.cos(a)))
for i in range(K):
    for j in range(M): F.append((i*M+j,((i+1)%K)*M+j,((i+1)%K)*M+(j+1)%M,i*M+(j+1)%M))
finish('Wrap',V,F,SAFF,['chest'],wr=.005)
for q,(x,l) in enumerate(((.145,.68),(.10,.52))):
    V=[];F=[]
    for i in range(15):
        t=i/14
        for j in range(12): u=j/11-.5; V.append((x+u*(.085+.06*t),.108+.03*q+.12*t+.016*math.sin(u*13+t*4)*min(1,t*4),1.49-l*t))
    for i in range(14):
        for j in range(11): a=i*12+j; F.append((a,a+1,a+13,a+12))
    finish('Tail%d'%q,V,F,lambda p,n,l=l:SAFF,list(SC),thick=.006,sub=1,power=4)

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
for i,(act,f,a) in enumerate((('Idle',1,.45),('Idle',1,pi-.5),('Run',6,1.2),('Swing',9,2.2),('Idle',1,.35),('Idle',1,pi-.35))):
    for t in rig.animation_data.nla_tracks: t.mute=t.name!=act
    cd.ortho_scale=2.15 if i<4 else .62; zz=1.15 if i<4 else (1.80 if i==4 else 1.58)
    sc.frame_set(f); co.location=(math.sin(a)*5,-math.cos(a)*5,zz); co.rotation_euler=(pi/2-.04,0,a)
    sc.render.filepath=PRE.replace('.png','%d.png'%i); bpy.ops.render.render(write_still=True)
