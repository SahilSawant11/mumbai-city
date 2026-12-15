# 64 Mumbai facade, shop and roof pieces (3.2 m square), modelled in 3D and baked flat: colour+occlusion, normals, masks
# blender -b --factory-startup -P tiles.py -- outdir [px]
import bpy, sys, math, random, os
import numpy as np
OUT=sys.argv[sys.argv.index('--')+1]; PX=int(sys.argv[sys.argv.index('--')+2]); S=3.2; pi=math.pi
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; R=random.Random(4)
def lin(h): return tuple(((h>>s&255)/255)**2.2 for s in (16,8,0))
V=[];F=[];C=[];K=[]   # K: masks (glow pane, wall tint, gloss)
ox=oz=0
def poly(pts,c,k): 
    o=len(V); V.extend((ox+x,y,oz+z) for x,y,z in pts); F.append(tuple(range(o,o+len(pts)))); C.append(c); K.append(k)
W0=(0,1,0); FX=(0,0,0); GL=(1,0,1); MET=(0,0,.5)
def box(x0,x1,z0,z1,y0,y1,c,k=FX):   # y0 front (towards viewer is negative), y1 back
    if isinstance(c,int): c=lin(c)
    a=[(x0,z0),(x1,z0),(x1,z1),(x0,z1)]
    poly([(x,y0,z) for x,z in a],c,k)
    for i in range(4): (p,q),(r,s)=a[i],a[(i+1)%4]; poly([(p,y0,q),(p,y1,q),(r,y1,s),(r,y0,s)],c,k)
def cyl(x,z0,z1,y,r,c,k=FX,n=10,horiz=False):
    if isinstance(c,int): c=lin(c)
    for i in range(n):
        a,b=pi+pi*i/n,pi+pi*(i+1)/n
        if horiz: poly([(z0,y+math.sin(a)*r,x+math.cos(a)*r),(z1,y+math.sin(a)*r,x+math.cos(a)*r),(z1,y+math.sin(b)*r,x+math.cos(b)*r),(z0,y+math.sin(b)*r,x+math.cos(b)*r)],c,k)
        else: poly([(x+math.cos(a)*r,y+math.sin(a)*r,z0),(x+math.cos(b)*r,y+math.sin(b)*r,z0),(x+math.cos(b)*r,y+math.sin(b)*r,z1),(x+math.cos(a)*r,y+math.sin(a)*r,z1)],c,k)
def wallhole(x0,x1,z0,z1,d=.22,c=0xdedad2,k=W0):
    box(0,x0,0,S,0,.3,c,k); box(x1,S,0,S,0,.3,c,k); box(x0,x1,0,z0,0,.3,c,k); box(x0,x1,z1,S,0,.3,c,k)
CLOTH=[0xc8372d,0xe8a02a,0x2c7f8c,0xd9d3c6,0x6a3f86,0x3f6f3a,0xd8628a,0x2b4a86,0xe4d27a,0xf1eee6]
WOOD=[0x5d3a22,0x3f5c50,0x2f4f66,0x74492b]
def room(x0,x1,z0,z1,y,v):
    """what is seen through a pane: wall, curtain, shelf, fan, tube light"""
    c=lin([0xd9b98a,0x8fb3a8,0xc99a86,0xd8cfa6][v%4]); poly([(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)],c,GL); w=x1-x0;h=z1-z0
    if v%3==0:
        k=CLOTH[(v*3+1)%10]; n=7
        for i in range(n): poly([(x0+w*.55*i/n,y-.02,z0),(x0+w*.55*(i+.8)/n,y-.03,z0),(x0+w*.5*(i+.8)/n,y-.02,z1),(x0+w*.5*i/n,y-.02,z1)],tuple(q*(.75+.25*(i%2)) for q in lin(k)),GL)
    if v%3==1:
        box(x0+w*.55,x0+w*.95,z0,z0+h*.62,y-.03,y,0x7a5233,GL)
        for i in range(3): box(x0+w*.60+i*w*.11,x0+w*.67+i*w*.11,z0+h*.35,z0+h*.52,y-.05,y,CLOTH[(v+i)%10],GL)
    if v%3==2: box(x0+w*.2,x0+w*.5,z0+h*.45,z0+h*.8,y-.03,y,CLOTH[(v+5)%10],GL); box(x0,x1,z0,z0+h*.18,y-.03,y,0x5a4030,GL)
    if v%2: box(x0+w*.2,x0+w*.8,z1-.12,z1-.07,y-.04,y,0xfffbe8,GL)
def frame(x0,x1,z0,z1,y,c,t=.06,mx=1,mz=0,d=.06):
    for a,b,e,f in ((x0,x0+t,z0,z1),(x1-t,x1,z0,z1),(x0,x1,z0,z0+t),(x0,x1,z1-t,z1)): box(a,b,e,f,y-d,y,c)
    for i in range(1,mx+1): q=x0+(x1-x0)*i/(mx+1); box(q-t*.4,q+t*.4,z0,z1,y-d*.8,y,c)
    for i in range(1,mz+1): q=z0+(z1-z0)*i/(mz+1); box(x0,x1,q-t*.3,q+t*.3,y-d*.8,y,c)
def grille(x0,x1,z0,z1,y,c=0x39363c,nx=9,nz=5,st=0):
    for i in range(nx+1): q=x0+(x1-x0)*i/nx; box(q-.012,q+.012,z0,z1,y-.025,y,c)
    for i in range(nz+1): q=z0+(z1-z0)*i/nz; box(x0,x1,q-.012,q+.012,y-.03,y-.005,c)
    if st:
        m=4
        for i in range(m):
            cx=x0+(x1-x0)*(i+.5)/m; cz=(z0+z1)/2; r=.16
            for a in range(8):
                p,q=2*pi*a/8,2*pi*(a+1)/8; poly([(cx+math.cos(p)*r,y-.035,cz+math.sin(p)*r),(cx+math.cos(q)*r,y-.035,cz+math.sin(q)*r),(cx+math.cos(q)*r*.8,y-.035,cz+math.sin(q)*r*.8),(cx+math.cos(p)*r*.8,y-.035,cz+math.sin(p)*r*.8)],lin(c),FX)
def ac(x,z,y=-.02):
    box(x-.42,x+.42,z-.28,z+.28,y-.34,y,0xd6d2c6); 
    for i in range(14):
        a,b=2*pi*i/14,2*pi*(i+1)/14; poly([(x-.1,y-.345,z),(x-.1+math.cos(a)*.22,y-.345,z+math.sin(a)*.22),(x-.1+math.cos(b)*.22,y-.345,z+math.sin(b)*.22)],lin(0x35343a),FX)
    for i in range(4): box(x-.32,x+.12,z-.17+i*.11,z-.155+i*.11,y-.36,y-.34,0xbab6aa)
    box(x+.18,x+.36,z-.2,z+.2,y-.35,y-.34,0xb5b1a4); box(x-.36,x-.30,z-.46,z-.28,y-.3,y,0x6a6560); box(x+.30,x+.36,z-.46,z-.28,y-.3,y,0x6a6560); cyl(x+.5,0,z,y-.02,.018,0xbfb9ac)
def laundry(x0,x1,z,y,n=5,dr=.75):
    box(x0,x1,z-.01,z+.01,y-.01,y,0x4b464a); x=x0+.05
    while x<x1-.2:
        w=R.uniform(.22,.5); w=min(w,x1-x-.03); h=R.uniform(.45,dr); c=lin(R.choice(CLOTH)); m=4
        for i in range(m): poly([(x+w*i/m,y-.02-.03*(i%2),z-h),(x+w*(i+1)/m,y-.02-.03*((i+1)%2),z-h+R.uniform(-.03,.03)),(x+w*(i+1)/m,y-.02,z),(x+w*i/m,y-.02,z)],c,FX)
        x+=w+R.uniform(.03,.1)
def plants(x0,x1,z,y,n=4):
    for i in range(n):
        x=x0+(x1-x0)*(i+.5)/n; box(x-.09,x+.09,z,z+.16,y-.18,y,R.choice([0xa9532f,0x8a4327,0xd8d0bf,0x2f6a78]))
        for j in range(16): a=R.uniform(0,2*pi); r=R.uniform(.05,.24); p=(x+math.cos(a)*r,y-.12+R.uniform(-.1,.06),z+.24+abs(math.sin(a))*r*1.2); q=R.uniform(.05,.1); g=lin(R.choice([0x3f7a34,0x5c9440,0x2d5c30,0x79a648])); poly([(p[0]-q,p[1],p[2]),(p[0],p[1]-.03,p[2]-q*.6),(p[0]+q,p[1],p[2]+.02),(p[0],p[1]-.02,p[2]+q)],g,FX)
def chhajja(x0,x1,z,d=.55): box(x0,x1,z,z+.09,-d,0,0xd2cdc2,W0); box(x0,x1,z+.09,z+.12,-d-.02,0,0xbab4a8,W0)
def slab(c=0xd2cdc2): box(0,S,S-.16,S,-.10,.3,c,W0)
def shutters(x0,x1,z0,z1,y,c,open_=.5):
    w=(x1-x0)/2
    for a,b in ((x0-w*open_*.9,x0+w*(1-open_)*.0+.02),(x1-.02,x1+w*open_*.9)):
        box(a,b,z0,z1,y-.07,y,c); n=11
        for i in range(n): q=z0+.08+(z1-z0-.16)*i/n; box(a+.05,b-.05,q,q+.05,y-.10,y-.07,c)
def sign(c,z=2.62): box(0.04,S-.04,z,S-.08,-.16,0,c); box(0.0,S,z-.05,z,-.2,0,0x3a3438)
def shop(v):
    c=[0x2d6a5f,0x8c2f2b,0x23466e,0xc77e24,0x5b3a6e,0x2f6a32,0x9a4a2a,0x1f5f6b][v]; wallhole(.18,S-.18,.12,2.55,c=0xb9b2a6); box(0,S,0,.12,-.05,.3,0x7d766d); sign(c)
    if v in(0,4):
        for i in range(17): box(.18,S-.18,.12+i*.143,.12+i*.143+.125,.06-(i%2)*.0,.1,[0x8c9298,0,0,0,0xa7743f][v]); 
        box(1.3,1.9,.16,.24,-.02,.06,0x4a4a50); return
    poly([(.18,.9,.12),(S-.18,.9,.12),(S-.18,.9,2.55),(.18,.9,2.55)],lin(0xd9b27a),GL)
    if v in(1,5):
        for i in range(11): w=.25; h=R.uniform(1.0,1.9); cl=lin(CLOTH[(i*3+v)%10]); poly([(.2+i*w,.5,2.4-h),(.2+i*w+.21,.46,2.4-h),(.2+i*w+.19,.5,2.4),(.2+i*w+.02,.5,2.4)],cl,GL)
    elif v in(2,6):
        for r in range(4):
            box(.2,S-.2,.5+r*.5,.54+r*.5,.5,.9,0x7b5a3c,GL)
            for i in range(13): h=R.uniform(.18,.38); box(.25+i*.21,.25+i*.21+.16,.54+r*.5,.54+r*.5+h,.55,.7,CLOTH[R.randrange(10)],GL)
    elif v==3: box(.3,2.2,.12,1.0,.0,.5,0xb98f52); box(.4,2.1,.55,.95,-.02,.0,0xffe2a0,GL); [box(.45+i*.28,.67+i*.28,1.0,1.12,.1,.4,[0xe8a02a,0xf1eee6,0xd8628a][i%3]) for i in range(6)]
    else: box(.18,1.5,.12,2.45,.3,.35,0x4b2e1d); box(1.6,3.0,.12,.9,.1,.5,0x8a5a34); box(1.8,2.8,1.4,2.2,.8,.85,0x2f6f72,GL)
    box(.6,2.6,2.40,2.47,.2,.26,0xfffbe8,GL)
    if v%2:  # awning
        for i in range(8): x=i*S/8; c2=lin([0xf1eee6,c][i%2]); poly([(x,-.95,2.05),(x+S/8,-.95,2.05),(x+S/8,0,2.62),(x,0,2.62)],c2,FX); poly([(x,-.95,1.9),(x+S/8,-.95,1.9),(x+S/8,-.95,2.05),(x,-.95,2.05)],c2,FX)
def chawl(v):
    w=WOOD[v%4]; box(0,S,0,S,1.0,1.1,0xd8d0c0,W0); box(0,S,0,.14,-.06,1.0,0x9a9186,W0); box(0,S,S-.2,S,-.04,1.0,0xc9c1b3,W0)
    dx=.45 if v%2 else 1.9; box(dx,dx+.85,.14,2.3,.93,1.0,w); box(dx+.10,dx+.75,.3,1.3,.91,.93,tuple(q*.75 for q in lin(w))); 
    if v%3==0: poly([(dx+.06,.92,.14),(dx+.79,.92,.14),(dx+.79,.92,2.2),(dx+.06,.92,2.2)],lin(0xe0b070),GL)
    wx=1.75 if v%2 else .35; room(wx,wx+1.05,1.0,2.2,.96,v); frame(wx,wx+1.05,1.0,2.2,.95,w,mx=1); grille(wx,wx+1.05,1.0,2.2,.9,nx=8,nz=3)
    box(0,.13,.14,S-.2,-.04,.12,w); box(S-.02,S,.14,S-.2,-.04,.1,w)
    for i in range(22): q=.16+i*(S-.2)/22; box(q,q+.045,.14,1.02,-.01,.03,w)
    box(0,S,1.02,1.12,-.05,.06,w); box(0,S,.30,.35,-.03,.04,w)
    for i in range(12): a=.13+i*(S-.13)/12; poly([(a,-.02,S-.2),(a+.25,-.02,S-.2),(a+.125,-.02,S-.48)],lin(w),FX)
    if v in(1,3,6): laundry(.2,S-.1,2.35,.02)
    if v in(2,5): laundry(.3,1.9,1.1,-.08,dr=.7)
    if v in(4,7,0): plants(.3,2.9,1.12 if v==4 else .14,-.02 if v==4 else .3,5)
def deco(v):
    x0,x1=(.65,2.55) if v<5 else (.95,2.25); wallhole(x0,x1,.95,2.4); slab(); room(x0,x1,.95,2.4,.22,v+2); c=[0xe9e4d8,0x3f6f66,0x6b4126,0x35587a][v%4]; frame(x0,x1,.95,2.4,.2,c,mx=2 if v<5 else 1,mz=1); box(x0-.1,x1+.1,.85,.95,-.14,0,0xcfc9bd,W0); chhajja(x0-.22,x1+.22,2.5,.6)
    if v in(0,3): # box grille full of pots
        grille(x0-.05,x1+.05,.9,1.95,-.42,nx=10,nz=4); box(x0-.05,x1+.05,.86,.9,-.44,0,0x55505a); plants(x0,x1,.9,-.15,5); 
        for s in (x0-.05,x1+.05): box(s-.012,s+.012,.9,1.95,-.42,0,0x39363c)
    if v==1: grille(x0,x1,.95,2.4,-.02,nx=10,nz=5,st=1)
    if v in(2,6): ac(1.6,.5)
    if v==4: laundry(x0-.3,x1+.3,1.0,-.35,dr=.7)
    if v==7: shutters(x0,x1,.95,2.4,-.01,0x3f6f66,.8)
    for z in (.18,.30): box(0,S,z,z+.05,-.03,0,0xc6bfb2,W0)
def flat(v):   # later flats: balcony glazed in, sliding aluminium
    wallhole(.25,2.95,.35,2.65); slab(0xc2bdb4); room(.25,1.6,.35,2.65,.16,v); room(1.6,2.95,.35,2.65,.16,v+4); fc=[0xb9bcc0,0x4b4f57,0x8a5a3a][v%3]; frame(.25,2.95,.35,2.65,.14,fc,mx=3,mz=0); box(.25,2.95,1.08,1.14,.06,.14,fc)
    poly([(.31,.13,.41),(2.89,.13,.41),(2.89,.13,1.08),(.31,.13,1.08)],lin([0x6d8f96,0x8fa69a,0xa88c6e][v%3]),(0,0,1))
    if v in(0,4): grille(.2,3.0,.3,2.7,-.22,nx=12,nz=6); plants(.3,2.9,.34,-.05,4)
    if v in(1,5): ac(2.35,.36); laundry(.3,1.8,2.2,-.12)
    if v==2: laundry(.2,3.0,1.2,-.3); 
    if v==6: ac(.8,.38); ac(2.2,.38)
    if v in(3,7): plants(.3,2.9,.3,-.02,6); box(.2,3.0,.2,.3,-.3,0,0xb9b2a6,W0)
    chhajja(.1,3.1,2.72,.45)
def office(v):
    wallhole(0.08,S-.08,.75,2.75,c=0xcfcac0); slab(0xbdb7ad); n=2; 
    for i in range(n): a=.08+i*1.52; room(a,a+1.52,.75,2.75,.14,v*2+i)
    frame(.08,S-.08,.75,2.75,.12,[0x2e3138,0x6f4a30,0x9aa0a6,0x24424a][v%4],mx=3,mz=1 if v%2 else 0); box(0,S,.62,.75,-.16,0,0xbcb6ab,W0)
    for i in range(4): q=i*.8; box(q-.05+.02,q+.05,.0,S-.16,-.24,0,0xd8d3c8,W0)
    if v in(1,5): ac(1.2,.38)
    if v==6: [box(.08,S-.08,.8+i*.1,.83+i*.1,-.05,.05,0xd9d5ca) for i in range(19)]
def stone(v):
    c=0xc9b08c; x0,x1=.85,2.35; cz=1.75; r=.75; n=12; box(0,x0,0,S,0,.35,c,W0); box(x1,S,0,S,0,.35,c,W0); box(x0,x1,0,.75,0,.35,c,W0); box(x0,x1,2.5,S,0,.35,c,W0)
    for i in range(n):
        a,b=pi*i/n,pi*(i+1)/n; X=lambda t:1.6+math.cos(t)*r; Z=lambda t:cz+math.sin(t)*r; top=2.5
        poly([(X(a),0,Z(a)),(X(a),0,top),(X(b),0,top),(X(b),0,Z(b))],lin(c),W0); poly([(X(a),0,Z(a)),(X(b),0,Z(b)),(X(b),.3,Z(b)),(X(a),.3,Z(a))],lin(0xa88f6e),W0)
        o=lambda t,q:(1.6+math.cos(t)*q,-.07,cz+math.sin(t)*q); poly([o(a,r),o(a,r+.2),o(b,r+.2),o(b,r)],lin(0xe0cba6 if i%2 else 0xb0754c),FX)
    room(x0,x1,.75,2.5,.28,v); frame(x0,x1,.75,2.5,.26,WOOD[v%4],mx=1,mz=2)
    if v%2: shutters(x0,x1,.75,1.8,.0,WOOD[(v+1)%4],.85)
    box(x0-.12,x1+.12,.63,.75,-.16,0,0xe0cba6,W0); box(0,S,S-.22,S-.08,-.14,0,0xe0cba6,W0); box(0,S,S-.08,S,-.22,0,0xd2ba92,W0)
    for i in range(8): box(0,S,i*.4,i*.4+.012,-.004,0,0x8d7758,W0)
    for e in (.0,S-.12): box(e,e+.12,0,S-.22,-.09,0,0xd9c39c,W0)
    if v in(2,6): box(.8,2.4,.75,1.2,-.5,-.46,0x2f2c33); grille(.8,2.4,.75,1.3,-.46,nx=12,nz=2); box(.75,2.45,.66,.75,-.52,0,0xd2ba92,W0)
def blind(v):
    box(0,S,0,S,0,.3,0xd2ccc0,W0); box(0,S,S-.14,S,-.02,0,0xbdb6aa,W0)
    if v in(0,1,3,5): 
        for x in ([.5,.75] if v%2 else [2.4]): cyl(x,0,S,-.07,.06,[0xb8b2a6,0x7a4a34][v%2]); [cyl(x,z,z+.09,-.07,.08,0x8c867c) for z in (.5,2.1)]
    if v in(0,2,4): box(1.2,1.8,1.5,2.2,.0,.1,0x2c3036,GL); frame(1.2,1.8,1.5,2.2,.0,0xc9c4b8,mx=0,mz=5); chhajja(1.1,1.9,2.25,.35)
    if v in(3,6): ac(1.5,2.2); ac(1.5,1.1)
    if v==6: ac(2.5,1.6)
    if v==7:
        for i in range(5): box(.4+i*.5,.8+i*.5,.6,1.3,-.14,0,0x8d8f8c); cyl(.6+i*.5,1.3,S,-.04,.015,0x2c2a2e)
    if v==5: # painted waves
        n=24
        for j,c in enumerate((0x2c7f8c,0xe0b872,0xb85a3c,0x274f6b)):
            f=lambda i,k: .35+k*.42+math.sin(i/n*pi*4+k*.9)*.11
            for i in range(n): x0,x1=.9+i*2.1/n,.9+(i+1)*2.1/n; poly([(x0,-.004,f(i,j)),(x1,-.004,f(i+1,j)),(x1,-.004,f(i+1,j+1)),(x0,-.004,f(i,j+1))],lin(c),FX)
    if v==4: 
        for z in range(9): box(2.3,2.9,.2+z*.33,.23+z*.33,-.12,-.09,0x55505a)
        for x in (2.3,2.9): box(x-.02,x+.02,0,S,-.12,-.08,0x55505a)
def roof(v):
    c=[0x8d857a,0x4f4a50,0xa2553a,0x2f74a8,0x8f8a84,0x24405e,0x5f7d3c,0xc9c3b6][v]; box(0,S,0,S,0,.2,c)
    if v in(0,7): [box(i*.8-.012,i*.8+.012,0,S,-.004,0,0x6c655c) or box(0,S,i*.8-.012,i*.8+.012,-.004,0,0x6c655c) for i in range(5)]
    if v==1: [poly([(x,-.01,z),(x+w,-.01,z+.1),(x+w-.1,-.01,z+h),(x-.1,-.01,z+h)],lin(q),FX) for x,z,w,h,q in ((.4,.3,1.1,.7,0x6a646a),(1.7,1.2,1.0,1.4,0x3a363d),(.2,1.9,1.1,.9,0x77706f))]
    if v==2:
        for i in range(16):
            for j in range(8): box(j*.4+(i%2)*.2-.2,j*.4+(i%2)*.2+.17,i*.2,i*.2+.23,-.05-.0*(i),0,[0xa2553a,0xb5674a,0x8c4530][(i*3+j*5)%3])
    if v in(3,4): [cyl(i*.16+.08,0,S,0.0,.055,c) for i in range(20)]
    if v==3: [box(x,x+.14,z,z+.3,-.12,0,0xb59a78) for x,z in ((.3,.4),(2.7,.5),(.4,2.6),(2.6,2.5),(1.5,1.4))]
    if v==5: [box(i*1.07+.03,i*1.07+1.02,j*1.6+.03,j*1.6+1.55,-.05,0,0x1d3556,(0,0,1)) for i in range(3) for j in range(2)]+[box(0,S,j*.2,j*.2+.01,-.055,0,0x8fa6b8) for j in range(16)]
    if v==6: [poly([(x-.15,-.05,z),(x,-.12,z-.12),(x+.16,-.06,z+.03),(x,-.1,z+.17)],lin(R.choice([0x4b7a34,0x6d9844,0x3a6230,0x88a850])),FX) for x,z in ((R.uniform(0,S),R.uniform(0,S)) for _ in range(420))]
ROWS=[shop,chawl,deco,flat,office,stone,blind,roof]
for r,fn in enumerate(ROWS):
    for v in range(8): ox,oz=v*4+.4,(7-r)*4+.4; fn(v)
me=bpy.data.meshes.new('t'); me.from_pydata(V,[],F); ob=bpy.data.objects.new('t',me); sc.collection.objects.link(ob)
for nm,src in (('Col',C),('Msk',K)):
    at=me.color_attributes.new(nm,'FLOAT_COLOR','CORNER'); buf=np.ones(len(me.loops)*4,np.float32); i=0
    for p,c in zip(me.polygons,src):
        for _ in range(p.loop_total): buf[i*4:i*4+3]=c; i+=1
    at.data.foreach_set('color',buf)
print('faces',len(F))
m=bpy.data.materials.new('m'); m.use_nodes=True; nt=m.node_tree; N=nt.nodes; N.clear(); L=nt.links.new; me.materials.append(m)
out=N.new('ShaderNodeOutputMaterial'); em=N.new('ShaderNodeEmission'); L(em.outputs[0],out.inputs[0])
cd=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cd); sc.collection.objects.link(co); sc.camera=co; cd.type='ORTHO'; cd.ortho_scale=32; co.location=(16,-20,16); co.rotation_euler=(pi/2,0,0)
sc.render.engine='CYCLES'; sc.cycles.samples=20; sc.cycles.use_denoising=False; sc.cycles.max_bounces=0; sc.render.resolution_x=sc.render.resolution_y=PX*10; sc.render.image_settings.file_format='PNG'; sc.render.image_settings.color_mode='RGB'
try:
    pr=bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type='METAL'; pr.get_devices(); [setattr(d,'use',True) for d in pr.devices]; sc.cycles.device='GPU'
except Exception as e: print('cpu',e)
def attr(n): a=N.new('ShaderNodeAttribute'); a.attribute_name=n; return a
def go(sock,name,vt): 
    for l in list(em.inputs[0].links): nt.links.remove(l)
    L(sock,em.inputs[0]); sc.view_settings.view_transform=vt; sc.render.filepath=OUT+'/'+name+'.png'; bpy.ops.render.render(write_still=True)
# colour: paint * occlusion * grime (streaks run down, blotches anywhere)
def mth(op,a,b): n=N.new('ShaderNodeMath'); n.operation=op; [L(x,n.inputs[i]) if not isinstance(x,(int,float)) else setattr(n.inputs[i],'default_value',x) for i,x in enumerate((a,b))]; return n.outputs[0]
def vmul(c,f): n=N.new('ShaderNodeVectorMath'); n.operation='SCALE'; L(c,n.inputs[0]); L(f,n.inputs[3]); return n.outputs[0]
g=N.new('ShaderNodeNewGeometry'); mp=N.new('ShaderNodeVectorMath'); mp.operation='MULTIPLY'; mp.inputs[1].default_value=(5.5,1,.55); L(g.outputs['Position'],mp.inputs[0])
n1=N.new('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value=1.4; n1.inputs['Detail'].default_value=6; L(mp.outputs[0],n1.inputs['Vector']); n2=N.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value=2.1; n2.inputs['Detail'].default_value=7; L(g.outputs['Position'],n2.inputs['Vector'])
gr=mth('ADD',mth('MULTIPLY',n1.outputs[0],.62),mth('ADD',mth('MULTIPLY',n2.outputs[0],.55),.42)); ao=N.new('ShaderNodeAmbientOcclusion'); ao.samples=8; ao.inputs['Distance'].default_value=.9
a2=mth('ADD',mth('MULTIPLY',mth('POWER',ao.outputs['AO'],1.35),.88),.12)
go(vmul(vmul(attr('Col').outputs['Color'],a2),gr),'col','Standard')
nn=N.new('ShaderNodeVectorMath'); nn.operation='MULTIPLY_ADD'; nn.inputs[1].default_value=(.5,-.5,.5); nn.inputs[2].default_value=(.5,.5,.5); L(g.outputs['Normal'],nn.inputs[0]); go(nn.outputs[0],'nrm','Raw'); go(attr('Msk').outputs['Color'],'msk','Raw')

# crop the gutters, then paint: flat dabs (edge-keeping), bristle marks, small shifts of hue
def load(n):
    i=bpy.data.images.load(OUT+'/'+n+'.png'); i.colorspace_settings.name='Non-Color'; w,h=i.size; a=np.empty(w*h*4,np.float32); i.pixels.foreach_get(a); return a.reshape(h,w,4)[::-1,:,:3]
def crop(a): P=PX*10//8; g=(P-PX)//2; return np.concatenate([np.concatenate([a[r*P+g:r*P+g+PX,c*P+g:c*P+g+PX] for c in range(8)],1) for r in range(8)],0)
def blur(a,r,ax): 
    p=[(0,0)]*a.ndim; p[ax]=(r,r); q=np.cumsum(np.pad(a,p,'wrap'),ax,dtype=np.float64); n=a.shape[ax]; z=np.zeros_like(np.take(q,[0],ax)); q=np.concatenate([z,q],ax); return ((np.take(q,range(2*r+1,2*r+1+n),ax)-np.take(q,range(0,n),ax))/(2*r+1)).astype(np.float32)
def kuwa(t,r):
    m=blur(blur(t,r//2,0),r//2,1); v=(blur(blur(t*t,r//2,0),r//2,1)-m*m).sum(2); best=None; h=r//2+1
    for dy in(-h,h):
        for dx in(-h,h):
            M=np.roll(m,(dy,dx),(0,1)); Q=np.roll(v,(dy,dx),(0,1))
            if best is None: best,bv=M.copy(),Q.copy()
            else: k=Q<bv; best[k]=M[k]; bv[k]=Q[k]
    return best
rg=np.random.default_rng(5); col=crop(load('col')); nrm=crop(load('nrm')); msk=crop(load('msk')); out=np.empty_like(col)
def stroke(lx,ly): n=rg.random((PX,PX)).astype(np.float32); n=blur(blur(blur(n,lx,1),lx,1),ly,0); n-=n.mean(); return n/n.std()
for r in range(8):
    for c in range(8):
        S_=np.s_[r*PX:r*PX+PX,c*PX:c*PX+PX]; t=col[S_]; k=kuwa(t,4); p=k*.72+t*.28; h=stroke(16,2); v=stroke(2,20); b=stroke(26,9); w=msk[S_][:,:,1:2]
        p=p*(1+.036*(h*(1-w[:,:,0])+v*w[:,:,0])[:,:,None])+b[:,:,None]*np.array([.012,0,-.014],np.float32); out[S_]=np.clip(p,0,1)
def save(a,n,q):
    h,w,_=a.shape; i=bpy.data.images.new(n,w,h); i.colorspace_settings.name='Non-Color'; b=np.ones((h,w,4),np.float32); b[:,:,:3]=a[::-1]; i.pixels.foreach_set(b.ravel()); i.filepath_raw=OUT+'/'+n+'.jpg'; i.file_format='JPEG'; sc.render.image_settings.quality=q; i.save(quality=q)
save(out,'wall_col',88); save(np.dstack([nrm[:,:,0],nrm[:,:,2],msk[:,:,0]]),'wall_aux',86); save(np.dstack([msk[:,:,1],msk[:,:,2],msk[:,:,0]*0]),'wall_msk',80)
