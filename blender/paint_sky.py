# Paints the cloud picture for the sky (assets/sky/clouds.webp): a 360 degree strip from the horizon (bottom) to the top of the sky.
# Red is how thick the cloud is, after a Kuwahara "oil paint" filter so it reads as brush strokes, not noise.
# Green and blue are the way the cloud thickens (around the sky, and up it), so the game can light each cloud from wherever the sun is.
# Clouds: low banks along the horizon, broken mid-level clouds, and thin high streaks. Run once by hand; needs numpy and Pillow.
import numpy as np, os
from PIL import Image
W,H=2048,512; rng=np.random.default_rng(11)
f32=np.float32
P=rng.permutation(256); P=np.concatenate([P,P])
G=rng.normal(size=(256,2)).astype(f32); G/=np.linalg.norm(G,axis=1,keepdims=True)
def grad(x,y):  # gradient noise, about -0.7..0.7
    xi=np.floor(x).astype(np.int64); yi=np.floor(y).astype(np.int64); xf=(x-xi).astype(f32); yf=(y-yi).astype(f32)
    def g(ix,iy,dx,dy): h=P[(P[ix&255]+iy)&255]; v=G[h]; return v[...,0]*dx+v[...,1]*dy
    u=xf*xf*xf*(xf*(xf*6-15)+10); v=yf*yf*yf*(yf*(yf*6-15)+10)
    a=g(xi,yi,xf,yf); b=g(xi+1,yi,xf-1,yf); c=g(xi,yi+1,xf,yf-1); d=g(xi+1,yi+1,xf-1,yf-1)
    return a+(b-a)*u+(c-a)*v+(a-b-c+d)*u*v
def fbm(x,y,o=7,g=.52):
    s=np.zeros_like(x,dtype=f32); a=f32(1); n=0
    for i in range(o): s+=a*grad(x,y); n+=a; x=x*2.03+31.7; y=y*2.03-17.3; a*=g
    return .5+s/n*1.3
az=(np.arange(W)+.5)/W*2*np.pi; el=(np.arange(H)[::-1]+.5)/H*np.pi/2   # row 0 = top of the sky
AZ,EL=np.meshgrid(az,el); sy=np.sin(EL).astype(f32); cx=np.cos(EL)*np.cos(AZ); cz=np.cos(EL)*np.sin(AZ)
def plane(h): k=1/(sy+h); return (cx*k).astype(f32),(cz*k).astype(f32)
sm=lambda a,b,x:np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1))
# low and mid clouds: one plane, warped twice so the shapes billow
px,pz=plane(.10); px*=.55; pz*=.55
w1=fbm(px*.35+3,pz*.35-7,5); w2=fbm(px*.35-11,pz*.35+5,5)
qx=px+(w1-.5)*2.2; qz=pz+(w2-.5)*2.2
d=fbm(qx*.8,qz*1.1,8)
d+= .10*(1-sm(.0,.32,EL))                     # banks gather along the horizon
d-= .06*sm(.6,1.4,EL)                          # thinner overhead
low=sm(.47,.78,d)
# thin high streaks, on a higher plane, stretched one way
hx,hz=plane(.35); s=fbm(hx*.25+40,hz*2.2,6); hi=sm(.56,.82,s)*.45*sm(.10,.45,EL)
dens=np.clip(np.maximum(low,hi),0,1).astype(f32)
dens*=sm(.0,.05,EL)                            # nothing below the horizon line
def box(a,r):  # mean over a (2r+1) square, wrapping around the sky
    p=np.pad(a,((r,r),(0,0)),mode='edge'); p=np.pad(p,((0,0),(r,r)),mode='wrap')
    c=np.cumsum(np.cumsum(p,0),1); c=np.pad(c,((1,0),(1,0)))
    k=2*r+1; return (c[k:,k:]-c[:-k,k:]-c[k:,:-k]+c[:-k,:-k])/(k*k)
def kuwahara(a,r):
    m=box(a,r); v=box(a*a,r)-m*m; best=None
    for dy in(-r,r):
        for dx in(-r,r):
            mm=np.roll(np.roll(m,dy,0),dx,1); vv=np.roll(np.roll(v,dy,0),dx,1)
            if best is None: best,bv=mm.copy(),vv.copy()
            else: k=vv<bv; best[k]=mm[k]; bv[k]=vv[k]
    return best
paint=box(kuwahara(kuwahara(dens,2),4),2)
soft=box(box(paint,4),4)
gu=(np.roll(soft,-2,1)-np.roll(soft,2,1)); gv=(np.roll(soft,2,0)-np.roll(soft,-2,0))   # around the sky, and up it
gv[:3]=0; gv[-3:]=0; m=np.sqrt(gu*gu+gv*gv)+1e-6; sc=np.clip(m*12,0,1)/m
gu=kuwahara(gu*sc,4); gv=kuwahara(gv*sc,4)
img=np.stack([paint,.5+.5*gu,.5+.5*gv],-1)
out=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'assets/sky/clouds.webp')
Image.fromarray((np.clip(img,0,1)*255+.5).astype(np.uint8)).save(out,quality=86,method=6)
print('clouds.webp',os.path.getsize(out)//1024,'KB', 'cover %.2f'%dens.mean())
