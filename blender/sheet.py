# Join same-height PNGs side by side: blender -b -P sheet.py -- out.png a.png b.png ...
import bpy, sys, numpy as np
o,*f=sys.argv[sys.argv.index('--')+1:]; A=[]
for p in f:
    i=bpy.data.images.load(p); w,h=i.size; A.append(np.array(i.pixels[:],dtype=np.float32).reshape(h,w,4))
a=np.concatenate(A,1); i=bpy.data.images.new('s',a.shape[1],a.shape[0]); i.pixels=a.ravel(); i.filepath_raw=o; i.file_format='PNG'; i.save()
