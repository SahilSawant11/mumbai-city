# Fight motions for the crowd (marine-drive.html), made from the crowd's own recorded motions, no Blender needed:
#   python3 blender/people_fight.py   ->  assets/real/people/fight.bin (+ prints the clip table for blender/real_moves.js)
# people.bin keeps, for every person, bone and frame, where the bone has moved its part of the body (a rotation and an offset).
# Joints are found where two neighbouring bones always agree (least squares over all recorded frames); new frames are then
# posed from the idle and walk frames by turning whole limbs about their joints (each limb pointed a set way, as for the hero
# in blender/real_moves.js: x the person's left, y up, z forward). The new frames follow on from people.bin's last frame, so
# the page adds them to the same motion texture. Clips: fguard (fists up, bobbing), fwalk (walk with fists up), fpunch (a right
# cross), fhit (head snaps back, a step back), fdown (lying limp, with the body tipped over by the page).
import json,os,numpy as np
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));D=ROOT+'/assets/real/people/'
J=json.load(open(D+'people.json'));B=open(D+'people.bin','rb').read();NB=J['nb'];W=J['w']
n=J['w']*J['h']*4;raw=np.frombuffer(B,np.int16,n).astype('f8')/32767.;NF=len(raw)//(NB*8);M=raw[:NF*NB*8].reshape(NF,NB,2,4)
def rot(q):
  x,y,z,w=[q[...,i] for i in range(4)]
  return np.stack([np.stack([1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],-1),np.stack([2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],-1),np.stack([2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)],-1)],-2)
def quat(m):
  t=m[0,0]+m[1,1]+m[2,2]
  if t>0:s=np.sqrt(t+1)*2;q=[(m[2,1]-m[1,2])/s,(m[0,2]-m[2,0])/s,(m[1,0]-m[0,1])/s,s/4]
  elif m[0,0]>m[1,1] and m[0,0]>m[2,2]:s=np.sqrt(1+m[0,0]-m[1,1]-m[2,2])*2;q=[s/4,(m[0,1]+m[1,0])/s,(m[0,2]+m[2,0])/s,(m[2,1]-m[1,2])/s]
  elif m[1,1]>m[2,2]:s=np.sqrt(1+m[1,1]-m[0,0]-m[2,2])*2;q=[(m[0,1]+m[1,0])/s,s/4,(m[1,2]+m[2,1])/s,(m[0,2]-m[2,0])/s]
  else:s=np.sqrt(1+m[2,2]-m[0,0]-m[1,1])*2;q=[(m[0,2]+m[2,0])/s,(m[1,2]+m[2,1])/s,s/4,(m[1,0]-m[0,1])/s]
  q=np.array(q);return q/np.linalg.norm(q)
R=rot(M[:,:,0,:]);T=M[:,:,1,:3]*4
# the skeleton (same order for every person): parent of each bone; fingers and toes follow their hand or foot
PAR={1:0,2:1,3:2,4:3,5:4,6:4,7:6,8:7,9:8,25:4,26:25,27:26,28:27,44:1,45:44,46:45,47:46,48:1,49:48,50:49,51:50}
for b in range(10,25):PAR[b]=9
for b in range(29,44):PAR[b]=28
def depth(b):
  d=0
  while b in PAR:b=PAR[b];d+=1
  return d
ORDER=sorted(range(52),key=depth)
def joint(o,c,p):
  A=(R[:,o+c]-R[:,o+p]).reshape(-1,3);b=(T[:,o+p]-T[:,o+c]).reshape(-1);return np.linalg.lstsq(A,b,rcond=None)[0]
# limb segments: bone -> (proximal joint, distal joint) in the rest space; the left arm uses the right arm's joints mirrored
LIMB={'armL':7,'foreL':8,'armR':26,'foreR':27,'thighL':44,'shinL':45,'thighR':48,'shinR':49}
TURN={'hips':1,'spine':2,'chest':3,'head':5}
def skeleton(P):
  o=P*52;j={b:joint(o,b,PAR[b]) for b in PAR}
  j[16]=joint(o,16,9);j[35]=joint(o,35,28)
  mi=lambda v:np.array([-v[0],v[1],v[2]])
  for l,r in((7,26),(8,27),(9,28),(16,35)):j[l]=mi(j[r])
  seg={7:(j[7],j[8]),8:(j[8],j[9]),26:(j[26],j[27]),27:(j[27],j[28]),44:(j[44],j[45]),45:(j[45],j[46]),48:(j[48],j[49]),49:(j[49],j[50])}
  return j,seg
def eul(a):
  x,y,z=a;cx,sx,cy,sy,cz,sz=np.cos(x),np.sin(x),np.cos(y),np.sin(y),np.cos(z),np.sin(z)
  Rx=np.array([[1,0,0],[0,cx,-sx],[0,sx,cx]]);Ry=np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]]);Rz=np.array([[cz,-sz,0],[sz,cz,0],[0,0,1]]);return Ry@Rx@Rz
def onto(v,d):
  v=v/np.linalg.norm(v);d=np.array(d,'f8');d=d/np.linalg.norm(d);c=np.cross(v,d);s=np.linalg.norm(c);k=np.dot(v,d)
  if s<1e-8:return np.eye(3)
  K=np.array([[0,-c[2],c[1]],[c[2],0,-c[0]],[-c[1],c[0],0]])/s;a=np.arctan2(s,k);return np.eye(3)+np.sin(a)*K+(1-np.cos(a))*K@K
def posed(P,f,pose,w=1.):
  """frame f of person P with the pose laid over it: returns new rotations and offsets for its 52 bones"""
  o=P*52;j,seg=skeleton_cache[P];A={};out_R=np.zeros((52,3,3));out_T=np.zeros((52,3))
  for b in ORDER:
    Ra,ta=A[PAR[b]] if b in PAR else (np.eye(3),np.array([0,-pose.get('drop',0)*w,0]))
    Rf,Tf=R[f,o+b],T[f,o+b]
    if b in PAR:
      Jw=Ra@(Rf@j[b]+Tf)+ta;D=None
      tn=[k for k,v in TURN.items() if v==b];lb=[k for k,v in LIMB.items() if v==b]
      if tn and tn[0] in pose:D=eul(np.array(pose[tn[0]])*w)
      elif lb and lb[0] in pose:p0,p1=seg[b];v=Ra@Rf@(p1-p0);d=np.array(pose[lb[0]],'f8');d=d/np.linalg.norm(d);vn=v/np.linalg.norm(v);dd=vn+(d-vn)*w;D=onto(v,dd)
      if D is not None:Ra,ta=D@Ra,D@(ta-Jw)+Jw
    A[b]=(Ra,ta);out_R[b]=Ra@Rf;out_T[b]=Ra@Tf+ta
  return out_R,out_T
# ---- poses (same frame and numbers as the hero's in blender/real_moves.js)
GUARD=dict(thighL=[.12,-.95,.3],shinL=[.04,-1,-.04],thighR=[-.12,-.95,-.24],shinR=[-.04,-1,-.3],armL=[.3,-.68,.45],foreL=[-.28,.78,.55],armR=[-.32,-.72,.3],foreR=[.3,.8,.5],hips=[0,-.28,0],chest=[.06,-.08,0],head=[.04,.34,0],drop=.08)
ARMS={k:GUARD[k] for k in('armL','foreL','armR','foreR')}
CRS0=dict(GUARD,armR=[-.4,-.6,-.1],foreR=[.12,.85,.35],chest=[.04,-.3,0],hips=[0,-.4,0],head=[.04,.68,0],drop=.11)
CRS=dict(GUARD,armR=[-.06,.08,1],foreR=[-.02,.06,1],chest=[.14,.5,0],hips=[0,.15,0],head=[.06,-.62,0],spine=[.14,0,0],thighR=[-.1,-.96,-.32],shinR=[0,-1,-.12],thighL=[.12,-.88,.42],shinL=[.04,-1,.04],drop=.12)
HIT0=dict(head=[-.65,.2,0],spine=[-.38,0,0],chest=[0,.25,0],armL=[.75,-.1,.35],foreL=[.4,.6,.3],armR=[-.7,-.25,.5],foreR=[-.3,.5,.5],thighR=[-.1,-.92,-.38],shinR=[0,-1,-.15],thighL=[.1,-.98,.1],shinL=[0,-1,0],drop=.06)
HIT1=dict(head=[-.22,0,0],spine=[-.14,0,0],chest=[0,0,0],armL=[.5,-.6,.3],foreL=[.3,-.2,.8],armR=[-.5,-.6,.3],foreR=[-.3,-.2,.8],thighR=[-.1,-.97,-.2],shinR=[0,-1,-.05],thighL=[.1,-.97,.05],shinL=[0,-1,0],drop=.04)
DOWN=dict(armL=[.85,.45,.1],foreL=[.5,.85,.15],armR=[-.8,.5,-.1],foreR=[-.4,.9,.1],thighL=[.18,-.9,.32],shinL=[.05,-1,-.25],thighR=[-.1,-.97,.1],shinR=[0,-1,.05],head=[-.25,.3,0])
TURNS=('hips','spine','chest','head')
def mix(A,Bp,k):
  o={}
  for n in set(A)|set(Bp):
    a,b=A.get(n),Bp.get(n)
    if n=='drop':o[n]=(a or 0)+((b or 0)-(a or 0))*k
    elif a is not None and b is not None:o[n]=list(np.array(a)+(np.array(b)-np.array(a))*k)
    elif n in TURNS:z=[0,0,0];o[n]=list(np.array(a or z)+(np.array(b or z)-np.array(a or z))*k)
    else:o[n]=a if a is not None else b
  return o
ease=lambda x:0 if x<=0 else 1 if x>=1 else x*x*(3-2*x);snap=lambda x:0 if x<=0 else 1 if x>=1 else 1-(1-x)**3
def seq(K,t):
  if t<=K[0][0]:return K[0][1]
  for i in range(1,len(K)):
    if t<K[i][0]:a,A=K[i-1][:2];b,Bp=K[i][:2];e=K[i][2] if len(K[i])>2 else '';k=(t-a)/(b-a);return mix(A,Bp,snap(k) if e=='o' else ease(k))
  return K[-1][1]
CL=J['clips'];I0,WK=CL['idle'][0],CL['walk']
NEUT={}  # nothing laid over: the recorded frame
CLIPS=[('fguard',[(I0+k,GUARD,1.) for k in range(8)],1.25),
  ('fwalk',[(WK[0]+k,ARMS,1.) for k in range(WK[1])],0),
  ('fpunch',[(I0,seq([[0,GUARD],[.08,CRS0],[.16,CRS,'o'],[.26,CRS],[.5,GUARD]],k*.5/12),1.) for k in range(12)],0),
  ('fhit',[(I0,seq([[0,HIT1],[.06,HIT0,'o'],[.28,HIT1],[.55,HIT1]],k*.55/10),1.-max(0,(k-6)/4)*.8) for k in range(10)],0),
  ('fdown',[(I0+k,DOWN,1.) for k in range(4)],.6)]
skeleton_cache={P:skeleton(P) for P in range(NB//52)}
if __name__=='__main__':
  frames=[];table={};f0=NF
  for name,F,sp in CLIPS:
    table[name]=[f0+len(frames),len(F),sp]
    for f,pose,w in F:
      fr=np.zeros((NB,2,4))
      for P in range(NB//52):
        Rn,Tn=posed(P,f,pose,w)
        for b in range(52):fr[P*52+b,0]=quat(Rn[b]);fr[P*52+b,1,:3]=Tn[b]/4
      frames.append(fr)
  a=np.clip(np.round(np.array(frames)*32767),-32767,32767).astype('<i2');open(D+'fight.bin','wb').write(a.tobytes())
  print('fight.bin',a.nbytes,'bytes; clips',json.dumps(table))
