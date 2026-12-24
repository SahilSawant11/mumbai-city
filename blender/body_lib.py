# Shared by blender/bodies_build.py, basics_build.py and icarus_build.py: read a GLB, rasterise a mesh into its UV space, load and save pictures.
import json,struct,zlib,numpy as np
CT={5126:'f4',5123:'u2',5125:'u4',5121:'u1'};NC={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}
def load(p):
    b=open(p,'rb').read();n=struct.unpack('<I',b[12:16])[0];J=json.loads(b[20:20+n]);o=20+n;bl=struct.unpack('<I',b[o:o+4])[0];B=b[o+8:o+8+bl]
    def acc(i):
        a=J['accessors'][i];v=J['bufferViews'][a['bufferView']];off=v.get('byteOffset',0)+a.get('byteOffset',0);k=NC[a['type']];dt=np.dtype(CT[a['componentType']])
        st=v.get('byteStride',0)
        if st and st!=k*dt.itemsize:
            raw=np.frombuffer(B,np.uint8,a['count']*st,off).reshape(a['count'],st)[:,:k*dt.itemsize].copy();return raw.view(dt).reshape(a['count'],k)
        return np.frombuffer(B,dt,a['count']*k,off).reshape(a['count'],k)
    return J,acc
def raster(P,N,UV,I,S):
    """per texel: 3D position, normal, coverage. UV in glTF convention (v down)."""
    pos=np.zeros((S,S,3),'f4');nor=np.zeros((S,S,3),'f4');cov=np.zeros((S,S),bool)
    T=I.reshape(-1,3);uv=UV*S-.5
    for a,b,c in T:
        A,B,C=uv[a],uv[b],uv[c];x0,y0=np.floor(np.minimum(np.minimum(A,B),C)).astype(int);x1,y1=np.ceil(np.maximum(np.maximum(A,B),C)).astype(int)
        x0,y0=max(x0,0),max(y0,0);x1,y1=min(x1,S-1),min(y1,S-1)
        if x1<x0 or y1<y0:continue
        ys,xs=np.mgrid[y0:y1+1,x0:x1+1];d=(B[1]-C[1])*(A[0]-C[0])+(C[0]-B[0])*(A[1]-C[1])
        if abs(d)<1e-12:continue
        l0=((B[1]-C[1])*(xs-C[0])+(C[0]-B[0])*(ys-C[1]))/d;l1=((C[1]-A[1])*(xs-C[0])+(A[0]-C[0])*(ys-C[1]))/d;l2=1-l0-l1
        m=(l0>=-.02)&(l1>=-.02)&(l2>=-.02)
        if not m.any():continue
        yy,xx=ys[m],xs[m];w=np.stack([l0[m],l1[m],l2[m]],1)
        pos[yy,xx]=w@np.stack([P[a],P[b],P[c]]);nor[yy,xx]=w@np.stack([N[a],N[b],N[c]]);cov[yy,xx]=True
    nor/=np.linalg.norm(nor,axis=2,keepdims=True)+1e-9
    return pos,nor,cov
def prims(p):
    J,acc=load(p);out={}
    for m in J['meshes']:
        for pr in m['primitives']:
            A=pr['attributes'];out[J['materials'][pr['material']]['name']]=(acc(A['POSITION']).astype('f4'),acc(A['NORMAL']).astype('f4'),acc(A['TEXCOORD_0']).astype('f4'),acc(pr['indices']).ravel().astype(int))
    return out
def dilate(img,cov,n=8):
    img=img.copy();cov=cov.copy()
    for _ in range(n):
        acc=np.zeros_like(img);cnt=np.zeros(cov.shape,'f4')
        for dy,dx in((0,1),(0,-1),(1,0),(-1,0),(1,1),(-1,-1),(1,-1),(-1,1)):
            c=np.roll(cov,(dy,dx),(0,1));acc+=np.roll(img*cov[...,None] if img.ndim==3 else img*cov,(dy,dx),(0,1));cnt+=c
        new=(~cov)&(cnt>0)
        if img.ndim==3:img[new]=acc[new]/cnt[new][:,None]
        else:img[new]=acc[new]/cnt[new]
        cov=cov|new
    return img,cov
# ---- pictures, through Blender (rows bottom first)
import bpy
def img(p):
    i=bpy.data.images.load(p);w,h=i.size;a=np.array(i.pixels[:],'f4').reshape(h,w,4);bpy.data.images.remove(i);return a
def save(a,p,phone=True):
    h,w=a.shape[:2]
    for path,sz in((p+'.webp',w),(p+'-phone.webp',w//2)):
        if path.endswith('-phone.webp') and not phone:continue
        i=bpy.data.images.new('x',w,h,alpha=True);i.colorspace_settings.name='Non-Color';i.pixels=a.ravel();
        if sz!=w:i.scale(sz,sz)
        i.filepath_raw=path;i.file_format='WEBP';i.save(quality=88);bpy.data.images.remove(i)
def skin_mask(a):
    # bare skin: reddish, not grey, mid brightness, red over blue
    r,g,b=a[...,0],a[...,1],a[...,2];mx=np.maximum(r,np.maximum(g,b));mn=np.minimum(r,np.minimum(g,b));sat=(mx-mn)/(mx+1e-4)
    return ((r>b*1.18)&(r>g*1.03)&(r>.30)&(r<.98)&(sat>.12)&(sat<.62)&(g>b*.95)).astype('f4')
def skin_mean(a,m):
    w=m.sum()
    return (a[...,:3]*m[...,None]).reshape(-1,3).sum(0)/max(w,1)
def blur(m,r=2):
    o=m.copy()
    for _ in range(r):o=(o+np.roll(o,1,0)+np.roll(o,-1,0)+np.roll(o,1,1)+np.roll(o,-1,1))/5
    return o
