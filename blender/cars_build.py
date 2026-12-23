# The three showroom cars, from free models by vinish.dev (CC BY 4.0, credited in the game's credits): original designs with no
# real makes, badges or logos. X1 (key Vayu) is their Rear-Engine Sports Coupe, X2 (Shahi) their Luxury Limousine, X3 (Sahyadri) their
# Boxy Off-Roader. Each comes with a full cabin (seats, dash, screens, steering wheel) for the inside view.
#   blender -b --factory-startup -P blender/cars_build.py -- <folder with the three .glb> <out folder> [preview]
#   downloads: https://models.vinish.dev/realistic-cars/{rear-engine-sports-coupe,luxury-limousine,boxy-off-roader}.glb
# What it does to each: turns it so the nose is +z (three.js) with the driver on the right (Indian cars), scales it to the car's
# length in real_lux.js, drops the parts under the floor no one sees, cuts it down for phones, and gives every face a cell of the
# cars' 16-colour palette (paint, glass, chrome, ...) as its UV, so the game draws it with the same paint-and-glass shader as all
# the other cars: traffic colours, dents and scrapes still work.
# Out: cars.glb with, per car, <Car>_hi (body and cabin, no wheels), <Car>_mid (body only, lighter, for traffic), <Car>_wheel
# (one wheel, centred, outer face to +x), <Car>_steer (the steering wheel, about its own z), empties <Car>_eye (the driver's eyes)
# and <Car>_wf, <Car>_wr (front and rear left wheel centres); and Cockpit (Shahi's cabin alone, for the traffic cars' inside view).
import bpy,bmesh,sys,os,math,numpy as np
from mathutils import Vector,Matrix
A=sys.argv[sys.argv.index('--')+1:];SRC,OUT=A[0],A[1];PREV='preview' in A[2:];os.makedirs(OUT,exist_ok=True)
CARS={'Vayu':('rear-engine-sports-coupe',4.52),'Shahi':('luxury-limousine',5.60),'Sahyadri':('boxy-off-roader',4.62)}
# palette cells (real_lux.js): 0 paint 1 glass 2 chrome 3 trim 4 tyre 5 lamp 6 tail 7 amber 8 grille (near black) 9 gloss black
# 10 rim (grey metal) 11 gold 12 leather 13 dash 14 gauge 15 cloth
CELL={'Paint_Maroon':9,'Paint_Grey':3,'Glass':1,'Frit':8,'Chrome':2,'Mirror':2,'Lamp_Chrome':2,'Mesh_Chrome':2,'Projector':2,
  'Alu':10,'Alloy':10,'Satin':10,'Steel':10,'Disc':10,'Bolt':10,'Pedal':10,'Plate_Back':10,'Exhaust':10,'Plate':10,
  'Alloy_Dark':9,'Alloy_Black':9,'Alloy_Gun':9,'Cast':9,'Disc_Hat':9,'Cap':9,'Caliper_Grey':9,'Piano':9,
  'Tyre':4,'Tread_Sport':4,'Tread_Car':4,'Tread_AT':4,'Sidewall':4,'Tyre_Block':4,'Rubber':4,'Pad':4,
  'Lens':5,'LED':5,'Lens_Dim':5,'Lens_Red':6,'LED_Red':6,'Lamp_RedDark':6,'Reflector':6,'Belt_Red':6,'Caliper_Red':6,
  'Lamp_Amber':7,'Caliper_Yellow':7,'Plastic':3,'Trim':13,
  'Skin':12,'Skin_Tan':12,'Seat':12,'Seat_Tan':12,'Seat_Insert_Tan':12,'Seat_Cream':12,'Seat_Insert_Cream':12,'Trim_Tan':12,'Wood':11,
  'Carpet':15,'Headliner':15,'Headliner_Dark':15,'Screens':14,'Speaker':13,'Belt':13,'Screen_Edge':13}
DROP={'Chassis','Spring','Damper'}          # under the floor
CABIN={11,12,13,14,15}                       # cells that make the inside; the mid model goes without them
def cell(n):
    n=n.split('.')[0]
    if n in CELL:return CELL[n]
    return 0 if n.startswith('Paint') else 8
def ctx(o):
    bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
def apply_all(o):o.data=o.data.copy() if o.data.users>1 else o.data;ctx(o);bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
def tris(o):return sum(len(p.vertices)-2 for p in o.data.polygons)
def cells_of(o):
    # the material of each face becomes its palette cell, kept as an integer face attribute so joining and decimating keep it
    me=o.data;cl=[cell(me.materials[p.material_index].name) if me.materials else 8 for p in me.polygons]
    nm=[me.materials[p.material_index].name.split('.')[0] in DROP if me.materials else False for p in me.polygons]
    a=me.attributes.new('cell','INT','FACE');a.data.foreach_set('value',[-1 if d else c for c,d in zip(cl,nm)])
def drop_faces(o,keep):
    bm=bmesh.new();bm.from_mesh(o.data);a=bm.faces.layers.int.get('cell')
    bmesh.ops.delete(bm,geom=[f for f in bm.faces if not keep(f[a],f)],context='FACES');bm.to_mesh(o.data);bm.free()
def decimate(o,target):
    if tris(o)<=target:return
    ctx(o);m=o.modifiers.new('d','DECIMATE');m.ratio=target/tris(o);m.use_collapse_triangulate=True;bpy.ops.object.modifier_apply(modifier='d')
def smooth(o,deg=32):
    # fresh normals after cutting: the model's own custom normals don't survive the decimation, and stale ones ripple the paint
    ctx(o)
    try:bpy.ops.mesh.customdata_custom_splitnormals_clear()
    except Exception:pass
    if hasattr(bpy.ops.object,'shade_smooth_by_angle'):bpy.ops.object.shade_smooth_by_angle(angle=math.radians(deg))
    else:bpy.ops.object.shade_smooth()
def split_decimate(o,outer,inner):
    # the outside keeps most of the detail (the paint is what you look at); the cabin, seen only from the driver's seat, less
    c=dup(o,o.name+'_cab');drop_faces(c,lambda v,f:v in CABIN);drop_faces(o,lambda v,f:v not in CABIN)
    decimate(o,outer);decimate(c,inner);return join([o,c],o.name)
def palette_uv(o):
    me=o.data
    while me.uv_layers:me.uv_layers.remove(me.uv_layers[0])
    uv=me.uv_layers.new(name='UVMap');cl=[0]*len(me.polygons);me.attributes['cell'].data.foreach_get('value',cl)
    for p in me.polygons:
        u=(max(cl[p.index],0)+.5)/16
        for li in p.loop_indices:uv.data[li].uv=(u,.5)
    me.materials.clear();me.attributes.remove(me.attributes['cell'])
def dup(o,name):
    c=o.copy();c.data=o.data.copy();c.name=name;bpy.context.collection.objects.link(c);return c
def join(objs,name):
    bpy.ops.object.select_all(action='DESELECT')
    for x in objs:x.select_set(True)
    bpy.context.view_layer.objects.active=objs[0];bpy.ops.object.join();objs[0].name=name;return objs[0]
def ctr(o):
    # the middle of its bounding box, from the vertices (the object's cached box goes stale after mesh transforms)
    P=np.array([v.co[:] for v in o.data.vertices]);return o.matrix_world@Vector(((P.min(0)+P.max(0))/2).tolist())
def build(k,fn,L):
    old=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=f'{SRC}/{fn}.glb');new=[o for o in bpy.data.objects if o not in old]
    ms=[o for o in new if o.type=='MESH']
    # flatten the hierarchy: every mesh straight in the world, transforms applied
    for o in ms:mw=o.matrix_world.copy();o.parent=None;o.matrix_world=mw
    for o in new:
        if o.type!='MESH':bpy.data.objects.remove(o)
    for o in ms:apply_all(o)
    by={o.name.split('.')[0]:o for o in ms}
    def xf(M,flip=False):
        for o in ms:
            o.data.transform(M)
            if flip:o.data.flip_normals()
            o.data.update()
    fl,rl=ctr(by['Wheel_FL']),ctr(by['Wheel_RL'])
    # turn: nose to Blender -y (three.js +z)
    fwd=(fl-rl).normalized();xf(Matrix.Rotation(math.atan2(fwd.x,-fwd.y),4,'Z'))
    MX=Matrix.Scale(-1,4,(1,0,0))
    # the wheel named front-left onto +x (three.js x is the car's left)
    if ctr(by['Wheel_FL']).x<0:xf(MX,True)
    lhd=ctr(by['Steering_Wheel']).x>0
    if lhd:
        # left-hand drive: mirror the whole car so the driver sits on the right, as in India; the wheels swap names
        xf(MX,True);by['Wheel_FL'],by['Wheel_FR'],by['Wheel_RL'],by['Wheel_RR']=by['Wheel_FR'],by['Wheel_FL'],by['Wheel_RR'],by['Wheel_RL']
    # scale to the game's length, centre on the length, ground at 0
    P=np.array([v.co[:] for o in ms for v in o.data.vertices]);y0,y1,z0=P[:,1].min(),P[:,1].max(),P[:,2].min();s=L/(y1-y0)
    xf(Matrix.Translation((0,-(y0+y1)/2*s,-z0*s))@Matrix.Scale(s,4))
    for o in ms:cells_of(o)
    fl,rl,sw=ctr(by['Wheel_FL']),ctr(by['Wheel_RL']),ctr(by['Steering_Wheel'])
    out={}
    # ---- the wheel: front-left, centred; the game puts on four
    w=dup(by['Wheel_FL'],k+'_wheel');w.data.transform(Matrix.Translation(-fl));decimate(w,3200);smooth(w,40);palette_uv(w);out['wheel']=w
    for n,p in(('wf',fl),('wr',rl)):
        e=bpy.data.objects.new(k+'_'+n,None);e.location=p;bpy.context.collection.objects.link(e);out[n]=e
    # ---- the steering wheel: about its own axis (the column), turned by the game as you steer. Its local Blender -y is the
    # column (toward the nose), which the glTF export makes three.js local +z.
    st=dup(by['Steering_Wheel'],k+'_steer');Q=np.array([v.co[:] for v in st.data.vertices]);c=Q.mean(0);ax=Vector(np.linalg.svd(Q-c)[2][2])
    if ax.y>0:ax=-ax
    yl=-ax;xl=Vector((1,0,0));xl=(xl-yl*xl.dot(yl)).normalized();zl=xl.cross(yl)
    Rm=Matrix((xl,yl,zl)).transposed().to_4x4();Rm.translation=Vector(c)
    st.data.transform(Rm.inverted());st.matrix_world=Rm;decimate(st,2000);smooth(st,40)
    # ---- the eyes: behind and above the wheel, under the roof
    B=by['Body'].data.vertices;near=[v.co.z for v in B if abs(v.co.x-sw.x)<.15 and abs(v.co.y-(sw.y+.55))<.2]
    eye=Vector((sw.x,sw.y+.55,min(sw.z+.36,(max(near) if near else sw.z+.7)-.12)))
    e=bpy.data.objects.new(k+'_eye',None);e.location=eye;bpy.context.collection.objects.link(e);out['eye']=e
    # ---- the body: the rest, without the wheels, and without the parts under the floor
    rest=[o for o in ms if not o.name.split('.')[0].startswith(('Wheel_','Steering'))]
    if 'Spare_Wheel' in by and by['Spare_Wheel'] not in rest:rest.append(by['Spare_Wheel'])
    b=join(rest,k+'_body');drop_faces(b,lambda c,f:c>=0)
    if k=='Shahi':
        # the cabin alone, for the traffic cars: inside the body's sides, none of the paint or the glass, with its steering wheel
        ck=dup(b,'Cockpit');hw=max(abs(v.co.x) for v in b.data.vertices)
        def inn(c,f):m=f.calc_center_median();return c not in(0,1,9) and abs(m.x)<hw*.86 and m.z>.25 and abs(m.y-eye.y)<1.3
        drop_faces(ck,inn);decimate(ck,9000);smooth(ck)
        sc=dup(st,'ck_s');sc.data.transform(st.matrix_world);sc.matrix_world=Matrix();ck=join([ck,sc],'Cockpit');palette_uv(ck);out['cockpit']=ck
    palette_uv(st);out['steer']=st
    m=dup(b,k+'_mid');drop_faces(m,lambda c,f:c not in CABIN);decimate(m,8000);smooth(m);palette_uv(m);out['mid']=m
    b.name=k+'_hi';b=split_decimate(b,{'Vayu':52000,'Shahi':50000,'Sahyadri':46000}[k],12000);b.name=k+'_hi';smooth(b);palette_uv(b);out['hi']=b
    for o in list(bpy.data.objects):
        if o not in out.values() and not o.name.startswith(('Vayu_','Shahi_','Sahyadri_','Cockpit')):bpy.data.objects.remove(o)
    print('CAR',k,'lhd' if lhd else 'rhd',{n:tris(o) for n,o in out.items() if o.type=='MESH'},'eye',[round(v,2) for v in eye],'wf',[round(v,2) for v in fl],'wr',[round(v,2) for v in rl])
    return out
bpy.ops.wm.read_factory_settings(use_empty=True)
ALL={k:build(k,fn,L) for k,(fn,L) in CARS.items()}
# ---- previews (the palette's colours, roughly) before export
if PREV:
    PAL=[(.74,.74,.74),(.035,.04,.05),(.82,.82,.84),(.045,.045,.05),(.03,.03,.03),(.96,.95,.90),(.72,.04,.03),(.92,.48,.06),(.02,.02,.025),(.06,.06,.07),(.55,.56,.58),(.80,.66,.30),(.16,.085,.05),(.028,.028,.032),(.80,.92,1.0),(.20,.19,.18)]
    sc=bpy.context.scene;en=[e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items];sc.render.engine='BLENDER_EEVEE_NEXT' if 'BLENDER_EEVEE_NEXT' in en else 'BLENDER_EEVEE'
    sc.render.resolution_x,sc.render.resolution_y=900,560
    wd=bpy.data.worlds.new('w');sc.world=wd;wd.use_nodes=True;wd.node_tree.nodes['Background'].inputs['Color'].default_value=(.6,.65,.72,1)
    sn=bpy.data.objects.new('s',bpy.data.lights.new('s','SUN'));sn.data.energy=3.5;sn.rotation_euler=(math.radians(50),0,math.radians(30));sc.collection.objects.link(sn)
    mt=bpy.data.materials.new('pal');mt.use_nodes=True;nt=mt.node_tree;bs=nt.nodes['Principled BSDF']
    im=bpy.data.images.new('p',16,1);px=[];[px.extend((*c,1)) for c in PAL];im.pixels=px
    tx=nt.nodes.new('ShaderNodeTexImage');tx.image=im;tx.interpolation='Closest';nt.links.new(tx.outputs[0],bs.inputs['Base Color']);bs.inputs['Roughness'].default_value=.35
    cam=bpy.data.objects.new('c',bpy.data.cameras.new('c'));sc.collection.objects.link(cam);sc.camera=cam;temp=[]
    for k,out in ALL.items():
        parts=[out['hi'],out['steer']]
        for n,sx in(('wf',1),('wf',-1),('wr',1),('wr',-1)):
            wc=out['wheel'].copy();sc.collection.objects.link(wc);p=out[n].location.copy();p.x*=sx;wc.location=p;wc.scale.x=sx;parts.append(wc);temp.append(wc)
        for o in parts:
            if not o.data.materials:o.data.materials.append(mt)
        for o in bpy.data.objects:
            if o.type=='MESH':o.hide_render=o not in parts
        L=CARS[k][1];cam.location=(L*.95,-L*1.05,L*.42);cam.rotation_euler=(Vector((0,0,.6))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=40
        sc.render.filepath=f'{OUT}/{k}.png';bpy.ops.render.render(write_still=True)
        cam.location=out['eye'].location;cam.rotation_euler=(math.radians(82),0,math.pi);cam.data.lens=16
        sc.render.filepath=f'{OUT}/{k}_in.png';bpy.ops.render.render(write_still=True)
    for o in temp:bpy.data.objects.remove(o)
    for o in bpy.data.objects:
        if o.type=='MESH':o.hide_render=False;o.data.materials.clear()
    bpy.data.objects.remove(sn);bpy.data.objects.remove(cam)
bpy.ops.object.select_all(action='SELECT')
bpy.ops.export_scene.gltf(filepath=f'{OUT}/cars.glb',export_format='GLB',export_materials='NONE',export_yup=True,use_selection=True,export_normals=True,export_texcoords=True,export_extras=False,export_apply=True)
print('WROTE',os.path.getsize(f'{OUT}/cars.glb'))
