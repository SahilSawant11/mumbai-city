# Two Marine Drive hotels, from photographs. Runs on top of edit_lm6's output
R0='/Users/sahil/mumbai-city/blender/';s=open(R0+'landmarks.py').read()
if '# Marine Drive hotels' in s:raise SystemExit('run edit_lm5.py and edit_lm6.py first')
a="bpy.ops.object.select_all(action='SELECT')\n";assert s.count(a)==1
s=s.replace(a,'''# Marine Drive hotels
def plot(k):
    b=D0['b'][k]; pts=list(zip(b[2::2],b[3::2])); c=(sum(x for x,_ in pts)/len(pts),sum(z for _,z in pts)/len(pts)); return c,ccw([(x-c[0],-(z-c[1])) for x,z in pts])
D0=json.load(open('/Users/sahil/mumbai-city/data/city.json'))
def railing(e,a,b,z,o,c):
    e.box(a,b,z+.95,z+1.03,o-.07,o,c); e.box(a,b,z+.12,z+.18,o-.06,o,c); e.box(a,b,z+.62,z+.66,o-.05,o,c); n=max(2,round((b-a)/.55))
    for k in range(n+1): u=a+(b-a-.05)*k/n; e.box(u,u+.05,z,z+1.0,o-.05,o,c)
# the domed cream hotel: stone base, piers, sea-green glass, iron balconies, corner tower under a ribbed dome
at,p=plot(188); CM,CM2,ST2,IR=lin(0xe9dcc0),lin(0xcdb994),lin(0xe4dccb),lin(0x3a3230); SEA=[lin(h) for h in (0x1f5f66,0x2a727a,0x245866,0x347f84)]; H=31.0; FH=3.45; B0=8.2; random.seed(5)
gp=lambda:GLOW if random.random()<.36 else random.choice(SEA)
add([(x,y,H) for x,y in p],[(0,1,2,3)],lin(0xa59c92))
W_=min(range(4),key=lambda k:p[k][0]+p[(k+1)%4][0]); N_=min(range(4),key=lambda k:-(p[k][1]+p[(k+1)%4][1])); cn=min(p,key=lambda v:v[0]-v[1])
for k in range(4):
    e=Edge(p[k],p[(k+1)%4]); L=e.L; main=k in(W_,N_); add([e.P(0,-2,0),e.P(L,-2,0),e.P(L,H,0),e.P(0,H,0)],[(0,1,2,3)],CM)
    courses(e,0,L,0,B0,0,ST2); e.box(0,L,B0-.5,B0+.15,0,.55,CM); e.box(0,L,H-.5,H+.2,-.2,1.0,CM); e.box(0,L,H+.2,H+.5,-.3,.6,CM)
    n=8 if main else 7; w=L/n
    for j in range(n):
        u=(j+.5)*w; mid=main and 2<=j<=5
        for f in range(2): z=.7+f*3.9; e.box(u-w*.36,u+w*.36,z,z+2.9,0,.07,gp()); e.box(u-w*.4,u+w*.4,z-.16,z,0,.22,CM); e.box(u-.04,u+.04,z,z+2.9,0,.13,IR)
        for f in range(6):
            z=B0+.35+f*FH; z1=z+2.75
            if not main and j%2: e.box(u-w*.2,u+w*.2,z+.6,z1-.4,0,.06,gp()); continue
            e.box(u-w*.37,u+w*.37,z+.15,z1,-.0,.06,gp()); e.box(u-.035,u+.035,z+.15,z1,0,.12,IR); e.box(u-w*.37,u+w*.37,z1-.62,z1-.55,0,.11,IR)
            e.box(u-w*.42,u+w*.42,z+2.8,z+2.95,0,.3,CM)
            if not mid: e.box(u-w*.4,u+w*.4,z-.15,z+.15,0,.25,CM)
    for j in range(n+1):
        u=min(L-.55,max(0,j*w-.27)); e.box(u,u+.55,B0,H-.4,0,.55 if main else .3,CM2 if main and 2<=j<=6 else CM)
        if main: e.box(u+.05,u+.5,H-1.5,H-.5,.5,.95,CM)
    if main:
        for f in range(6): z=B0+.2+f*FH; e.box(2*w,6*w,z-.18,z+.02,0,1.35,CM); railing(e,2*w,6*w,z,1.33,IR)
        railing(e,0,L,H+.5,.3,lin(0xa9b7b4)); [e.box(u,u+.12,H+.5,H+3.4,-1.2,-1.08,CM) for u in [L*q/6 for q in range(6)]]; e.box(1,L-4,H+3.3,H+3.42,-5,-.6,CM2)
    if k==W_:   # porte-cochere towards the sea
        c=L*.5; e.box(c-7,c+7,4.5,5.35,0,6.2,WHT); e.box(c-6.6,c+6.6,4.42,4.5,.2,6,GLOW); railing(e,c-7,c+7,5.35,6.1,lin(0x8fb5b2)); e.box(c-2.6,c+2.6,.1,3.9,0,.14,GLOW)
        for u in (c-5.8,c-4.6,c+4.2,c+5.4):
            for o_ in (2.4,5.2): e.box(u,u+.5,0,4.5,o_,o_+.5,WHT)
        for q in range(9): e.box(c-6.4+q*1.6,c-5.6+q*1.6,5.35,6.0,5.2,5.8,lin(0x3f6a34))
cx,cy=cn[0]*.80,cn[1]*.80; lathe(cx,cy,[(5.0,-1),(5.0,B0-.5),(5.7,B0-.4),(5.7,B0+.2),(4.6,B0+.2),(4.6,H+3.6),(5.3,H+3.8),(5.3,H+4.3),(4.7,H+4.4)],CM,28)
for f in range(7):
    z=B0+.5+f*FH+(.5 if f==6 else 0)
    for q in range(5):
        a0=math.atan2(cn[1],cn[0])-1.15+q*.46; m=4
        for t in range(m):
            b0,b1=a0+.05+t*.36/m,a0+.05+(t+1)*.36/m; add([(cx+math.cos(b)*4.68,cy+math.sin(b)*4.68,zz) for b,zz in ((b0,z),(b1,z),(b1,z+2.5),(b0,z+2.5))],[(0,1,2,3)],gp() if t==0 else G_); G_=G_ if t else random.choice(SEA)
    lathe(cx,cy,[(4.6,z-.35),(5.0,z-.3),(5.0,z-.1),(4.6,z-.05)],CM,28)
lathe(cx,cy,[(4.7,H+4.4),(4.6,H+5.6),(4.1,H+6.9),(3.2,H+8.0),(1.8,H+8.8),(.5,H+9.1),(.35,H+9.8),(.1,H+10.4)],CM,28)
for q in range(14): a=2*pi*q/14; R_=[(4.75,H+4.5),(4.66,H+5.6),(4.16,H+6.95),(3.25,H+8.08),(1.85,H+8.88)]; [rod((cx+math.cos(a)*r0,cy+math.sin(a)*r0,z0),(cx+math.cos(a)*r1,cy+math.sin(a)*r1,z1),.09,CM2) for (r0,z0),(r1,z1) in zip(R_,R_[1:])]
emit('HotelDome',[round(v,2) for v in at],[[26,27,math.atan2(p[1][1]-p[0][1],p[1][0]-p[0][0]),H]])
# the white and blue-glass hotel: bowed glass corner under a saucer turret, ribbon windows, striped awnings
at,p=plot(68); BL=[lin(h) for h in (0x1f3f78,0x27508c,0x2c5a94,0x1b3768)]; H=23.6; B0=4.6; FH=3.7; random.seed(8); gp=lambda:GLOW if random.random()<.24 else random.choice(BL)
add([(x,y,H) for x,y in p],[(0,1,2,3)],lin(0xb4aeaa)); cn=min(p,key=lambda v:v[0]+v[1]); W_=min(range(4),key=lambda k:p[k][0]+p[(k+1)%4][0]); S_=min(range(4),key=lambda k:p[k][1]+p[(k+1)%4][1])
for k in range(4):
    e=Edge(p[k],p[(k+1)%4]); L=e.L; add([e.P(0,-2,0),e.P(L,-2,0),e.P(L,H,0),e.P(0,H,0)],[(0,1,2,3)],WHT); e.box(0,L,H-.2,H+1.1,-.3,.45,WHT); e.box(0,L,3.4,B0,0,.9,WHT); e.box(0,L,0,3.4,0,.1,lin(0x4a4e58))
    main=k in(W_,S_); m0,m1=(L*.36,L*.60) if main else (0,0)
    for f in range(5):
        z=B0+f*FH; n=round(L/1.45)
        for j in range(n):
            u0,u1=j*L/n,(j+1)*L/n
            if main and u1>m0-.6 and u0<m1+.6: continue
            e.box(u0+.03,u1-.03,z+1.35,z+3.55,0,.10,gp())
        for a_,b_ in (((0,m0-.6),(m1+.6,L)) if main else ((0,L),)): e.box(a_,b_,z+.02,z+1.35,0,.75,WHT); e.box(a_,b_,z+1.28,z+1.4,0,.85,WH2)
    if main:
        e.box(m0-.9,m0,B0,H+1.6,0,1.3,WHT); e.box(m1,m1+.9,B0,H+1.6,0,1.3,WHT); e.box(m0,m1,B0+10.6,H+1.6,0,1.1,WHT); e.box(m0-1.4,m1+1.4,B0+10.3,B0+10.9,0,1.8,WH2)
        for i in range(5):
            for j in range(5): w=(m1-m0)/5; e.box(m0+i*w+.04,m0+(i+1)*w-.04,B0+j*2.06+.04,B0+(j+1)*2.06,.2,.5,gp())
        for i in range(2):
            for f in range(2): u=m0+(m1-m0)*(.28+.44*i); z=B0+12.0+f*3.6; e.box(u-1.15,u+1.15,z,z+2.0,1.1,1.16,gp()); e.box(u-1.35,u+1.35,z-.2,z,1.1,1.4,WH2)
        e.box(m0-2.5,m1+2.5,3.5,4.5,0,3.6,WHT); e.box(m0-2.2,m1+2.2,3.42,3.5,.2,3.4,GLOW); e.box(m0+1,m1-1,.1,3.1,.1,.2,GLOW); [e.box(m0-2.3+q*.9,m0-1.95+q*.9,3.85,4.2,3.6,3.66,lin(0x5a6f96)) for q in range(int((m1-m0+4.6)/.9))]
        n=int(L/4.2)
        for j in range(n):
            u=(j+.5)*L/n
            if m0-3<u<m1+3: continue
            e.box(u-1.5,u+1.5,.7,3.2,.1,.16,GLOW if j%3 else BL[0])
            for q in range(8): u0=u-1.7+q*.425; add([e.P(u0,3.3,.3),e.P(u0+.425,3.3,.3),e.P(u0+.425,2.2,1.7),e.P(u0,2.2,1.7)],[(0,1,2,3)],WHT if q%2 else lin(0x2a62ae)); add([e.P(u0,2.2,1.7),e.P(u0+.425,2.2,1.7),e.P(u0+.425,1.9,1.7),e.P(u0,1.9,1.7)],[(0,1,2,3)],WHT if q%2 else lin(0x2a62ae))
cx,cy=cn[0]*.74,cn[1]*.74; lathe(cx,cy,[(7.0,3.4),(7.6,3.4),(7.6,B0),(6.7,B0),(6.7,H),(7.5,H+.1),(7.5,H+1.4),(6.2,H+1.5)],WHT,36); ac=math.atan2(cn[1],cn[0])
for q in range(18):
    for j in range(10): a0,a1=ac-1.75+q*.1944+.008,ac-1.75+(q+1)*.1944-.008; z0,z1=B0+.2+j*1.86,B0+.2+(j+1)*1.86-.07; add([(cx+math.cos(a)*6.86,cy+math.sin(a)*6.86,z) for a,z in ((a0,z0),(a1,z0),(a1,z1),(a0,z1))],[(0,1,2,3)],GLOW if random.random()<.10 else BL[(q//3+j)%4])
lathe(cx,cy,[(4.3,H+1.4),(4.3,H+3.7),(4.9,H+4.0),(7.2,H+4.9),(7.3,H+5.3),(6.6,H+5.6),(2.4,H+6.1),(1.1,H+6.3),(.9,H+7.0),(0.05,H+7.2)],WHT,36); lathe(cx,cy,[(4.36,H+2.1),(4.36,H+3.3)],GLOW,30,smooth=False)
emit('HotelBlue',[round(v,2) for v in at],[[L,L,math.atan2(p[1][1]-p[0][1],p[1][0]-p[0][0]),H]])
'''+a)
s=s.replace("a0=math.atan2(cn[1],cn[0])-1.15+q*.46; m=4","a0=math.atan2(cn[1],cn[0])-1.15+q*.46; m=4; G_=gp()").replace("gp() if t==0 else G_); G_=G_ if t else random.choice(SEA)","G_)")
open(R0+'landmarks.py','w').write(s)
