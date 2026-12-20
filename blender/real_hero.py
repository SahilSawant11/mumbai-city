# blender -b --factory-startup -P blender/real_hero.py -- <Rocketbox avatar folder>
# Creator body: HERO_OUT=assets/real/creator/ HERO_NOANIM=1 with Rocketbox Sports_Male_01 (same skeleton, no clips; the game swaps it in).
# The player: a Rocketbox person (MIT) moved onto the skeleton and clips of models/hero-core.gltf.json. Writes assets/real/hero/hero.glb + textures.
import bpy,sys,os,glob,shutil,tempfile,numpy as np
from mathutils import Vector,Matrix
D=sys.argv[sys.argv.index('--')+1].rstrip('/');ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));OUT=os.environ.get('HERO_OUT',ROOT+'/assets/real/hero/')
bpy.ops.wm.read_factory_settings(use_empty=True);t=tempfile.mkdtemp();shutil.copy(ROOT+'/models/hero-core.gltf.json',t+'/h.gltf');bpy.ops.import_scene.gltf(filepath=t+'/h.gltf')
H=next(o for o in bpy.data.objects if o.type=='ARMATURE')
for o in [o for o in bpy.data.objects if o.type=='MESH']:bpy.data.objects.remove(o)
h={b.name:np.array(H.matrix_world@b.head_local) for b in H.data.bones};old=set(bpy.data.objects)
bpy.ops.import_scene.fbx(filepath=glob.glob(D+'/*.fbx')[0]);new=[o for o in bpy.data.objects if o not in old];A=next(o for o in new if o.type=='ARMATURE');m=max((o for o in new if o.type=='MESH'),key=lambda o:len(o.data.vertices))
a={b.name[6:]:np.array(A.matrix_world@b.head_local) for b in A.data.bones};me=m.data;n=len(me.vertices);co=np.empty(n*3,'f4');me.vertices.foreach_get('co',co);W=np.array(m.matrix_world);P=co.reshape(-1,3)@W[:3,:3].T+W[:3,3]
cx=(a['L Thigh']+a['R Thigh'])/2;hz=h['thighL'][2];k=hz/(cx[2]-P[:,2].min());f=lambda p:(np.asarray(p)-[cx[0],cx[1],P0])*k+[0,(h['thighL'][1]+h['thighR'][1])/2,0];P0=P[:,2].min();P=f(P);a={q:f(v) for q,v in a.items()}
def rot(u,v):return np.array(Vector(u).rotation_difference(Vector(v)).to_matrix())
def limb(p0,p1,q0,q1):   # carry p0-p1 to q0-q1: turn, and stretch along the bone only
    u,v=p1-p0,q1-q0;R=rot(u,v);e=v/np.linalg.norm(v);s=np.linalg.norm(v)/np.linalg.norm(u);M=(np.eye(3)+(s-1)*np.outer(e,e))@R;return M,q0-M@p0,R
ks=(h['armL'][2]-hz)/(a['L UpperArm'][2]-hz);dy=h['armL'][1]-a['L UpperArm'][1];print('scale',round(float(k),3),'trunk',round(float(ks),3),'dy',round(float(dy),3))
Tr=(np.diag([1,1,ks]),np.array([0,0,hz*(1-ks)]),np.eye(3));nk=Tr[0]@a['Head']+Tr[1];T={'hips':Tr,'spine':Tr,'chest':Tr,'head':(np.eye(3),nk-a['Head'],np.eye(3))}
for s in'LR':
    T['arm'+s]=limb(a[s+' UpperArm'],a[s+' Forearm'],h['arm'+s],h['fore'+s]);T['fore'+s]=limb(a[s+' Forearm'],a[s+' Hand'],h['fore'+s],h['hand'+s]);R=T['fore'+s][2];T['hand'+s]=(R,h['hand'+s]-R@a[s+' Hand'],R)
    T['thigh'+s]=limb(a[s+' Thigh'],a[s+' Calf'],h['thigh'+s],h['shin'+s]);T['shin'+s]=limb(a[s+' Calf'],a[s+' Foot'],h['shin'+s],h['foot'+s]);T['foot'+s]=(np.eye(3),h['foot'+s]-a[s+' Foot'],np.eye(3))
def to(b):
    while b:
        q=b.name[6:]
        for s in'LR':
            for x,y in(('Thigh','thigh'),('Calf','shin'),('Foot','foot'),('UpperArm','arm'),('Forearm','fore'),('Hand','hand'),('Clavicle','chest')):
                if q==s+' '+x:return y if y=='chest' else y+s
        if q in('Pelvis','Spine','Spine1','Spine2','Neck','Head'):return{'Pelvis':'hips','Spine':'spine','Spine1':'spine','Spine2':'chest','Neck':'chest','Head':'head'}[q]
        b=b.parent
    return 'hips'
B=list(T);G=np.zeros((n,len(B)));gm={g.index:B.index(to(A.data.bones.get(g.name))) for g in m.vertex_groups}
for v in me.vertices:
    for g in v.groups:G[v.index,gm[g.group]]+=g.weight
G/=G.sum(1,keepdims=True)+1e-9;Q=np.zeros((n,3))
for j,b in enumerate(B):M,o,_=T[b];Q+=G[:,[j]]*(P@M.T+o)
Q[:,2]-=min(0,Q[:,2].min());print('height',round(float(Q[:,2].max()),2),'width',round(float(Q[:,0].max()),2))
nu=bpy.data.meshes.new('HeroBody');nu=me.copy();nu.name='HeroBody'
if nu.shape_keys:pass
o=bpy.data.objects.new('HeroBody',nu);bpy.context.scene.collection.objects.link(o)
if nu.shape_keys:o.shape_key_clear()
iw=np.linalg.inv(np.array(H.matrix_world));nu.vertices.foreach_set('co',(Q@iw[:3,:3].T+iw[:3,3]).astype('f4').ravel());nu.update()
bpy.context.view_layer.objects.active=o;o.select_set(True)
try:bpy.ops.mesh.customdata_custom_splitnormals_clear()
except Exception as e:print(e)
for p in nu.polygons:p.use_smooth=True
o.vertex_groups.clear()
for j,b in enumerate(B):
    g=o.vertex_groups.new(name=b)
    for i in np.where(G[:,j]>.004)[0]:g.add([int(i)],float(G[i,j]),'REPLACE')
o.parent=H;md=o.modifiers.new('a','ARMATURE');md.object=H
for i,s in enumerate(nu.materials):
    q='head' if'head'in s.name else'hair' if'opacity'in s.name else'body';mt=bpy.data.materials.new(q);nu.materials[i]=mt;print(i,s.name,q)
for q in new:bpy.data.objects.remove(q)
for q in('body','head'):
    for x,sz in(('color',1536 if q=='body' else 1024),('normal',1024)):
        fl=glob.glob(f'{D}/*_{q}_{x}.tga')
        if fl:i=bpy.data.images.load(fl[0]);i.colorspace_settings.name='Non-Color';i.scale(sz,sz);i.filepath_raw=OUT+f'{q}_{x[0]}.webp';i.file_format='WEBP';i.save(quality=90)
fl=glob.glob(D+'/*_opacity_color.tga')
if fl:i=bpy.data.images.load(fl[0]);i.colorspace_settings.name='Non-Color';i.alpha_mode='CHANNEL_PACKED';i.scale(1024,1024);i.filepath_raw=OUT+'hair_c.webp';i.file_format='WEBP';i.save(quality=90)
bpy.ops.export_scene.gltf(filepath=OUT+'hero.glb',export_format='GLB',export_animations=not os.environ.get('HERO_NOANIM'),export_animation_mode='ACTIONS',export_materials='EXPORT',export_image_format='NONE',export_yup=True)
