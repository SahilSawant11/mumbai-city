# Shared tools: dress and repose Blender Studio's CC0 human base meshes (blender/src/human_m.npz, human_f.npz)
import bpy, bmesh, math, random, os, numpy as np
from mathutils import Vector as Ve, noise
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
pi=math.pi; HERE=os.path.dirname(os.path.abspath(__file__)); sc=bpy.context.scene
def lin(h): return tuple(((h>>s&255)/255)**2.2 for s in (16,8,0))
def ss(a,b,x): t=np.clip((np.asarray(x,float)-a)/(b-a),0,1); return t*t*(3-2*t)
def G(x,s): return np.exp(-(np.asarray(x,float)/s)**2)
def mix(a,b,t): return tuple(x+(y-x)*t for x,y in zip(a,b))
W='tint'
mat=bpy.data.materials.new('Paint'); mat.use_nodes=True
_b=next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED'); _c=mat.node_tree.nodes.new('ShaderNodeVertexColor'); _c.layer_name='Col'; mat.node_tree.links.new(_c.outputs[0],_b.inputs['Base Color']); _b.inputs['Roughness'].default_value=.8
JT=dict(m=dict(sh=(.180,-.005,1.365),el=(.290,.002,1.095),wr=(.376,-.078,.862),tip=(.42,-.11,.77),hip=(.092,-.005,.885),kn=(.135,.008,.47),an=(.176,.055,.10),toe=(.20,-.08,.03),eye=1.5737,eyx=.0329,mouth=1.500,
    xb=((.6,.30),(.78,.28),(.9,.25),(1.02,.21),(1.10,.19),(1.14,.186),(1.18,.172),(1.22,.160),(1.26,.155),(1.34,.150),(1.45,.142))),
  f=dict(sh=(.150,.005,1.335),el=(.234,.025,1.075),wr=(.343,-.027,.862),tip=(.385,-.075,.77),hip=(.090,-.005,.87),kn=(.112,0,.46),an=(.126,.042,.10),toe=(.145,-.08,.03),eye=1.5344,eyx=.0329,mouth=1.4675,
    xb=((.6,.28),(.78,.26),(.9,.226),(1.02,.167),(1.10,.150),(1.14,.148),(1.18,.132),(1.22,.126),(1.30,.122),(1.45,.116))))
def rotm(a,b):
    q=Ve(a).normalized().rotation_difference(Ve(b).normalized()); return np.array(q.to_matrix())
class Body:
    """posed copy of the base mesh, with limb parameters kept per vertex"""
    def __init__(s,kind,lod=0,arm=((.20,.03,-1),(.08,-.20,-1)),leg=(.018,0,0),splay=.10,slim=1.0):
        d=np.load(HERE+'/src/human_%s.npz'%kind); s.k=kind; s.V0=d['v%d'%lod].astype(float); s.F=[tuple(int(i) for i in f if i>=0) for f in d['f%d'%lod]]; s.eyes=[d['eL'].astype(float),d['eR'].astype(float)]; s.ef=[tuple(int(i) for i in f if i>=0) for f in d['ef']]
        J={k:np.array(v,float) if isinstance(v,tuple) and k!='xb' else v for k,v in JT[kind].items()}; s.J0=J; V=s.V0; x,y,z=abs(V[:,0]),V[:,1],V[:,2]; sg=np.where(V[:,0]>=0,1,-1)
        xb=np.interp(z,[a for a,_ in J['xb']],[b for _,b in J['xb']]); bw=.004+.030*ss(1.12,1.28,z); s.arm=ss(xb-bw,xb+bw,x)*(z<1.5)*(z>.55)
        P=np.stack([x,y,z],1)
        def pr(a,b): u=b-a; return (P-a)@u/(u@u)
        ta,tf,th=pr(J['sh'],J['el']),pr(J['el'],J['wr']),pr(J['wr'],J['tip']); s.t=np.where(ta<1,ta,np.where(tf<1,1+np.maximum(tf,0),2+np.maximum(th,0)))   # along the arm: 0 shoulder, 1 elbow, 2 wrist
        wf=ss(.88,1.12,np.where(ta<.8,ta,np.maximum(ta,0)))*s.arm; wh=ss(.92,1.10,tf)*wf
        s.leg=ss(J['hip'][2]+.07,J['hip'][2]-.10,z)*(1-s.arm)*ss(0,.016,x); ws=ss(J['kn'][2]+.06,J['kn'][2]-.06,z)*s.leg; wo=ss(.135,.075,z)*s.leg
        # joint targets
        A1,A2=np.array(arm[0],float),np.array(arm[1],float); L=lambda a,b:np.linalg.norm(b-a)
        N={'sh':J['sh'].copy()}; N['el']=N['sh']+A1/np.linalg.norm(A1)*L(J['sh'],J['el']); N['wr']=N['el']+A2/np.linalg.norm(A2)*L(J['el'],J['wr']); Ra,Rf=rotm(J['el']-J['sh'],A1),rotm(J['wr']-J['el'],A2)
        N['tip']=N['wr']+Rf@(J['tip']-J['wr'])
        T=J['kn']-J['hip']; T=np.array([leg[0]*abs(T[2]),T[1],T[2]]); S=J['an']-J['kn']; S=np.array([leg[1]*abs(S[2]),S[1],S[2]])
        N['hip']=J['hip'].copy(); N['kn']=N['hip']+T/np.linalg.norm(T)*L(J['hip'],J['kn']); N['an']=N['kn']+S/np.linalg.norm(S)*L(J['kn'],J['an']); Rt,Rs=rotm(J['kn']-J['hip'],T),rotm(J['an']-J['kn'],S)
        c,n=math.cos(-splay),math.sin(-splay); Ro=np.array([[c,-n,0],[n,c,0],[0,0,1]]); N['toe']=N['an']+Ro@(J['toe']-J['an'])
        X=lambda R,a,b:(P-J[a])@R.T+N[b if b else a]
        Q=P.copy(); up=X(Ra,'sh',None); fo=X(Rf,'el',None); w=s.arm[:,None]; f=wf[:,None]; Q=P*(1-w)+up*(w-f)+fo*f
        tg=X(Rt,'hip',None); sh=X(Rs,'kn',None); ft=X(Ro,'an',None); l=s.leg[:,None]; k=ws[:,None]; o=wo[:,None]; Q=Q+(tg*(l-k)+sh*(k-o)+ft*o)-P*l
        Q[:,0]*=sg; lo=Q[:,2].min(); Q[:,2]-=lo; sl=1-(1-slim)*ss(1.44,1.37,z); Q[:,0]*=sl; Q[:,1]*=1-(1-sl)*.8; s.V=Q; s.sg=sg; s.J={k:v*np.array([slim,1,1])+np.array([0,0,-lo]) for k,v in N.items()}; s.dz=-lo; s.z0=z; s.eyes=[e+np.array([0,0,-lo]) for e in s.eyes]; s.ez=J['eye']-lo; s.mz=J['mouth']-lo
        s.N=normals(Q,s.F); s.kd=KDTree(len(Q)); [s.kd.insert(Ve(v),i) for i,v in enumerate(Q)]; s.kd.balance(); s.bvh=BVHTree.FromPolygons([Ve(v) for v in Q],s.F); s.aw=s.arm*sg; s.lw=s.leg*sg
    def weights(s,p):
        a=l=t=0
        for _,i,d in s.kd.find_n(Ve(p),6): k=1/(d+.004); a+=s.aw[i]*k; l+=s.lw[i]*k; t+=k
        return a/t,l/t
    def own(s,V,u,leg=False):
        """weights taken only from the skin a garment was cut from, so a hem never follows a passing hand"""
        kd=KDTree(len(V)); [kd.insert(Ve(v),i) for i,v in enumerate(V)]; kd.balance()
        def w(p):
            a=l=t=0
            for _,i,d in kd.find_n(Ve(p),6): k=1/(d+.004); a+=s.aw[u[i]]*k; l+=s.lw[u[i]]*k; t+=k
            return (0 if leg else a/t),l/t
        return w
    def nl(s,neck,x,y):
        m=s.k=='m'; return neck+(.062 if m else .042)*ss(-.050,.040,y)+.070*ss(.079 if m else .070,.104 if m else .094,np.abs(x))
    def rib(s,neck,col,r=.0052,h=.0085,off=.004):
        P=[]; n=44
        for i in range(n):
            a=2*pi*i/n; d=Ve((math.sin(a),-math.cos(a),0)); z=neck+.03
            for _ in range(12):
                q=s.bvh.ray_cast(Ve((0,-.004,z))+d*.25,-d); z=z*.5+.5*float(s.nl(neck,0,q[0].y)) if q[0] else z
            P.append((q[0]+q[1]*off,q[1],d))
        C=[p for p,_,_ in P]
        for _ in range(3): C=[(C[i-1]+C[i]*2+C[(i+1)%n])/4 for i in range(n)]
        V=[];F=[];m=8
        for i,c in enumerate(C):
            t=(C[(i+1)%n]-C[i-1]).normalized(); o=P[i][1]; o=(o-t*o.dot(t)).normalized(); up=o.cross(t); up=up if up.z>0 else -up
            for j in range(m): b=2*pi*j/m; V.append(tuple(c+o*math.cos(b)*r+up*math.sin(b)*h))
        for i in range(n):
            for j in range(m): F.append((i*m+j,i*m+(j+1)%m,((i+1)%n)*m+(j+1)%m,((i+1)%n)*m+j))
        o=obj(V,F); bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(o.data); bm.free(); return put(o,col,w=(0,0))
    def hit(s,o,d): h=s.bvh.ray_cast(Ve(o),Ve(d)); return h[0],h[1]
    def legaxis(s,z):
        J=s.J; return np.array([np.interp(z,[J['an'][2],J['kn'][2],J['hip'][2]],[J[k][i] for k in('an','kn','hip')]) for i in(0,1)])
def normals(V,F):
    N=np.zeros_like(V)
    for f in F:
        a,b,c=V[f[0]],V[f[1]],V[f[2]]; n=np.cross(b-a,c-a)
        if len(f)==4: n=n+np.cross(c-a,V[f[3]]-a)
        for i in f: N[i]+=n
    return N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9)
def obj(V,F,name='m'):
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(map(float,v)) for v in V],[],[tuple(f) for f in F]); o=bpy.data.objects.new(name,me); sc.collection.objects.link(o); return o
def act(o): bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o
def mod(o,t,**k):
    act(o); m=o.modifiers.new('m',t); [setattr(m,a,b) for a,b in k.items()]; bpy.ops.object.modifier_apply(modifier='m')
def patch(V,F,keep):
    ix=-np.ones(len(V),int); G_=[f for f in F if all(keep[i] for i in f)]; u=sorted({i for f in G_ for i in f}); ix[u]=range(len(u)); return V[u],[tuple(int(ix[i]) for i in f) for f in G_],u
def loft(R,n=16,m=3,defo=None,sup=1.0):
    """closed tube through rings (x,y,z,rx,ry), smoothed along its length"""
    Q=[]
    for i in range(len(R)-1):
        p0,p1,p2,p3=R[max(i-1,0)],R[i],R[i+1],R[min(i+2,len(R)-1)]
        for k in range(m): t=k/m; Q.append([.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3) for a,b,c,d in zip(p0,p1,p2,p3)])
    Q.append(list(R[-1])); V=[];F=[];C=[Ve(q[:3]) for q in Q]; pw=lambda q:math.copysign(abs(q)**sup,q)
    for i,q in enumerate(Q):
        d=(C[min(i+1,len(C)-1)]-C[max(i-1,0)]).normalized(); X=Ve((1,0,0)); X=X-d*X.dot(d); X=X.normalized() if X.length>.05 else Ve((0,1,0)); Y=d.cross(X)
        for j in range(n):
            a=2*pi*j/n; o=X*pw(math.cos(a))*max(q[3],.001)+Y*pw(math.sin(a))*max(q[4],.001); v=C[i]+o
            if defo: v=v+o.normalized()*defo(v)
            V.append(tuple(v))
    for i in range(len(Q)-1):
        for j in range(n): F.append((i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j))
    F.append(tuple(range(n))[::-1]); F.append(tuple((len(Q)-1)*n+j for j in range(n))); return np.array(V),F
PARTS=[]
def put(o,col,b=None,w=None,flag=0):
    """colour (linear tuple, 'tint', or function of position and normal) and limb weights: UV = signed arm, signed leg; UV1.x = tinted cloth"""
    me=o.data; me.update(); n=len(me.vertices)
    for a in list(me.color_attributes): me.color_attributes.remove(a)
    at=me.color_attributes.new('Col','FLOAT_COLOR','POINT'); tn=np.full(n,float(flag)); wt=np.zeros((n,2))
    for v in me.vertices:
        c=col(v.co,v.normal) if callable(col) else col; k=1.
        if isinstance(c,str): tn[v.index]=.9 if c=='shirt' else 1; c=(1,1,1)
        elif len(c)==4: k=c[3]; c=c[:3]
        at.data[v.index].color=(*[max(0,min(1,x*k)) for x in c],1)
        if w is not None: wt[v.index]=w(v.co) if callable(w) else w
        elif b is not None: wt[v.index]=b.weights(v.co)
    while me.uv_layers: me.uv_layers.remove(me.uv_layers[0])
    u0=me.uv_layers.new(name='UVMap'); u1=me.uv_layers.new(name='UV1')
    for l in me.loops: u0.data[l.index].uv=wt[l.vertex_index]; u1.data[l.index].uv=(tn[l.vertex_index],1)
    for p in me.polygons: p.use_smooth=True
    me.materials.clear(); me.materials.append(mat); PARTS.append(o); return o
def solid(Ps,vox=.0085,smooth=6,fold=None,tris=None,flat=None,fac=.5):
    """fuse closed shapes into one skin, relax, fold, thin out"""
    O=[]
    for V,F in Ps:
        o=obj(V,F); bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.holes_fill(bm,edges=[e for e in bm.edges if e.is_boundary],sides=0); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(o.data); bm.free(); O.append(o)
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in O]; bpy.context.view_layer.objects.active=O[0]
    if len(O)>1: bpy.ops.object.join()
    o=bpy.context.view_layer.objects.active
    if vox: mod(o,'REMESH',mode='VOXEL',voxel_size=vox)
    if smooth: mod(o,'SMOOTH',factor=fac,iterations=smooth)
    if fold:
        N=[v.normal.copy() for v in o.data.vertices]
        for v,n in zip(o.data.vertices,N): v.co=v.co+n*fold(v.co,n)
    if flat is not None:
        for v in o.data.vertices: v.co.z=max(v.co.z,flat)
    if tris:
        t=sum(len(p.vertices)-2 for p in o.data.polygons)
        if t>tris: mod(o,'DECIMATE',ratio=tris/t)
    return o
def done(name,lift=0,scale=1):
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in PARTS]; bpy.context.view_layer.objects.active=PARTS[0]; bpy.ops.object.join(); o=bpy.context.object; o.name=name; o.data.name=name; PARTS.clear()
    for v in o.data.vertices: v.co=v.co*scale+Ve((0,0,lift))
    o.data.update(); tr=BVHTree.FromPolygons([v.co.copy() for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons]); R=[]; random.seed(5)
    for i in range(20): z=1-(2*i+1)/20; a=i*2.39996; R.append(Ve((math.cos(a)*math.sqrt(1-z*z),math.sin(a)*math.sqrt(1-z*z),z)))
    ao=[]
    for v in o.data.vertices:
        s=t=0
        for d in R:
            k=d.dot(v.normal)
            if k<=.05: continue
            t+=k; h=tr.ray_cast(v.co+v.normal*.004,d,.22); s+=k*(1 if h[0] is None else min(1,h[3]/.22)**.6)
        ao.append(s/max(t,1e-6))
    u=o.data.uv_layers['UV1']
    for l in o.data.loops: q=u.data[l.index].uv; q[1]=.30+.70*ao[l.vertex_index]
    print(name,'TRIS',sum(len(p.vertices)-2 for p in o.data.polygons),'VERTS',len(o.data.vertices),flush=True); return o
def band(b,z0,z1,ell,col,n=40,fn=None,w=None,out=.003):
    V=[];F=[]
    for z in (z0,(z0+z1)/2,z1):
        for j in range(n):
            a=2*pi*j/n; rx,ry,y=[np.interp(z,[e[0] for e in ell],[e[i] for e in ell]) for i in(1,2,3)]; v=Ve((math.cos(a)*rx,y+math.sin(a)*ry,z)); d=Ve((math.cos(a),math.sin(a),0)); V.append(tuple(v+d*((fn(v) if fn else 0)+out)))
    for i in range(2):
        for j in range(n): F.append((i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j))
    o=obj(V,F); mod(o,'SOLIDIFY',thickness=.004,offset=0); return put(o,col,w=w or (0,0))
# ---------------------------------------------------------------- pieces
def skin(b,keep,col,tris=None,beard=0,lip=None,grey=0,hair=None,bindi=False,hands=1500):
    if tris:
        hm=keep&(b.arm>=.5); V,F,u=patch(b.V,b.F,hm); o=obj(V,F); mod(o,'DECIMATE',ratio=min(1,hands/max(1,sum(len(f)-2 for f in F)))); put(o,lambda p,n:tuple(x*(1+.05*noise.noise(p*14))*(1.12 if p.z<b.J['wr'][2]-.09 else 1) for x in col),b,flag=.5); keep=keep&(b.arm<.5)
    k,h,a=scalp(b); keep=keep&~(k&(h>.062)&(a<1.2)&(b.V[:,2]>b.ez+.085))&~(k&(a>=1.2)&(h>.045)); V,F,u=patch(b.V,b.F,keep); o=obj(V,F); ez,mz=b.ez,b.mz; LP=lin(lip or 0x8a4a40); HC=hair or lin(0x15100f); fem=b.k=='f'
    if tris:   # thin out, but keep the face
        t=sum(len(p.vertices)-2 for p in o.data.polygons); mod(o,'DECIMATE',ratio=min(1,tris/t))
    def c(p,n):
        x,y,z=abs(p.x),p.y,p.z; q=Ve(col)*(1+.05*noise.noise(p*14))
        if z>mz-.06 and y<-.05:
            l=float(G(x,.0235)*(G(z-mz-.0065,.0060)+G(z-mz+.0085,.0070))); q=q.lerp(Ve(LP),min(.85,l)); q=q*(1-.30*float(G(x,.020)*G(z-mz,.0022)))
            q=q*(1-.34*float(G(x-b.J0['eyx'],.021)*G(z-ez-.004,.0135))); q=q.lerp(Ve(lin(0xb06048)),.20*float(G(x-.048,.018)*G(z-ez+.036,.016)))
            q=q*(1-.35*float(G(x-.008,.005)*G(z-ez+.050,.004)))
        _,i,_=b.kd.find(p); q=q.lerp(Ve(HC)*1.3,.88*float(ss(-.010,.010,b.edge[i]))*(z>ez-.10)) if abs(p.x)<.0775 else q
        if beard and y<.0: k=beard*float(ss(ez-.030,ez-.062,z)*ss(mz-.075,mz-.045,z))*(1-.85*float(G(x,.020)*G(z-mz,.011)))*float(ss(-.030,-.060,y)+.4*ss(.0,-.03,y)*ss(.05,.06,x)); q=q.lerp(Ve(HC),min(.9,k))
        return tuple(q)
    put(o,c,b,flag=.5)
    for e,sx in zip(b.eyes,(1,-1)):
        o=obj(e,b.ef); c0=e.mean(0); r=(e[:,0].max()-e[:,0].min())/2
        def ec(p,n,c0=c0,r=r): d=math.hypot(p.x-c0[0],p.z-c0[2])/r; return (.004,.003,.003) if d<.24 else lin(0x3a2012) if d<.56 and p.y<c0[1] else lin(0x1c120e) if d<.62 and p.y<c0[1] else tuple(q*(1-.45*max(0,min(1,(p.z-c0[2])/r*1.6))) for q in lin(0xc9bdb1))
        mod(o,'DECIMATE',ratio=.45); put(o,ec,w=(0,0))
    for sx in(1,-1):   # brows and lashes laid on the surface
        B=[]
        for i in range(8):
            t=i/7; x=sx*(.012+.040*t); z=ez+.0195+.0065*math.sin(min(1,t/.62)*pi/2)-.007*max(0,t-.6)/.4; h,n=b.hit((x,-.3,z),(0,1,0))
            if h: B.append((*(h+n*.0008),(.0029 if not fem else .0021)*(1-.65*t*t)+.0004,.0022))
        V,F=loft(B,6,2); put(obj(V,F),HC,w=(0,0))
        L=[]
        for i in range(7):
            t=-1+2*i/6; x=sx*b.J0['eyx']+t*.0155; z=ez+.0062*(1-t*t)+.0006*t*sx; h,n=b.hit((x,-.3,z),(0,1,0))
            if h: L.append((h.x,h.y-.0012,h.z,.0013,.0016 if not fem else .0022))
        if len(L)>3: V,F=loft(L,5,1); put(obj(V,F),(.006,.004,.004),w=(0,0))
    if bindi:
        h,n=b.hit((0,-.3,ez+.026),(0,1,0)); V,F=loft([(*(h+n*.0005),.0032,.0032),(*(h+n*.0015),.0026,.0026)],8,1); put(obj(V,F),lin(0x9c1a24),w=(0,0))
def scalp(b,recede=0):
    h=b.V[:,2]-b.ez; a=np.abs(np.arctan2(b.V[:,0],-(b.V[:,1]+.055))); fem=b.k=='f'
    line=np.interp(a,(0,.45,.85,1.12,1.36,1.46,1.62,1.95,2.15,2.5,3.2),(.066+recede,.064+recede*1.3,.046+recede*1.2,.026,-.012 if not fem else .0,.030,.036,.030,-.030,-.058,-.066)) ; b.edge=h-line; ear=(np.abs(b.V[:,0])>.072)&(h<.040)&(b.V[:,1]>-.072)&(b.V[:,1]<.012); return (h>line)&~ear&(h>-.09),h,a
def hairdo(b,col,th=.011,top=.020,extra=(),vox=.006,tris=1500,fr=20,am=.0030,recede=0,part=0,smooth=2,wfn=None):
    k,h,a=scalp(b,recede); t=th*.30+(th*.70)*ss(-.02,.065,h)+(top-th)*ss(.05,.10,h); t=-.003+(t+.003)*ss(-.004,.028-.016*ss(.9,1.3,a),b.edge); V,F,u=patch(b.V+b.N*t[:,None],b.F,k); Vi,Fi,_=patch(b.V-b.N*.004,b.F,k)
    n0=len(V); E={}
    for f in F:
        for i in range(len(f)): e=(f[i],f[(i+1)%len(f)]); E[e]=1
    rim=[(j,i,n0+i,n0+j) for (i,j) in E if (j,i) not in E]; V=np.concatenate([V,Vi]); F=F+[tuple(n0+i for i in f[::-1]) for f in Fi]+rim
    def st(p,n):
        q=math.atan2(p.x-part*.03,-(p.y+.05)); s=am*(math.sin(q*fr+p.z*40+3*noise.noise(p*18))+1.3*noise.noise(Ve((p.x*60,p.y*60,p.z*16))))
        s*=.35+.65*float(ss(b.ez+.06,b.ez+.105,p.z)) if p.y<-.05 else 1
        return s-(.005*float(G(p.x-part*.03,.004))*float(ss(b.ez+.06,b.ez+.09,p.z))*(p.y<-.02) if part else 0)
    o=solid([(V,F),*extra],vox,smooth,st,tris)
    def c(p,n): s=.5+.5*math.sin(math.atan2(p.x,-(p.y+.05))*fr*1.6+p.z*30); return tuple(q*(.55+.75*s)*(1+1.1*max(0,n.z)) for q in col)
    return put(o,c,w=wfn or (0,0))
def shoes(b,col,sole,off=.010,tris=700,heel=0,cut=.095):
    k=(b.leg>.4)&(b.z0<cut+.02); V,F,u=patch(b.V+b.N*off,b.F,k)
    o=solid([(V,F)],.007,14,None,tris,0); zt=.024
    put(o,(lambda p,n:(sole if p.z<zt else tuple(q*(.7 if n.z>.45 and p.y<-.02 and abs((p.y*55)%1-.5)<.18 else 1) for q in col))) if sole else col,b)
def legwear(b,col,waist,hem,off=.012,rmin=None,tris=1500,fold=1,vox=.0085,smooth=12,loose=0):
    z=b.V[:,2]; k=(b.arm<.5)&(z<waist)&(z>hem); V=b.V+b.N*off; ax=np.array([b.legaxis(q) for q in z]); ax[:,0]*=b.sg; d=V[:,:2]-ax; r=np.linalg.norm(d,axis=1)
    if rmin is not None: R_=np.interp(z,*zip(*rmin)); m=(b.leg>.6); s=np.where(m&(r<R_),R_/np.maximum(r,1e-4),1); V[:,:2]=ax+d*s[:,None]
    kz,an=b.J['kn'][2],hem
    def f(p,n):
        if not fold: return 0
        q=p.z+.35*p.y+.04*noise.noise(p*7); return fold*(.0042*math.sin(q*110)*float(G(p.z-kz+.02,.06))*(1 if n.y>-.2 else .5)+.0055*math.sin(q*95)*float(G(p.z-hem-.05,.05))+.0030*math.sin(q*70+abs(p.x)*40)*float(G(p.z-b.J['hip'][2]+.06,.06))+.0030*noise.noise(Ve((p.x*18,p.y*18,p.z*6))))
    V,F,u=patch(V,b.F,k); return put(solid([(V,F)],vox,smooth,f,tris),col,w=b.own(V,u,True))
def top(b,col,hem,neck,sleeve,off=.010,ell=None,sloff=None,extra=(),fold=1,tris=1900,vox=.0085,smooth=9,w=None,keep=None,rib=None):
    """shirt from the body's own surface. hem height, neck height, sleeve length along the arm (1 elbow, 2 wrist); ell: least half-widths by height"""
    z=b.V[:,2]; x,y=b.V[:,0],b.V[:,1]; nl=b.nl(neck,x,y); k=((b.arm<.5)&(z>hem)&(z<nl+.034)&(b.leg*(z<.75)<.9))|((b.arm>=.5)&(b.t<sleeve)); k&=~((b.arm>=.5)&(z>nl+.034))
    o_=off+.007*ss(hem+.16,hem,z)+(0 if sloff is None else (sloff-off)*b.arm*ss(.05,.5,b.t)); dv=ss(.002,.012,z-nl); o_=o_*(1-dv)-.016*dv; V=b.V+b.N*(o_*np.ones(len(z)))[:,None]
    if ell:
        rx,ry,y0=(np.interp(z,[e[0] for e in ell],[e[i] for e in ell]) for i in(1,2,3)); q=np.sqrt((V[:,0]/rx)**2+((V[:,1]-y0)/ry)**2); m=b.arm<.35; s=np.where(m&(q<1),1/np.maximum(q,.05),1); f=ss(.35,.1,b.arm)*ss(b.J['sh'][2]-.02,b.J['sh'][2]-.12,z); s=1+(s-1)*f; V[:,0]*=s; V[:,1]=y0+(V[:,1]-y0)*s
    ch=b.J['sh'][2]
    def fo(p,n):
        if not fold: return 0
        a=math.atan2(p.x,-p.y); lo=float(ss(ch-.18,hem,p.z)); s=.0038*lo*math.sin(a*6+1.2+p.z*7)+.0018*lo*math.sin(a*13+p.z*11)
        s+=.0042*math.sin((p.z*1.2-abs(p.x)*1.5+.4*noise.noise(p*6))*62)*float(G(p.z-ch+.07,.07)*G(abs(p.x)-b.J['sh'][0]+.02,.06)); s+=.0036*math.sin((p.z+.5*p.x+.04*noise.noise(p*7))*80)*float(G(p.z-ch+.30,.09))
        if abs(p.x)>b.J['sh'][0]+.01: s+=.0040*math.sin((p.z+.4*p.y+.03*noise.noise(p*9))*105)*float(G(p.z-b.J['el'][2],.09))
        return fold*s+.0020*noise.noise(Ve((p.x*16,p.y*16,p.z*9)))
    V,F,u=patch(V,b.F,k if keep is None else keep(b,k)); T=put(solid([(V,F),*extra],vox,smooth,fo,tris),col,w=b.own(V,u) if w is None else w); b.rib(neck+.002,rib or (col if isinstance(col,tuple) else 'tint')) if rib is not False else None; return T
def collar(b,col,z0,z1,off=.013,gap=.016):
    z=b.V[:,2]; y,x=b.V[:,1],b.V[:,0]; t=z-.35*(y+.02); k=(b.arm<.3)&(t>z0)&(t<z1)&~((np.abs(x)<gap)&(y<-.03)); V,F,u=patch(b.V+b.N*off,b.F,k); o=obj(V,F); mod(o,'SMOOTH',factor=.5,iterations=12); mod(o,'SOLIDIFY',thickness=.005,offset=0); return put(o,col,b)
def strap(b,P,w,col,off=.018,n=26,th=.004,on=None):
    """flat strap laid over the clothed body through given points"""
    Q=[Ve(p) for p in P]; C=[]; tr=b.bvh
    if on: tr=BVHTree.FromPolygons([v.co.copy() for v in on.data.vertices],[tuple(p.vertices) for p in on.data.polygons]); off=.003
    for i in range(len(Q)-1):
        p0,p1,p2,p3=Q[max(i-1,0)],Q[i],Q[i+1],Q[min(i+2,len(Q)-1)]
        for k in range(max(2,n//(len(Q)-1))): t=k/max(2,n//(len(Q)-1)); C.append(.5*(2*p1+(p2-p0)*t+(2*p0-5*p1+4*p2-p3)*t*t+(3*p1-p0-3*p2+p3)*t**3))
    C.append(Q[-1]); V=[];F=[];NN=[]
    for i,c in enumerate(C):
        h=tr.find_nearest(c); nn=(h[1] if h and h[0] else Ve((0,-1,0)))
        if h and h[0] and (c-h[0]).length<.11: C[i]=h[0]+nn*(off+.004)
        NN.append(nn)
    for _ in range(5): C=[C[0]]+[(C[i-1]+C[i]*2+C[i+1])/4 for i in range(1,len(C)-1)]+[C[-1]]; NN=[NN[0]]+[(NN[i-1]+NN[i]+NN[i+1]).normalized() for i in range(1,len(NN)-1)]+[NN[-1]]
    for i,c in enumerate(C):
        d=(C[min(i+1,len(C)-1)]-C[max(i-1,0)]).normalized(); nn=NN[i]
        if on:
            h=tr.find_nearest(c)
            if h[0] and (c-h[0]).dot(h[1])<.004: c=h[0]+h[1]*.005
        s=d.cross(nn).normalized()*w/2
        for q in (c-s,c+s,c+s+nn*th,c-s+nn*th): V.append(tuple(q))
    for i in range(len(C)-1):
        for j in range(4): F.append((i*4+j,i*4+(j+1)%4,i*4+4+(j+1)%4,i*4+4+j))
    return put(obj(V,F),col,w=(0,0))
