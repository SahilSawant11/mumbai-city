# blender -b --factory-startup -P blender/real_cars.py -- <folder with the Objaverse .glb files> [names...]
# Turns downloaded vehicles into game ones: real size, nose towards +z, one baked texture set each, near and far versions.
#   assets/real/veh/<name>_d.jpg colour (paint areas are light grey, tinted in the game), <name>_m.jpg R roughness, G glass, B paint
#   assets/real/veh/vehicles.glb the shapes
import bpy,sys,math,os,numpy as np
from mathutils import Vector,Matrix
A=sys.argv[sys.argv.index('--')+1:];SRC=A[0];ONLY=A[1:];OUT=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'assets/real/veh/')
INT=['carpet','lether','sedacky','kuze','perfored','wood','radio','centralni','klimat','speaker','plastic_mat_red','INTERIOR','seat','Zemin','Black_Specularless']
# name: file, forward in the file, length in metres, hidden materials, glass, paint (material names), fixed colours, near triangles
V={'Taxi':('a84ef712',(1,0),4.31,[],['blinn2'],'green',{},12000),
 'Car':('b40695a1',(-1,0),3.10,INT,['Transparent_Glass'],['carpaint'],{},14000),
 'Coupe':('87208c27',(0,-1),4.60,['Black_Specularless'],['Windows'],['Clearcoat'],{'Tires':(.03,.03,.03)},13000),
 'Lux':('e2678da9',(-1,0),4.75,['INTERIOR'],['UCB_GLASS_CLEAN'],['Bodycolor'],{},14000),
 'Sedan':('90006f59',(0,-1),4.48,[],['Glass'],'blue',{},14000),
 'Suv':('5c0007c0',(-1,-1),3.45,['Zemin'],['Material_326'],['S_Boya'],{},16000),
 'Bus':('14fe03d7',(1,0),10.9,['seat','wood'],['glass'],[],{'standard1':(.05,.05,.05),'standard':(.50,.018,.012),'standard21':(.50,.018,.012),'standard2':(.80,.62,.36),'black':(.02,.02,.02)},20000),
 'Scooter':('91b031e0',(0,1),1.78,[],[],['BODY_MAIN'],{'BODY_SEC':(.45,.45,.44),'LEATHER_A':(.025,.022,.02),'RUBBER_B':(.3,.3,.3)},9000),
 'Bike':('36d04d99',(0,1),2.0,[],['glass'],[],{},9000)}
# SET=props: street things, written to assets/real/prop the same way. DROP: parts of a file to leave out; FARN: triangles of the far version
DROP=lambda n,lo,hi:'Icosphere' in n;FARN={'Scooter':900,'Bike':900};GLB='vehicles.glb'
if os.environ.get('SET')=='props':
    OUT=OUT.replace('/veh/','/prop/');GLB='props.glb';FARN={'Cart':1500,'Bench':300,'Crow':220,'Pigeon':260}
    V={'Cart':('c2106d6c',(0,-1),2.25,[],[],[],{},13000),'Bench':('01a5b644',(0,-1),.70,[],[],[],{},4800),'Crow':('d5a9b0df',(0,-1),.44,[],[],[],{},1500),'Pigeon':('4383b3f8',(0,-1),.33,[],[],[],{},1500)}
    DROP=lambda n,lo,hi:any(k in n for k in('Icosphere','environemnt','vendor','bulbWire','banner')) or n.endswith('plate_0') and (lo[1]<-392 or hi[1]>392 or lo[0]<-330 or hi[0]>310 or hi[2]<60)
S=bpy.context.scene
def bake(o,mats,fn,name,size,flt=False):
    im=bpy.data.images.new(name,size,size,alpha=False,float_buffer=True);im.colorspace_settings.name='Non-Color'
    for m in mats:
        nt=m.node_tree;out=next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL' and n.is_active_output);em=nt.nodes.new('ShaderNodeEmission');s=fn(m,nt)
        if isinstance(s,tuple):em.inputs[0].default_value=(*s,1)
        else:nt.links.new(s,em.inputs[0])
        nt.links.new(em.outputs[0],out.inputs[0]);t=nt.nodes.new('ShaderNodeTexImage');t.image=im;
        for n in nt.nodes:n.select=False
        t.select=True;nt.nodes.active=t
    bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
    assert bpy.ops.object.bake(type='EMIT',margin=6)=={'FINISHED'};a=np.empty(size*size*4,'f4');im.update();im.pixels.foreach_get(a);return a.reshape(size,size,4)[...,:3].copy()
def save(a,name):
    h,w,_=a.shape;im=bpy.data.images.new(name,w,h,alpha=False);im.colorspace_settings.name='Non-Color';b=np.ones((h,w,4),'f4');b[...,:3]=np.clip(a,0,1);im.pixels.foreach_set(b.ravel());im.update();im.filepath_raw=OUT+name+'.jpg';im.file_format='JPEG';S.render.image_settings.quality=90;im.save()
srgb=lambda c:np.where(c<=.0031308,c*12.92,1.055*np.clip(c,1e-8,None)**(1/2.4)-.055)
KEEP=[]
def run(name):
    f,fw,LEN,hide,glass,paint,fix,ntri=V[name];old=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=f'{SRC}/{f}.glb');new=[o for o in bpy.data.objects if o not in old];bpy.context.view_layer.update()
    if name=='Bus':
        # the route band on the side (stored upside down in the file), and grey wheels instead of blue
        mi={t.image for o in new if o.type=='MESH' for m in o.data.materials if m and m.node_tree for t in m.node_tree.nodes if t.type=='TEX_IMAGE' and t.image}
        for im in mi:
            W,H=im.size;px=np.empty(W*H*4,'f4');im.pixels.foreach_get(px);px=px.reshape(H,W,4)
            if (W,H)==(1024,128):
                w=bpy.data.images.load(os.path.join(os.path.dirname(os.path.abspath(__file__)),'src/best.png'));w.scale(W,50);q=np.empty(W*50*4,'f4');w.pixels.foreach_get(q);px[:]=(.91,.85,.70,1);px[58:108]=q.reshape(50,W,4)[::-1];print('BAND')
            else:
                k=px[...,2]>px[...,0]*1.35;px[k,:3]=(px[k,:3].mean(1)*.95)[:,None]
            im.pixels.foreach_set(px.ravel());im.update();im.pack()
    bb=lambda o:[o.matrix_world@Vector(c) for c in o.bound_box];ms=[]
    for o in new:
        if o.type=='MESH' and len(o.data.polygons):
            P=bb(o);lo=[min(p[k] for p in P) for k in range(3)];hi=[max(p[k] for p in P) for k in range(3)]
            if not DROP(o.name,lo,hi):ms.append(o)
    for o in ms:
        w=o.matrix_world.copy();o.parent=None;o.data=o.data.copy();o.data.transform(w);o.matrix_world=Matrix();o.modifiers.clear()
        if w.determinant()<0:o.data.flip_normals()
        while len(o.data.uv_layers)>1:o.data.uv_layers.remove(o.data.uv_layers[-1])
        if o.data.uv_layers:o.data.uv_layers[0].name='src'
    bpy.ops.object.select_all(action='DESELECT')
    for o in ms:o.select_set(True)
    bpy.context.view_layer.objects.active=ms[0];bpy.ops.object.join();o=bpy.context.object;me=o.data
    for q in new:
        try:
            if q is not o and q.name in bpy.data.objects:bpy.data.objects.remove(q)
        except ReferenceError:pass
    bad={i for i,m in enumerate(me.materials) if m and any(h.lower() in m.name.lower() for h in hide)}
    if bad:
        import bmesh;bm=bmesh.new();bm.from_mesh(me);bmesh.ops.delete(bm,geom=[p for p in bm.faces if p.material_index in bad],context='FACES');bm.to_mesh(me);bm.free()
    a=math.atan2(-1,0)-math.atan2(fw[1],fw[0]);me.transform(Matrix.Rotation(a,4,'Z'));P=np.empty(len(me.vertices)*3,'f4');me.vertices.foreach_get('co',P);P=P.reshape(-1,3);lo,hi=P.min(0),P.max(0);k=LEN/(hi[1]-lo[1])
    me.transform(Matrix.Scale(k,4)@Matrix.Translation((-(lo[0]+hi[0])/2,-(lo[1]+hi[1])/2,-lo[2])));print('DIM',name,[round(float(x*k),2) for x in hi-lo],'tris',sum(len(p.vertices)-2 for p in me.polygons))
    import bmesh;bm=bmesh.new();bm.from_mesh(me);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.0006);bm.to_mesh(me);bm.free()
    mats=[]
    for i,m in enumerate(me.materials):
        if not m:m=bpy.data.materials.new('x')
        m=m.copy();m.use_nodes=True;me.materials[i]=m;mats.append(m)
    nt0=sum(len(p.vertices)-2 for p in me.polygons)
    if nt0>60000:
        d=o.modifiers.new('d','DECIMATE');d.ratio=45000/nt0;bpy.ops.object.modifier_apply(modifier='d')
    uv=me.uv_layers.new(name='bake');me.uv_layers.active=uv;bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=1.15,island_margin=.002,area_weight=.3);bpy.ops.object.mode_set(mode='OBJECT')
    uv.active_render=False
    if 'src' in me.uv_layers:me.uv_layers['src'].active_render=True
    nm=lambda m:m.name.rsplit('.',1)[0] if m.name[-3:].isdigit() else m.name
    bs=lambda m:next((n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
    def inp(k,dflt):
        def f(m,nt):
            b=bs(m)
            if k=='Base Color' and nm(m) in fix:return fix[nm(m)]
            if not b:return dflt
            i=b.inputs[k]
            if i.is_linked:return i.links[0].from_socket
            v=i.default_value;return tuple(v)[:3] if hasattr(v,'__len__') else (v,)*3
        return f
    SZ=1024;C=bake(o,mats,inp('Base Color',(.5,)*3),'c',SZ);Ro=bake(o,mats,inp('Roughness',(.6,)*3),'r',SZ);isin=lambda L:lambda m,nt:((1.,)*3 if any(nm(m)==q for q in L) else (0.,)*3)
    G=bake(o,mats,isin(glass),'g',SZ)[...,0]
    if isinstance(paint,list):Pm=bake(o,mats,isin(paint),'p',SZ)[...,0]
    else:
        r,g,b=C[...,0],C[...,1],C[...,2];Pm=((g>r*1.5)&(g>b*1.5)&(g>.012) if paint=='green' else (b>r*1.25)&(b>.02)&(b>g*1.05)).astype('f4')*(G<.5)
    if not isinstance(paint,list):   # colour-keyed paint: take the weak edges too, then let each texel follow its neighbours so no flecks are left
        if paint=='blue':Pm=((b>r*1.1)&(b>.008)&(b>g*.98)).astype('f4')*(G<.5)
        def box(A,k):
            I=np.pad(A,((k+1,k),(k+1,k)),mode='edge').cumsum(0).cumsum(1);w=2*k+1;return (I[w:,w:]-I[:-w,w:]-I[w:,:-w]+I[:-w,:-w])/w/w
        for k in(4,3,2):Pm=((box(Pm,k)>.34)&(G<.5)).astype('f4')
        t=Pm>.5;wt=box(Pm,6)+1e-4
        for j in range(3):C[...,j]=np.where(t,box(C[...,j]*Pm,6)/wt,C[...,j])
    if name in('Taxi','Amb'):
        def pos(m,nt):
            g=nt.nodes.new('ShaderNodeNewGeometry');return g.outputs['Position']
        Z=bake(o,mats,pos,'z',SZ)
        if name=='Taxi':
            t=Pm>.5;top=t&(Z[...,2]>1.40);C[t]=(.012,.012,.013);C[top]=(.78,.35,.004);Ro[t]=.16;Pm[:]=0
    t=Pm>.5
    if t.any():
        L=C[t]@np.array([.3,.6,.1]);med=np.median(L);C[t]=(np.clip(.80*(L/max(med,1e-4))**.5,.25,.95))[:,None];Ro[t]=np.minimum(Ro[t],.22)
    gl=G>.5;C[gl]=(.018,.022,.024);Ro[gl]=.05
    save(srgb(C),name+'_d');save(np.stack([Ro[...,0],G,Pm],-1),name+'_m')
    if 'src' in me.uv_layers:me.uv_layers.remove(me.uv_layers['src'])
    me.materials.clear();me.materials.append(bpy.data.materials.get('one') or bpy.data.materials.new('one'));n=sum(len(p.vertices)-2 for p in me.polygons)
    for suf,t in(('',ntri),('Far',FARN.get(name,1900))):
        q=o.copy();q.data=me.copy();S.collection.objects.link(q);q.name=name+suf;bpy.ops.object.select_all(action='DESELECT');q.select_set(True);bpy.context.view_layer.objects.active=q
        try:bpy.ops.mesh.customdata_custom_splitnormals_clear()
        except Exception:pass
        if suf:   # drop the small loose bits, then join the rest so it can be simplified
            bm=bmesh.new();bm.from_mesh(q.data);seen=set()
            for f0 in list(bm.faces):
                if f0 in seen:continue
                st=[f0];isl=[];seen.add(f0)
                while st:
                    g=st.pop();isl.append(g)
                    for e in g.edges:
                        for h in e.link_faces:
                            if h not in seen:seen.add(h);st.append(h)
                vs=[v.co for g in isl for v in g.verts];dg=max(max(v[k] for v in vs)-min(v[k] for v in vs) for k in range(3))
                if dg<LEN*.035:
                    for g in isl:g.tag=True
            bmesh.ops.delete(bm,geom=[g for g in bm.faces if g.tag],context='FACES');bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=LEN*.004);bm.to_mesh(q.data);bm.free()
        for _ in range(4):
            c=sum(len(p.vertices)-2 for p in q.data.polygons)
            if c<=t*1.08:break
            d=q.modifiers.new('d','DECIMATE');d.ratio=t/c;bpy.ops.object.modifier_apply(modifier='d')
        bpy.ops.object.shade_smooth_by_angle(angle=.7);q.data.validate();q.data.name=name+suf;KEEP.append(q);print('OUT',q.name,sum(len(p.vertices)-2 for p in q.data.polygons))
    bpy.data.objects.remove(o)
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;S.render.engine='CYCLES';S.cycles.samples=1;S.cycles.use_denoising=False
for n in ONLY or V:run(n)
bpy.ops.object.select_all(action='DESELECT')
for q in KEEP:q.select_set(True)
bpy.ops.export_scene.gltf(filepath=OUT+GLB,export_format='GLB',use_selection=True,export_materials='NONE',export_animations=False,export_yup=True)
# proof sheet of the near versions, as baked
for i,q in enumerate([q for q in KEEP if not q.name.endswith('Far')]):
    m=bpy.data.materials.new(q.name);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];t=m.node_tree.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(OUT+q.name+'_d.jpg');t.image.colorspace_settings.name='sRGB';m.node_tree.links.new(t.outputs[0],b.inputs[0]);b.inputs['Roughness'].default_value=.25;q.data.materials.clear();q.data.materials.append(m);q.location=((i%4)*5.2,(i//4)*-5.6,0);q.rotation_euler=(0,0,.75 if i%2 else 3.5)
    if q.name=='Bus':q.location=(8,6.5,0);q.rotation_euler=(0,0,1.2)
bpy.ops.mesh.primitive_plane_add(size=200);cam=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',cam);S.collection.objects.link(co);S.camera=co;cam.lens=42;co.location=(8,-27,11);co.rotation_euler=(Vector((8,-3.4,0))-co.location).to_track_quat('-Z','Y').to_euler()
w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.75,.85,1,1);l=bpy.data.lights.new('s','SUN');l.energy=3.5;lo=bpy.data.objects.new('s',l);lo.rotation_euler=(.8,.2,-.5);S.collection.objects.link(lo)
S.render.engine='BLENDER_EEVEE';S.render.resolution_x=1700;S.render.resolution_y=1000;S.render.filepath='/private/tmp/claude-501/s/163506411195/scratchpad/proof.png';bpy.ops.render.render(write_still=True)
