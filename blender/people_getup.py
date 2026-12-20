# Getting up off the ground for the crowd (marine-drive.html): recorded human motion put onto each of the 14 crowd people.
#   blender -b --factory-startup -P blender/real_mocap_dump.py -- <dump folder> <CMU 140_08.bvh> <CMU 111_06.bvh>
#   python3 blender/people_getup.py <dump folder>   ->  assets/real/people/getup.bin (+ prints the clip table)
# Motion: CMU Graphics Lab Motion Capture Database (mocap.cs.cmu.edu; free for research and commercial use), BVH release by
# B. Hahne. 140_08 "get up from ground laying on back": sits up, squats, stands with hands on knees. 111_06 "get up from floor":
# face down, rolls over to sit, gets onto hands and knees, then a knee, and stands.
# Each person's joints come from blender/people_fight.py (found where neighbouring bones agree). Every crowd bone follows one
# source bone's turn from its rest pose; the source's rest (a T pose) is first swung so each limb points the way the person's
# rest limb points. The hips follow the source pelvis, scaled by leg length. Frames are the crowd's motion format (per person,
# bone and frame: where the bone has moved its part of the body, a quaternion and an offset / 4 m, int16), and follow on from
# fight.bin's last frame, so the page adds them to the fight motion texture.
# Clip frame: the clip ends standing at the origin facing +z. Its first frame lies with the feet (between the ankles) at the
# printed spot [x, z, turn] taken back out, the head to -z on the back and to +z on the front of that lying frame, as the crowd
# code lays people down; the page puts the person where the clip will end, from where the ragdoll lies.
import sys,os,json,numpy as np
here=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,here);DUMP=sys.argv[1];sys.argv=[sys.argv[0]]
import people_fight as F
ROOT=os.path.dirname(here);D=ROOT+'/assets/real/people/'
def swing(a,b):
    a=a/np.linalg.norm(a);b=b/np.linalg.norm(b);v=np.cross(a,b);c=float(a@b);s=np.linalg.norm(v)
    if s<1e-8:return np.eye(3)
    k=v/s;K=np.array([[0,-k[2],k[1]],[k[2],0,-k[0]],[-k[1],k[0],0]]);an=np.arctan2(s,c);return np.eye(3)+np.sin(an)*K+(1-np.cos(an))*K@K
def yaw(a):c,s=np.cos(a),np.sin(a);return np.array([[c,0,s],[0,1,0],[-s,0,c]])
# crowd bone: (CMU bone it follows, CMU joint it starts at, CMU joint it points to, crowd joints it points between)
UP=None
MAP={1:('Hips','Hips','Spine1',UP),2:('LowerBack','LowerBack','Spine',UP),3:('Spine','Spine','Spine1',UP),4:('Spine1','Spine1','Head',UP),5:('Head','Neck1','Head',UP),
     6:('LeftShoulder','LeftShoulder','LeftArm',(6,7)),7:('LeftArm','LeftArm','LeftForeArm',(7,8)),8:('LeftForeArm','LeftForeArm','LeftHand',(8,9)),9:('LeftHand','LeftHand','LeftHandIndex1',(9,16)),
     25:('RightShoulder','RightShoulder','RightArm',(25,26)),26:('RightArm','RightArm','RightForeArm',(26,27)),27:('RightForeArm','RightForeArm','RightHand',(27,28)),28:('RightHand','RightHand','RightHandIndex1',(28,35)),
     44:('LeftUpLeg','LeftUpLeg','LeftLeg',(44,45)),45:('LeftLeg','LeftLeg','LeftFoot',(45,46)),46:('LeftFoot','LeftFoot','LeftToeBase',(46,47)),
     48:('RightUpLeg','RightUpLeg','RightLeg',(48,49)),49:('RightLeg','RightLeg','RightFoot',(49,50)),50:('RightFoot','RightFoot','RightToeBase',(50,51))}
FOLLOW={0:1,47:46,51:50,**{b:9 for b in range(10,25)},**{b:28 for b in range(29,44)}}
class Src:
    def __init__(s,name):
        d=np.load(f'{DUMP}/{name}.npz');s.n=[str(x) for x in d['names']];s.I={k:i for i,k in enumerate(s.n)};s.W=d['W'].astype('f8');s.fps=float(d['fps']);s.rest=d['rest'].astype('f8')
        s.W[:,:,:3,:3]/=np.linalg.norm(s.W[:,:,:3,:3],axis=2,keepdims=True);s.rest[:,:3,:3]/=np.linalg.norm(s.rest[:,:3,:3],axis=1,keepdims=True)
    def at(s,t):
        x=min(max(t*s.fps,0),len(s.W)-1);i=int(np.floor(x));j=min(i+1,len(s.W)-1);f=x-i;m=s.W[i]*(1-f)+s.W[j]*f;m[:,:3,:3]/=np.linalg.norm(m[:,:3,:3],axis=1,keepdims=True);return m
    def p(s,m,k):return m[s.I[k],:3,3]
def facing(s,m):   # turn that brings the body's left to +x
    l=s.p(m,'LeftUpLeg')-s.p(m,'RightUpLeg');return np.arctan2(l[2],l[0])
def clip(name,keys,n,back):
    # keys: [(output share 0..1, source seconds)...], n output frames. Returns rotations (n,728,3,3), offsets (n,728,3), end spot
    s=Src(name);rr=yaw(facing(s,s.rest));ts=np.interp(np.linspace(0,1,n),[k[0] for k in keys],[k[1] for k in keys])
    m0=s.at(ts[0]);ft=(s.p(m0,'LeftFoot')+s.p(m0,'RightFoot'))/2;hd=s.p(m0,'Head')-ft;Ry=yaw(np.arctan2(hd[0],-hd[2]) if back else np.arctan2(-hd[0],hd[2]))
    an=np.minimum(s.W[:,s.I['LeftFoot'],1,3],s.W[:,s.I['RightFoot'],1,3]);floor=float(np.percentile(an,5))
    legs=np.linalg.norm(s.p(s.rest,'LeftUpLeg')-s.p(s.rest,'LeftLeg'))+np.linalg.norm(s.p(s.rest,'LeftLeg')-s.p(s.rest,'LeftFoot'))
    py=s.p(s.rest,'Hips')[1]-min(s.p(s.rest,'LeftFoot')[1],s.p(s.rest,'RightFoot')[1])
    tail=lambda k:s.p(s.rest,k) if k in s.I else None
    NBT=F.NB;outR=np.zeros((n,NBT,3,3));outT=np.zeros((n,NBT,3));ends=[]
    for P in range(NBT//52):
        j,_=F.skeleton_cache[P];o=P*52
        leg=np.linalg.norm(j[44]-j[45])+np.linalg.norm(j[45]-j[46]);k=leg/legs;hipy=(j[44][1]+j[48][1])/2;ank=(j[46][1]+j[50][1])/2
        O={};lo=np.zeros(n)
        for b,(drv,a,c,tj) in MAP.items():
            ds=rr@(s.p(s.rest,c)-s.p(s.rest,a)) if c!=a else rr@s.rest[s.I[drv],:3,1];dt=np.array([0,1.,0]) if tj is None else j[tj[1]]-j[tj[0]]
            O[b]=np.linalg.inv(swing(ds,dt)@rr@s.rest[s.I[drv],:3,:3])
        for i,t in enumerate(ts):
            m=s.at(t);Dm={b:Ry@m[s.I[MAP[b][0]],:3,:3]@O[b] for b in MAP}
            for b,f in FOLLOW.items():Dm[b]=Dm[f]
            ph=Ry@(s.p(m,'Hips')-ft)*k;ph[1]=j[1][1]+(s.p(m,'Hips')[1]-floor-py)*k   # the hips: standing height matches the rest
            pos={}
            for b in F.ORDER:
                if b in(0,1):pos[b]=ph+(j[b]-j[1] if b in j else 0)
                else:pa=F.PAR[b];pos[b]=pos[pa]+Dm[pa]@(j[b]-j[pa])
            for b in range(52):
                jb=j[b] if b in j else j[1];outR[i,o+b]=Dm[b];outT[i,o+b]=pos[b]-Dm[b]@jb
            # what touches the ground: the lowest of the ankles, toes, knees, hips, hands and head over its own clearance
            lo[i]=min(pos[b][1]-c for b,c in((46,j[46][1]),(50,j[50][1]),(47,j[47][1]*.6),(51,j[51][1]*.6),(45,.07),(49,.07),(1,.11),(9,.04),(28,.04),(5,.09)))
        sh=np.convolve(np.pad(-lo,2,mode='edge'),np.ones(5)/5,'valid');outT[:,o:o+52,1]+=sh[:,None];pos={b:v+np.array([0,sh[-1],0]) for b,v in pos.items()}
        e=(pos[46]+pos[50])/2;l=pos[44]-pos[48];ends.append((float(e[0]),float(e[2]),float(np.arctan2(-l[2],l[0]))))
    # re-expressed from where they end up: standing at the origin facing +z (so the clip ends where the person stands); the page
    # places the lying start from the body with the printed spot and turn
    E=np.mean(ends,0);Rb=yaw(-E[2]);outR=np.einsum('ij,fbjk->fbik',Rb,outR);outT=np.einsum('ij,fbj->fbi',Rb,outT-np.array([E[0],0,E[1]]))
    return outR,outT,[round(float(x),3) for x in E]
def quat(m):return F.quat(m)
B=[];table={};f0=F.NF+50   # people.bin frames, then fight.bin's 50
# on the back: lying still a moment, sit up, squat, stand with the hands on the knees
for nm,src,keys,n,back in(('getb','140_08',[(0,.45),(1,5.3)],30,True),('getf','111_06',[(0,.45),(.3,3.0),(.42,5.0),(.78,9.4),(1,10.7)],40,False)):
    R,T,E=clip(src,keys,n,back);fr=np.zeros((n,F.NB,2,4))
    for i in range(n):
        for g in range(F.NB):fr[i,g,0]=quat(R[i,g]);fr[i,g,1,:3]=T[i,g]/4
        if i:fr[i,:,0]*=np.sign(np.sum(fr[i,:,0]*fr[i-1,:,0],1))[:,None]
    table[nm]=[f0+sum(len(x) for x in B),n,0];B.append(fr);table[nm+'_end']=E
a=np.clip(np.round(np.concatenate(B)*32767),-32767,32767).astype('<i2');open(D+'getup.bin','wb').write(a.tobytes())
print('getup.bin',a.nbytes,'bytes; clips',json.dumps(table))
