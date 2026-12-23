# Body packs for the hero: the female hero and clothes from Rocketbox (MIT) people, each moved onto the hero skeleton so every move
# plays on it. A pack is one body (its clothes) with a head and hair of its own; changing clothes keeps the same face.
#   blender -b --factory-startup -P blender/bodies_build.py -- <Rocketbox download folder> [pack ...]
# The download folder holds one folder per Rocketbox person (its .fbx and its Textures .tga files side by side), e.g. Female_Adult_12/.
# Out: assets/real/bodies/<pack>/hero.glb (meshes body, head, hair; no clips) and body_c, body_n, head_c, head_n, hair_c (.webp and -phone.webp).
# Steps per pack: blender/real_hero.py moves each person onto the skeleton (in a temp folder); the head and hair come from the head
# person; the bare skin on the body (hands, neck, arms, legs) is shifted to the face's skin tone so the two match at the neck.
import bpy,sys,os,subprocess,tempfile,shutil,numpy as np
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A=sys.argv[sys.argv.index('--')+1:];SRC=A[0].rstrip('/');ONLY=set(A[1:])
# pack id: (body person, head person). her-*: the female hero (Female_Adult_12's face and hair) in different clothes
PACKS={'her':('Female_Adult_12','Female_Adult_12'),'her-shirt':('Female_Adult_01','Female_Adult_12'),'her-jacket':('Female_Adult_07','Female_Adult_12'),
  'her-dress':('Female_Adult_11','Female_Adult_12'),'her-sport':('Sports_Female_02','Female_Adult_12'),'her-suit':('Business_Female_01','Female_Adult_12'),
  # him-*: the hero (Male_Adult_17, his face exactly as in assets/real/hero) in other clothes
  'him-suit':('Business_Male_01','Male_Adult_17'),'him-blazer':('Business_Male_03','Male_Adult_17'),'him-track':('Sports_Male_02','Male_Adult_17'),
'him-a01':('Male_Adult_01','Male_Adult_17'),'him-a05':('Male_Adult_05','Male_Adult_17'),
  'him-a08':('Male_Adult_08','Male_Adult_17'),'him-a11':('Male_Adult_11','Male_Adult_17')}
# a face picture to use as it is instead of tinting the head person's own (the hero's, so his face doesn't change with his clothes)
FACE={'Male_Adult_17':ROOT+'/assets/real/hero/head_c.webp'}
# a warm, medium skin tone for the face (multiplies the face texture's skin, keeps its detail)
FACE_TINT=np.array([.92,.80,.70],'f4')
TMP=tempfile.mkdtemp();BL=bpy.app.binary_path
def retarget(person):
    out=f'{TMP}/{person}/'
    if os.path.exists(out+'hero.glb'):return out
    os.makedirs(out,exist_ok=True);env=dict(os.environ,HERO_OUT=out,HERO_NOANIM='1')
    r=subprocess.run([BL,'-b','--factory-startup','-P',ROOT+'/blender/real_hero.py','--',f'{SRC}/{person}'],env=env,capture_output=True,text=True)
    if not os.path.exists(out+'hero.glb'):print(r.stdout[-2000:],r.stderr[-2000:]);raise SystemExit('retarget failed: '+person)
    return out
def img(p):
    i=bpy.data.images.load(p);w,h=i.size;a=np.array(i.pixels[:],'f4').reshape(h,w,4);bpy.data.images.remove(i);return a
def save(a,p,phone=True):
    h,w=a.shape[:2]
    for path,sz in((p+'.webp',w),(p+'-phone.webp',w//2)):
        if path.endswith('-phone.webp') and not phone:continue
        i=bpy.data.images.new('x',w,h,alpha=True);i.colorspace_settings.name='Non-Color';i.pixels=a.ravel();
        if sz!=w:i.scale(sz,sz)
        i.filepath_raw=path;i.file_format='WEBP';i.save(quality=88);bpy.data.images.remove(i)
def skin_mask(a):
    # bare skin: reddish, not grey, mid brightness, red over blue
    r,g,b=a[...,0],a[...,1],a[...,2];mx=np.maximum(r,np.maximum(g,b));mn=np.minimum(r,np.minimum(g,b));sat=(mx-mn)/(mx+1e-4)
    return ((r>b*1.18)&(r>g*1.03)&(r>.30)&(r<.98)&(sat>.12)&(sat<.62)&(g>b*.95)).astype('f4')
def skin_mean(a,m):
    w=m.sum()
    return (a[...,:3]*m[...,None]).reshape(-1,3).sum(0)/max(w,1)
def blur(m,r=2):
    o=m.copy()
    for _ in range(r):o=(o+np.roll(o,1,0)+np.roll(o,-1,0)+np.roll(o,1,1)+np.roll(o,-1,1))/5
    return o
def build(pid,bp,hp):
    B=retarget(bp);H=retarget(hp);out=f'{ROOT}/assets/real/bodies/{pid}/';os.makedirs(out,exist_ok=True)
    # ---- textures: face tinted; body skin moved to the face's skin colour
    if hp in FACE:hc=img(FACE[hp])
    else:hc=img(H+'head_c.webp');hm=skin_mask(hc);hc[...,:3]=hc[...,:3]*(1-hm[...,None]*(1-FACE_TINT))
    face=skin_mean(hc,skin_mask(hc))
    bc=img(B+'body_c.webp');bm=blur(skin_mask(bc));src=skin_mean(bc,skin_mask(bc))
    k=np.clip(face/np.maximum(src,1e-3),.4,1.6);bc[...,:3]=bc[...,:3]*(1+bm[...,None]*(k-1))
    print(pid,'face',face.round(3),'body skin',src.round(3),'gain',k.round(2))
    save(np.clip(hc,0,1),out+'head_c');save(np.clip(bc,0,1),out+'body_c')
    for n,s in(('head_n',H),('body_n',B)):
        a=img(s+n+'.webp');save(a,out+n)
    if os.path.exists(H+'hair_c.webp'):
        a=img(H+'hair_c.webp');save(a,out+'hair_c')
    # ---- meshes: the body person's armature and body, the head person's head and hair
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=B+'hero.glb');bo=set(bpy.data.objects);arm=next(o for o in bo if o.type=='ARMATURE')
    def mats(o):return[m.name.split('.')[0] for m in o.data.materials]
    keep=[]
    for o in [o for o in bo if o.type=='MESH']:
        # the retargeted model is one mesh with three materials (body, head, hair): split it by material
        keep.append(o)
    bpy.ops.import_scene.gltf(filepath=H+'hero.glb');ho=[o for o in bpy.data.objects if o not in bo]
    harm=next(o for o in ho if o.type=='ARMATURE')
    def split(o):
        bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
        bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.separate(type='MATERIAL');bpy.ops.object.mode_set(mode='OBJECT')
        return[x for x in bpy.context.selected_objects]
    parts_b=[p for o in keep for p in split(o)];parts_h=[p for o in [o for o in ho if o.type=='MESH'] for p in split(o)]
    def kind(o):
        n=o.data.materials[0].name if o.data.materials else ''
        return 'hair' if n.startswith('hair') else 'head' if n.startswith('head') else 'body'
    for p in parts_b:
        if kind(p)!='body':bpy.data.objects.remove(p)
    for p in parts_h:
        if kind(p)=='body':bpy.data.objects.remove(p);continue
        mw=p.matrix_world.copy();p.parent=arm;p.matrix_world=mw
        for m in p.modifiers:
            if m.type=='ARMATURE':m.object=arm
    bpy.data.objects.remove(harm)
    # one plain material per part, named for the game (it finds meshes by material name)
    for o in bpy.data.objects:
        if o.type!='MESH':continue
        k=kind(o);m=bpy.data.materials.get('pk_'+k) or bpy.data.materials.new('pk_'+k);o.data.materials.clear();o.data.materials.append(m)
    # free the plain names first (the imported models' own materials hold them), then take them
    for m in list(bpy.data.materials):
        if not m.name.startswith('pk_'):m.name='old_'+m.name
    for k in('body','head','hair'):
        m=bpy.data.materials.get('pk_'+k)
        if m:m.name=k
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.export_scene.gltf(filepath=out+'hero.glb',export_format='GLB',export_animations=False,export_materials='EXPORT',export_image_format='NONE',export_yup=True,use_selection=True)
    print('WROTE',pid,os.path.getsize(out+'hero.glb'))
for pid,(bp,hp) in PACKS.items():
    if ONLY and pid not in ONLY:continue
    build(pid,bp,hp)
shutil.rmtree(TMP,ignore_errors=True)
