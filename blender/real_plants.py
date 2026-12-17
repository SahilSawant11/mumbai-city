# Slims the Poly Haven scans for marine-real.html: every kept leaf becomes a small folded leaf with the scan's own colour, place and direction;
# wood is decimated. blender -b --factory-startup -P blender/real_plants.py -- <raw folder>
import bpy,json,os,sys
import numpy as np
RAW=sys.argv[sys.argv.index('--')+1]; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); rng=np.random.default_rng(7)
CT={5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}; NC=dict(SCALAR=1,VEC2=2,VEC3=3,VEC4=4)
def load(m):
    g=json.load(open(f'{RAW}/{m}/{m}.gltf')); B=np.fromfile(f"{RAW}/{m}/{g['buffers'][0]['uri']}",'u1')
    def acc(i):
        a=g['accessors'][i]; v=g['bufferViews'][a['bufferView']]; n=NC[a['type']]; t=np.dtype(CT[a['componentType']]); o=v.get('byteOffset',0)+a.get('byteOffset',0); s=v.get('byteStride',0)
        if s and s!=t.itemsize*n: return np.lib.stride_tricks.as_strided(B[o:].view('u1'),(a['count'],s))[:,:t.itemsize*n].copy().view(t).reshape(-1,n)
        return B[o:o+a['count']*n*t.itemsize].view(t).reshape(-1,n).copy()
    out=[]
    for n in g['nodes']:
        if 'mesh' not in n: continue
        for p in g['meshes'][n['mesh']]['primitives']:
            A=p['attributes']; mt=g['materials'][p['material']]; ti=mt['pbrMetallicRoughness'].get('baseColorTexture',{}).get('index')
            img=g['images'][g['textures'][ti]['source']]['uri'] if ti is not None else None
            out.append(dict(node=n['name'],mat=mt['name'],P=acc(A['POSITION'])+np.array(n.get('translation',[0,0,0]),'f4')*0,N=acc(A['NORMAL']),uv=acc(A['TEXCOORD_0']),I=acc(p['indices']).reshape(-1,3).astype('i8'),img=f'{RAW}/{m}/{img}'))
    return out
IM={}
def tex(path,uv):
    if path not in IM:
        i=bpy.data.images.load(path); w,h=i.size; a=np.empty(w*h*4,'f4'); i.pixels.foreach_get(a); IM[path]=a.reshape(h,w,4)[::-1,:,:3]
    a=IM[path]; h,w=a.shape[:2]; return a[(uv[:,1]%1*h).astype(int)%h,(uv[:,0]%1*w).astype(int)%w]
def weld(P): _,inv=np.unique(np.round(P*1e5).astype('i8'),axis=0,return_inverse=True); return inv.reshape(-1)
def comps(P,I):
    """connected pieces, by repeated lowest-label passing"""
    w=weld(P); T=w[I]; L=np.arange(w.max()+1)
    while True:
        m=L[T].min(1); K=L.copy()
        for c in range(3): np.minimum.at(K,T[:,c],m)
        K=K[K]
        if (K==L).all(): break
        L=K
    _,c=np.unique(L[w],return_inverse=True); return c.reshape(-1)
def leaves(p,keep,tris,big,crown,bend=.6,green=(.36,.46,.20)):
    c=comps(p['P'],p['I']); n=c.max()+1; cnt=np.bincount(c,minlength=n).astype('f4'); P=p['P'].astype('f8')
    mean=lambda X:np.stack([np.bincount(c,X[:,k],n)/cnt for k in range(X.shape[1])],1)
    C=mean(P); D=P-C[c]; S=np.stack([np.bincount(c,D[:,i]*D[:,j],n)/cnt for i in range(3) for j in range(3)],1).reshape(-1,3,3); ok=np.flatnonzero(cnt>=4); w,V=np.linalg.eigh(S[ok])
    print('   pieces',n,'usable',len(ok),'verts each',round(float(cnt.mean()),1))
    ex=[]; 
    for k in(2,1):
        ax=np.zeros((n,3)); ax[ok]=V[:,:,k]; d=(D*ax[c]).sum(1); m=np.zeros(n); np.maximum.at(m,c,np.abs(d)); ex.append((ax,m))
    col=mean(tex(p['img'],p['uv'])); s=ok[rng.permutation(len(ok))[:keep]]; g=np.sqrt(len(ok)/len(s))*big if len(ok)>len(s) else big
    X,hl=ex[0][0][s],ex[0][1][s,None]*g; Y,hw=ex[1][0][s],ex[1][1][s,None]*g; Z=np.cross(X,Y); out=C[s]-crown; out/=np.linalg.norm(out,axis=1,keepdims=True)+1e-9
    f=np.sign((Z*out).sum(1,keepdims=True)+1e-9); Z*=f; Y*=f; flip=np.sign((X*out).sum(1,keepdims=True)+1e-9); X*=flip; Y*=flip; c0=C[s]; hw=np.minimum(np.maximum(hw,hl*.30),hl*.55)
    UV=None
    if tris==2: V=[c0-X*hl-Y*hw,c0+X*hl-Y*hw+Z*hw*.25,c0+X*hl+Y*hw+Z*hw*.25,c0-X*hl+Y*hw]; F=[[0,1,2],[0,2,3]]; UV=np.array([[0,-1],[1,-1],[1,1],[0,1]],'f4')
    else: V=[c0-X*hl,c0+Y*hw*.85-X*hl*.35+Z*hw*.3,c0+Y*hw*.8+X*hl*.35+Z*hw*.28,c0+X*hl-Z*hl*.15,c0-Y*hw*.8+X*hl*.35+Z*hw*.28,c0-Y*hw*.85-X*hl*.35+Z*hw*.3]; F=[[0,5,4],[0,4,3],[0,3,2],[0,2,1]]
    k=len(V); V=np.stack(V,1).reshape(-1,3); N=Z*(1-bend)+out*bend; N/=np.linalg.norm(N,axis=1,keepdims=True); I=(np.array(F)[None]+np.arange(len(s))[:,None,None]*k).reshape(-1,3)
    lum=col[s].mean(1,keepdims=True); lum=np.clip(lum/(lum.mean()+1e-6),.55,1.6); t=rng.random((len(s),1)); C2=np.array(green)*lum*(.85+.3*t)+np.array([.10,.05,-.02])*(t>.90)*t; C2=np.clip(C2,0,1)
    return V,np.repeat(N,k,0),np.repeat(C2,k,0),I,np.ones(len(V)),(np.tile(UV,(len(s),1)) if UV is not None else np.tile([[.5,0]],(len(V),1)))
def wood(p,minv,tris):
    P,I=p['P'],p['I']; c=comps(P,I); cnt=np.bincount(c); ext=np.zeros(len(cnt)); lo=np.full((len(cnt),3),1e9); hi=-lo; np.minimum.at(lo,c,P); np.maximum.at(hi,c,P); ext=np.linalg.norm(hi-lo,axis=1)
    order=np.argsort(-ext)[:minv]; k=np.isin(c,order); w=weld(P); F=w[I[k[I[:,0]]]]; u,first=np.unique(w,return_index=True); V=P[first]
    F=F[(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2])]; us,F2=np.unique(F,return_inverse=True); F2=F2.reshape(-1,3); V=V[us]; col=tex(p['img'],p['uv'])[first][us]
    if len(F2)>tris*6:   # dense scan: snap to a grid first, the collapse tool stalls on it
        g=.004
        while True:
            q=np.round(V/g).astype('i8'); _,ix,iv=np.unique(q,axis=0,return_index=True,return_inverse=True); T=iv.reshape(-1)[F2]; T=T[(T[:,0]!=T[:,1])&(T[:,1]!=T[:,2])&(T[:,0]!=T[:,2])]; T=T[np.unique(np.sort(T,1),axis=0,return_index=True)[1]]
            if len(T)<tris*2.2: break
            g*=1.18
        cn=np.bincount(iv.reshape(-1)); V=np.stack([np.bincount(iv.reshape(-1),V[:,k])/cn for k in range(3)],1); col=col[ix]; F2=T
    me=bpy.data.meshes.new('w'); me.from_pydata(V.tolist(),[],F2.tolist()); me.validate(); o=bpy.data.objects.new('w',me); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.objects.active=o
    if len(F2)>tris: m=o.modifiers.new('d','DECIMATE'); m.ratio=tris/len(F2); bpy.ops.object.modifier_apply(modifier='d')
    me=o.data; me.calc_loop_triangles(); Vn=np.array([v.co[:] for v in me.vertices]); Nn=np.array([v.normal[:] for v in me.vertices]); T=np.array([t.vertices[:] for t in me.loop_triangles]); return Vn,Nn,np.repeat(col.mean(0)[None],len(Vn),0),T,np.zeros(len(Vn))
OUT={}; BUF=bytearray()
def add(name,parts,scale):
    V=[];N=[];C=[];I=[];L=[];U=[];o=0
    for v,n,c,i,l,*uv in parts: U.append(uv[0] if uv else np.zeros((len(v),2)));V.append(v);N.append(n);C.append(c);L.append(l);I.append(i+o);o+=len(v)
    V=np.concatenate(V)*scale;N=np.concatenate(N);C=np.concatenate(C);I=np.concatenate(I);L=np.concatenate(L)
    e={}
    for k,a in(('p',V.astype('<f4')),('n',np.clip(np.round(N*127),-127,127).astype('i1')),('c',np.concatenate([np.clip(C*255,0,255),L[:,None]*255],1).astype('u1')),('i',I.astype('<u4').reshape(-1)),('u',np.clip(np.round(np.concatenate(U)*127),-127,127).astype('i1'))):
        while len(BUF)%4: BUF.append(0)
        e[k]=[len(BUF),int(a.size)]; BUF.extend(a.tobytes())
    OUT[name]=e; print('  =',name,len(I),'tris',V.min(0).round(2),V.max(0).round(2))
for m,key,sc,near,far in(('jacaranda_tree','rain',.52,22000,3600),('tree_small_02','small',1.75,15000,2600),('island_tree_02','broad',2.6,20000,3000)):
    ps=load(m); lf=next(p for p in ps if 'leaves' in p['mat']); tr=next(p for p in ps if 'leaves' not in p['mat'] and 'branches' not in p['mat']); br=next(p for p in ps if 'branches' in p['mat'])
    cr=np.median(lf['P'],0).astype('f8'); cr[1]=np.percentile(lf['P'][:,1],25); print(m,cr)
    add(key,[wood(tr,60,5000),wood(br,500,6000),leaves(lf,near,2,1.12,cr)],sc); add(key+'Far',[wood(tr,20,500),leaves(lf,far,2,1.0,cr,.75)],sc)
ps=load('covered_car'); parts=[]
g=json.load(open(f'{RAW}/covered_car/covered_car.gltf')); tr={n['name']:n.get('translation',[0,0,0]) for n in g['nodes'] if 'mesh' in n}
for p in ps: parts.append((p['P']+np.array(tr[p['node']]),p['N'],tex(p['img'],p['uv']),p['I'],np.zeros(len(p['P']))))
add('covered',parts,1)
os.makedirs(ROOT+'/assets/real',exist_ok=True); open(ROOT+'/assets/real/plants.bin','wb').write(BUF); json.dump(OUT,open(ROOT+'/assets/real/plants.json','w'),separators=(',',':')); print('BYTES',len(BUF))
