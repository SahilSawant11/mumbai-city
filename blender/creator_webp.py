# blender -b --factory-startup -P blender/creator_webp.py -- <png folder> <out folder>: the creator_bake.py PNGs as WebP for the game,
# full size (2048) and -phone (1024, what phones load)
import bpy,sys,os,glob
A=sys.argv[sys.argv.index('--')+1:];src,out=A[0],A[1];os.makedirs(out,exist_ok=True)
for f in sorted(glob.glob(src+'/*.png')):
    n=os.path.basename(f)[:-4];i=bpy.data.images.load(f);i.colorspace_settings.name='Non-Color';w,h=i.size;i.scale(w,h)
    i.filepath_raw=f'{out}/{n}.webp';i.file_format='WEBP';bpy.context.scene.render.image_settings.quality=92
    i.save(quality=92 if n.endswith('_n') else 88);print(n,os.path.getsize(f'{out}/{n}.webp'))
    i.scale(w//2,h//2);i.filepath_raw=f'{out}/{n}-phone.webp';i.save(quality=90 if n.endswith('_n') else 86);print(n+'-phone',os.path.getsize(f'{out}/{n}-phone.webp'))
