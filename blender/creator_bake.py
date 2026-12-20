# Paints the creator's hero suit onto the creator body (assets/real/creator/hero.glb, Rocketbox Sports_Male_01 on the hero skeleton).
# Plain Python + numpy (Blender's own Python has numpy):
#   /Applications/Blender.app/Contents/Resources/5.3/python/bin/python3.13 blender/creator_bake.py <Sports_Male_01 folder> <out folder>
# then: blender -b --factory-startup -P blender/creator_webp.py -- <out folder> assets/real/creator/
# Every texel of the body and head textures is looked up in 3D (the bind pose, metres, +y up, +z the way the face looks, +x his left),
# and the suit is drawn there by body position, the same on both meshes so it runs on across the seam at the neck:
#   a close-fitting suit with a fine hex weave; raised armour plates with bevelled edges (chest, abs, shoulders, forearms, shins, knees,
#   outer thighs, spine and shoulder blades); gloves and boots; a belt with a round buckle; a high collar under the chin; a made-up chest
#   emblem (a kite with a glowing core); thin glowing seams outlining the chest and running down the sides, arms and legs.
# The head keeps his face and hair; the beard and moustache are painted out (lips kept) and the skin made a touch fairer.
# Out: body/head colour for each look, plus shared normal (Rocketbox's own muscle and face detail under the suit's), rough/metal and glow maps.
import sys,os,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from creator_lib import prims,raster,dilate,tga,png
SRC,OUT=sys.argv[1],sys.argv[2];os.makedirs(OUT,exist_ok=True)
GLB=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'assets/real/creator/hero.glb')
S=2048
def sm(a,b,v):t=np.clip((v-a)/(b-a),0,1);return t*t*(3-2*t)
def hexc(c):return np.array([int(c[i:i+2],16)/255 for i in(1,3,5)],'f4')
# looks: suit, armour, metal trim, glow (the glow colour itself is set in the game; here it tints the seam a little in daylight)
LOOKS={'regent':('#1d212b','#0c0e12','#b4b8c0','#ff2418'),'ember':('#1a1517','#4a0f0c','#d0522e','#ff3a1a'),'gold':('#1c1c1f','#0b0b0c','#d2ab52','#ffb02a')}
J=dict(arm=(.185,1.469,.005),fore=(.249,1.165,-.004),hand=(.291,.893,.042),tip=(.31,.73,.06),thigh=(.094,.956,.005),shin=(.107,.511,-.009),foot=(.107,.113,-.059))
J={k:np.array(v,'f4') for k,v in J.items()}
def seg(p,a,b):
    d=b-a;L=np.linalg.norm(d);e=d/L;t=((p-a)@e)/L;q=p-a-np.outer(t*L,e);return t,np.linalg.norm(q,axis=1),q,e,L
def ang(q,e,out):
    o=out-e*(out@e);o/=np.linalg.norm(o);f=np.cross(e,o);return np.arctan2(q@f,q@o)
def rbox(u,v,u0,u1,v0,v1,r):
    du=np.maximum(np.maximum(u0-u,u-u1)+r,0);dv=np.maximum(np.maximum(v0-v,v-v1)+r,0);inside=np.minimum(np.maximum(np.maximum(u0-u,u-u1),np.maximum(v0-v,v-v1))+r,0)
    return np.hypot(du,dv)+inside-r
def design(p,n):
    x,y,z=p[:,0],p[:,1],p[:,2];ax=np.abs(x);k=len(p);nz=n[:,2]
    H=np.zeros(k,'f4');PAN=np.zeros(k,'f4');MET=np.zeros(k,'f4');GLW=np.zeros(k,'f4');AO=np.ones(k,'f4');DARK=np.zeros(k,'f4')
    def plate(sdf,hgt=.0024,bev=.0032,w=1.):
        m=sm(0,-bev,sdf)*w;g=sm(.0018,0,np.abs(sdf-.0008))*w
        nonlocal H,PAN,AO
        H+=hgt*m-.0006*g;PAN=np.maximum(PAN,sm(0,-.0008,sdf)*w);AO*=1-.45*g
    def glow(d,wd=.0012,w=1.):
        nonlocal GLW,H
        g=sm(wd,wd*.35,np.abs(d))*w;GLW=np.maximum(GLW,g);H+=.0005*g
    front=sm(-.05,.35,nz);back=sm(-.05,.35,-nz)
    # torso front: chest plates either side of the emblem
    yb=1.262+.04*(ax/.16)**2;yt=1.462-.07*(ax/.17)**2
    chest=np.maximum.reduce([.012-ax,ax-.168,yb-y,y-yt])
    plate(chest,w=front);glow(chest-.0065,w=front*(y>1.25))
    # abs: two columns of three
    for v0,v1 in((1.175,1.240),(1.100,1.165),(1.025,1.090)):plate(rbox(ax,y,.012,.080,v0,v1,.008),hgt=.002,w=front*sm(.02,.2,nz))
    # emblem: a kite, metal, with a glowing core
    ky=1.36;kit=ax/.036+np.where(y>ky,(y-ky)/.045,(ky-y)/.075)-1;kits=kit*.03
    emb=sm(0,-.002,kits)*front;H+=.003*emb;MET=np.maximum(MET,emb);AO*=1-.4*sm(.002,0,np.abs(kits-.001))*front
    core=ax/.012+np.where(y>ky+.008,(y-ky-.008)/.018,(ky+.008-y)/.03)-1;GLW=np.maximum(GLW,sm(0,-.08,core)*front);H-=.001*sm(0,-.1,core)*front
    glow(kits+.006,wd=.0009,w=front)
    # belt and buckle
    belt=np.maximum(.958-y,y-1.002);bm=sm(0,-.002,belt);H+=.0018*bm;PAN=np.maximum(PAN,bm);AO*=1-.4*sm(.0016,0,np.abs(belt))
    glow(y-.98,wd=.0009,w=bm*(1-sm(.03,.034,np.hypot(x,y-.98))*front))
    bk=np.hypot(x,y-.98)-.026;bkm=sm(0,-.002,bk)*front;H+=.0016*bkm;MET=np.maximum(MET,bkm);glow(np.hypot(x,y-.98)-.017,wd=.0012,w=front)
    # spine ridge and shoulder blades
    plate(np.maximum.reduce([ax-.02,1.02-y,y-1.46]),hgt=.002,w=back)
    plate(rbox(ax,y,.045,.150,1.30,1.445,.02),w=back)
    # torso side seams, armpit to belt
    r=np.hypot(ax,z+.01);th=np.arctan2(ax,z+.01);glow((th-np.pi/2)*r,w=sm(1.0,1.02,y)*sm(1.37,1.33,y)*(ax>.06)*(y<1.4))
    # shoulder caps
    sh=np.array([.205,1.455,0.]);d=np.linalg.norm(np.stack([ax,y,z],1)-sh,axis=1)
    plate(np.maximum(d-.095,1.385-y),hgt=.0028);plate(np.maximum(d-.06,1.43-y),hgt=.0018)
    # arms: outer seam, forearm gauntlet, gloves
    pa=np.stack([ax,y,z],1)
    t,dd,q,e,L=seg(pa,J['arm'],J['fore']);a=ang(q,e,np.array([1,0,0],'f4'));arm1=(t>0)&(t<1.02)&(ax>.15)
    glow(a*dd,w=arm1*sm(.12,.2,t))
    t2,dd2,q2,e2,L2=seg(pa,J['fore'],J['hand']);a2=ang(q2,e2,np.array([1,0,0],'f4'));arm2=(t2>-.05)&(dd2<.08)&(ax>.15)
    glow(a2*dd2,w=arm2*(t2<.3))
    gaunt=np.maximum(.32-t2,t2-.97)*L2;plate(gaunt,hgt=.0028,w=arm2);glow(gaunt-.006,w=arm2*(t2<.5))
    for rr in(.55,.7,.85):H-=.0007*sm(.0016,0,np.abs((t2-rr)*L2))*arm2*(t2<.97)
    glove=sm(.975,1.0,t2)*(ax>.2)*(y<.92);DARK=np.maximum(DARK,glove);PAN=np.maximum(PAN,glove)
    H-=.0008*sm(.0016,0,np.abs(t2-1.0)*L2)*(ax>.2)
    # legs: outer seam, thigh panel, knee, shin guard, boots
    t4,dd4,q4,e4,L4=seg(pa,J['thigh'],J['shin']);a4=ang(q4,e4,np.array([1,0,0],'f4'));leg1=(t4>-.02)&(t4<1.02)&(dd4<.14)&(y<.97)
    glow(a4*dd4,w=leg1*sm(.02,.06,t4))
    plate(np.maximum(np.abs(a4)*dd4-.045,np.maximum(.18-t4,t4-.78)*L4),w=leg1)
    t5,dd5,q5,e5,L5=seg(pa,J['shin'],J['foot']);a5=ang(q5,e5,np.array([0,0,1],'f4'));leg2=(t5>-.1)&(t5<1.1)&(dd5<.12)
    glow(ang(q5,e5,np.array([1,0,0],'f4'))*dd5,w=leg2*(y>.31))
    plate(np.maximum(np.abs(a5)*dd5-.042,np.maximum(.10-t5,t5-.55)*L5),hgt=.003,w=leg2)
    kn=np.linalg.norm(pa-(J['shin']+np.array([0,.01,.055],'f4')),axis=1);plate(kn-.05,hgt=.003)
    boot=sm(.30,.29,y);DARK=np.maximum(DARK,boot);PAN=np.maximum(PAN,boot)
    cuff=np.maximum(y-.315,.292-y);plate(cuff,hgt=.0022);glow(y-.304,wd=.001)
    sole=sm(.026,.02,y);AO*=1-.3*sm(.0015,0,np.abs(y-.026))
    # collar under the chin: the suit's edge, raised, with a metal trim (only reaches the head mesh's neck)
    th2=np.arctan2(x,z-.008);cy=1.578+.038*(1-np.cos(th2))/2
    col=y-cy;suit=sm(.0005,-.0005,col)
    band=np.maximum(col,-.012-col);H+=.0016*sm(0,-.002,band);MET=np.maximum(MET,sm(.0016,.0004,np.abs(col+.0016))*suit)
    # the weave: tiny hexagons, faces a touch lighter than the grooves, only where there is no armour
    ux=np.where(np.abs(n[:,0])>np.abs(n[:,2]),z,x);uy=y;s=.0042
    qx=ux/s;qy=uy/(s*.866);qx=qx-.5*np.floor(qy);fx=qx-np.floor(qx)-.5;fy=qy-np.floor(qy)-.5;hd=np.maximum(np.abs(fx),np.abs(fx)*.5+np.abs(fy)*.866*1.15)
    weave=sm(.42,.5,hd)*(1-PAN)*(1-MET);H-=.00022*weave
    return dict(H=H,PAN=PAN,MET=MET,GLW=GLW,AO=AO,DARK=DARK,SOLE=sole,SUIT=suit,WEAVE=weave)
def paint(D,look,skin=None):
    B,K,M,G=[hexc(c) for c in LOOKS[look]];k=len(D['H'])
    c=np.tile(B,(k,1))*(1-.12*D['WEAVE'])[:,None]
    c=c*(1-D['PAN'])[:,None]+K*D['PAN'][:,None]
    c=c*(1-D['DARK'])[:,None]+(K*.7+.008)*D['DARK'][:,None]
    c=c*(1-D['SOLE'])[:,None]+np.array([.02,.02,.022])*D['SOLE'][:,None]
    c=c*(1-D['MET'])[:,None]+M*D['MET'][:,None]
    c=c*(1-D['GLW'])[:,None]+(G*.55)*D['GLW'][:,None]
    c=c*D['AO'][:,None]
    if skin is not None:c=c*D['SUIT'][:,None]+skin*(1-D['SUIT'])[:,None]
    return c
def orm(D):
    r=.62*(1-D['PAN'])+.30*D['PAN'];r=r*(1-D['DARK'])+.42*D['DARK'];r=r*(1-D['MET'])+.24*D['MET'];r=r*(1-D['GLW'])+.35*D['GLW'];r=r*(1-D['SOLE'])+.85*D['SOLE']
    m=.0+.08*D['PAN']+.45*D['MET'];return r,m
def normals(Himg,pos,cov,base):
    """height (metres, on the texture grid) -> tangent-space normal, Rocketbox's convention (green down), blended over base"""
    Hd,_=dilate(Himg,cov,6);Pd,_=dilate(pos,cov,6)
    su=np.linalg.norm(np.diff(Pd,axis=1,append=Pd[:,-1:]),axis=2);sv=np.linalg.norm(np.diff(Pd,axis=0,append=Pd[-1:]),axis=2)
    su=np.clip(np.where(su>0,su,1e-3),2e-4,4e-3);sv=np.clip(np.where(sv>0,sv,1e-3),2e-4,4e-3)
    gu=(np.roll(Hd,-1,1)-np.roll(Hd,1,1))/(2*su);gv=(np.roll(Hd,-1,0)-np.roll(Hd,1,0))/(2*sv)
    gu=np.clip(gu,-1.5,1.5);gv=np.clip(gv,-1.5,1.5)
    bx=base[...,0]*2-1;by=base[...,1]*2-1
    nx=-gu+bx;ny=gv+by;nz=np.ones_like(nx);l=np.sqrt(nx*nx+ny*ny+nz*nz)
    return np.stack([nx/l*.5+.5,ny/l*.5+.5,nz/l*.5+.5],2)
def flat_base(a,w):
    """keep the low relief of Rocketbox's normal map (muscle under the suit), w: how much of it"""
    b=a.copy();b[...,0]=.5+(a[...,0]-.5)*w;b[...,1]=.5+(a[...,1]-.5)*w;return b
def blur(a,r):
    for _ in range(3):
        a=(np.roll(a,r,0)+np.roll(a,-r,0)+a)/3;a=(np.roll(a,r,1)+np.roll(a,-r,1)+a)/3
    return a
pr=prims(GLB)
for part in('body','head'):
    P,N,UV,I=pr[part];pos,nor,cov=raster(P,N,UV,I,S);idx=np.nonzero(cov)
    D=design(pos[idx],nor[idx])
    srcc=tga(f'{SRC}/m021_{part}_color.tga');srcn=tga(f'{SRC}/m021_{part}_normal.tga')
    skin=None
    if part=='head':
        x,y,z=pos[...,0],pos[...,1],pos[...,2]-.008;an=np.degrees(np.arctan2(np.abs(x),z))
        zone=sm(95,70,an)*sm(1.681,1.676,y)*sm(1.560,1.580,y)*cov
        lips=sm(1.15,.8,np.hypot(x/.030,(y-1.6478)/.0112));M=np.clip(zone*(1-lips),0,1)
        def down(a,k):h,w=a.shape[:2];return a.reshape(h//k,k,w//k,k,*a.shape[2:]).mean((1,3))
        kq=4;sr=down(srcc,kq);mk=down(M,kq)>.15;cv=down(cov.astype('f4'),kq)>.5;f=sr.copy();fix=(~mk)&cv
        for it in range(900):f=np.where(fix[...,None],sr,(np.roll(f,1,0)+np.roll(f,-1,0)+np.roll(f,1,1)+np.roll(f,-1,1))/4)
        F=blur(np.repeat(np.repeat(f,kq,0),kq,1),2);hp=srcc-blur(srcc,3)
        rng=np.random.default_rng(7);pore=(blur(rng.standard_normal(M.shape).astype('f4'),1)*.012)[...,None]
        clean=F+np.clip(hp,-.012,.03)*.6+pore
        face=srcc*(1-M[...,None])+clean*M[...,None]
        lum=face@np.array([.3,.59,.11],'f4');sk=cov*sm(1.80,1.77,y)*(lum>.25)
        face=face*(1+.06*sk[...,None])+np.array([.012,.008,.006])*sk[...,None]
        srcn=srcn*(1-M[...,None])+blur(srcn,3)*M[...,None]
        skin=face[idx]
    Hm=np.zeros(cov.shape,'f4');Hm[idx]=D['H']
    if part=='head':Hm[idx]*=D['SUIT']
    base=flat_base(srcn,.55 if part=='body' else 1.)
    if part=='head':
        sb=np.zeros(cov.shape,'f4');sb[idx]=D['SUIT'];sb=sb[...,None];base=base*(1-sb)+flat_base(srcn,.55)*sb
    nm=normals(Hm,pos,cov,base)
    r,m=orm(D);rm=np.zeros(cov.shape+(3,),'f4');rm[...,0]=1;rm[idx[0],idx[1],1]=r;rm[idx[0],idx[1],2]=m
    gl=np.zeros(cov.shape,'f4');gl[idx]=D['GLW']
    if part=='head':
        sv=D['SUIT'];rm[idx[0],idx[1],1]=r*sv+.55*(1-sv);rm[idx[0],idx[1],2]=m*sv;gl[idx]*=sv
        unc=~cov;rm[unc,1]=.55
    rm,_=dilate(rm,cov,24);gl,_=dilate(gl,cov,24)
    png(f'{OUT}/{part}_n.png',nm);png(f'{OUT}/{part}_r.png',rm);png(f'{OUT}/{part}_e.png',np.repeat(gl[...,None],3,2))
    for look in LOOKS:
        c=np.zeros_like(srcc);c[idx]=paint(D,look,skin);c,cv=dilate(c,cov,24)
        if part=='head':c[~cv]=srcc[~cv]
        png(f'{OUT}/{part}_{look}.png',c)
    print(part,'done',len(idx[0]))
