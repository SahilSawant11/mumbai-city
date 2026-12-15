# Generic, unbadged Mumbai street vehicles. blender -b --factory-startup -P vehicles.py -- out.glb preview.png
import bpy, math, sys
from mathutils import Vector as Ve, noise
OUT, PRE = sys.argv[sys.argv.index('--')+1:][:2]
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; pi=math.pi
def lin(h): return tuple(((h>>s&255)/255)**2.2 for s in (16,8,0))
WHITE,BLACK,YEL,RED,GLASS,TYRE,CHROME,LAMP,TAIL,CREAM,GREEN,TRIM=map(lin,(0xf2f2f2,0x1b1b20,0xf6bd1a,0xc22a2c,0x35506e,0x17171b,0xb9bcc4,0xfff0c8,0xe23420,0xf1e6cd,0x2c7a4b,0x26262c))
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
            b=(.82+.18*min(1,max(0,c.z/.8)))*(1+.07*noise.noise(Ve((c.x*3,c.y*2,c.z*7)))); at.data[li].color=(*[min(1,x*b) for x in k],1)
        p.use_smooth=True
    me.materials.append(mat); bpy.ops.object.shade_smooth_by_angle(angle=.6); parts.append(o); return o
def prism(prof,w,col,x=0,**k):
    """side profile [(y,z)] extruded across width w"""
    n=len(prof); V=[(x-w/2,y,z) for y,z in prof]+[(x+w/2,y,z) for y,z in prof]
    return mesh(V,[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],col,**k)
def box(c,s,col,bev=.02,**k):
    x,y,z=c;a,b,d=(q/2 for q in s); return prism([(y-b,z-d),(y+b,z-d),(y+b,z+d),(y-b,z+d)],s[0],col,x=x,bev=bev,**k)
def wheel(x,y,r,w=.19,hub=CHROME):
    s=1 if x>0 else -1; pr=[(-w/2,r*.55),(-w/2,r*.93),(-w*.3,r),(w*.3,r),(w/2,r*.93),(w/2,r*.64),(w*.36,r*.60),(w*.30,r*.2),(w*.42,r*.14),(w*.42,0.001)]; n=20; V=[];F=[]
    for a,q in pr:
        for j in range(n): t=2*pi*j/n; V.append((x+s*a,y+math.cos(t)*q,r+math.sin(t)*q))
    for i in range(len(pr)-1):
        for j in range(n): F.append((i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j))
    def c(p,nn):
        d=math.hypot(p.y-y,p.z-r)
        if d>r*.61: return TYRE
        return TRIM if (r*.25<d<r*.52 and math.cos(math.atan2(p.z-r,p.y-y)*5)<-.2) else hub
    mesh(V,F,c)
def arch(y,r,z0,n=9): return [(y+math.cos(pi-pi*i/n)*-r*-1,z0+math.sin(pi*i/n)*r) for i in range(n+1)]
def done(name):
    bpy.ops.object.select_all(action='DESELECT')
    for o in parts: o.select_set(True)
    bpy.context.view_layer.objects.active=parts[0]; bpy.ops.object.join(); o=bpy.context.object; o.name=name; print(name,sum(len(p.vertices)-2 for p in o.data.polygons)); parts.clear(); return o
def car(name,body,roof,L,W,hood,tail,cab,H,round_=.07,carrier=False):
    f,b=-L/2,L/2; wf,wr=f+.78,b-.80; R=.31; z0=.24
    low=[(f+.03,z0)]+arch(wf,R+.07,z0)+arch(wr,R+.07,z0)+[(b-.03,z0),(b,.5),(b-.03,tail),(cab[3]+.02,tail+.05),(cab[0]-.05,hood+.05),(f+.16,hood-.04),(f,hood-.2)]
    sh=lambda v:Ve((v.x*(1-.10*max(0,(abs(v.y)-L*.28)/(L*.22))**2-.07*max(0,v.z-.55)/.4),v.y,v.z))
    prism(low,W,body,bev=round_,seg=3,taper=sh)
    zb=min(hood,tail)+.0; a0,a1,a2,a3=cab; T=lambda v:Ve((v.x*(1-.20*max(0,v.z-zb)/(H-zb)),v.y,v.z))
    prism([(a0,zb),(a3,zb),(a2,H-.06),(a1,H-.06)],W*.90,GLASS,bev=.03,taper=T)
    prism([(a1-.06,H-.085),(a2+.06,H-.085),(a2-.04,H),(a1+.06,H)],W*.755,roof,bev=.035,seg=3)
    for s in (1,-1):
        for (ya,yb) in ((a0,a1),(a3,a2),((a0+a3)/2,(a1+a2)/2+.02)):
            V=[];wd=.045
            for (y,z) in ((ya,zb),(yb,H-.06)):
                xx=s*(W*.45*(1-.20*(z-zb)/(H-zb))+.008)
                V+=[(xx,y-wd,z),(xx,y+wd,z),(xx-s*.05,y+wd,z),(xx-s*.05,y-wd,z)]
            mesh(V,[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],roof if ya!=(a0+a3)/2 else TRIM)
        x=s*(W/2-.10); box((x*.92,f+.045,hood-.17),(.27,.10,.15),LAMP,.04); box((x*.93,b-.045,tail-.17),(.24,.08,.15),TAIL,.03)
        for y in ((a0+a3)/2+.04,a0+.12): box((s*W*.497,y,.64),(.004,.014,.62),TRIM,0)
        for y in ((a0+a3)/2-.14,a3-.40): box((s*W*.492,y,hood-.10),(.03,.15,.03),CHROME,.01)
        box((s*(W/2+.07),a0+.20,hood+.12),(.15,.08,.11),body if not callable(body) else TRIM,.03)
        for y in (wf,wr): wheel(s*(W/2-.10),y,R)
        box((s*W*.495,0,.50),(.02,L*.52,.035),CHROME,.008)
    for y,s in ((f-.02,1),(b+.02,-1)): box((0,y,.37),(W*.93,.13,.13),CHROME,.045,seg=3)
    box((0,f+.01,hood-.20),(W*.52,.05,.15),TRIM,.02)
    for i in range(4): box((0,f-.02,hood-.255+.035*i),(W*.5,.02,.012),CHROME,0)
    box((0,f-.09,.37),(.42,.01,.10),CREAM,0); box((0,b+.09,.37),(.42,.01,.10),CREAM,0)
    if carrier:
        for s in (1,-1): box((s*.46,(a1+a2)/2,H+.10),(.03,a2-a1,.03),CHROME,.008)
        for i in range(7): box((0,a1+(a2-a1)*i/6,H+.08),(.94,.03,.025),CHROME,.006)
    return done(name)
objs=[car('Car',WHITE,WHITE,3.85,1.62,.86,.98,(-.88,-.28,1.05,1.72),1.46,.10),
      car('Taxi',BLACK,YEL,3.95,1.50,.90,.90,(-.72,-.36,.72,1.12),1.46,.085,True)]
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
objs.append(done('Bus'))
# auto-rickshaw: black tub, yellow canopy
prism([(-1.18,.42),(-.62,.30),(1.10,.30),(1.16,.95),(.50,.98),(.42,.52),(-.40,.50),(-.86,1.02),(-1.10,.92)],1.22,BLACK,bev=.07,seg=3,taper=lambda v:Ve((v.x*(1-.42*max(0,(-v.y-.45)/.73)),v.y,v.z)))
prism([(-.80,1.60),(-.52,1.74),(.95,1.74),(1.16,1.55),(1.18,.95),(1.06,.95),(1.02,1.50),(.88,1.62),(-.72,1.55)],1.26,YEL,bev=.04,seg=3)
prism([(-.90,1.02),(-.86,1.02),(-.74,1.56),(-.78,1.56)],.92,GLASS,bev=.01)
box((0,.72,.72),(1.0,.42,.16),lin(0x4a3434),.05); box((0,.95,1.05),(1.0,.12,.5),lin(0x4a3434),.04)
for s in (1,-1):
    for y0,y1 in ((-.86,-.74),(.42,.42)): mesh([(s*.52,y0-.02,.95),(s*.52,y0+.02,.95),(s*.60,y1+.02,1.6),(s*.60,y1-.02,1.6),(s*.48,y0,.95),(s*.56,y1,1.6)],[(0,1,2,3),(1,4,5,2),(4,0,3,5)],BLACK)
    wheel(s*.52,.78,.22,.12); box((s*.45,1.17,.68),(.14,.04,.12),TAIL,.02); box((s*.55,-.80,1.16),(.12,.04,.09),TRIM,.02)
wheel(.03,-.98,.22,.12); box((0,-1.14,.78),(.18,.10,.18),LAMP,.05); box((0,-.98,.46),(.22,.5,.06),YEL,.03)
objs.append(done('Auto'))
bpy.ops.object.select_all(action='SELECT')
bpy.ops.export_scene.gltf(filepath=OUT,export_format='GLB',use_selection=True,export_vertex_color='MATERIAL',export_yup=True)
for o,(x,y) in zip(objs,((-2.3,0),(0,0),(5.2,3.2),(2.2,-.3))): o.location=(x,y,0)
sc.render.engine='BLENDER_EEVEE' if 'BLENDER_EEVEE' in [i.identifier for i in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items] else 'CYCLES'
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.35,.3,.45,1)
for e,r,c in ((3.5,(.8,.1,.6),(1,.85,.65)),(1.2,(1,0,3.8),(.7,.6,1))):
    l=bpy.data.lights.new('s','SUN'); l.energy=e; l.color=c; o=bpy.data.objects.new('s',l); o.rotation_euler=r; sc.collection.objects.link(o)
cd=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cd); sc.collection.objects.link(co); sc.camera=co; cd.lens=42
co.location=(-6.5,-10,3.6); co.rotation_euler=(Ve((1.0,.4,.8))-co.location).to_track_quat('-Z','Y').to_euler()
sc.render.resolution_x=1300; sc.render.resolution_y=650; sc.view_settings.view_transform='Standard'; sc.render.filepath=PRE; bpy.ops.render.render(write_still=True)
