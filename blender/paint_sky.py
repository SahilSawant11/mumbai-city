# Paints the cloud picture for the sky (assets/sky/clouds.webp): a 360 degree strip, horizon at the bottom, top of the sky at the top.
# Modelled on how hand-painted anime/Spider-Verse skies are built: long sheared bands of stratocumulus, thicker low down,
# a few high wisps, painted edges (Kuwahara filter plus a sideways smear), and a brush grain over the whole sky.
# Red: cloud thickness. Green: which way it thickens around the sky. Blue: which way it thickens up the sky
# (the game lights each cloud from wherever the sun is with these). Alpha: brush grain for the whole sky.
# Rows are spaced like 1-exp(-3.8*elevation), so more of the picture goes to the low sky where clouds are seen edge on.
# Run once by hand; needs numpy and Pillow.
import numpy as np, os
from PIL import Image
W,H=2048,512; rng=np.random.default_rng(7); f32=np.float32
P=rng.permutation(256); Gr=rng.normal(size=(256,2)).astype(f32); Gr/=np.linalg.norm(Gr,axis=1,keepdims=True)
def gnoise(x,y,per):  # gradient noise, repeats every `per` in x
    xi=np.floor(x).astype(np.int64); yi=np.floor(y).astype(np.int64); xf=(x-xi).astype(f32); yf=(y-yi).astype(f32)
    def g(ix,iy,dx,dy): v=Gr[P[(P[(ix%per)&255]+iy)&255]]; return v[...,0]*dx+v[...,1]*dy
    u=xf*xf*xf*(xf*(xf*6-15)+10); v=yf*yf*yf*(yf*(yf*6-15)+10)
    a=g(xi,yi,xf,yf); b=g(xi+1,yi,xf-1,yf); c=g(xi,yi+1,xf,yf-1); d=g(xi+1,yi+1,xf-1,yf-1)
    return a+(b-a)*u+(c-a)*v+(a-b-c+d)*u*v
def fbm(x,y,per,o=7,g=.5):
    s=np.zeros_like(x,dtype=f32); a=1.; n=0.
    for i in range(o): s+=a*gnoise(x,y,per); n+=a; x=x*2; y=y*2+13.7; per*=2; a*=g
    return .5+s/n*1.35
sm=lambda a,b,x:np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1))
u=(np.arange(W)+.5)/W; t=(np.arange(H)[::-1]+.5)/H            # t: 0 horizon .. 1 top
U,T=np.meshgrid(u,t); EL=-np.log(1-T*(1-np.exp(-3.8*np.pi/2)))/3.8   # elevation in radians for each row
PER=8
X=U*PER; Y=T*5.
# sheared, warped bands
w=fbm(X*.5,Y*.5+3,PER//2,5); X2=X+Y*.9+(w-.5)*1.4; Y2=Y+(w-.5)*.8
band=fbm((X2/PER)*5,Y2*.85,5,8)
env=sm(.02,.14,T)*(1-sm(.65,.98,T))*(.85+.3*(1-T))
low=sm(.44,.62,band)*env
wisp=sm(.58,.80,fbm((X2/PER)*6,Y2*2.6,6,7))*sm(.30,.55,T)*(1-sm(.85,1.,T))*.6
dens=np.clip(np.maximum(low,wisp),0,1).astype(f32)
def box(a,ry,rx):
    p=np.pad(a,((ry,ry),(0,0)),mode='edge'); p=np.pad(p,((0,0),(rx,rx)),mode='wrap')
    c=np.cumsum(np.cumsum(p,0),1); c=np.pad(c,((1,0),(1,0)))
    return (c[2*ry+1:,2*rx+1:]-c[:-2*ry-1,2*rx+1:]-c[2*ry+1:,:-2*rx-1]+c[:-2*ry-1,:-2*rx-1])/((2*ry+1)*(2*rx+1))
def kuwahara(a,r):
    m=box(a,r,r); v=box(a*a,r,r)-m*m; best=None
    for dy in(-r,r):
        for dx in(-r,r):
            mm=np.roll(np.roll(m,dy,0),dx,1); vv=np.roll(np.roll(v,dy,0),dx,1)
            if best is None: best,bv=mm.copy(),vv.copy()
            else: k=vv<bv; best[k]=mm[k]; bv[k]=vv[k]
    return best
paint=box(kuwahara(kuwahara(dens,2),4),1,5)                  # painted, then smeared sideways like a flat brush
soft=box(paint,5,9)
gu=np.roll(soft,-3,1)-np.roll(soft,3,1); gv=np.roll(soft,3,0)-np.roll(soft,-3,0); gv[:4]=0; gv[-4:]=0
m=np.sqrt(gu*gu+gv*gv)+1e-6; sc=np.clip(m*10,0,1)/m; gu=gu*sc; gv=gv*sc
# brush grain: short strokes leaning about 20 degrees, everywhere in the sky
a=np.radians(-20); gx=(U*W*np.cos(a)-T*H*np.sin(a)); gy=(U*W*np.sin(a)+T*H*np.cos(a))
grain=fbm(gx*.012,gy*.30,int(W*.012*np.cos(a)) or 1,4,.55)
grain=box(grain,0,2)
img=np.stack([paint,.5+.5*gu,.5+.5*gv,np.clip(grain,0,1)],-1)
out=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'assets/sky/clouds.webp')
Image.fromarray((np.clip(img,0,1)*255+.5).astype(np.uint8),'RGBA').save(out,quality=80,method=6)
print('clouds.webp',os.path.getsize(out)//1024,'KB','cover %.2f'%dens.mean())
