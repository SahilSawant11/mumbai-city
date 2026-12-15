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
import os
_h=open(os.path.join(os.path.dirname(os.path.abspath(globals().get('__file__','props.py'))),'hero.py')).read()
exec("def G(x,s): return math.exp(-(x/s)**2)\n"+_h[_h.index("HP=[("):_h.index("V=[];F=[];NA,NZ")])
def lerp(a,b,t): return tuple(x+(y-x)*t for x,y in zip(a,b))
def cloth(R,col,n=18,m=3,defo=None,paint=.10,cap=True):
    """smooth swept tube: rings resampled m times, then pushed in and out by folds"""
    P=[(*r[0],r[1],r[2]) for r in R]; Q=[]
    for i in range(len(P)-1):
        p0,p1,p2,p3=P[max(i-1,0)],P[i],P[i+1],P[min(i+2,len(P)-1)]
        for k in range(m):
            t=k/m; Q.append([.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3) for a,b,c,d in zip(p0,p1,p2,p3)])
    Q.append(list(P[-1])); V=[];F=[];C=[Ve(q[:3]) for q in Q]
    for i,q in enumerate(Q):
        d=(C[min(i+1,len(C)-1)]-C[max(i-1,0)]).normalized(); X=Ve((1,0,0)); X=X-d*X.dot(d); X=X.normalized() if X.length>.05 else Ve((0,1,0)); Y=d.cross(X)
        for j in range(n):
            a=2*pi*j/n; o=X*math.cos(a)*q[3]+Y*math.sin(a)*q[4]; v=C[i]+o
            if defo: v=v+o.normalized()*defo(v)
            V.append(v)
    for i in range(len(Q)-1):
        for j in range(n): F.append((i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j))
    if cap: F.append(tuple(range(n))); F.append(tuple((len(Q)-1)*n+j for j in range(n)))
    return mesh(V,F,col,paint=paint)
def wrk(z0,w,amp,f): return lambda p:amp*math.sin((p.z+.4*p.y+.03*noise.noise(p*8))*f)*G(p.z-z0,w)
def add(*fs): return lambda p:sum(f(p) for f in fs)
def head(skin,h=0,hair='short',tache=False,beard=0,glasses=False,wide=1.0,grey=0):
    S=.955; T=lambda v:Ve((v.x*S*wide,v.y*S,1.463+(v.z-1.572)*.955+h)); inv=lambda p:(p.x/S/wide,p.y/S,(p.z-h-1.463)/.955+1.572); HC=lerp(HAIR,lin(0x8d8a8a),grey)
    cloth([((0,.006,1.39+h),.056,.058),((0,0,1.45+h),.049,.052),((0,-.006,1.51+h),.046,.052)],skin,10,2)
    V=[];F=[];A,Z=32,27
    for i in range(Z+1):
        z=1.573+.26*i/Z
        for j in range(A): u=2*j/A-1; V.append(T(fp(pi*(.42*u+.58*u**3),z)))
    for i in range(Z):
        for j in range(A): F.append((i*A+j,i*A+(j+1)%A,(i+1)*A+(j+1)%A,(i+1)*A+j))
    F+= [tuple(range(A)),tuple(Z*A+j for j in range(A))]
    def fc(p,n):
        x,y,z=inv(p); cy,_,_=prof(z); a=math.atan2(x,-(y-cy)); b=abs(a); c=Ve(skin)
        if y<-.055:
            l=G(a,.24)*(G(z-1.6535,.006)+G(z-1.6425,.007)); c=c.lerp(Ve(lin(0x84453c)),min(.8,l)); c=c*(1-.30*G(b-EA,.24)*G(z-EZ,.016)); c=c.lerp(Ve(lin(0xa4533c)),.25*G(b-.62,.2)*G(z-1.688,.016))
        if beard: c=c.lerp(Ve(HC),beard*ss(1.672,1.640,z)*ss(1.75,1.35,b)*(1-.8*G(a,.22)*G(z-1.648,.008)))
        return tuple(c)
    mesh(V,F,fc,paint=.05)
    for x in (1,-1):
        c=fp(EA*x,EZ); E=T(c+Ve((0,.0075,0))); r=.0150
        loft([(E+Ve((0,q*r*-1,0)),r*1.12*k,r*.62*k) for q,k in ((-.2,.9),(.45,.86),(.80,.55),(.93,.2))],lin(0xe6ddd2),8,paint=0)
        g=E+Ve((0,-r*.84,0)); loft([(g,.0062,.0068),(g-Ve((0,.0016,0)),.0058,.0064),(g-Ve((0,.0024,0)),.002,.002)],lin(0x1d100b),8,paint=0)
        up=[(E+Ve((t*.0175,-math.sqrt(max(0,.0158**2-(t*.012)**2)),.0086*(1-t*t)+.001*t*x)),.0020,.0032) for t in (-1,-.5,0,.5,1)]
        loft(up,lerp(skin,(.02,.01,.01),.55),5,paint=0)
        B=[T(fp(x*(.15+.54*i/4),1.7405+.0065*math.sin(min(1,i/2.6)*pi/2)-.004*(i==4)))+Ve((0,-.0012,0)) for i in range(5)]; loft([(b,.0032*(1-.16*i),.0028) for i,b in enumerate(B)],HC,5,paint=0)
        loft([T(Ve(q)) and (T(Ve(q)),a,b) for q,a,b in (((.0765*x,-.003,1.670),.005,.010),((.084*x,.002,1.688),.008,.015),((.0875*x,.006,1.714),.008,.019),((.080*x,.007,1.740),.004,.010))],skin,7)
    if tache: loft([(T(fp(a,1.6605-.010*abs(a)))+Ve((0,-.002,0)),.0050*(1-abs(a)*1.7)+.0012,.0036) for a in (-.38,-.2,-.05,.05,.2,.38)],HC,6,paint=0)
    if glasses:
        for x in (1,-1):
            c=T(fp(.40*x,1.712))+Ve((0,-.012,0)); mesh([c+Ve((math.cos(a)*.021*k,0,math.sin(a)*.016*k)) for k in (1,.82) for a in [2*pi*q/14 for q in range(14)]],[(q,(q+1)%14,14+(q+1)%14,14+q) for q in range(14)],(.02,.02,.025),paint=0)
            loft([(c+Ve((.02*x,0,.004)),.0018,.0018),(T(Ve((.084*x,-.01,1.722))),.0018,.0018)],(.02,.02,.025),5,paint=0)
        loft([(T(fp(q,1.716))+Ve((0,-.012,0)),.0018,.0018) for q in (-.16,.16)],(.02,.02,.025),5,paint=0)
    def hc(p,n): return tuple(q*(1+.8*max(0,n.z))*(.75+.5*(.5+.5*math.sin(math.atan2(p.x,-p.y)*23+p.z*20))) for q in HC)
    def strands(p): return .0032*math.sin(math.atan2(p.x,-(p.y+.02))*17+p.z*35)+.004*noise.noise(p*30)
    if hair=='cap':
        C1=lin(0x23252c); cloth([(T(Ve((0,.040,1.680))),.058,.054),(T(Ve((0,.034,1.715))),.075,.076),(T(Ve((0,.024,1.745))),.080,.086)],hc,16,2,strands)
        cloth([(T(Ve((0,.006,1.752))),.087,.103),(T(Ve((0,.004,1.79))),.085,.100),(T(Ve((0,.004,1.828))),.066,.078),(T(Ve((0,.004,1.848))),.030,.036),(T(Ve((0,.004,1.853))),.006,.006)],C1,20,2)
        V=[];F=[]
        for i in range(9):
            a=-.95+1.9*i/8
            for k,dz in ((1.0,0),(1.78-.42*abs(a)**2,-.012)): V.append(T(Ve((math.sin(a)*.086,.006-math.cos(a)*.102*k,1.762+dz-.012*abs(a)))))
        for i in range(8): F.append((2*i,2*i+2,2*i+3,2*i+1))
        mesh(V,F,C1); return
    if hair in('long','pony','bob'):
        HC=lin(0x1d1310); cloth([(T(Ve((0,.040,1.680))),.064,.060),(T(Ve((0,.032,1.715))),.083,.084),(T(Ve((0,.020,1.765))),.088,.096),(T(Ve((0,.008,1.812))),.077,.090),(T(Ve((0,.004,1.842))),.044,.052),(T(Ve((0,.004,1.852))),.010,.012)],hc,22,2,strands)
        if hair=='pony': cloth([(T(Ve((0,.100,1.780))),.020,.020),(T(Ve((0,.140,1.785))),.032,.028),(T(Ve((0,.168,1.72))),.034,.028),(T(Ve((0,.165,1.62))),.028,.024),(T(Ve((.01,.150,1.53))),.016,.014),(T(Ve((.012,.145,1.49))),.004,.004)],hc,10,3,strands)
        else:
            lo=1.40 if hair=='long' else 1.575
            cloth([(T(Ve((0,.052,1.74))),.084,.066),(T(Ve((0,.066,1.66))),.092,.056),(T(Ve((0,.080,(1.66+lo)/2))),.094,.048),(T(Ve((0,.086,lo+.04))),.086,.040),(T(Ve((0,.084,lo))),.060,.022)],hc,22,3,lambda p:.006*math.sin(p.x*150+p.z*22)+strands(p))
            for x in (1,-1): cloth([(T(Ve((.070*x,-.030,1.775))),.016,.030),(T(Ve((.087*x,-.018,1.70))),.013,.032),(T(Ve((.090*x,-.010,1.63))),.015,.030),(T(Ve((.088*x,-.012 if hair=='bob' else -.035,lo+.07))),.016,.026),(T(Ve((.080*x,-.01 if hair=='bob' else -.05,lo+.02))),.004,.006)],hc,8,3,strands)
        return
    if hair in('short','bald'):
        if hair=='short': cloth([(T(Ve((0,.036,1.688))),.060,.058),(T(Ve((0,.030,1.715))),.076,.078),(T(Ve((0,.018,1.760))),.084,.092),(T(Ve((0,.004,1.805))),.080,.098),(T(Ve((0,-.004,1.838))),.058,.074),(T(Ve((0,0,1.856))),.018,.024)],hc,18,2,strands)
        else: cloth([(T(Ve((0,.036,1.685))),.058,.056),(T(Ve((0,.033,1.715))),.076,.076),(T(Ve((0,.034,1.755))),.080,.074),(T(Ve((0,.040,1.775))),.066,.058)],hc,16,2,strands)
    else:
        cloth([(T(Ve((0,.040,1.680))),.062,.056),(T(Ve((0,.034,1.715))),.080,.080),(T(Ve((0,.022,1.765))),.085,.092),(T(Ve((0,.010,1.812))),.073,.084),(T(Ve((0,.008,1.842))),.040,.046),(T(Ve((0,.008,1.850))),.010,.012)],hc,20,2,strands)
        if hair=='bun': cloth([(T(Ve((0,.112,1.755))),.018,.018),(T(Ve((0,.125,1.728))),.040,.032),(T(Ve((0,.122,1.695))),.036,.030),(T(Ve((0,.112,1.675))),.012,.012)],hc,12,2,strands); loft([(T(Ve((.036*math.cos(a)*1.15,.130,1.722+.032*math.sin(a)))),.0085,.0085) for a in [pi*.95*q/7+.05 for q in range(8)]],lin(0xf1ead8),5)
        if hair=='plait': cloth([(T(Ve((0,.105,1.715))),.030,.026),(T(Ve((.01,.135,1.62))),.024,.022),(T(Ve((.015,.150,1.50))),.021,.019),(T(Ve((.02,.155,1.36))),.018,.016),(T(Ve((.02,.155,1.24))),.012,.011),(T(Ve((.02,.155,1.20))),.004,.004)],hc,8,4,lambda p:.0048*math.sin(p.z*95)); loft([(T(Ve((.02,.155,1.262))),.014,.013),(T(Ve((.02,.155,1.245))),.014,.013)],lin(0xc23a52),6)
        loft([(T(fp(0,1.748))+Ve((0,-.0005,0)),.0038,.0038),(T(fp(0,1.748))+Ve((0,-.0018,0)),.0015,.0015)],lin(0xb01c24),6,paint=0)
        for x in (1,-1): loft([(T(Ve((.086*x,-.002,1.672))),.004,.004),(T(Ve((.087*x,-.002,1.655))),.007,.006),(T(Ve((.087*x,-.002,1.646))),.002,.002)],lin(0xd9a53a),6,paint=0)
def arms(skin,sl,cut,w=1,loose=0,bangle=None):
    for x in (1,-1):
        P=[(.118,0,1.350),(.172,0,1.322),(.208,.006,1.26),(.222,.012,1.13),(.226,.004,1.06),(.230,-.018,.95),(.234,-.036,.855)]; r=[.030,.052,.047,.041,.038,.033,.023]
        cloth([((a*x*w,b,c),q*.93,q) for (a,b,c),q in zip(P,r) if c<cut+.09],skin,9,1)
        k=[(a,b,c) for a,b,c in P if c>cut]+[min(P,key=lambda q:abs(q[2]-cut))[:2]+(cut,)]
        cloth([((a*x*w,b,c),(.054 if c>1.3 else .050)+(loose*(1.35-c) if c<1.35 else 0)-(.020 if i==0 else 0),(.056 if c>1.3 else .053)+(loose*(1.35-c) if c<1.35 else 0)-(.020 if i==0 else 0)) for i,(a,b,c) in enumerate(k)],sl,11,2,add(wrk(1.12,.07,.0042,120),wrk(1.30,.05,.0032,95)))
        H=Ve((.234*x*w,-.036,.855)); D=Ve((.02*x,-.10,-.99)).normalized()
        loft([(H,.018,.025),(H+D*.035,.016,.034),(H+D*.075,.014,.035)],skin,8)
        for f in range(4): b=H+D*.074+Ve((0,-.026+.017*f,0)); l=(.052,.060,.056,.042)[f]; loft([(b,.0085,.0085),(b+D*l*.55+Ve((-.006*x,0,0)),.008,.008),(b+D*l+Ve((-.018*x,0,0)),.005,.005)],skin,5)
        b=H+D*.02+Ve((0,-.026,0)); loft([(b,.011,.011),(b+D*.035+Ve((-.004*x,-.018,0)),.009,.009),(b+D*.060+Ve((-.008*x,-.020,0)),.005,.005)],skin,5)
        if bangle:
            for q in range(4): loft([((.2325*x*w,-.030-.0*q,.885+.011*q),.0285,.0315),((.2325*x*w,-.030,.891+.011*q),.0285,.0315)],bangle[q%len(bangle)],9,paint=0)
def legs(col,shoe,top=.9,slim=1,sandal=None):
    for x in (1,-1):
        cloth([((.072*x,0,top),.082*slim,.092*slim),((.082*x,-.004,.70),.076*slim,.086*slim),((.086*x,-.008,.50),.064*slim,.072*slim),((.087*x,0,.36),.060*slim,.068*slim),((.089*x,.010,.18),.057*slim,.064*slim),((.090*x,.012,.07),.058*slim,.066*slim)],col,11,2,add(wrk(.48,.08,.0055,105),wrk(.12,.06,.0055,130),wrk(.80,.06,.004,90)))
        f=shoe if not sandal else sandal
        loft([((.092*x,.062,.030),.030,.028),((.093*x,.045,.050),.040,.044),((.094*x,.0,.052),.043,.046),((.096*x,-.07,.042),.046,.034),((.098*x,-.13,.032),.042,.025),((.098*x,-.172,.024),.022,.014)],f,10)
        loft([((.092*x,.072,.008),.032,.010),((.094*x,0,.009),.044,.011),((.097*x,-.10,.009),.049,.011),((.098*x,-.178,.010),.026,.010)],lin(0x2a2220) if sandal else lin(0xd8d0c2) ,10)
        if sandal: loft([((.050*x,-.085,.030),.008,.012),((.096*x,-.095,.078),.008,.014),((.146*x,-.085,.030),.008,.012)],lin(0x4a2c1c),6)
def btn(x,y,z,c,r=.006): loft([((x,y,z),r,r),((x,y-.003,z),r*.7,r*.7)],c,6,paint=0)
def man():   # untucked checked shirt, jeans, backpack
    s=lin(0x8e5636); legs(lin(0x39415a),SHOE)
    cloth([((0,0,.80),.176,.134),((0,0,.86),.172,.131),((0,0,1.0),.156,.117),((0,0,1.12),.152,.110),((0,-.004,1.26),.168,.118),((0,0,1.345),.166,.106),((0,.002,1.395),.118,.082),((0,.002,1.425),.064,.062)],W,24,3,add(wrk(1.0,.09,.0055,80),lambda p:.006*math.sin(math.atan2(p.x,-p.y)*7+p.z*9)*G(p.z-.84,.10)))
    loft([((-.012,-.116,.83),.006,.004),((-.012,-.112,1.0),.006,.004),((-.010,-.121,1.25),.006,.004),((-.006,-.092,1.375),.006,.004)],(.55,.52,.48),4)
    for z in (.90,1.0,1.10,1.20,1.30): btn(-.012,-.118-.006*G(z-1.25,.07)+.004*G(z-1.05,.08),z,(.75,.72,.66))
    for x in (1,-1): mesh([(.012*x,-.072,1.418),(.060*x,-.040,1.440),(.074*x,-.062,1.395),(.034*x,-.100,1.372)],[(0,1,2,3)],W)
    arms(s,W,1.14); head(s,tache=True)
    BP=lin(0x3b4f46); cloth([((0,.165,.98),.100,.045),((0,.180,1.02),.122,.066),((0,.182,1.16),.125,.072),((0,.172,1.28),.112,.060),((0,.155,1.345),.060,.030)],BP,16,2,wrk(1.1,.1,.004,60)); cloth([((0,.238,1.0),.082,.020),((0,.250,1.04),.090,.026),((0,.246,1.13),.084,.022)],lerp(BP,(0,0,0),.25),12,2)
    for x in (1,-1): loft([((.085*x,.135,1.34),.020,.008),((.098*x,.02,1.412),.020,.007),((.104*x,-.085,1.34),.020,.007),((.118*x,-.102,1.20),.018,.007),((.140*x,-.02,1.05),.014,.007),((.10*x,.135,1.03),.014,.007)],lerp(BP,(0,0,0),.3),6)
    return done('Man')
SNK0=lin(0xdad6cc)
def office(): # tucked shirt, belt, trousers, office bag
    s=lin(0x94603c); legs(lin(0x2c3040),SNK0,.96,.92)
    cloth([((0,0,.965),.146,.110),((0,0,1.0),.154,.116),((0,0,1.10),.153,.113),((0,-.004,1.25),.168,.118),((0,0,1.345),.166,.106),((0,.002,1.395),.118,.082),((0,.002,1.430),.064,.062)],W,24,3,add(wrk(1.02,.06,.0065,95),wrk(1.2,.08,.003,60)))
    loft([((0,0,.945),.148,.112),((0,0,.95),.153,.117),((0,0,.978),.152,.116),((0,0,.982),.146,.110)],lin(0x1b1410),20); loft([((0,-.112,.963),.020,.014),((0,-.122,.963),.019,.013)],lin(0xb9b4a6),8)
    for z in (1.04,1.12,1.20,1.28,1.36): btn(0,-.120+.018*max(0,z-1.28)/.08*.8,z,(.8,.78,.72))
    for x in (1,-1): mesh([(.010*x,-.074,1.420),(.060*x,-.040,1.442),(.074*x,-.062,1.398),(.034*x,-.100,1.374)],[(0,1,2,3)],W)
    cloth([((.075,-.112,1.22),.024,.003),((.075,-.118,1.29),.026,.003)],W,6,1); loft([((.068,-.120,1.25),.003,.003),((.068,-.117,1.315),.003,.003)],lin(0x24406e),5)
    arms(s,W,1.06,1,.012); head(s,glasses=True,beard=.6)
    B=lin(0x24262c); cloth([((.225,.02,.70),.030,.130),((.232,.02,.72),.038,.145),((.232,.02,.86),.036,.142),((.226,.02,.875),.020,.12)],B,14,1); loft([((.215,.11,.87),.006,.018),((.135,.085,1.28),.006,.020),((.04,.02,1.435),.008,.022),((-.04,-.07,1.40),.006,.020),((.06,-.125,1.18),.006,.020),((.215,-.08,.87),.006,.018)],lerp(B,(0,0,0),.3),6); return done('Office')
def kurta(): # long kurta, churidar, grey hair, cloth bag
    s=lin(0x7a452c); legs(lin(0xd9cdb6),0,.72,.82,sandal=s)
    cloth([((0,0,.46),.205,.160),((0,0,.50),.202,.158),((0,0,.68),.186,.146),((0,0,.86),.168,.132),((0,0,1.04),.160,.122),((0,-.008,1.14),.163,.128),((0,-.004,1.26),.167,.120),((0,0,1.345),.166,.106),((0,.002,1.395),.118,.082),((0,.002,1.440),.060,.058)],lambda p,n:(lin(0xb88a3a) if p.z<.485 else W),28,3,add(lambda p:(.014*math.sin(math.atan2(p.x,-p.y)*8+1.2*math.sin(p.z*6)))*ss(1.0,.5,p.z),wrk(1.12,.10,.004,75)))
    mesh([(-.016,-.136,1.16),(.016,-.136,1.16),(.016,-.126,1.27),(.015,-.090,1.385),(-.015,-.090,1.385),(-.016,-.126,1.27)],[(0,1,2,5),(5,2,3,4)],lin(0xb88a3a))
    for z in (1.20,1.26,1.32): btn(0,-.139+.10*max(0,z-1.27),z,lin(0xe8d9a8))
    arms(s,W,.90,1,.02); head(s,hair='bald',tache=True,beard=.0,glasses=True,grey=.75); cloth([((-.245,.0,.50),.035,.10),((-.25,.0,.53),.050,.125),((-.248,-.01,.68),.040,.12),((-.240,-.02,.75),.010,.07)],lin(0xc9b98a),12,2,wrk(.6,.1,.007,50)); return done('Kurta')
def drape(w0,w1,L,x0,y0,col,P,nu=9,nt=18,f=13,amp=.014):
    V=[];F=[]
    for i in range(nt):
        t=i/(nt-1); c=P(t)
        for j in range(nu): u=j/(nu-1)-.5; V.append(c+Ve((u*(w0+(w1-w0)*t),amp*math.sin(u*f+t*3)*(.3+t),0)))
    for i in range(nt-1):
        for j in range(nu-1): a=i*nu+j; F.append((a,a+1,a+nu+1,a+nu))
    return mesh(V,F,col)
def saree():  # pleated nine-yard fall, gold border, pallu over the shoulder
    s=lin(0x9a6040); GD=lin(0xd9a53a); B=lin(0x7c2440)
    def pl(p):
        a=math.atan2(p.x,-p.y); k=ss(1.0,.30,p.z); return k*(.016*math.sin(a*26)*G(a-.05,.48)+.011*math.sin(a*7+p.z*8+1))
    cloth([((0,0,.025),.225,.208),((0,0,.07),.222,.204),((0,0,.30),.196,.176),((0,0,.58),.176,.156),((0,.004,.84),.170,.146),((0,.002,.96),.152,.124),((0,0,1.03),.136,.106)],lambda p,n:(GD if p.z<.085 or .105<p.z<.118 else W),44,3,pl)
    cloth([((0,0,1.00),.130,.100),((0,0,1.08),.130,.098),((0,-.008,1.15),.138,.104),((0,-.020,1.245),.156,.128),((0,-.006,1.335),.160,.102),((0,.002,1.395),.112,.078),((0,.002,1.42),.074,.064)],lambda p,n:(s if p.z<1.135 or p.z>1.392 else B),22,2)
    def ch(t): q=t*1.0; a=-2.2+q*2.75; R=1.07; return Ve((math.sin(a)*(.150-.012*q),-math.cos(a)*(.124+.014*G(q-.62,.2)),1.02+.37*q**1.15))
    V=[];F=[];nt,nu=22,8
    for i in range(nt):
        t=i/(nt-1); c=ch(t); w=.165-.045*t
        for j in range(nu): u=j/(nu-1)-.5; o=Ve((c.x,c.y,0)).normalized()*(.016+.006*math.sin(u*16)+.004*math.sin(t*20)); V.append(c+o+Ve((.35*u*w*(1 if c.y<0 else -1),0,u*w)))
    for i in range(nt-1):
        for j in range(nu-1): a=i*nu+j; F.append((a,a+1,a+nu+1,a+nu))
    mesh(V,F,W)
    drape(.17,.27,.8,0,0,lambda p,n:(GD if p.z<.66 or .70<p.z<.712 else W),lambda t:Ve((.105+.03*t,.02+.11*min(1,t*4)+.05*t,1.425-.82*t+.012*math.sin(min(1,t*4)*pi))),nu=14,f=24,amp=.016)
    arms(s,B,1.24,.95,0,[GD,lin(0xb0243c),GD,lin(0x2f7d55)]); head(s,-.015,'bun',wide=.94); return done('Saree')
def salwar(): # kameez, loose salwar, dupatta, plait, handbag
    s=lin(0x8a5233); GD=lin(0xe0c070); P2=lin(0xe6d9c4)
    legs(P2,0,.80,1.12,sandal=s)
    cloth([((0,0,.50),.205,.158),((0,0,.54),.203,.156),((0,0,.70),.186,.146),((0,.002,.88),.166,.136),((0,0,1.03),.136,.106),((0,0,1.10),.134,.104),((0,-.020,1.245),.156,.128),((0,-.006,1.335),.160,.102),((0,.002,1.395),.112,.078),((0,.002,1.42),.074,.064)],lambda p,n:(GD if p.z<.535 else s if p.z>1.395 else W),30,3,lambda p:(.015*math.sin(math.atan2(p.x,-p.y)*7+1.4*math.sin(p.z*7)))*ss(1.0,.52,p.z)+.0035*math.sin(p.z*90)*G(p.z-1.06,.05))
    for x in (1,-1): drape(.085,.15,.6,0,0,lambda p,n:(GD if p.z<.80 else P2),lambda t,x=x:Ve((.095*x+.012*x*t,(.03+.115*min(1,t*4)+.03*t),1.418-.66*t+.012*math.sin(min(1,t*4)*pi))),nu=8,nt=14,f=17,amp=.012)
    loft([((-.098,.03,1.42),.040,.012),((-.085,-.055,1.385),.038,.016),((-.045,-.130,1.315),.034,.016),((0,-.150,1.285),.034,.016),((.045,-.130,1.315),.034,.016),((.085,-.055,1.385),.038,.016),((.098,.03,1.42),.040,.012)],P2,8)
    arms(s,W,1.10,.95,.015,[GD]); head(s,-.02,'plait',wide=.94); B=lin(0x7a2f3a); cloth([((-.225,.03,.80),.030,.085),((-.232,.03,.83),.042,.10),((-.228,.03,.93),.034,.09)],B,12,2); loft([((-.222,.09,.93),.006,.008),((-.150,.075,1.30),.006,.008),((-.105,0,1.435),.006,.008),((-.150,-.09,1.25),.006,.008),((-.222,-.03,.93),.006,.008)],B,5); return done('Salwar')
def worker(): # tiffin carrier: white kurta-shirt, loose pyjama, cotton cap, crate of lunch tins
    s=lin(0x6a3c26); C=lin(0xe9e4d6); legs(C,0,.84,1.05,sandal=s)
    cloth([((0,0,.72),.178,.138),((0,0,.76),.176,.136),((0,0,.90),.162,.126),((0,0,1.05),.156,.116),((0,-.004,1.26),.167,.119),((0,0,1.345),.166,.106),((0,.002,1.395),.118,.082),((0,.002,1.432),.062,.060)],C,24,3,add(lambda p:.009*math.sin(math.atan2(p.x,-p.y)*7+p.z*9)*ss(1.0,.75,p.z),wrk(1.08,.1,.005,80)))
    cloth([((.10,.02,1.425),.045,.010),((.115,-.085,1.36),.042,.010),((.11,-.128,1.22),.042,.009),((.11,-.130,1.06),.046,.009)],W,8,2); arms(s,C,1.13); head(s,hair='short',tache=True)
    cloth([((0,-.010,1.645),.084,.104),((0,-.012,1.68),.080,.102),((0,-.012,1.725),.062,.098),((0,-.012,1.742),.022,.082)],C,16,2)
    T=lin(0xb9bec4)
    for y in (.06,-.06):
        for q in range(3): loft([((.262,y,.60+q*.062),.048,.048),((.262,y,.604+q*.062),.052,.052),((.262,y,.652+q*.062),.052,.052),((.262,y,.656+q*.062),.047,.047)],T,12)
        loft([((.262,y-.054,.62),.004,.004),((.262,y-.054,.80),.004,.004),((.262,y,.835),.004,.004),((.262,y+.054,.80),.004,.004),((.262,y+.054,.62),.004,.004)],T,5)
    return done('Worker')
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
def ico(c,r,flat,col,sub,off,amp=1):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub,radius=1); o=bpy.context.object; V=[v.co.copy() for v in o.data.vertices]; F=[tuple(p.vertices) for p in o.data.polygons]; bpy.data.objects.remove(o)
    mesh([Ve((c[0]+v.x*r*k,c[1]+v.y*r*k,c[2]+v.z*r*flat*k)) for v in V for k in [1+amp*(.26*noise.noise(v*1.7+off)+.22*noise.noise(v*4.1+off))]],F,col,paint=.4)
def leaves(B,n,size,pal,mid,fl=None,ff=0):
    """folded leaf sprigs spread over the crown, shaded as one soft mass"""
    V=[];F=[];N=[];C=[]; tot=sum(b[1]**2 for b in B)
    for c,r,flat,off in B:
        c=Ve(c)
        for _ in range(int(n*r*r/tot)):
            d=Ve((random.gauss(0,1),random.gauss(0,1),random.gauss(.25,1))).normalized(); k=1+.26*noise.noise(d*1.7+off)+.22*noise.noise(d*4.1+off); q=c+Ve((d.x*r*k,d.y*r*k,d.z*r*flat*k))*random.uniform(.93,1.16)
            if any(((q-Ve(e[0])).x**2+(q-Ve(e[0])).y**2+((q-Ve(e[0])).z/e[2])**2)<(e[1]*.80)**2 for e in B): continue
            nn=(Ve((d.x,d.y,d.z/flat)).normalized()*.6+((q-mid).normalized())*.6).normalized()
            t=Ve((random.gauss(0,1),random.gauss(0,1),random.gauss(-.35,.6))); t=(t-nn*t.dot(nn)*.75).normalized(); b=nn.cross(t).normalized(); z=size*random.uniform(.7,1.3); lift=nn*z*random.uniform(.05,.35); i=len(V)
            flw=fl and d.z>-.15 and random.random()<ff; g=random.uniform(.78,1.2); h=max(0,min(1,.5+.5*d.z+random.uniform(-.2,.2)))
            col=tuple(x*g for x in (random.choice(fl) if flw else lerp(pal[0],pal[1],h)))
            V+=[q-t*z*.5,q+b*z*.30+lift*.6,q+t*z*.62+lift,q-b*z*.30+lift*.6]; F+=[(i,i+1,i+2),(i,i+2,i+3)]; N+=[nn]*4; C+=[col]*4
    me=bpy.data.meshes.new('l'); me.from_pydata(V,[],F); at=me.color_attributes.new('Col','FLOAT_COLOR','POINT')
    for k,c in enumerate(C): at.data[k].color=(*[min(.99,x) for x in c],1)
    for p in me.polygons: p.use_smooth=True
    me.normals_split_custom_set_from_vertices(N); me.materials.append(mat); o=bpy.data.objects.new('l',me); sc.collection.objects.link(o); parts.append(o)
def tree(name,pal,bark,spread,flat,fl=None,ff=0):
    def wood(n,m):
        tube([(0,0,-.2),(.02,0,.25),(.06,.02,.9),(.0,.06,1.7),(.1,0,2.5)],[.50,.33,.26,.23,.21],bark,n)
        for k in range(6):
            a=2*pi*k/6+.3; e=Ve((math.cos(a)*1.9*spread,math.sin(a)*1.9*spread,4.0+.35*(k%2))); s0=Ve((.08,0,2.1+.12*(k%3))); md=s0.lerp(e,.48)+Ve((0,0,.12)); tube([s0,md,e],[.16,.10,.045],bark,m)
            if n>6:
                for w in (-.5,.5): e2=e+Ve((math.cos(a+w)*.9,math.sin(a+w)*.9,.55)); tube([md.lerp(e,.55),e.lerp(e2,.4),e2],[.06,.04,.02],bark,5)
    st=random.getstate(); B=[]
    for k in range(9): a=2*pi*k/9; R=random.uniform(1.9,2.6)*spread; B.append(((math.cos(a)*R,math.sin(a)*R,random.uniform(4.0,4.7)),random.uniform(.95,1.4),flat,Ve((random.random()*50,)*3)))
    for k in range(4): a=2*pi*k/4; B.append(((math.cos(a)*1.0*spread,math.sin(a)*1.0*spread,5.0),1.4,flat,Ve((random.random()*50,)*3)))
    mid=Ve((0,0,3.2)); dk=lambda p,n:tuple(x*.42 for x in lerp(pal[0],pal[1],max(0,min(1,.35+.45*n.z))))
    out=[]
    for far in (0,1):
        wood(5 if far else 11,3 if far else 7)
        for c,r,fz,off in B: ico(c,r*(.97 if far else .88),fz,(lambda p,n:lerp(pal[0],pal[1],max(0,min(1,.5+.5*n.z)))) if far else dk,1 if far else 2,off)
        leaves(B,420 if far else 9000,.62 if far else .25,pal,mid,fl,ff); out.append(done(name+('Far' if far else '')))
    return out
G0=(lin(0x2a5230),lin(0x8fb347))
rainT=tree('Rain',G0,lin(0x5b4638),1,.60); gulT=tree('Gul',(lin(0x35602f),lin(0x9cba4c)),lin(0x6f6253),1.12,.46,[lin(0xe8432a),lin(0xf2662b),lin(0xd9322c)],.46)
SNK=lin(0xe4e2dc)
def tee(hem,loose=1.0,col=W,neckskin=None):
    cloth([((0,0,hem),.172*loose,.132*loose),((0,0,hem+.05),.170*loose,.131*loose),((0,0,1.05),.158*loose,.119*loose),((0,-.003,1.18),.163*loose,.118*loose),((0,-.004,1.27),.172,.121),((0,0,1.345),.168,.107),((0,.002,1.395),.120,.083),((0,.002,1.422),.066,.062)],col,24,3,add(wrk(1.02,.10,.0065,72),lambda p:.007*math.sin(math.atan2(p.x,-p.y)*6+p.z*9)*ss(1.05,hem,p.z)))
def phones(h=0,c=0x2a2c33):
    f=lambda x,y,z:Ve((x,y,1.463+(z-1.572)*.955+h)); c=lin(c)
    loft([(f(.094*math.cos(a),.002,1.742+.118*math.sin(a)),.005,.011) for a in [pi*q/10 for q in range(11)]],c,6)
    for x in (1,-1): loft([(f(.080*x,.002,1.712),.020,.026),(f(.092*x,.002,1.712),.025,.031),(f(.104*x,.002,1.712),.022,.028),(f(.107*x,.002,1.712),.012,.016)],c,10)
def phone(x=1):   # held at chest height in the lowered hand
    mesh([(.222*x,-.075,.775),(.244*x,-.075,.775),(.244*x,-.060,.90),(.222*x,-.060,.90)],[(0,1,2,3)],lin(0x15171c))
def man():    # student: oversized tee, slim jeans, backpack, headphones
    s=lin(0xa06a44); legs(lin(0x3c4c66),SNK,.92,.94); tee(.80,1.06); arms(s,W,1.16,1,.03); head(s,hair='short'); phones()
    BP=lin(0x25282e); cloth([((0,.165,.98),.100,.045),((0,.180,1.02),.122,.066),((0,.182,1.16),.125,.072),((0,.172,1.28),.112,.060),((0,.155,1.345),.060,.030)],BP,16,2,wrk(1.1,.1,.004,60)); cloth([((0,.238,1.0),.082,.020),((0,.250,1.04),.090,.026),((0,.246,1.13),.084,.022)],lin(0x3a3f48),12,2)
    for x in (1,-1): loft([((.085*x,.135,1.34),.020,.008),((.098*x,.02,1.412),.020,.007),((.104*x,-.090,1.34),.020,.007),((.118*x,-.108,1.20),.018,.007),((.145*x,-.02,1.05),.014,.007),((.10*x,.135,1.03),.014,.007)],lin(0x1b1d22),6)
    return done('Man')
def kurta():  # hoodie, black joggers, cap
    s=lin(0x8a5633); legs(lin(0x20222a),SNK,.92,1.02)
    cloth([((0,0,.84),.160,.122),((0,0,.87),.166,.127),((0,0,.90),.178,.138),((0,0,1.05),.172,.130),((0,-.004,1.24),.178,.126),((0,0,1.345),.172,.112),((0,.002,1.395),.126,.088),((0,.002,1.43),.074,.070)],lambda p,n:(W if p.z>.885 else W),24,3,add(wrk(1.0,.10,.009,66),wrk(1.2,.07,.004,80)))
    cloth([((0,.070,1.30),.085,.030),((0,.092,1.36),.108,.050),((0,.070,1.43),.104,.062),((0,.030,1.462),.084,.066),((0,.010,1.470),.066,.058)],W,18,2,wrk(1.38,.06,.005,70))
    cloth([((0,-.128,.95),.095,.012),((0,-.134,1.0),.088,.013),((0,-.128,1.08),.060,.010)],W,12,2)
    for x in (1,-1): loft([((.026*x,-.098,1.42),.0032,.0032),((.030*x,-.126,1.34),.0032,.0032),((.031*x,-.133,1.24),.0032,.0032)],SNK,5)
    arms(s,W,.90,1.02,.03); head(s,hair='cap',beard=.55); phone(); return done('Kurta')
def saree():  # cropped tee, wide-leg jeans, tote, long hair
    s=lin(0xb07a52); D=lin(0x6f87a6)
    for x in (1,-1):
        cloth([((.070*x,0,1.02),.070,.094),((.076*x,0,.90),.086,.100),((.084*x,-.002,.70),.088,.092),((.092*x,0,.45),.092,.092),((.098*x,.004,.20),.104,.104),((.100*x,.006,.045),.112,.114)],D,14,2,add(wrk(.5,.12,.006,70),lambda p:.008*math.sin(math.atan2(p.y,p.x)*5)*ss(.5,.05,p.z)))
        loft([((.096*x,-.06,.035),.044,.030),((.098*x,-.14,.030),.040,.024),((.098*x,-.180,.022),.020,.012)],SNK,9)
    loft([((0,0,.985),.140,.108),((0,0,1.03),.134,.104)],D,20)
    cloth([((0,0,1.00),.128,.098),((0,0,1.10),.130,.098)],s,18,1)
    cloth([((0,0,1.055),.142,.110),((0,-.004,1.12),.145,.112),((0,-.018,1.245),.158,.128),((0,-.006,1.335),.160,.103),((0,.002,1.395),.112,.078),((0,.002,1.42),.072,.064)],W,22,3,wrk(1.12,.05,.005,90))
    arms(s,W,1.18,.95,.015); head(s,-.015,'long',wide=.94); T=lin(0xe2d8c2); cloth([((-.235,.02,.66),.030,.130),((-.242,.02,.69),.040,.150),((-.238,.02,.90),.030,.150),((-.235,.02,.96),.022,.140)],T,14,2)
    for y in (.09,-.06): loft([((-.235,y,.95),.005,.010),((-.170,y*.8,1.28),.005,.011),((-.110,y*.2,1.432),.005,.012)],T,5)
    return done('Saree')
def salwar(): # open shirt over a top, black leggings, sling bag, bob
    s=lin(0x9a6543); legs(lin(0x1e2027),SNK,.94,.82)
    cloth([((0,0,.90),.142,.112),((0,0,1.03),.134,.104),((0,-.018,1.245),.150,.122),((0,-.006,1.335),.150,.096),((0,.002,1.39),.100,.072)],lin(0xe6e2da),20,2,wrk(1.05,.07,.004,90))
    V=[];F=[];nz,na=12,22
    for i in range(nz):
        z=.72+(1.40-.72)*i/(nz-1); k=ss(1.30,1.41,z); rx,ry=(.176-.024*ss(.9,1.05,z)+.022*ss(1.05,1.25,z))*(1-.34*k),(.140-.02*ss(.9,1.05,z)+.012*ss(1.05,1.25,z))*(1-.30*k)
        for j in range(na): a=.42+(2*pi-.84)*j/(na-1); r=1+.035*math.sin(a*6+z*8)*ss(1.1,.72,z); V.append((math.sin(a)*rx*r,-math.cos(a)*ry*r,z))
    for i in range(nz-1):
        for j in range(na-1): q=i*na+j; F.append((q,q+1,q+na+1,q+na))
    mesh(V,F,W); arms(s,W,1.02,.95,.02); head(s,-.02,'bob',wide=.94,glasses=True); B=lin(0x1f1b1c)
    cloth([((-.185,-.03,.90),.030,.07),((-.195,-.03,.92),.042,.085),((-.190,-.03,1.01),.036,.08)],B,12,2); loft([((-.185,-.08,1.0),.005,.008),((-.02,-.150,1.22),.005,.009),((.10,-.07,1.395),.006,.010),((.11,.04,1.39),.006,.010),((0,.135,1.2),.005,.009),((-.185,.03,1.0),.005,.008)],B,6)
    return done('Salwar')
def worker(): # evening jogger: sports tee, shorts, running shoes, ponytail, earbuds
    s=lin(0x93603d); legs(s,lin(0xff6a3c),.80,.80)
    for x in (1,-1): cloth([((.070*x,0,.97),.078,.096),((.080*x,0,.84),.088,.100),((.088*x,-.002,.66),.094,.102),((.089*x,-.002,.655),.088,.096)],lin(0x23252e),12,2,wrk(.75,.08,.006,80))
    for x in (1,-1): loft([((.089*x,.012,.10),.046,.052),((.089*x,.012,.16),.046,.052)],SNK,9)
    tee(.90,.94); arms(s,W,1.20,.97,.0); head(s,-.005,'pony',wide=.96)
    for x in (1,-1): loft([((.089*x,-.006,1.590),.006,.006),((.094*x,-.006,1.586),.007,.007)],(.85,.85,.86),6)
    return done('Worker')
objs=[man(),kurta(),saree(),office(),salwar(),worker(),palm(),rainT[0]]
def light(o,r):
    bpy.ops.object.select_all(action='DESELECT'); q=o.copy(); q.data=o.data.copy(); q.name=o.name+'Far'; sc.collection.objects.link(q); q.select_set(True); bpy.context.view_layer.objects.active=q
    k=q.modifiers.new('d','DECIMATE'); k.ratio=r; bpy.ops.object.modifier_apply(modifier='d'); print(q.name,len(q.data.polygons)); return q
far=[light(o,.20) for o in objs[:6]]
bpy.ops.object.select_all(action='SELECT')
bpy.ops.export_scene.gltf(filepath=OUT,export_format='GLB',use_selection=True,export_vertex_color='MATERIAL',export_yup=True)
for i,q in enumerate(far): q.location=(-1.75+.7*i,-3.2,1.0)
for o,(x,y) in zip(objs,((-1.75,-5),(-1.05,-5),(-.35,-5),(.35,-5),(1.05,-5),(1.75,-5),(5,6),(-4.5,5))): o.location=(x,y,0); o.rotation_euler=(0,0,-.4)
sc.render.engine='BLENDER_EEVEE' if 'BLENDER_EEVEE' in [i.identifier for i in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items] else 'CYCLES'
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.35,.3,.45,1)
l=bpy.data.lights.new('s','SUN'); l.energy=3.5; l.color=(1,.85,.65); o=bpy.data.objects.new('s',l); o.rotation_euler=(.8,.1,-.5); sc.collection.objects.link(o)
cd=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cd); sc.collection.objects.link(co); sc.camera=co; cd.lens=34; co.location=(0,-8.9,1.15); co.rotation_euler=(pi/2-.05,0,0)
sc.render.resolution_x=1500; sc.render.resolution_y=800; sc.view_settings.view_transform='Standard'; sc.render.filepath=PRE; bpy.ops.render.render(write_still=True)

for o in bpy.data.objects:
    if o.type=='MESH': o.hide_render=True
T6=[rainT[0],gulT[0],rainT[1],gulT[1]]
for o,(x,y) in zip(T6,((-4,0),(4.2,0),(-5,16),(5,16))): o.hide_render=False; o.location=(x,y,0)
cd.lens=30; co.location=(0,-11,2.2); co.rotation_euler=(pi/2+.09,0,0); sc.render.filepath=PRE.replace('.png','_trees.png'); bpy.ops.render.render(write_still=True)
