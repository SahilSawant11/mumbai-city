# python3 blender/real_mocap.py <dump folder>        (the folder blender/real_mocap_dump.py wrote)
# Gives the hero motion-captured clips. Writes them into assets/real/hero/hero.glb in place of the hand-made Idle, Walk and Run,
# and adds Sprint, Guard, Jab, Cross, Hook, Kick, SitDown, Sit and StandUp. Jump, Swing, Hover and Fly stay as they were.
#   Microsoft Rocketbox (MIT): m_idle_neutral_01, m_walk_neutral, m_run_neutral, m_run_fast_01, m_sit_down_chair_01,
#     m_sit_chair_breathe_01, m_sit_stand_up_chair_01 (github.com/microsoft/Microsoft-Rocketbox, Assets/Animations)
#   CMU Graphics Lab Motion Capture Database (free for research and commercial use, mocap.cs.cmu.edu), BVH release by
#     B. Hahne: 13_17 (guard, jab, cross), 14_02 (hook), 86_06 (front kick)
# Retargeting: each hero bone follows one source bone's world rotation. At a reference pose (the source standing still, its
# limbs swung to point the way the hero's rest pose points) the two are matched, so a source turn becomes the same hero turn.
# The hips follow the source pelvis, scaled by leg length. Walk and run cycles are made to run on the spot and start on the
# same foot, so the game can blend them in step. Punches and the kick are re-timed so they land when the game expects.
import sys,os,json,struct,numpy as np
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));D=sys.argv[1];HERO=ROOT+'/assets/real/hero/hero.glb';FPS=30
# ---- glTF
def load(p):
    b=open(p,'rb').read();n=struct.unpack('<I',b[12:16])[0];J=json.loads(b[20:20+n]);o=20+n;m=struct.unpack('<I',b[o:o+4])[0];return J,bytearray(b[o+8:o+8+m])
def save(p,J,B):
    while len(B)%4:B.append(0)
    j=json.dumps(J,separators=(',',':')).encode()
    while len(j)%4:j+=b' '
    open(p,'wb').write(struct.pack('<III',0x46546C67,2,12+8+len(j)+8+len(B))+struct.pack('<II',len(j),0x4E4F534A)+j+struct.pack('<II',len(B),0x004E4942)+bytes(B))
def qm(q):
    x,y,z,w=q;return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
def mq(m):
    t=np.trace(m)
    if t>0:s=np.sqrt(t+1)*2;q=np.array([(m[2,1]-m[1,2])/s,(m[0,2]-m[2,0])/s,(m[1,0]-m[0,1])/s,s/4])
    else:
        i=int(np.argmax(np.diag(m)));j,k=(i+1)%3,(i+2)%3;s=np.sqrt(1+m[i,i]-m[j,j]-m[k,k])*2;q=np.zeros(4);q[i]=s/4;q[j]=(m[j,i]+m[i,j])/s;q[k]=(m[k,i]+m[i,k])/s;q[3]=(m[k,j]-m[j,k])/s
    return q/np.linalg.norm(q)
def ortho(m):u,_,v=np.linalg.svd(m);return u@v
def swing(a,b):   # the shortest turn taking direction a to b
    a=a/np.linalg.norm(a);b=b/np.linalg.norm(b);v=np.cross(a,b);c=float(a@b);s=np.linalg.norm(v)
    if s<1e-8:return np.eye(3)
    k=v/s;K=np.array([[0,-k[2],k[1]],[k[2],0,-k[0]],[-k[1],k[0],0]]);an=np.arctan2(s,c);return np.eye(3)+np.sin(an)*K+(1-np.cos(an))*K@K
def yaw(a):c,s=np.cos(a),np.sin(a);return np.array([[c,0,s],[0,1,0],[-s,0,c]])
J,B=load(HERO);N=J['nodes'];NI={n['name']:i for i,n in enumerate(N)};PAR={c:i for i,n in enumerate(N) for c in n.get('children',[])}
JOINTS=[N[j]['name'] for j in J['skins'][0]['joints']]
def trs(n):M=np.eye(4);M[:3,:3]=qm(n.get('rotation',[0,0,0,1]))*np.array(n.get('scale',[1,1,1]));M[:3,3]=n.get('translation',[0,0,0]);return M
RW={}
def rw(i):
    if i not in RW:RW[i]=(rw(PAR[i])@trs(N[i])) if i in PAR else trs(N[i])
    return RW[i]
for i in range(len(N)):rw(i)
TR={n:ortho(rw(NI[n])[:3,:3]) for n in JOINTS};TP={n:rw(NI[n])[:3,3] for n in JOINTS}
TDIR={n:TR[n][:,1] for n in JOINTS};LT={n:np.array(N[NI[n]].get('translation',[0,0,0])) for n in JOINTS}                         # each hero bone points along its y axis
LEG=np.linalg.norm(TP['thighL']-TP['shinL'])+np.linalg.norm(TP['shinL']-TP['footL']);HIPY=TP['hips'][1]
# hero bone: (source bone it follows, source joint it starts at, source joint it points to)
RB=lambda s:'Bip01 '+s
MAPS={'rb':{'hips':(RB('Pelvis'),RB('Pelvis'),RB('Spine2')),'spine':(RB('Spine1'),RB('Spine1'),RB('Spine2')),'chest':(RB('Spine2'),RB('Spine2'),RB('Neck')),'head':(RB('Head'),RB('Head'),RB('HeadNub')),
  **{f'{t}{s}':(RB(f'{s} {a}'),RB(f'{s} {a}'),RB(f'{s} {b}')) for s in'LR' for t,a,b in(('arm','UpperArm','Forearm'),('fore','Forearm','Hand'),('hand','Hand','Finger2'),('thigh','Thigh','Calf'),('shin','Calf','Foot'),('foot','Foot','Toe0'))},
  'pelvis':RB('Pelvis'),'lthigh':RB('L Thigh'),'rthigh':RB('R Thigh'),'lfoot':RB('L Foot'),'rfoot':RB('R Foot')},
 'cmu':{'hips':('Hips','Hips','Spine1'),'spine':('Spine','Spine','Spine1'),'chest':('Spine1','Spine1','Neck1'),'head':('Head','Head','*Head'),
  **{f'{t}{s}':(f'{S}{a}',f'{S}{a}',f'{S}{b}') for s,S in(('L','Left'),('R','Right')) for t,a,b in(('arm','Arm','ForeArm'),('fore','ForeArm','Hand'),('hand','Hand','HandIndex1'),('thigh','UpLeg','Leg'),('shin','Leg','Foot'),('foot','Foot','ToeBase'))},
  'pelvis':'Hips','lthigh':'LeftUpLeg','rthigh':'RightUpLeg','lfoot':'LeftFoot','rfoot':'RightFoot'}}
BODY=[n for n in JOINTS if not n.startswith('sc')]
class Src:
    def __init__(s,name,kind,ref=None):
        d=np.load(f'{D}/{name}.npz');s.n=[str(x) for x in d['names']];s.I={k:i for i,k in enumerate(s.n)};s.W=d['W'].astype('f8');s.fps=float(d['fps']);s.M=MAPS[kind];s.tails=d['tails'];s.rest=d['rest']
        s.W[:,:,:3,:3]/=np.linalg.norm(s.W[:,:,:3,:3],axis=2,keepdims=True);s.rest[:,:3,:3]/=np.linalg.norm(s.rest[:,:3,:3],axis=1,keepdims=True)
        s.ref=ref
    def pos(s,k,f=None):
        if k.startswith('*'):return s.refT[s.I[k[1:]]]
        return (s.refW if f is None else s.W[f])[s.I[k],:3,3]
    def at(s,t):   # world matrices at time t (seconds), rotations interpolated
        x=min(max(t*s.fps,0),len(s.W)-1);i=int(np.floor(x));j=min(i+1,len(s.W)-1);f=x-i;m=s.W[i]*(1-f)+s.W[j]*f
        m[:,:3,:3]=m[:,:3,:3]/np.linalg.norm(m[:,:3,:3],axis=1,keepdims=True);return m
def reference(s,frame=None):
    # the pose the source is matched in: one of its frames (Rocketbox: standing still) or its rest (CMU: the T pose)
    if frame is None:s.refW=s.rest.copy();s.refT=s.tails
    else:s.refW=s.W[frame].copy();s.refT=None
    s.O={}
    for b in BODY:
        drv,a,c=s.M[b];d=s.pos(c)-s.pos(a);R=s.refW[s.I[drv],:3,:3]
        if np.linalg.norm(d)<1e-6:print('zero',b,a,c)
        s.O[b]=np.linalg.inv(swing(d,TDIR[b])@R)@TR[b]
    l=s.pos(s.M['lthigh'])-s.pos(s.M['rthigh']);s.legs=np.linalg.norm(s.pos(s.M['lthigh'])-s.pos(s.M['lfoot']))
    # standing pelvis height above the floor at the reference; the floor is where the lower ankle sits (the hero's ankles are TP['footL'] up)
    s.k=LEG/s.legs;s.py=s.pos(s.M['pelvis'])[1]-min(s.pos(s.M['lfoot'])[1],s.pos(s.M['rfoot'])[1])
def floor(s):   # ankle height on the floor in the source's frames
    a=np.minimum(s.W[:,s.I[s.M['lfoot']],1,3],s.W[:,s.I[s.M['rfoot']],1,3]);return float(np.percentile(a,5))
def pose(s,m,Ry):
    # hero local rotations (x y z w) and hips position for one source frame (world matrices m), turned by Ry
    Wt={}
    for b in BODY:Wt[b]=Ry@m[s.I[s.M[b][0]],:3,:3]@s.O[b]
    q=[];inv={}
    for n in JOINTS:
        p=N[PAR[NI[n]]]['name'] if NI[n] in PAR else None
        if n.startswith('sc'):q.append(np.array(N[NI[n]].get('rotation',[0,0,0,1])));continue
        Pw=Wt.get(p,TR.get(p,np.eye(3))) if p in JOINTS else np.eye(3);q.append(mq(Pw.T@Wt[n]))
    pp=Ry@m[s.I[s.M['pelvis']],:3,3]
    # where the ankles are from the hips, through the hero's own leg bones
    an=[Wt['hips']@LT['thigh'+x]+Wt['thigh'+x]@LT['shin'+x]+Wt['shin'+x]@LT['foot'+x] for x in'LR'];s.ank.append(an);return np.array(q),pp
def facing(s,m):
    l=m[s.I[s.M['lthigh']],:3,3]-m[s.I[s.M['rthigh']],:3,3];return np.arctan2(l[2],l[0])   # turn that brings left to +x
def aimto(s,t,a,b):   # turn that points the way from joint a to joint b at time t forward (+z)
    m=s.at(t);v=m[s.I[b],:3,3]-m[s.I[a],:3,3];return np.arctan2(-v[0],v[2])
def bake(s,times,face=None,mode='rel',plant=None):
    # times: source seconds for each output frame. mode 'loop' takes the drift out, 'rel' keeps moves relative to the first frame
    if plant is None:plant='Hips' in s.I
    if face is None:face=facing(s,s.at(times[0]))
    Ry=yaw(face);Q=[];P=[];s.ank=[]
    for t in times:q,p=pose(s,s.at(t),Ry);Q.append(q);P.append(p)
    Q=np.array(Q);P=np.array(P);H=np.zeros_like(P)
    H[:,1]=HIPY+(P[:,1]-floor(s)-s.py)*s.k
    if mode=='loop':
        n=len(P)-1;dr=(P[-1]-P[0])/n;H[:,[0,2]]=(P[:,[0,2]]-P[0,[0,2]]-np.arange(n+1)[:,None]*dr[[0,2]])*s.k
        H[:,[0,2]]-=H[:-1,[0,2]].mean(0)
    else:H[:,[0,2]]=(P[:,[0,2]]-P[0,[0,2]])*s.k
    for i in range(1,len(Q)):Q[i]*=np.sign(np.sum(Q[i]*Q[i-1],axis=1))[:,None]
    if plant:   # keep the lower ankle on the floor, as the hero's rest pose has it (smoothed a little)
        A=np.array(s.ank)[:,:,1];c=TP['footL'][1]-(H[:,1]+A.min(1));k=np.ones(5)/5;c=np.convolve(np.pad(c,2,mode='edge'),k,'valid');H[:,1]+=c
    return Q,H
def cycle(s,lead='lfoot'):
    # one walk or run cycle on the spot, starting with the left foot furthest forward; first frame repeated at the end
    n=len(s.W)-1;pf=s.W[:n,s.I[s.M[lead]],:3,3]-s.W[:n,s.I[s.M['pelvis']],:3,3];st=int(np.argmax(pf[:,2]))
    # frames past the end wrap round; the source's last frame equals its first plus the travel
    W=s.W.copy();tr=W[n,s.I[s.M['pelvis']],:3,3]-W[0,s.I[s.M['pelvis']],:3,3];e2=W[:n+1].copy();e2[:,:,:3,3]+=tr;s.W=np.concatenate([W[:n],e2],0)
    Q,H=bake(s,[(st+i)/s.fps for i in range(n+1)],face=0.,mode='loop');s.W=W
    return Q,H,n/s.fps,np.hypot(tr[0],tr[2])*s.k
def loopify(Q,H,k):
    # blend the last k frames toward the first so the clip loops without a jump
    n=len(Q)
    for i in range(k):
        w=(i+1)/(k+1);j=n-k+i;w=w*w*(3-2*w);q0=Q[j];q1=Q[0]*np.sign(np.sum(Q[0]*Q[j],1))[:,None];q=q0*(1-w)+q1*w;Q[j]=q/np.linalg.norm(q,axis=1,keepdims=True);H[j]=H[j]*(1-w)+H[0]*w
    Q=np.concatenate([Q,Q[:1]*np.sign(np.sum(Q[:1]*Q[-1:],2))[...,None]]);H=np.concatenate([H,H[:1]]);return Q,H
def warp(keys,n):
    # output frame times (s) -> source times: keys [(out t, src t)...], piecewise linear
    ko=np.array([k[0] for k in keys]);ks=np.array([k[1] for k in keys]);to=np.linspace(0,ko[-1],n);return to,np.interp(to,ko,ks)
CLIPS={};G0=6.8
def add(name,Q,H,dur=None):
    t=np.arange(len(Q))/FPS
    if dur:t=np.linspace(0,dur,len(Q))
    CLIPS[name]=(t,Q,H)
# ---- Rocketbox: idle, walk, jog, sprint, sitting
idle=Src('m_idle_neutral_01','rb');reference(idle,0)
def rb(name):s=Src(name,'rb');s.O,s.k,s.py,s.legs=idle.O,idle.k,idle.py,idle.legs;return s
t=np.arange(0,8.0,1/FPS);Q,H=bake(idle,t,face=0.);Q,H=loopify(Q,H,24);add('Idle',Q,H)
info={}
for nm,src in(('Walk','m_walk_neutral'),('Run','m_run_neutral'),('Sprint','m_run_fast_01')):
    s=rb(src);Q,H,du,L=cycle(s);add(nm,Q,H,du);info[nm]=dict(dur=round(du,4),stride=round(float(L),3),speed=round(float(L/du),3))
sd=rb('m_sit_down_chair_01');su=rb('m_sit_stand_up_chair_01');si=rb('m_sit_chair_breathe_01')
# sitting down and standing up, sped up to about 1.1 and 0.9 s; seated breathing loop
# seated, the hips sit on the spot the game pins you to (the seat); standing they are in front of it
n=int(1.1*FPS)+1;Q,H=bake(sd,np.linspace(0,(len(sd.W)-1)/30,n),face=0.);sdH=H[-1].copy();H[:,[0,2]]-=sdH[[0,2]];add('SitDown',Q,H)
Q,H=bake(si,np.arange(0,6.0,1/FPS),face=0.);H[:,[0,2]]-=H[0,[0,2]];Q,H=loopify(Q,H,20);add('Sit',Q,H)
n=int(.9*FPS)+1;Q,H=bake(su,np.linspace(0,(len(su.W)-1)/30,n),face=0.);H[:,[0,2]]-=H[0,[0,2]];add('StandUp',Q,H)
# ---- CMU: the guard, punches and the kick, each re-timed to the game's moves (blender/real_moves.js T and STRIKE)
def strike(src,name,t0,hit,t1,L,S,face):
    # start in the guard, land at S seconds, back in the guard at L; the hips end where they started
    s=src;to,ts=warp([(0,t0),(S,hit),(L,t1)],int(round(L*FPS))+1);Q,H=bake(s,ts,face=face);n=len(H)-1;H[:,[0,2]]-=H[0,[0,2]]+np.arange(n+1)[:,None]/n*(H[-1,[0,2]]-H[0,[0,2]]);add(name,Q,H,L)
def apex(s,hand,t,w=.25):   # time of the furthest reach of a hand or foot near t
    ts=np.arange(t-w,t+w,1/s.fps);ch=s.M['pelvis'];best=max(ts,key=lambda x:np.linalg.norm(s.at(x)[s.I[hand],:3,3]-s.at(x)[s.I[ch],:3,3]));return best
bx=Src('13_17','cmu');reference(bx);hj=apex(bx,'LeftHand',3.0);hc=apex(bx,'RightHand',3.3);f0=aimto(bx,hj,'Spine1','LeftHand')
Q,H=bake(bx,np.arange(G0,G0+1.0,1/FPS),face=f0);Q,H=loopify(Q,H,12);H[:,[0,2]]-=H[:,[0,2]].mean(0);add('Guard',Q,H)
strike(bx,'Jab',hj-.17,hj,hj+.3,.42,.10,f0);strike(bx,'Cross',hc-.2,hc,hc+.3,.42,.13,f0)
hk=Src('14_02','cmu');reference(hk);hh=apex(hk,'LeftHand',23.4,.2);strike(hk,'Hook',hh-.25,hh,hh+.35,.5,.15,aimto(hk,hh,'Spine1','LeftHand'))
kk=Src('86_06','cmu');reference(kk);ka=apex(kk,'RightFoot',27.1,.3);strike(kk,'Kick',ka-.42,ka,ka+.5,.72,.22,aimto(kk,ka,'Hips','RightFoot'))
# ---- write: the new clips replace Idle, Walk and Run; old accessors and views for those three are dropped
keep=[a for a in J['animations'] if a['name'] not in CLIPS]
used=set()
for a in keep:
    for sm in a['samplers']:used|={sm['input'],sm['output']}
anim_acc=set()
for a in J['animations']:
    for sm in a['samplers']:anim_acc|={sm['input'],sm['output']}
# rebuild the binary: everything not only used by dropped clips, in order
acc=J['accessors'];views=J['bufferViews'];alive=[i for i in range(len(acc)) if i not in anim_acc or i in used]
vmap={};nb=bytearray();nviews=[];amap={}
for i in alive:
    a=acc[i];v=views[a['bufferView']]
    if a['bufferView'] not in vmap:
        while len(nb)%4:nb.append(0)
        o=v.get('byteOffset',0);vmap[a['bufferView']]=len(nviews);nv=dict(v);nv['byteOffset']=len(nb);nb+=B[o:o+v['byteLength']];nviews.append(nv)
    na=dict(a);na['bufferView']=vmap[a['bufferView']];amap[i]=len(amap)
nacc=[acc[i] for i in alive]
for k,a in enumerate(nacc):nacc[k]=dict(a);nacc[k]['bufferView']=vmap[a['bufferView']]
for a in keep:
    for sm in a['samplers']:sm['input']=amap[sm['input']];sm['output']=amap[sm['output']]
def put(arr,typ,mm=False):
    global nb
    while len(nb)%4:nb.append(0)
    a=np.ascontiguousarray(arr,'f4');nviews.append({'buffer':0,'byteOffset':len(nb),'byteLength':a.nbytes});nb+=a.tobytes()
    d={'bufferView':len(nviews)-1,'componentType':5126,'count':len(a),'type':typ}
    if mm:d['min']=[float(a.min())];d['max']=[float(a.max())]
    nacc.append(d);return len(nacc)-1
for name,(t,Q,H) in CLIPS.items():
    ti=put(t,'SCALAR',True);ch=[];sm=[]
    for j,n in enumerate(JOINTS):
        if n.startswith('sc'):continue
        sm.append({'input':ti,'output':put(Q[:,j],'VEC4'),'interpolation':'LINEAR'});ch.append({'sampler':len(sm)-1,'target':{'node':NI[n],'path':'rotation'}})
    sm.append({'input':ti,'output':put(H,'VEC3'),'interpolation':'LINEAR'});ch.append({'sampler':len(sm)-1,'target':{'node':NI['hips'],'path':'translation'}})
    keep.append({'name':name,'channels':ch,'samplers':sm})
J['animations']=keep;J['accessors']=nacc;J['bufferViews']=nviews;J['buffers'][0]['byteLength']=len(nb)
save(HERO,J,nb)
print(json.dumps(info));print({k:round(float(v[0][-1]),3) for k,v in CLIPS.items()});print('bin',len(nb),'bytes')
