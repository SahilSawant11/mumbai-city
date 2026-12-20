# blender -b --factory-startup -P blender/real_mocap_dump.py -- <out folder> <file.fbx|file.bvh> ...
# Reads motion-capture files and saves each as <out>/<name>.npz: bone names, parents, rest and per-frame world matrices
# (game axes: y up, metres), frames per second. blender/real_mocap.py turns them into the hero's clips.
import bpy,sys,os,numpy as np
A=sys.argv[sys.argv.index('--')+1:];OUT=A[0];os.makedirs(OUT,exist_ok=True)
SW=np.array([[1,0,0,0],[0,0,1,0],[0,-1,0,0],[0,0,0,1]],'f8')   # blender to game axes
for f in A[1:]:
    bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene
    if f.lower().endswith('.bvh'):bpy.ops.import_anim.bvh(filepath=f,global_scale=.056444,frame_start=1,use_fps_scale=False,update_scene_fps=True,update_scene_duration=True,axis_forward='-Z',axis_up='Y')
    else:bpy.ops.import_scene.fbx(filepath=f,use_anim=True)
    arm=next(o for o in bpy.data.objects if o.type=='ARMATURE');act=arm.animation_data.action;r=act.frame_range;fps=S.render.fps/S.render.fps_base
    AB=arm.data.bones;names=[b.name for b in AB];par=[names.index(b.parent.name) if b.parent else -1 for b in AB];PB=[arm.pose.bones[n] for n in names]
    rest=np.array([SW@np.array(arm.matrix_world@b.matrix_local) for b in AB]);W=[]
    for t in range(int(r[0]),int(r[1])+1):S.frame_set(t);W.append([SW@np.array(arm.matrix_world@b.matrix) for b in PB])
    tails=np.array([SW[:3,:3]@np.array(arm.matrix_world@b.tail_local) for b in AB])
    n=os.path.basename(f).split('.')[0];np.savez_compressed(f'{OUT}/{n}.npz',names=np.array(names),par=np.array(par),rest=rest,W=np.array(W,'f4'),fps=fps,tails=tails)
    print('dumped',n,len(W),'frames',fps,'fps',len(names),'bones')
