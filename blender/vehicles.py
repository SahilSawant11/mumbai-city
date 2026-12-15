# Generic, unbadged Mumbai street vehicles. blender -b --factory-startup -P vehicles.py -- out.glb preview.png
import bpy, math, sys
from mathutils import Vector as Ve, noise
OUT, PRE = sys.argv[sys.argv.index('--')+1:][:2]
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; pi=math.pi
WH=(1,1,1); GLASS=None
def lin(h): return tuple(((h>>s&255)/255)**2.2 for s in (16,8,0))
WHITE,BLACK,YEL,RED,GLASS0,TYRE,CHROME,LAMP,TAIL,CREAM,GREEN,TRIM=map(lin,(0xf2f2f2,0x1b1b20,0xf6bd1a,0xc22a2c,0x35506e,0x17171b,0xb9bcc4,0xfff0c8,0xe23420,0xf1e6cd,0x2c7a4b,0x26262c))
GLASS=lin(0x1c2833)
mat=bpy.data.materials.new('Paint'); mat.use_nodes=True
bs=next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED'); vc=mat.node_tree.nodes.new('ShaderNodeVertexColor'); vc.layer_name='Col'
mat.node_tree.links.new(vc.outputs[0],bs.inputs['Base Color']); bs.inputs['Roughness'].default_value=.35
parts=[]
def mesh(V,F,col,bev=0,seg=2,taper=None):
    me=bpy.data.meshes.new('m'); me.from_pydata(V,[],F); o=bpy.data.objects.new('m',me); sc.collection.objects.link(o)
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o
    if taper:
        for v in me.vertices: v.co=taper(v.co)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode='OBJECT')
    if bev:
        k=o.modifiers.new('b','BEVEL'); k.width=bev; k.segments=seg; k.limit_method='ANGLE'; k.angle_limit=.5; bpy.ops.object.modifier_apply(modifier='b')
    me=o.data; at=me.color_attributes.new('Col','FLOAT_COLOR','CORNER')
    for p in me.polygons:
        for li in p.loop_indices:
            c=me.vertices[me.loops[li].vertex_index].co; k=(col(p.center,p.normal) if callable(col) else col)
            b=(.82+.18*min(1,max(0,c.z/.8)))*(1+.07*noise.noise(Ve((c.x*3,c.y*2,c.z*7)))); b=1 if tuple(k) in (WH,GLASS) else b; at.data[li].color=(*[min(1,x*b) for x in k],1)
        p.use_smooth=True
    me.materials.append(mat); bpy.ops.object.shade_smooth_by_angle(angle=.6); parts.append(o); return o
def prism(prof,w,col,x=0,**k):
    """side profile [(y,z)] extruded across width w"""
    n=len(prof); V=[(x-w/2,y,z) for y,z in prof]+[(x+w/2,y,z) for y,z in prof]
    return mesh(V,[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],col,**k)
def box(c,s,col,bev=.02,**k):
    x,y,z=c;a,b,d=(q/2 for q in s); return prism([(y-b,z-d),(y+b,z-d),(y+b,z+d),(y-b,z+d)],s[0],col,x=x,bev=bev,**k)
def wheel(x,y,r,w=.19,hub=CHROME,steel=False):
    s=1 if x>0 else -1; n=24
    def ring(pr,c):
        V=[];F=[]
        for a,q in pr:
            for j in range(n): t=2*pi*j/n; V.append((x+s*a,y+math.cos(t)*q,r+math.sin(t)*q))
        for i in range(len(pr)-1):
            for j in range(n): F.append((i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j))
        mesh(V,F,c)
    ring([(-w/2,r*.5),(-w/2,r*.90),(-w*.38,r*.985),(-w*.1,r),(w*.1,r),(w*.38,r*.985),(w/2,r*.91),(w*.50,r*.70),(w*.44,r*.66)],TYRE)
    ring([(w*.44,r*.67),(w*.49,r*.665),(w*.47,r*.61),(w*.20,r*.58),(w*.14,.001)],lambda p,nn:hub if math.hypot(p.y-y,p.z-r)>r*.585 else TRIM)
    if steel: ring([(w*.30,r*.60),(w*.40,r*.42),(w*.34,r*.28),(w*.46,r*.20),(w*.46,.001)],hub); return
    for k in range(5):
        a=2*pi*k/5+.3; d=Ve((0,math.cos(a),math.sin(a))); t=Ve((0,-d.z,d.y)); C=Ve((x,y,r)); V=[]
        for q,h,dep in ((.10,.085,.44),(.63,.055,.40)):
            for u,z in ((-1,0),(1,0),(1,-.16),(-1,-.16)): V.append(C+d*r*q+t*r*h*2*u*.5*1.6+Ve((s*(w*dep+w*z),0,0)))
        mesh(V,[(0,1,5,4),(1,2,6,5),(3,0,4,7),(0,3,2,1),(4,5,6,7)],hub,bev=.004,seg=1)
    ring([(w*.40,r*.19),(w*.47,r*.16),(w*.48,.001)],hub)
def arch(y,r,z0,n=9): return [(y+math.cos(pi-pi*i/n)*-r*-1,z0+math.sin(pi*i/n)*r) for i in range(n+1)]
def done(name):
    bpy.ops.object.select_all(action='DESELECT')
    for o in parts: o.select_set(True)
    bpy.context.view_layer.objects.active=parts[0]; bpy.ops.object.join(); o=bpy.context.object; o.name=name; print(name,sum(len(p.vertices)-2 for p in o.data.polygons)); parts.clear(); return o
def cr(P,x):
    """smooth curve through (x,value) points"""
    if x<=P[0][0]: return P[0][1]
    for i in range(len(P)-1):
        (a,u),(b,v)=P[i],P[i+1]
        if x<=b:
            p0=P[i-1] if i else P[i]; p3=P[i+2] if i+2<len(P) else P[i+1]; t=(x-a)/(b-a); m0=(v-p0[1])/(b-p0[0])*(b-a); m1=(p3[1]-u)/(p3[0]-a)*(b-a)
            if abs(v-u)<1e-4: m0=m1=0
            return (2*t**3-3*t*t+1)*u+(t**3-2*t*t+t)*m0+(-2*t**3+3*t*t)*v+(t**3-t*t)*m1
    return P[-1][1]
def car(name,body,roof,L,W,hood,tail,cab,H,bpil,R=.31,wb=(.74,.76),doors=4,carrier=False,steel=False,clad=False,meter=False,belt=None):
    f,b=-L/2,L/2; wf,wr=f+wb[0],b-wb[1]; a0,a1,a2,a3=cab; low=.20 if not clad else .26
    ZB=[(f,hood-.17),(f+.10,hood-.07),(f+.35,hood-.015),(a0,hood+.03),((a0+a3)/2,(hood+tail)/2+.045),(a3,tail+.015),(b-.12,tail-.015),(b,tail-.10)]
    def zt(y):
        if y<=a0 or y>=a3: return None
        if y<a1: t=(y-a0)/(a1-a0); return cr(ZB,y)+(H-.035-cr(ZB,y))*(t*(1.10-.10*t))
        if y>a2: t=(a3-y)/(a3-a2); return cr(ZB,y)+(H-.045-cr(ZB,y))*(t*(1.14-.14*t))
        t=(y-a1)/(a2-a1); return H-.035+.035*4*t*(1-t)-.010*t
    Y={f,f+.02,f+.05,f+.10,f+.18,f+.30,b-.02,b-.05,b-.10,b-.2,b-.34,a0,a1,a2,a3,a0+.03,a3-.03,a1-.05,a1+.05,a2-.05,a2+.05}
    gaps=[a0+.10,bpil]+([min(a3-.16,wr-.16)] if doors==4 else [])
    for g in gaps: Y|={g-.007,g+.007}
    for q in (bpil-.045,bpil+.045): Y.add(q)
    for w in (wf,wr):
        for i in range(17): Y.add(w+(R+.065)*math.cos(pi*i/16))
        Y|={w-R-.09,w+R+.09}
    for i in range(34): Y.add(f+L*i/33)
    Y=sorted(Y); Y=[y for i,y in enumerate(Y) if i==0 or y-Y[i-1]>.004]; V=[];F=[];M=21;K=[]
    for y in Y:
        e=max(0,(abs(y)-(L/2-.42))/.42); w=W/2*(1-.17*e**2.6-.012*(y/(L/2))**2); z0=cr(ZB,y); t=zt(y); k=0 if t is None else max(0,min(1,(t-z0)/(H-z0))); 
        if t is None: t=z0+.02
        ar=0
        for q in (wf,wr):
            d=abs(y-q)
            if d<R+.07: ar=max(ar,R+math.sqrt(max(0,(R+.068)**2-d*d)))
        lo=low+.10*e**2; half=[(w*.90,lo),(w*.985,lo+.07),(w*1.0,.43),(w*1.004,.56),(w*(1.0),z0-.13),(w*.985,z0-.045),(w*.945,z0-.002),(w*(.905-.015*k),z0+.018+.0*k)]
        xt=w*(.905-.215*k); half+=[(xt,max(z0+.019,t-.055*k)),(xt*.93,max(z0+.0195,t-.018*k)),(0 ,t)]
        if ar>lo:
            half=[(max(x,w*.975) if z<ar else x,max(z,ar+(i*.006 if i<4 else 0))) for i,(x,z) in enumerate(half)]
        row=[(x,y,z) for x,z in half[:-1]]+[(0,y,t)]+[(-x,y,z) for x,z in reversed(half[:-1])]; V+=row; K.append(k)
    n=len(Y)
    for i in range(n-1):
        for j in range(M-1): F.append((i*M+j,i*M+j+1,(i+1)*M+j+1,(i+1)*M+j))
    F.append(tuple(range(M))); F.append(tuple((n-1)*M+j for j in range(M)))
    idx={}
    for q,fa in enumerate(F): idx[tuple(round(sum(V[v][c] for v in fa)/len(fa),4) for c in range(3))]=q
    def colr(p,nn):
        q=idx.get(tuple(round(c,4) for c in p),-1)
        if q<0 or q>=(n-1)*(M-1): return body
        i,j=divmod(q,M-1); y=(Y[i]+Y[i+1])/2; r=min(j,M-2-j)   # r: 0 sill .. 9 roof
        dark=r==0 or (clad and r<=1)
        if any(abs(y-g)<.0075 for g in gaps) and 1<=r<=6 and y<a3: return TRIM
        if r==7 and a0+.10<y<a3-.07 and min(K[i],K[i+1])>.10: return TRIM if abs(y-bpil)<.046 else GLASS
        if r in(8,9) and (a0<y<a1-.0 or a2<y<a3): return (GLASS if r==9 else roof)
        if r==6 and a0<y<a3: return TRIM
        if r>=8 and a1-.01<y<a2+.01: return roof
        if belt and r==3: return belt
        return TRIM if dark else body
    o=mesh(V,F,colr); bpy.context.view_layer.objects.active=o
    for q in (wf,wr): # dark wheel housings and floor
        for sx in (1,-1): box((sx*(W/2-.21),q,R+.17),(.30,2*R+.10,2*R-.20),TYRE,0)
    box((0,0,low+.06),(W*.84,L*.86,.10),TYRE,0)
    for sx in (1,-1):
        zl=hood-.185; hx=W*.365   # lamps: housing, lens, projector
        lens=lambda c,a,col:mesh([(c[0]+a[0]*math.cos(t)*k,c[1]-a[1]*d+.10*abs(math.cos(t)*k*a[0]/.16)**2*0+ (.06 if sx*math.cos(t)>0 else .0)*abs(math.cos(t))*k*(a[0]/.16)*(1 if c[1]<0 else -1),c[2]+a[2]*math.sin(t)*k) for k,d in ((1,0),(.82,.6),(.4,.95)) for t in [2*pi*u/16 for u in range(16)]],[(r*16+u,r*16+(u+1)%16,(r+1)*16+(u+1)%16,(r+1)*16+u) for r in range(2) for u in range(16)]+[tuple(32+u for u in range(16))],col)
        lens((sx*hx,f+.012,zl),(.165,.035,.085),CHROME); lens((sx*(hx+.010),f-.012,zl),(.125,.030,.062),LAMP); lens((sx*(hx-.03),f-.055,zl-.215),(.055,.02,.04),CREAM)
        lens((sx*W*.365,b-.012,tail-.20),(.12,-.030,.125),TAIL); lens((sx*W*.365,b+.012,tail-.275),(.085,-.030,.032),lin(0xf08a24))
        mx=sx*(W/2+.085); box((mx,a0+.26,hood+.125),(.17,.075,.115),TRIM if steel else body,.035,seg=3); box((mx,a0+.302,hood+.125),(.135,.006,.085),GLASS,0); box((sx*(W/2-.0),a0+.26,hood+.075),(.10,.04,.03),TRIM,.01)
        for g in gaps[1:]: box((sx*(W/2+.006),g-.13,(hood+tail)/2-.085),(.028,.145,.026),CHROME if steel else body,.010)
        for y in (wf,wr): wheel(sx*(W/2-.085),y,R,.19,CHROME,steel)
        if clad:
            for y in (wf,wr):
                V2=[];F2=[]
                for u in range(17):
                    t=pi*u/16
                    for rr,xx in ((R+.055,W/2-.02),(R+.055,W/2+.022),(R+.115,W/2+.018),(R+.115,W/2-.02)): V2.append((sx*xx,y+math.cos(t)*rr,R+math.sin(t)*rr))
                for u in range(16):
                    for q in range(4): F2.append((u*4+q,u*4+(q+1)%4,u*4+4+(q+1)%4,u*4+4+q))
                mesh(V2,F2,TRIM)
            box((sx*W*.30,(a1+a2)/2,H+.035),(.035,(a2-a1)*.82,.03),CHROME,.01)
    # grille, bumpers, plates, wipers
    box((0,f+.012,hood-.205),(W*.40,.045,.12),TRIM,.02)
    for i in range(4): box((0,f-.013,hood-.247+.028*i),(W*.385,.012,.010),CHROME,0)
    bc=CHROME if steel else (TRIM if clad else body)
    for y,sg in ((f+.02,-1),(b-.02,1)):
        V2=[];F2=[]
        hw=lambda d:W/2*(1-.17*(max(0,.42-d)/.42)**2.6)
        side=[(0,-.052),(W*.2,-.05),(W*.33,-.042),(hw(0)-.02,-.018),(hw(.03)+.012,.03),(hw(.09)+.016,.09),(hw(.18)+.014,.18),(hw(.27)+.004,.27)]
        for u in range(15):
            k=abs(u-7); xx=side[k][0]*(1 if u>7 else -1); yy=y+sg*(.02-side[k][1])-sg*.0
            for dy,dz in ((-.05,-.10),(.03,-.095),(.045,-.03),(.045,.045),(.02,.075),(-.05,.075)): q2=min(1,max(0,(k-3)/2)); V2.append((xx+(1 if u>7 else -1)*dy*q2*.5,yy+sg*dy*(1-q2),.40+dz))
        for u in range(14):
            for q in range(6): F2.append((u*6+q,u*6+(q+1)%6,u*6+6+(q+1)%6,u*6+6+q))
        F2+= [tuple(range(6)),tuple(84+q for q in range(6))]; mesh(V2,F2,bc)
        box((0,y+sg*.128,.42),(.46,.008,.11),YEL if steel else CREAM,0)
        for q in range(8): box((-.175+q*.05,y+sg*.134,.42),(.026,.004,.06),BLACK,0)
        box((0,y+sg*.045,.285),(W*.62,.05,.05),TRIM,.015)
    for x in (-.30,.18): mesh([(x-.02,a0+.02,hood+.062),(x+.40,a0+.10,hood+.115),(x+.40,a0+.085,hood+.125),(x-.02,a0+.0,hood+.075)],[(0,1,2,3)],BLACK)
    if carrier:
        z=H+.10; y0,y1=a1+.02,a2-.04
        for sx in (1,-1):
            box((sx*.50,(y0+y1)/2,z),(.028,y1-y0,.028),CHROME,.008); box((sx*.50,(y0+y1)/2,z+.09),(.022,y1-y0,.022),CHROME,.006)
            for q in range(4): box((sx*.50,y0+(y1-y0)*q/3,z+.01),(.022,.022,.20),CHROME,0)
        for q in range(8): box((0,y0+(y1-y0)*q/7,z),(1.0,.026,.020),CHROME,.005)
        for y in (y0,y1): box((0,y,z+.09),(1.0,.022,.022),CHROME,.006)
        for c,h,x,y in ((lin(0x7a3b34),.24,-.12,.14),(lin(0x2f5f7a),.18,.20,.36)): box((x,(y0+y1)/2-.2+y,z+.02+h/2),(.48,.34,h),c,.03)
    if meter: box((-W/2-.02,a0+.44,hood+.14),(.10,.14,.17),lin(0x9a2a22),.02)
    return done(name)
objs=[car('Car',WH,WH,3.72,1.62,.90,1.00,(-.98,-.36,1.36,1.80),1.50,.30,wb=(.70,.62)),
      car('Taxi',BLACK,YEL,3.95,1.54,.92,.93,(-.86,-.38,.92,1.36),1.47,.24,carrier=True,steel=True,meter=True),
      car('Sedan',WH,WH,4.35,1.70,.90,1.00,(-.92,-.22,.98,1.62),1.45,.36,R=.32,wb=(.84,.92)),
      car('Suv',WH,WH,4.15,1.78,1.06,1.14,(-.98,-.42,1.66,2.02),1.70,.36,R=.36,wb=(.80,.76),clad=True)]
# bus: rounded box, window bands with pillars, cream stripe
L,W,H=10.4,2.5,3.1; f,b=-L/2,L/2; wf,wr=f+2.0,b-2.6
prism([(f+.05,.35)]+arch(wf,.56,.35)+arch(wr,.56,.35)+[(b,.35),(b,H),(f+.16,H),(f,1.3)],W,lambda p,n:(CREAM if 1.18<p.z<1.36 or p.z>H-.03 else RED),bev=.12,seg=3)
for s in (1,-1):
    for i in range(8): box((s*(W/2),f+1.05+i*1.14,2.0),(.05,1.0,.95),GLASS,.05); box((s*(W/2+.02),f+1.05+i*1.14,2.12),(.03,1.0,.03),CHROME,0)
    box((s*W/2,0,1.27),(.03,L*.96,.16),CREAM,0)
    for y in (wf,wr): wheel(s*(W/2-.17),y,.48,.30,CREAM)
    box((s*.88,f-.02,.85),(.34,.10,.24),LAMP,.05); box((s*1.0,b+.01,.95),(.22,.06,.34),TAIL,.03); box((s*(W/2+.16),f+.15,2.2),(.10,.08,.42),TRIM,.03)
box((0,f+.05,2.0),(W*.88,.12,1.05),GLASS,.06); box((0,f+.10,2.78),(1.7,.12,.28),TRIM,.03); box((0,f+.03,2.78),(1.5,.02,.18),LAMP,0); box((0,b,2.1),(W*.8,.06,.8),GLASS,.05)
for y in (f-.03,b+.03): box((0,y,.46),(W*.96,.16,.22),TRIM,.05)
for y0 in (f+1.05,b-1.25):
    box((-(W/2+.012),y0,1.45),(.03,.92,2.25),TRIM,.02)
    for q in (-.225,.225): box((-(W/2+.028),y0+q,1.55),(.02,.39,1.85),GLASS,.02); box((-(W/2+.04),y0+q*.15,1.4),(.02,.03,.9),CHROME,0)
for s in (1,-1):
    box((s*(W/2+.01),0,.62),(.03,L*.93,.05),CREAM,0); box((s*W/2,-.6,2.72),(.04,2.6,.26),TRIM,.02); box((s*(W/2+.022),-.6,2.72),(.01,2.4,.16),LAMP,0)
    for i in range(14): box((s*(W/2+.005),f+.6+i*.7,.92),(.012,.018,.50),lin(0x8a1d20),0)
for y in (-2.6,1.4): box((0,y,H+.04),(1.1,1.0,.12),CREAM,.04)
for x in (-.45,.45): mesh([(x-.3,f-.02,1.52),(x+.25,f-.02,1.95),(x+.25,f-.02,1.98),(x-.3,f-.02,1.55)],[(0,1,2,3)],BLACK)
objs.append(done('Bus'))
# parked outside the Marine Drive hotels: a low two-door grand tourer and a long saloon, both generic
objs+=[car('Coupe',WH,WH,4.50,1.92,.80,.90,(-.62,.16,.62,1.86),1.27,.80,R=.36,wb=(.86,.86),doors=2),
       car('Lux',WH,WH,5.15,1.90,.95,1.03,(-1.02,-.22,1.14,2.04),1.48,.42,R=.37,wb=(.88,1.06))]
far=[]
for o,r in zip(list(objs),(.16,.14,.16,.14,.22,.14,.15)):
    bpy.ops.object.select_all(action='DESELECT'); q=o.copy(); q.data=o.data.copy(); q.name=o.name+'Far'; sc.collection.objects.link(q); q.select_set(True); bpy.context.view_layer.objects.active=q
    k=q.modifiers.new('d','DECIMATE'); k.ratio=r; bpy.ops.object.modifier_apply(modifier='d'); print(q.name,sum(len(p.vertices)-2 for p in q.data.polygons)); far.append(q)
bpy.ops.object.select_all(action='SELECT')
bpy.ops.export_scene.gltf(filepath=OUT,export_format='GLB',use_selection=True,export_vertex_color='MATERIAL',export_yup=True)
for o,(x,y) in zip(objs,((-3.6,0),(-1.2,-.4),(1.2,-.2),(3.6,0),(7.6,4.5))): o.location=(x,y,0)
sc.render.engine='BLENDER_EEVEE' if 'BLENDER_EEVEE' in [i.identifier for i in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items] else 'CYCLES'
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.35,.3,.45,1)
for e,r,c in ((3.5,(.8,.1,.6),(1,.85,.65)),(1.2,(1,0,3.8),(.7,.6,1))):
    l=bpy.data.lights.new('s','SUN'); l.energy=e; l.color=c; o=bpy.data.objects.new('s',l); o.rotation_euler=r; sc.collection.objects.link(o)
cd=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cd); sc.collection.objects.link(co); sc.camera=co; cd.lens=42
[setattr(q,'location',(-5+2.4*i,7.5,0)) for i,q in enumerate(far)]
co.location=(-6.2,-6.6,2.3); co.rotation_euler=(Ve((-.4,0,.6))-co.location).to_track_quat('-Z','Y').to_euler()
sc.render.resolution_x=1300; sc.render.resolution_y=650; sc.view_settings.view_transform='Standard'; sc.render.filepath=PRE; bpy.ops.render.render(write_still=True)

co.location=(9,-5.5,2.0); co.rotation_euler=(Ve((1.6,.9,.6))-co.location).to_track_quat('-Z','Y').to_euler(); objs[4].location=(-9,6,0)
for o in far: o.hide_render=True
for o in objs[:4]: o.rotation_euler[2]=pi*.85
sc.render.filepath=PRE.replace('.png','_b.png'); bpy.ops.render.render(write_still=True)
