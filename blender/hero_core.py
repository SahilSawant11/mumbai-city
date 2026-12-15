# The hero on Blender Studio's CC0 male body: plain black tee, black trousers, black boots. Reuses the rig and moves from hero.py.
# blender -b --factory-startup -P hero_core.py -- out.glb preview.png
import sys,os; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H)
SRC=open(H+'/hero.py').read(); a=SRC.index('# --- coat'); b_=SRC.index('# --- animation'); exec(SRC[:a])
import human as hu, numpy as np, math
from human import ss,G,lin,patch,obj,mod
hu.sc=bpy.context.scene
import importlib; importlib.reload(hu); from human import *
S=1.80/1.6844; b=Body('m',1,arm=((.22,.03,-1),(.16,-.17,-1)),leg=(.03,0,0),slim=.96); J=b.J; sk=lin(0x9c6845)
TEE=lin(0x17171b); TRO=lin(0x131317); BOOT=lin(0x100f10); HAIR=lin(0x15100f)
skin(b,(b.V[:,2]>1.33)&(b.arm<.5)|((b.arm>=.5)&(b.t>.40)&(b.V[:,2]<1.36)),sk,11000,beard=.16,hands=5200)
shoes(b,BOOT,lin(0x0a0a0a),.013,3000,cut=.16)
legwear(b,TRO,.95,.062,.011,((0,.074),(.12,.070),(.3,.068),(.48,.072),(.70,.084)),6500,1.1,.007,9)
top(b,TEE,.875,1.385,.60,.009,((.87,.182,.138,-.005),(1.0,.166,.126,-.008),(1.15,.160,.120,-.010),(1.25,.168,.124,-.012)),.017,tris=8000,vox=.0065,rib=lin(0x101013))
# full, short-sided hair swept back off the forehead
random.seed(3); ex=[]
for i in range(150):
    a0=random.uniform(-1.15,1.15); t=random.random(); y=-.135+.10*t; x=math.sin(a0)*.062; h,n=b.hit((x,y,b.ez+.4),(0,0,-1))
    if h is None: continue
    if h.z<b.ez+.062: continue
    l=random.uniform(.030,.048); P=[(*(h-n*.004),.0075,.005),(*(h+n*.014+Ve((x*.05,.10*l,0))),.0085,.0055),(*(h+n*.019+Ve((x*.25,.55*l,-.001))),.0070,.0045),(*(h+n*.010+Ve((x*.4,.95*l,-.006))),.0015,.0012)]; ex.append(loft(P,6,2))
hairdo(b,HAIR,.009,.018,ex,.0042,9000,20,.0020,recede=.004,smooth=1)
bpy.ops.object.select_all(action='DESELECT')
body=done('HeroMesh',0,S)
# shading baked into the colours
me=body.data; u=me.uv_layers['UV1']; c=me.color_attributes['Col']; ao={}
for l in me.loops: ao[l.vertex_index]=u.data[l.index].uv[1]
for i,k in ao.items(): q=c.data[i].color; c.data[i].color=(*[x*k**.8 for x in q[:3]],1)
while me.uv_layers: me.uv_layers.remove(me.uv_layers[0])
# rig: move the joints to this body, then weight the cloth from the skin under it
act(rig); bpy.ops.object.mode_set(mode='EDIT'); E=rig.data.edit_bones; q=lambda v,x=1:Ve((v[0]*x,v[1],v[2]))*S
for s,x in (('L',1),('R',-1)):
    for n,p,r in (('arm','sh','el'),('fore','el','wr'),('hand','wr','tip'),('thigh','hip','kn'),('shin','kn','an'),('foot','an','toe')): e=E[n+s]; e.use_connect=False; e.head=q(J[p],x); e.tail=q(J[r],x)
bpy.ops.object.mode_set(mode='OBJECT')
z=b.V[:,2]*S; A=b.arm; L=b.leg; n=len(z); B=['hips','spine','chest','head']+[k+s for k in('arm','fore','hand','thigh','shin','foot') for s in 'LR']; M=np.zeros((n,len(B))); ix={k:i for i,k in enumerate(B)}
tr=1-np.clip(A+L,0,1); s1=ss(1.0,1.12,z); s2=ss(1.16,1.32,z); s3=ss(1.50,1.60,z-.25*(b.V[:,1])); M[:,0]=tr*(1-s1); M[:,1]=tr*s1*(1-s2); M[:,2]=tr*s2*(1-s3); M[:,3]=tr*s3
el=ss(.86,1.14,b.t); wr=ss(1.90,2.08,b.t); kn=ss(J['kn'][2]+.06,J['kn'][2]-.06,b.V[:,2]); an=ss(.14,.075,b.V[:,2])
for s,x in (('L',1),('R',-1)):
    m=(b.sg==x)
    for k,w in (('arm',A*(1-el)),('fore',A*el*(1-wr)),('hand',A*wr),('thigh',L*(1-kn)),('shin',L*kn*(1-an)),('foot',L*an)): M[:,ix[k+s]]=w*m
# soften the shoulder and the groin
adj=[[] for _ in range(n)]
for f in b.F:
    for i in range(len(f)): adj[f[i]].append(f[i-1]); adj[f[i-1]].append(f[i])
I=np.array([i for i,a in enumerate(adj) for _ in a]); Jn=np.array([j for a in adj for j in a]); dg=np.bincount(I,minlength=n)[:,None]
for _ in range(26):
    X=np.zeros_like(M); np.add.at(X,I,M[Jn]); M=.4*M+.6*X/np.maximum(dg,1)
body.vertex_groups.clear()
for k in B: body.vertex_groups.new(name=k)
for v in me.vertices:
    w=np.zeros(len(B)); t=0
    for _,i,d in b.kd.find_n(v.co/S,10): k=1/(d+.006)**2; w+=M[i]*k; t+=k
    w/=t; o=np.argsort(-w)[:4]; t=w[o].sum()
    for i in o:
        if w[i]/t>.01: body.vertex_groups[int(i)].add([v.index],float(w[i]/t),'REPLACE')
print('HERO',len(me.vertices)); sc=bpy.context.scene; body.parent=rig; k=body.modifiers.new('Armature','ARMATURE'); k.object=rig
exec(SRC[b_:])
