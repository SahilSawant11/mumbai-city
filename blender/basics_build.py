# Plain clothes from the packs of blender/bodies_build.py: the same body with its clothes repainted in one colour (no prints, no logos,
# no tattoo), the folds taken from the pack's own normal map. Only a new body_c picture per basic; the rest is shared with its pack.
#   blender -b --factory-startup -P blender/basics_build.py
# Also the starters: him-tee and her-tee are repainted in place as plain black tees (from the pictures bodies_build.py wrote).
import bpy,os,sys,numpy as np
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));sys.path.insert(0,ROOT+'/blender');B=ROOT+'/assets/real/bodies/'
from body_lib import prims,raster,img,save,blur,skin_mask
def shade(n):
    # light from above the picture's folds: up-facing cloth a little lighter, creases darker
    f=(n[...,1]-.5)*1.5+(n[...,0]-.5)*.5;return np.clip(1+f,.55,1.4)
C={}
def pack(p):
    if p not in C:
        c=img(B+p+'/body_c.webp');n=img(B+p+'/body_n.webp');h=c.shape[0];s=h//n.shape[0]+(h%n.shape[0]>0);i=(np.arange(h)*n.shape[0]/h).astype(int);n=n[i][:,i]
        P,N,U,I=prims(B+p+'/hero.glb')['body'];pos,nor,cov=raster(P,N,U,I,512);j=(np.arange(h)*512/h).astype(int)
        # pictures come bottom row first; the raster is top row first
        C[p]=(c,n,pos[j][:,j][::-1],nor[j][:,j][::-1])
    return C[p]
def box(c,*L):
    h,w=c.shape[:2];v,u=np.mgrid[0:h,0:w];u=(u+.5)/w;v=1-(v+.5)/h;m=np.zeros((h,w),bool)
    for u0,u1,v0,v1 in L:m|=(u>=u0)&(u<u1)&(v>=v0)&(v<v1)
    return m
both=lambda u,v0,v1:((0,u,v0,v1),(1-u,1,v0,v1))
def paint(c,n,m,col,grain=.05,all=False):
    # all: nothing in this part of the picture is skin (so orange prints go too)
    m=m if all else m&(blur(skin_mask(c),3)<.45);r=np.random.default_rng(4).random(m.shape)
    t=np.array(col,'f4')[None,None]*(shade(n)*(1-grain/2+grain*r))[...,None];w=blur(m.astype('f4'),2)[...,None]*m[...,None];c[...,:3]=c[...,:3]*(1-w)+t*w
def stripe(c,pos,nor,m,col):
    # down the outside of the leg
    o=m&(nor[...,0]*np.sign(pos[...,0])>.9);k=np.polyfit(pos[o][:,1],pos[o][:,2],2);s=m&(nor[...,0]*np.sign(pos[...,0])>.3)&(np.abs(pos[...,2]-np.polyval(k,pos[...,1]))<.014);w=blur(s.astype('f4'),6)[...,None];c[...,:3]=c[...,:3]*(1-w)+np.array(col,'f4')*w
def make(out,p,f):
    c,n,pos,nor=pack(p);c=c.copy();f(c,n,pos,nor);os.makedirs(B+out,exist_ok=True);save(np.clip(c,0,1),B+out+'/body_c');print('WROTE',out)
def tattoo(c):
    # the tattoo on his arm: the skin beside it
    m=box(c,(.07,.15,.72,.85));h=c.shape[1];c[m]=np.roll(c,int(-.075*h),1)[m]
HT=((.31,.69,0,.90),);HS=both(.315,.435,.58);FT=((.335,.665,0,.775),)
def him(col):
    def f(c,n,pos,nor):tattoo(c);paint(c,n,box(c,*HT),col,all=True);paint(c,n,box(c,*HS),col)
    return f
def her(col):return lambda c,n,pos,nor:paint(c,n,box(c,*FT),col,all=True)
BLK,WHT=(.075,.075,.085),(.83,.82,.80)
def shorts(c,n,pos,nor):
    paint(c,n,box(c,(.29,.71,0,.85)),(.40,.43,.36),all=True);paint(c,n,box(c,(.25,.75,.28,.64)),(.40,.43,.36),all=True);paint(c,n,box(c,*both(.30,0,.205)),(.10,.115,.15));paint(c,n,box(c,*both(.27,.30,.57)),WHT)
def tracks(c,n,pos,nor):
    paint(c,n,box(c,(.30,.70,0,1),*both(.31,.43,.835)),(.44,.45,.47),.10);m=box(c,*both(.31,0,.43));paint(c,n,m,(.44,.45,.47),.10);stripe(c,pos,nor,m,(.88,.88,.86))
def hshorts(c,n,pos,nor):
    paint(c,n,box(c,(.31,.69,.03,1),*both(.33,.27,.50)),(.80,.76,.70),.06);paint(c,n,box(c,*both(.32,.50,.775)),(.10,.10,.115))
def htracks(c,n,pos,nor):
    paint(c,n,box(c,(.30,.70,0,.82)),WHT);m=box(c,*both(.33,.51,1));paint(c,n,m,(.17,.18,.21),.06);stripe(c,pos,nor,m,(.88,.88,.86))
if __name__=='__main__':
    make('him-white','him-tee',him(WHT));make('him-shorts','him-track',shorts);make('him-tracks','him-hood',tracks)
    make('her-white','her-tee',her(WHT));make('her-shorts','her',hshorts);make('her-tracks','her-sport',htracks)
    make('him-tee','him-tee',him(BLK));make('her-tee','her-tee',her(BLK))
