# Helpers for blender/creator_bake.py: read the GLB, rasterise a mesh into its UV space, read TGA, write PNG (numpy only).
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
def tga(p):
    b=open(p,'rb').read();idl=b[0];w,h=struct.unpack('<HH',b[12:16]);bpp=b[16];desc=b[17];assert b[2]==2,b[2]
    a=np.frombuffer(b,np.uint8,w*h*bpp//8,18+idl).reshape(h,w,bpp//8)[:,:,[2,1,0]].astype('f4')/255
    return a if desc&32 else a[::-1]
def png(p,a):
    a=np.clip(a,0,1);a=(a*255+.5).astype(np.uint8)
    if a.ndim==2:a=a[:,:,None]
    h,w,c=a.shape;ct={1:0,3:2,4:6}[c];raw=b''.join(b'\0'+a[y].tobytes() for y in range(h))
    ch=lambda t,d:struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
    open(p,'wb').write(b'\x89PNG\r\n\x1a\n'+ch(b'IHDR',struct.pack('>IIBBBBB',w,h,8,ct,0,0,0))+ch(b'IDAT',zlib.compress(raw,6))+ch(b'IEND',b''))
