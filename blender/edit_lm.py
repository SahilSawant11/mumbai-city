p='blender/landmarks.py';s=open(p).read()
def R(a,b,c=1):
    global s
    assert s.count(a)==c,(s.count(a),a[:90]);s=s.replace(a,b)
i=s.index("# CST: honey stone");j=s.index("# Taj: pale stone")
s=s[:i]+r'''# helpers for the bigger sets
def bx(c,h,col,rz=0,glow=None):
    """box: centre, half sizes"""
    cs,sn=math.cos(rz),math.sin(rz); V=[(c[0]+x*h[0]*cs-y*h[1]*sn,c[1]+x*h[0]*sn+y*h[1]*cs,c[2]+z*h[2]) for z in(-1,1) for x,y in((-1,-1),(1,-1),(1,1),(-1,1))]
    faces(V,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],col)
def rod(a,b,r,col,r2=None,n=4):
    a,b=Ve(a),Ve(b); d=(b-a).normalized(); X=d.cross(Ve((0,0,1))); X=X.normalized() if X.length>.02 else Ve((1,0,0)); Y=d.cross(X); r2=r if r2 is None else r2
    V=[tuple(q+(X*math.cos(2*pi*(k+.5)/n)+Y*math.sin(2*pi*(k+.5)/n))*w) for q,w in((a,r),(b,r2)) for k in range(n)]; faces(V,[(k,(k+1)%n,n+(k+1)%n,n+k) for k in range(n)]+[tuple(range(n))[::-1],tuple(range(n,2*n))],col)
def ridge(x0,x1,y0,y1,z,h,col,trim,ov=.6):
    """slate roof along the longer side, with dormers and iron cresting"""
    lx=x1-x0>y1-y0; a,b,c,d=(x0,x1,y0,y1) if lx else (y0,y1,x0,x1); P=lambda u,v,w:(u,v,w) if lx else (v,u,w); m=(c+d)/2; hp=(d-c)*.42
    V=[P(a-ov,c-ov,z),P(b+ov,c-ov,z),P(b+ov,d+ov,z),P(a-ov,d+ov,z),P(a+hp,m,z+h),P(b-hp,m,z+h)]; faces(V,[(0,1,5,4),(2,3,4,5),(1,2,5),(3,0,4)],col)
    n=int((b-a-2*hp)/1.2)
    for k in range(n+1): u=a+hp+(b-a-2*hp)*k/max(1,n); q=P(u,m,z+h); lathe(q[0],q[1],[(.12,z+h-.1),(.07,z+h+.7),(.02,z+h+1.1)],trim,4,smooth=False)
    n=max(2,int((b-a-2*hp)/8))
    for k in range(n):
        u=a+hp+(b-a-2*hp)*(k+.5)/n
        for sgn in (-1,1):
            v=m+sgn*(d-c)*.30; w=z+h*.40; f=P(u,v,w+.9); bx(f,(1.0,1.6,1.1) if lx else (1.6,1.0,1.1),WALL); g=P(u,v+sgn*1.64,w+.9); bx(g,(.6,.05,.75) if lx else (.05,.6,.75),GLOW); t=P(u,v,w+2.0); lathe(t[0],t[1],[(1.55,w+1.9),(.05,w+3.7)],col,4,smooth=False)
# CSMT: banded honey stone, slate roofs, domed corner towers, the great ribbed dome with its torch-bearer
p,H,c0=foot('CST'); WALL,WAL2,TR,LEAD,SLATE=lin(0xc08a50),lin(0x9c6038),lin(0xeadab8),lin(0x77857f),lin(0x5a5560)
E=facade(p,H,[8.4,7.8,7.8],4.6,WALL,TR); big=sorted(E,key=lambda e:-e.L)
for e in E:
    if e.L>3:
        for z in (3.1,6.4,11.2,13.0,19.0,20.8): e.box(0,e.L,z,z+.55,0,.10,WAL2)
for e in big[:5]: gable(e,e.L/2,min(15,e.L*.4),H,10,WALL,TR)
lx,ly=lambda x:x-c0[0],lambda z:-(z-c0[1])
for a,b,c,d in ((1683,1738,3346,3376),(1681,1736,3266,3298),(1744,1790,3268,3366)): ridge(lx(a),lx(b),ly(d),ly(c),H+.3,7.5,SLATE,TR)
for x,y in ((lx(1690),ly(3378)),(lx(1678),ly(3272.5)),(lx(1681),ly(3301)),(lx(1687),ly(3329)),(lx(1798),ly(3366)),(lx(1776),ly(3263))):
    lathe(x,y,[(3.7,0),(3.7,H+9)],WALL,10,smooth=False)
    for z in (4,8.4,16.2,H,H+8.6): lathe(x,y,[(3.7,z-.3),(4.2,z),(4.2,z+.35),(3.7,z+.6)],TR,10,smooth=False)
    dome(x,y,H+9,3.3,LEAD,WALL,TR,3.4,rib=.05,n=20,win=8)
# the courtyard porch: three tall arches, balcony, gable with the station clock
xc,yc=lx(1741),ly(3321.5); e=Edge((xc-6.5,yc+12.5),(xc-6.5,yc-12.5)); add([e.P(0,-2,0),e.P(25,-2,0),e.P(25,H+6,0),e.P(0,H+6,0)],[(0,1,2,3)],WALL); bx((xc,yc,H/2+2),(6.4,12.4,H/2+3.9),WALL)
for u in (4.2,12.5,20.8): e.arch(u,.5,5.6 if u==12.5 else 4.6,9.6,TR,lit=1,d=.1)
for u in (2.6,6.2,10.4,14.6,18.8,22.4): e.arch(u,13.2,2.1,5.6,TR,lit=.8,d=.1)
for u in (3,7,18,22): e.arch(u,21.5,1.9,5.2,TR,lit=.6,d=.1)
for z in (11.4,20.2,H+5.4): e.box(-.5,25.5,z,z+.7,0,1.5,TR)
for k in range(17): e.box(.4+k*1.5,.75+k*1.5,12.1,13.1,.9,1.2,TR)
gable(e,12.5,12,H+6,8,WALL,TR); cc=Ve(e.P(12.5,H+2.4,.5))
for r,d,col in ((3.0,0,TR),(2.45,.12,lin(0xf4eddc))): add([tuple(cc+e.t*math.cos(2*pi*k/24)*r+Ve((0,0,math.sin(2*pi*k/24)*r))+e.n*d) for k in range(24)],[tuple(range(24))],col)
for a,l,w in ((.9,1.4,.16),(2.5,2.0,.11)): q=cc+e.n*.2; dd=e.t*math.cos(a)+Ve((0,0,math.sin(a))); o=dd.cross(e.n)*w; add([tuple(q-o),tuple(q+o),tuple(q+dd*l+o*.5),tuple(q+dd*l-o*.5)],[(0,1,2,3)],lin(0x1c1a20))
for y in (yc-12.5,yc+12.5): turret(xc-6.5,y,0,1.9,H+11,WALL,TR,LEAD,n=8)
# great dome
x,y=xc+9,yc; s0=9.6; q=[(x-s0,y-s0),(x+s0,y-s0),(x+s0,y+s0),(x-s0,y+s0)]
for i in range(4):
    e=Edge(q[i],q[(i+1)%4],H); faces([e.P(0,0,0),e.P(2*s0,0,0),e.P(2*s0,15,0),e.P(0,15,0)],[(0,1,2,3)],WALL)
    for k in range(3): e.arch(2*s0*(k+.5)/3,3.2,4.0,9.4,TR,lit=1)
    for z in (2.2,13.6): e.box(-.6,2*s0+.6,z,z+1.0,-.3,.9,TR)
    turret(*q[i],H,1.9,18,WALL,TR,LEAD)
dome(x,y,H+15,9.0,LEAD,WALL,TR,9.5,rib=.06,n=40,win=16)
z=H+15+9.5+.5+9*1.18+9*.17*6.0; ST=lin(0xe9e2d2); lathe(x,y,[(1.5,z-6),(1.3,z-.2),(1.5,z)],TR,10); lathe(x,y,[(.95,z),(.75,z+1.6),(.55,z+2.6),(.62,z+3.4),(.22,z+3.9),(.30,z+4.4),(.05,z+4.9)],ST,10); rod((x,y,z+3.4),(x-1.0,y,z+5.6),.18,ST); lathe(x-1.0,y,[(.1,z+5.5),(.32,z+5.9),(.04,z+6.7)],GLOW,6)
# forecourt: railings, gate piers with the lion and the tiger
for k in range(26): yy=ly(3304)-k*1.55; bx((lx(1684),yy,1.1),(.05,.05,1.1),lin(0x2a2c30))
bx((lx(1684),(ly(3304)+ly(3343))/2,2.0),(.06,19.5,.06),lin(0x2a2c30))
for yy in (ly(3316),ly(3327)):
    bx((lx(1684),yy,1.9),(.9,.9,1.9),WALL); bx((lx(1684),yy,3.95),(1.15,1.15,.18),TR); b=Ve((lx(1684),yy,4.1)); rod(b+Ve((.9,0,.55)),b+Ve((-.5,0,.75)),.42,ST,.5,8); rod(b+Ve((-.5,0,.7)),b+Ve((-.95,0,1.45)),.42,ST,.45,8); bx(b+Ve((-1.2,0,1.5)),(.28,.24,.24),ST)
    for a,c in ((-.7,.3),(-.7,-.3),(.75,.3),(.75,-.3)): rod(b+Ve((a,c,0)),b+Ve((a,c,.6)),.14,ST)
objs.append((done('CST',0),x,y))

# ---- The Trident and the Oberoi at Nariman Point (35 storeys, 117 m; the lower one's height is estimated)
def slab(cx,cy,w,d,H0,H1,fl,bay,rz,wall,fin,glass,lit,band=None):
    """hotel slab: projecting fins and sills around recessed glass, random lit rooms"""
    cs,sn=math.cos(rz),math.sin(rz); P=lambda a,b:(cx+a*cs-b*sn,cy+a*sn+b*cs); q=[P(-w/2,-d/2),P(w/2,-d/2),P(w/2,d/2),P(-w/2,d/2)]; add([(*v,H1) for v in q],[(0,1,2,3)],lin(0x8b8288)); nf=round((H1-H0)/fl); fh=(H1-H0)/nf
    for i in range(4):
        e=Edge(q[i],q[(i+1)%4]); L=e.L; n=max(1,round(L/bay)); b=L/n; end=i%2==1
        add([e.P(0,H0,0),e.P(L,H0,0),e.P(L,H1,0),e.P(0,H1,0)],[(0,1,2,3)],wall)
        for f in range(nf):
            z=H0+f*fh
            if end and abs(0)<1: e.box(L*.40,L*.60,z+fh*.25,z+fh*.8,0,.08,GLOW if random.random()<lit*.6 else glass); continue
            for k in range(n): e.box(k*b+.35,(k+1)*b-.35,z+fh*.24,z+fh*.90,0,.06,GLOW if random.random()<lit else tuple(g*random.uniform(.7,1.5) for g in glass))
            e.box(0,L,z-.08,z+fh*.20,0,.75,fin)
        if not end:
            for k in range(n+1): e.box(k*b-.16,k*b+.16,H0,H1,0,.95,fin)
        e.box(-.4,L+.4,H1-.3,H1+1.8,-.5,1.0,fin)
    return P
WALL,FIN,GL=lin(0xd9c9ae),lin(0xf0e6d2),lin(0x2d3850); cx,cz=118,4683; rz=-math.atan2(43,54)
P=slab(0,0,66,19,13,117,3.1,4.1,rz,WALL,FIN,GL,.34); m=P(0,0)
for a,b,w,d,h in ((-12,0,16,12,6),(14,0,11,11,9),(0,0,40,14,3)): bx((*P(a,b),118+h/2),(w/2,d/2,h/2),FIN,rz)
for sgn in (-1,1):  # sign band, letters as plain lit bars
    q=[P(-14,sgn*10.8),P(14,sgn*10.8)]; e=Edge(q[0],q[1]) if sgn<0 else Edge(q[1],q[0])
    e.box(0,28,118.6,122.4,-.3,.1,lin(0x2a2530))
    for k in range(7): e.box(3.2+k*3.2,5.2+k*3.2,119.4,121.6,.1,.25,GLOW)
bx((*P(0,0),15.2),(38,17,2.2),lin(0xc9b698),rz); [bx((*P(-34+k*5.2,-17.4),9),(.5,.5,8.5),FIN,rz) for k in range(14)]; bx((*P(0,-21),6.2),(12,5,.4),FIN,rz); [bx((*P(a,-25),3),(.35,.35,3),FIN,rz) for a in (-11,-4,4,11)]
o=done('Trident',0); o['at']=(cx,cz); objs.append((o,0,0))
cx,cz=60,4757; WALL,FIN,GL=lin(0x8d6a52),lin(0xd8c3a2),lin(0x273044)
P=slab(0,0,58,26,13,52,3.2,4.3,-math.atan2(43,54)+pi/2,WALL,FIN,GL,.42); Q=slab(*P(-8,-16),34,14,13,40,3.2,4.3,-math.atan2(43,54)+pi/2,WALL,FIN,GL,.42); r2=-math.atan2(43,54)+pi/2
bx((*P(0,0),55),(16,9,3),FIN,r2); bx((*P(0,0),59.5),(8,6,1.5),lin(0x27303f),r2); bx((*P(0,0),14.6),(34,19,1.6),FIN,r2)
for k in range(9): bx((*P(-26+k*6.5,-23.5),14.5),(1.6,1.6,1.1),lin(0x3f6a3c),r2+.5)
o=done('Oberoi',0); o['at']=(cx,cz); objs.append((o,0,0))

# ---- Wankhede: two seating decks, open concourses on raking frames, and the white fabric roof hung from 45 trusses
N=90; CO,CO2=lin(0xcbbfb2),lin(0x8d8490); SEAT=[lin(0x1f4fa8)]*6+[lin(0x2a62c4)]*2; ACC=lin(0xf08a28); SH=[lin(h) for h in (0xf2efe8,0x2f6fd0,0x2f6fd0,0xe9b23c,0xd8483a,0x20242e,0xf2efe8)]
el=lambda r,a,z:(math.cos(a)*r*.97,math.sin(a)*r*1.03,z); A=[2*pi*k/N for k in range(N)]
gap=lambda k:k%15==7
def ring(r0,z0,r1,z1,c,skip=None):
    for k in range(N):
        if skip and skip(k): continue
        a,b=A[k],A[(k+1)%N] if k<N-1 else 2*pi; add([el(r0,a,z0),el(r0,b,z0),el(r1,b,z1),el(r1,a,z1)],[(0,1,2,3)],c(k) if callable(c) else c)
def tier(r0,z0,rows,tr,rh,dens):
    for i in range(rows):
        r,z=r0+i*tr,z0+i*rh; ring(r,z,r+tr,z,CO2); ring(r+tr,z,r+tr,z+rh,CO2)
        for k in range(N):
            if gap(k): continue
            for h in (0,.5):
                a,b=A[k]+h*2*pi/N+.004,A[k]+(h+.5)*2*pi/N-.004; blk=(k//15)%6; sc=ACC if blk in(1,4) and i%9<2 else random.choice(SEAT)
                add([el(r+tr*.35,a,z+.1),el(r+tr*.35,b,z+.1),el(r+tr*.8,b,z+rh*1.5),el(r+tr*.8,a,z+rh*1.5)],[(0,1,2,3)],sc)
                if random.random()<dens:
                    m=(a+b)/2+random.uniform(-.3,.3)*(b-a); w=.0055; g=random.choice(SH); add([el(r+tr*.5,m-w,z+.4),el(r+tr*.5,m+w,z+.4),el(r+tr*.55,m+w*.7,z+1.35),el(r+tr*.55,m-w*.7,z+1.35)],[(0,1,2,3)],g)
tier(71,1.9,17,.92,.46,.62); tier(84,13.6,19,.92,.66,.62)
G1,G2=lin(0x4f8f3c),lin(0x6aa84a)
for k in range(17):  # mown stripes
    x0,x1=-68+8*k,-60+8*k; f=lambda x:1.03*math.sqrt(max(0,68**2-(x/.97)**2)) if abs(x)<66 else 0
    xs=[x0+(x1-x0)*i/4 for i in range(5)]; V=[(x,-f(x),.25) for x in xs]+[(x,f(x),.25) for x in xs[::-1]]; add(V,[tuple(range(10))],G1 if k%2 else G2)
ring(64.6,.32,65.1,.32,lin(0xf5f2ea)); bx((0,0,.30),(1.6,10.5,.03),lin(0xcdb07c))
for k in range(40): a,b=2*pi*k/40,2*pi*(k+.5)/40; add([(27*math.cos(q)*1.0,27*math.sin(q),.34) for q in (a,b)]+[(27.4*math.cos(q),27.4*math.sin(q),.34) for q in (b,a)],[(0,1,2,3)],lin(0xf5f2ea))
ring(70.2,.2,70.2,1.5,lambda k:[lin(0x1c3f8c),lin(0xf1ece0),lin(0xd8483a),lin(0xe9b23c),lin(0x22262f)][(k//3)%5]); ring(70.2,1.5,71,1.9,CO)
for sgn in (1,-1): bx((0,sgn*71.5,3.6),(7,.3,3.4),lin(0xf3f0ea))
ring(86.6,9.8,86.6,13.6,lambda k:GLOW if k%3 else lin(0x2b3446)); ring(84,13.0,84,14.2,lambda k:CO if k%9 else ACC); ring(86.6,9.8,84,13.0,CO)
R1=101.6; top=26.2; ring(R1,top,R1+1.2,top,CO); ring(R1+1.2,top,R1+1.2,top-1.4,CO)
for z in (5.2,10.6,16.0,21.4): ring(R1-5,z,R1+.9,z,CO); ring(R1+.9,z-.5,R1+.9,z+1.1,lambda k:lin(0xe7dccb) if (k//5)%2 else lin(0xd9cbb9)); ring(R1-4.8,z-4.6,R1-4.8,z,lambda k:GLOW if random.random()<.34 else lin(0x473f52))
ring(R1-4.8,0,R1-4.8,5,lin(0x57506a))
for k in range(0,N,2):
    a=A[k]; rod(el(R1+3.4,a,0),el(R1+.6,a,top),.55,CO,.4); rod(el(R1+.4,a,10),el(R1-5,a,15),.3,CO2)
for k in range(6):  # spiral ramps / stair towers and stand names as bright panels
    a=2*pi*(k+.5)/6; c=el(R1+5.5,a,0); lathe(c[0],c[1],[(4.2,0),(4.2,23)],CO,14,smooth=False); [lathe(c[0],c[1],[(4.2,z),(4.7,z+.1),(4.7,z+.9),(4.2,z+1)],lin(0xe7dccb),14,smooth=False) for z in (4,9,14,19,22.4)]; lathe(c[0],c[1],[(5,23),(.1,26)],lin(0x2e5fb0),14,smooth=False)
T=45; FAB,FAB2,STL=lin(0xf4efe4),lin(0xd9cfd0),lin(0xe7e2dc)
for k in range(T):
    a,b=2*pi*k/T,2*pi*(k+1)/T; m=(a+b)/2; zo,zi=32.5,30.2
    O=[el(R1+3,a,zo),el(R1+3,m,zo+2.6),el(R1+3,b,zo)]; M=[el(90,a,zo+.4),el(90,m,zo+4.6),el(90,b,zo+.4)]; I=[el(75,a,zi),el(77.5,m,zi+2.4),el(75,b,zi)]
    for U,W in ((O,M),(M,I)):
        add([U[0],U[1],W[1],W[0]],[(0,1,2,3)],FAB,True); add([U[1],U[2],W[2],W[1]],[(0,1,2,3)],FAB2,True)
    mast=el(R1+4.6,a,40.5); rod(el(R1+2.6,a,24),mast,.42,STL,.22,6); rod(mast,el(77,a,zi),.10,STL); rod(mast,el(90,a,zo+.5),.08,STL); rod(mast,el(R1+10,a,0),.10,STL)
    rod(el(R1+2,a,30.6),el(75,a,zi-.3),.26,STL,.16); rod(el(R1+2,a,28.4),el(84,a,zi-.5),.18,STL); rod(el(75,a,zi),el(75,b,zi),.20,STL); rod(el(R1+3,a,zo),el(R1+3,b,zo),.20,STL)
    if k%3==0: c=Ve(el(75.6,a,zi-.9)); bx(c,(1.5,.25,.55),GLOW,a+pi/2)
o=done('Wankhede',0); o['at']=(611,3439); objs.append((o,0,0))

# ---- Sea Link: the 128 m Bandra tower and the 55 m Worli pair; local +y runs along the deck
CN,CN2,CB=lin(0xd8cdc6),lin(0xb5a8a8),lin(0xf3ece2)
def tower(H,half,spread,kz,yo,reach,ns,r):
    dz=16
    for sx in (1,-1):
        for sy in (1,-1):
            pts=[(sx*half*.62,yo+sy*spread,0),(sx*half,yo+sy*spread*.8,dz),(sx*2.2,yo+sy*1.3,H*kz),(sx*1.5,yo+sy*1.0,H)]
            for a,b,w0,w1 in zip(pts,pts[1:],(r*1.15,r,r*.8),(r,r*.8,r*.5)): rod(a,b,w0,CN if sy>0 else CN2,w1,8)
    for f in (.80,.88,.96): bx((0,yo,H*f),(2.6,1.9,.5),CN)
    bx((0,yo,H*kz),(3.4,2.6,1.6),CN); bx((0,yo,H+.6),(1.5,1.2,.8),CN2); bx((0,yo,H+2.0),(.25,.25,1.0),lin(0xf04030)); bx((0,yo,12.3),(half*1.02,spread*.75,1.0),CN2); bx((0,yo,.9),(half*.95,spread*1.5,1.6),CN2)
    for sx in (1,-1):
        for edge in (half-2.2,2.0):
            for sy in (1,-1):
                for k in range(ns): f=(k+1)/ns; rod((sx*1.2,yo+sy*.9,H*(kz+.02+(.95-kz)*f)),(sx*edge,yo+sy*(reach*(.10+.90*f)),18),.13,CB,n=3)
tower(128,24,9,.70,0,236,22,3.0); o=done('LinkBandra',0); objs.append((o,0,0))
for yo in (-75,75): tower(58,23,5,.72,yo,70,10,1.9)
o=done('LinkWorli',0); objs.append((o,0,0))

# ---- Mumbai local: 21 m coach, open doorways with riders, barred windows; generic livery. Runs along y, floor 1.1 m up
STE,PUR,LIL,YEL,DK=lin(0xd6d2d4),lin(0x5a3a8c),lin(0xb59ad0),lin(0xf2b824),lin(0x1c1a22)
def coach(cab,pan):
    L2=10.3; W2=1.83; D=(-6.6,0,6.6)
    for s in (1,-1):
        e=Edge((W2,-L2),(W2,L2)) if s>0 else Edge((-W2,L2),(-W2,-L2)); L=2*L2; dr=[d*s+L2 for d in D]
        cuts=[0]+[v for d in dr for v in (d-1.0,d+1.0)]+[L]
        for i in range(0,len(cuts),2):
            a,b=cuts[i],cuts[i+1]; e.box(a,b,1.0,1.95,-.1,0,STE); e.box(a,b,1.95,2.25,-.1,.02,PUR); e.box(a,b,3.1,3.75,-.1,0,STE); e.box(a,b,3.30,3.45,-.1,.02,LIL)
            n=max(1,round((b-a-.4)/1.25)); w=(b-a-.4)/n
            for k in range(n):
                u=a+.2+k*w; e.box(u,u+.13,2.25,3.1,-.1,0,STE); e.box(u+w-.13,u+w,2.25,3.1,-.1,0,STE); e.box(u+.13,u+w-.13,2.25,3.1,-.12,-.08,GLOW if random.random()<.75 else DK)
                for q in range(4): e.box(u+.13,u+w-.13,2.38+q*.18,2.40+q*.18,-.05,-.02,STE)
        for d in dr:
            e.box(d-1.0,d+1.0,3.35,3.75,-.1,0,STE); e.box(d-1.0,d+1.0,1.05,1.12,-.9,.05,YEL); e.box(d-.03,d+.03,1.1,3.35,-.25,-.19,STE); e.box(d-1.0,d+1.0,1.1,3.35,-1.0,-.95,GLOW)
            for u in (d-.55,d+.5):
                if random.random()<.8:
                    g=random.choice(SH); sk=lin(0x8e5c3a); z=1.12; o2=random.uniform(-.35,-.02); e.box(u-.13,u+.13,z,z+.82,o2-.2,o2,lin(0x2c3346)); e.box(u-.21,u+.21,z+.82,z+1.42,o2-.24,o2+.02,g); e.box(u-.10,u+.10,z+1.46,z+1.72,o2-.2,o2+.0,sk); e.box(u-.11,u+.11,z+1.66,z+1.76,o2-.22,o2+.01,DK)
    R=[(W2,3.75),(1.55,4.0),(.9,4.14),(0,4.18)]; R=R+[(-a,b) for a,b in R[-2::-1]]
    for (a,b),(c,d) in zip(R,R[1:]): add([(a,-L2,b),(a,L2,b),(c,L2,d),(c,-L2,d)],[(0,1,2,3)],lin(0xa9a5ad))
    for y in (-8,-4,4,8): bx((0,y,4.25),(.55,.9,.14),lin(0x8c8890))
    for y in (-L2,L2):
        f=1 if y>0 else -1; add([(W2,y,1.0),(W2,y,3.75)]+[(a,y,b) for a,b in R[1:-1]]+[(-W2,y,3.75),(-W2,y,1.0)],[tuple(range(len(R)+2))],STE if not(cab and f>0) else YEL); bx((0,y+f*.2,2.2),(.6,.25,1.1),DK) if not(cab and f>0) else None
    if cab:
        y=L2+.02; bx((0,y+.04,2.95),(1.45,.06,.45),DK); bx((0,y+.05,1.5),(W2,.05,.22),PUR); bx((0,y+.05,3.62),(.8,.05,.14),GLOW); [bx((s*1.2,y+.07,1.85),(.2,.07,.16),GLOW) for s in (1,-1)]; bx((0,y+.3,1.0),(1.3,.25,.18),DK)
    if pan: bx((0,3,4.35),(.8,.9,.08),DK); rod((0,2.4,4.4),(0,3.6,5.0),.05,DK); rod((0,3.6,5.0),(0,2.7,5.6),.05,DK); bx((0,2.7,5.62),(.85,.08,.03),DK)
    bx((0,0,.85),(1.5,L2-.2,.16),DK)
    for y in (-7,7):
        bx((0,y,.55),(1.2,1.6,.2),DK); [lathe_w(s*.84,y+o,.46) for s in (1,-1) for o in (-1.2,1.2)]
def lathe_w(x,y,r): V=[(x+d,y+math.cos(2*pi*k/12)*r,r+math.sin(2*pi*k/12)*r) for d in (-.07,.07) for k in range(12)]; faces(V,[(k,(k+1)%12,12+(k+1)%12,12+k) for k in range(12)]+[tuple(range(12)),tuple(range(12,24))],lin(0x3a3640))
coach(False,True); objs.append((done('Coach',0),0,0)); coach(True,False); objs.append((done('CoachCab',0),0,0))
'''+s[j:]
R("inv[t].astype(np.uint32)),core=[round(x,1),round(-y,1)])","inv[t].astype(np.uint32)),core=[round(x,1),round(-y,1)]); J[o.name].update(at=list(o['at'])) if 'at' in o else None")
open(p,'w').write(s)
