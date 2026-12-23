# The creator's body, Icarus: his face and body (assets/real/bodies/him-tee) with a long black robe open at the chest, a wrap from the left
# shoulder to the right hip, loose sleeves and dark curls, all made here and skinned to the hero skeleton. The wings are blender/real_wings.js.
#   blender -b --factory-startup -P blender/icarus_build.py     (after bodies_build.py and basics_build.py)
# Out: assets/real/bodies/icarus: hero.glb (body, head, robe, curls) and its pictures (the tee painted out as skin).
import bpy,os,sys,shutil,numpy as np
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));sys.path.insert(0,ROOT+'/blender')
from body_lib import img,save,skin_mask,skin_mean
S=ROOT+'/assets/real/bodies/him-tee/';O=ROOT+'/assets/real/bodies/icarus/';os.makedirs(O,exist_ok=True);rng=np.random.default_rng(7)
# ---- pictures: the shirt becomes skin, the shoes dark leather
c=img(S+'body_c.webp');h,w=c.shape[:2];v,u=np.mgrid[0:h,0:w];u=(u+.5)/w;v=1-(v+.5)/h;sk=skin_mean(c,skin_mask(c))
m=((u>.31)&(u<.69)&(v<.90))|(((u<.315)|(u>.685))&(v>.435)&(v<.585));n=img(S+'body_n.webp');i=(np.arange(h)*n.shape[0]/h).astype(int);f=np.clip(1+(n[i][:,i,1]-.5)*.5,.8,1.15)
c[m,:3]=(sk*f[m][:,None]);a=((u<.32)|(u>.68))&(v<.46);c[a,:3]=.03;save(np.clip(c,0,1),O+'body_c')
for q in('body_n','head_c','head_n'):
    for e in('','-phone'):shutil.copy(S+q+e+'.webp',O+q+e+'.webp')
# ---- the body it goes round, in the game's axes: x to his left, y up, z forward
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=S+'hero.glb');arm=next(o for o in bpy.data.objects if o.type=='ARMATURE')
M={o.data.materials[0].name.split('.')[0]:o for o in bpy.data.objects if o.type=='MESH' and o.data.materials};bpy.data.objects.remove(M.pop('hair'))
def pts(o):
    W=np.array(o.matrix_world);P=np.array([x.co[:] for x in o.data.vertices])@W[:3,:3].T+W[:3,3];return np.stack([P[:,0],P[:,2],-P[:,1]],1)
bo=M['body'];P=pts(bo);GN=[g.name for g in bo.vertex_groups];G=np.zeros((len(P),len(GN)))
for x in bo.data.vertices:
    for g in x.groups:G[x.index,g.group]=g.weight
armw=sum(G[:,i] for i,n in enumerate(GN) if n[:3]in('arm','for','han'));T=P[armw<.45]
NA=120;th=np.arange(NA)/NA*2*np.pi;D=np.stack([np.sin(th),np.cos(th)],1)   # 0 is straight ahead, a quarter turn is his left
def hull(y,dy=.05):
    q=T[np.abs(T[:,1]-y)<dy][:,[0,2]];s=(q@D.T).max(0);r=np.full(NA,9.)
    for k in range(-24,25):r=np.minimum(r,np.roll(s,-k)/np.cos(k/NA*2*np.pi))
    return r
ys=np.linspace(.04,1.56,77);R=np.stack([hull(y) for y in ys])
for i in range(len(ys)-2,-1,-1):
    if ys[i]<1.02:R[i]=np.maximum(R[i],R[i+1]*1.002)          # from the hips down it hangs, never in again
def rad(y,a):
    fy=np.clip((y-ys[0])/(ys[1]-ys[0]),0,len(ys)-1.001);i=fy.astype(int);t=fy-i;fa=(a/(2*np.pi)*NA)%NA;j=fa.astype(int)%NA;k=(j+1)%NA;s=fa-np.floor(fa)
    return (R[i,j]*(1-s)+R[i,k]*s)*(1-t)+(R[i+1,j]*(1-s)+R[i+1,k]*s)*t
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
wrap=lambda a:(a+np.pi)%(2*np.pi)-np.pi
ridge=lambda x:1-np.abs(np.sin(x))**.7
def folds(a,y):
    lo=sm(1.0,.25,y);hang=ridge(a*7+np.sin(a*3)*1.3+y*.7)*.022+ridge(a*11.5+1.7+np.sin(a*2+1)*1.6)*.014+np.sin(a*4+y*2.2)*.012
    up=ridge((np.sin(a)*.8+y*1.25)*13+np.sin(a*2)*.8)*.011;return hang*lo*1.35+up*(1-lo)
# over the shoulders it follows the slope up to the neck
def surf(a,y,off):r=rad(np.minimum(y,1.49),a)*(1-.24*sm(1.43,1.56,y)*np.abs(np.sin(a))**1.5)+off;return np.stack([np.sin(a)*r,y,np.cos(a)*r],-1)
MS=[]
def grid(V,closed):
    n,m=V.shape[:2];F=[]
    for i in range(n-1):
        for j in range(m if closed else m-1):F.append((i*m+j,(i+1)*m+j,(i+1)*m+(j+1)%m,i*m+(j+1)%m))
    return V.reshape(-1,3),F
def legw(p):
    # hips above, thighs and shins below; soft across the middle so the cloth spans the stride
    y=p[:,1];l=sm(-.13,.13,p[:,0]);t=sm(1.0,.62,y)*.85;s=sm(.62,.36,y)*t;W={k:np.zeros(len(p)) for k in GN};W['thighL']=(t-s)*l;W['thighR']=(t-s)*(1-l);W['shinL']=s*l;W['shinR']=s*(1-l)
    u=1-t;sp=sm(1.05,1.2,y);ch=sm(1.22,1.38,y);W['chest']=u*ch;W['spine']=u*(1-ch)*sp;W['hips']=u*(1-ch)*(1-sp);return W
# ---- the robe: hung round the hull, a deep V at the front
A=np.arange(NA)/NA*2*np.pi;K=70;t=np.linspace(0,1,K)[:,None]**.92;af=np.abs(wrap(A))
top=1.515-.235*(1-sm(.0,.62,af))+.015*sm(2.,3.,af);Y=top[None]*(1-t)+.075*t;AA=np.broadcast_to(A,Y.shape);V=surf(AA,Y,.018+folds(AA,Y)+.075*sm(.95,.1,Y)+.02*sm(.6,.0,(top[None]-Y)*8))
Y2=Y+0;V[...,1]+=np.sin(AA*5)*.012*t;MS.append((*grid(V,True),legw))
# ---- the wrap: a band of deep folds, left shoulder to right hip, round the back
K=15;t=np.linspace(-1,1,K)[:,None];yc=1.285+.225*np.cos(A-1.2);wd=.085+.035*np.sin(A*2+1)**2;Y=yc[None]+t*wd[None];AA=np.broadcast_to(A,Y.shape)
V=surf(AA,np.minimum(Y,1.56),.034+.022*sm(1.38,1.48,Y)+.022*(1-t**2)+ridge(t*5.2+np.sin(A*3)*.5)*.013+.006*np.sin(A*9)[None]);MS.append((*grid(V,True),legw))
# ---- the sleeves: round each arm, wide and hanging at the forearm
J=dict(arm=(.185,1.469,.005),fore=(.249,1.165,-.004),hand=(.291,.893,.042))
for sx,sd in((1,'L'),(-1,'R')):
    a,f,hn=[np.array(J[k])*[sx,1,1] for k in('arm','fore','hand')];a0=a+np.array([-sx*.10,.030,-.01]);a1=a+np.array([sx*.004,-.010,0]);K=34;N=30;t=np.linspace(0,1,K);kx=[0,.16,.58,1.];he=f+(hn-f)*.80;C=np.stack([np.interp(t,kx,[a0[q],a1[q],f[q],he[q]]) for q in range(3)],1)
    for _ in range(3):C[1:-1]=(C[:-2]+2*C[1:-1]+C[2:])/4
    ph=np.arange(N)/N*2*np.pi
    r=.098-.012*sm(.1,.4,t)+.040*sm(.4,1,t);ax=np.gradient(C,axis=0);ax/=np.linalg.norm(ax,axis=1)[:,None];e1=np.cross(ax,[0,0,1.]);e1/=np.linalg.norm(e1,axis=1)[:,None];e2=np.cross(e1,ax)
    rr=r[:,None]*(1+.10*ridge(ph[None]*3+t[:,None]*6+sx)+.05*np.sin(ph[None]*5+t[:,None]*14));V=C[:,None]+(e1[:,None]*np.cos(ph)[None,:,None]+e2[:,None]*np.sin(ph)[None,:,None])*rr[...,None]
    V[...,1]-=(sm(.5,1,t)**2)[:,None]*.05*(1-np.sin(ph))[None]*.5
    def wt(p,sd=sd,t=np.repeat(t,N)):
        W={k:np.zeros(len(p)) for k in GN};ch=1-sm(.0,.22,t);fo=sm(.45,.64,t);W['chest']=ch;W['arm'+sd]=(1-ch)*(1-fo);W['fore'+sd]=(1-ch)*fo;return W
    MS.append((*grid(V,True),wt))
def mesh(name,parts):
    V=[];F=[];W={k:[] for k in GN}
    for v,f,wf in parts:
        o=sum(map(len,V));V.append(v);F+=[tuple(i+o for i in q) for q in f];q=wf(v)
        for k in GN:W[k].append(q[k])
    V=np.concatenate(V);me=bpy.data.meshes.new(name);me.from_pydata([(p[0],-p[2],p[1]) for p in V],[],F);me.update()
    for p in me.polygons:p.use_smooth=True
    o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o);me.materials.append(bpy.data.materials.new(name));tot=sum(np.concatenate(W[k]) for k in GN)
    for k in GN:
        x=np.concatenate(W[k])/np.maximum(tot,1e-6);g=o.vertex_groups.new(name=k)
        for i in np.where(x>.004)[0]:g.add([int(i)],float(x[i]),'REPLACE')
    mw=o.matrix_world.copy();o.parent=arm;o.matrix_world=mw;d=o.modifiers.new('a','ARMATURE');d.object=arm;return o
# outside faces outwards
def orient(v,f,cx):
    q=np.array(f[len(f)//2]);n=np.cross(v[q[1]]-v[q[0]],v[q[2]]-v[q[0]]);d=v[q].mean(0)-cx;return f if n@d>0 else [x[::-1] for x in f]
MS=[(v,orient(v,f,v.mean(0)*[1,0,1]+[0,v[np.array(f[len(f)//2])].mean(0)[1],0]),w_) for v,f,w_ in MS];robe=mesh('robe',MS)
# ---- the curls: locks from the scalp, falling to the jaw, each a loose corkscrew
H=pts(M['head']);tr=np.array([[f.vertices[0],f.vertices[k],f.vertices[k+1]] for f in M['head'].data.polygons for k in range(1,len(f.vertices)-1)]);tr=tr[H[tr][:,:,1].min(1)>1.60];w3=rng.dirichlet([1,1,1],(len(tr),6));H=np.concatenate([H,np.einsum('tkj,tjc->tkc',w3,H[tr]).reshape(-1,3)]);cy=1.705;sk_=H[(H[:,1]>1.70)&(np.abs(H[:,0])<.06)];z0,z1=sk_[:,2].min(),sk_[:,2].max();c0=np.array([0,cy,(z0+z1)/2]);E=np.array([np.abs(H[H[:,1]>1.70][:,0]).max()+.002,H[:,1].max()-cy+.004,(z1-z0)/2+.004]);print('skull',E.round(3),c0.round(3))
q=H[(H[:,1]>1.66)]-c0;ok=~((q[:,2]>.045)&(q[:,1]<.062))&(q[:,1]>-.055)&(np.linalg.norm(q/E,axis=1)>.72);q=q[ok];sel=[];d=np.full(len(q),9.)
k=int(np.argmax(q[:,1]))
for _ in range(min(460,len(q)-1)):sel.append(k);d=np.minimum(d,np.linalg.norm(q-q[k],axis=1));k=int(np.argmax(d*(.8+.4*rng.random(len(q)))))
CP=[]
for k in sel:
    p=q[k]+c0;o=q[k]/np.linalg.norm(q[k]);sd=np.sign(p[0]) if abs(p[0])>.02 else rng.choice([-1,1]);front=sm(.0,.07,q[k][2]);up=sm(.02,.11,q[k][1]);L=(.13+.08*rng.random())*(1+.25*up)*(1-.12*front);n=13;st=L/n
    v=o*.55+np.array([sd*(.35+.75*front),0,-.25*front])+rng.normal(0,.18,3);pc=[];x=p-o*.004;ph=rng.random()*6.28;wv=1.1+rng.random()*.9;am=.006+.006*rng.random();lift=.006+.022*rng.random()
    for i in range(n+1):
        t=i/n;v=v+np.array([0,-1,0])*.22+rng.normal(0,.07,3);v/=np.linalg.norm(v);x=x+v*st;e=(x-c0)/(E+lift);l=np.linalg.norm(e)
        if l<1 and x[1]>1.60:x=c0+(x-c0)/l
        elif l>1.12 and x[1]>1.62:x=c0+(x-c0)*(1.12/l)
        # part round the face
        if x[2]-c0[2]>.045 and x[1]<c0[1]+.055 and abs(x[0])<.070:x[0]=sd*.070
        if x[2]-c0[2]>.05 and x[1]<c0[1]+.09 and x[0]*sd<.03:break
        s_=np.cross(v,[.3,.1,1.]);s_/=np.linalg.norm(s_);b=np.cross(v,s_);r=am*sm(0,.4,t);pc.append(x+s_*np.cos(ph+t*wv*6.28)*r+b*np.sin(ph+t*wv*6.28)*r)
    if len(pc)<n+1:continue
    pc=np.array(pc);ax=np.gradient(pc,axis=0);ax/=np.linalg.norm(ax,axis=1)[:,None];e1=np.cross(ax,[.21,.35,.9]);e1/=np.linalg.norm(e1,axis=1)[:,None];e2=np.cross(ax,e1);t=np.linspace(0,1,n+1)
    # flat, tapering locks
    r=(.0105+.005*rng.random())*np.minimum(1,.55+t*2)*(1-t**2.2*.96);N=3;a=np.arange(N)/N*2*np.pi;V=pc[:,None]+(e1[:,None]*np.cos(a)[None,:,None]*1.35+e2[:,None]*np.sin(a)[None,:,None]*.5)*r[:,None,None]
    v2,f=grid(V,True);CP.append((v2,f,lambda p:{g:(np.ones(len(p)) if g=='head' else np.zeros(len(p))) for g in GN}))
CP=[(v,orient(v,f,v.mean(0)),w_) for v,f,w_ in CP];curl=mesh('curls',CP)
for ob,k in((M['body'],'body'),(M['head'],'head')):ob.data.materials[0].name=k
bpy.ops.object.select_all(action='SELECT');bpy.ops.export_scene.gltf(filepath=O+'hero.glb',export_format='GLB',export_animations=False,export_materials='EXPORT',export_image_format='NONE',export_yup=True,use_selection=True)
print('WROTE icarus',os.path.getsize(O+'hero.glb'),'robe',len(robe.data.polygons)*2,'curls',len(curl.data.polygons)*2)
