# Bandra station and the auto-rickshaw. Runs on top of edit_lm5's output
R0='/Users/sahil/mumbai-city/blender/';s=open(R0+'landmarks.py').read()
if '# Bandra station' in s:raise SystemExit('run edit_lm5.py first')
a="bpy.ops.object.select_all(action='SELECT')\n";assert s.count(a)==1
s=s.replace(a,'''# Bandra station, 1888: long tiled hall, half-timbered dormers, twin-arched stone porch, lantern. Front faces -y
WH,BS,TIL,TI2,WD=lin(0xefe8d8),lin(0x6a6058),lin(0xb3583c),lin(0x9c4a34),lin(0x5a342a); HL,YF,YB=25.0,-6.0,8.0; WALL,TR=BS,WH
def tiles(p0,p1,p2,p3,n=9):   # p0,p1 along the eaves, p2,p3 along the top; courses as thin laps
    p0,p1,p2,p3=map(Ve,(p0,p1,p2,p3)); N=(p1-p0).cross(p3-p0).normalized(); N=N if N.z>0 else -N
    for k in range(n):
        a,b=k/n,(k+1)/n; q=[p0.lerp(p3,a)+N*.09,p1.lerp(p2,a)+N*.09,p1.lerp(p2,b)+N*.01,p0.lerp(p3,b)+N*.01]; add([v[:] for v in q],[(0,1,2,3)],tone(TIL if k%2 else TI2,.06)); add([(p0.lerp(p3,a))[:],(p1.lerp(p2,a))[:],q[1][:],q[0][:]],[(0,1,2,3)],TI2)
add([(-HL,YF,0),(HL,YF,0),(HL,YB,0),(-HL,YB,0)],[(0,1,2,3)],BS); bx((0,(YF+YB)/2-.6,.0),(HL+1,(YB-YF)/2+2.6,.16),lin(0xa89c8c))
for e in (Edge((-HL,YF),(HL,YF)),Edge((HL,YB),(-HL,YB)),Edge((HL,YF),(HL,YB)),Edge((-HL,YB),(-HL,YF))):
    thru=e.L>30; [courses(e,a_,b_,0,4.2,0,BS) for a_,b_ in (((0,HL-1.8),(HL+1.8,2*HL)) if thru else ((0,e.L),))]; thru and courses(e,HL-1.8,HL+1.8,3.4,4.2,0,BS); e.box(0,e.L,4.2,6.4,-.1,.02,WH); n=max(2,round(e.L/3.4)) if not thru else 16
    for k in range(n):
        u=(k+.5)*e.L/n
        if thru and abs(u-HL)<3: continue
        e.box(u-.75,u+.75,.1,3.0,.0,.10,lin(0x2a2224) if k%3 else GLOW); e.box(u-.95,u-.75,0,3.2,0,.2,WH); e.box(u+.75,u+.95,0,3.2,0,.2,WH); e.box(u-1,u+1,3.0,3.35,0,.24,WH)
        for j in range(-2,3): e.box(u+j*.62-.07,u+j*.62+.07,4.5,6.2,0,.07,WD)
        e.box(u-.9,u+.9,4.9,5.9,.0,.05,GLOW if k%2 else lin(0x2c3346))
# the passage through to the platforms
for s_ in (-1,1):
    add([(s_*1.8,YF,0),(s_*1.8,YB,0),(s_*1.8,YB,3.4),(s_*1.8,YF,3.4)],[(0,1,2,3)],WH); bx((s_*1.77,(YF+YB)/2,.55),(.05,(YB-YF)/2,.55),lin(0x7a4a38)); [bx((s_*1.72,y_,1.9),(.04,1.1,.55),c_) for y_,c_ in ((-3,lin(0x2f63a6)),(1,lin(0xe9b62e)),(5,lin(0x3f8a5a)))]
add([(-1.8,YF,3.4),(1.8,YF,3.4),(1.8,YB,3.4),(-1.8,YB,3.4)],[(0,1,2,3)],lin(0xd8cfbd)); [bx((0,y_,3.34),(.6,.12,.04),GLOW) for y_ in (-4,0,4)]
# verandah roof and posts, then the main roof with hipped ends
for y0_,y1_,sg in ((YF,YF-3.4,-1),(YB,YB+3.0,1)):
    tiles((-HL-.6,y1_,3.1),(HL+.6,y1_,3.1),(HL+.6,y0_,4.6),(-HL-.6,y0_,4.6),7); bx((0,y1_,3.0),(HL+.6,.06,.16),WD)
    for k in range(17):
        x=-HL+k*HL/8
        if sg<0 and abs(x)<5: continue
        bx((x,y1_-sg*.3,1.55),(.11,.11,1.45),WD); [rod((x,y1_-sg*.3,2.4),(x+d*.7,y1_-sg*.3,3.0),.05,WD) for d in (-1,1)]
RZ,RY=9.6,(YF+YB)/2
tiles((-HL-1,YF-1,6.3),(HL+1,YF-1,6.3),(HL-5,RY,RZ),(-HL+5,RY,RZ),13); tiles((HL+1,YB+1,6.3),(-HL-1,YB+1,6.3),(-HL+5,RY,RZ),(HL-5,RY,RZ),13)
for s_ in (1,-1):
    V=[(s_*(HL+1),YF-1,6.3),(s_*(HL+1),YB+1,6.3),(s_*(HL-5),RY,RZ)]; add(V if s_>0 else V[::-1],[(0,1,2)],TIL)
rod((-HL+5,RY,RZ),(HL-5,RY,RZ),.16,TI2); bx((0,YF-1,6.22),(HL+1,.08,.14),WD); bx((0,YB+1,6.22),(HL+1,.08,.14),WD)
# half-timbered dormers
for x in (-20,-11.5,11.5,20):
    e=Edge((x-1.9,YF-1.1),(x+1.9,YF-1.1)); add([e.P(0,5.6,0),e.P(3.8,5.6,0),e.P(3.8,7.2,0),e.P(1.9,9.3,0),e.P(0,7.2,0)],[(0,1,2,3,4)],WH)
    for u in (0,.62,1.25,1.9,2.55,3.18,3.8): h=7.2+2.1*(1-abs(u-1.9)/1.9); e.box(u-.08,u+.08,5.6,h,0,.08,WD)
    e.box(0,3.8,7.1,7.3,0,.1,WD); e.box(.7,3.1,5.9,6.9,.0,.06,GLOW)
    for s_ in (-1,1): p=[(x+s_*2.3,YF-1.7,6.95),(x,YF-1.7,9.5),(x,RY-1,9.5),(x+s_*2.3,YF+2.2,6.95)]; add(p if s_<0 else p[::-1],[(0,1,2,3)],TIL); rod((x+s_*2.3,YF-1.72,6.9),(x,YF-1.72,9.45),.10,WD)
    rod((x,YF-1.7,9.4),(x,YF-1.7,10.5),.05,WD)
# stone porch: two round arches, pierced parapet
PW,PF,PH=5.2,YF-5.4,7.4; e=Edge((-PW,PF),(PW,PF)); K=12
def porch(e,arches):
    m=len(arches); e.box(0,e.L,5.0,PH,-.5,0,BS); us=[0]+[v for u,r in arches for v in (u-r,u+r)]+[e.L]
    for i in range(0,len(us),2): e.box(us[i],us[i+1],0,5.0,-.5,0,WH); e.box(us[i]-.08,us[i+1]+.08,0,.5,-.6,.12,lin(0xb89a78)); e.box(us[i]-.1,us[i+1]+.1,2.7,2.95,-.55,.12,lin(0xb89a78))
    for u,r in arches:
        A=[(u-math.cos(pi*k/K)*r,2.9+math.sin(pi*k/K)*r) for k in range(K+1)]; O=[(u-math.cos(pi*k/K)*(r+.42),2.9+math.sin(pi*k/K)*(r+.42)) for k in range(K+1)]
        for k in range(K): add([e.P(*A[k],0),e.P(*A[k+1],0),e.P(A[k+1][0],5.05,0),e.P(A[k][0],5.05,0)],[(0,1,2,3)],BS); add([e.P(*A[k],.1),e.P(*A[k+1],.1),e.P(*O[k+1],.1),e.P(*O[k],.1)],[(0,1,2,3)],lin(0xcf9a72) if k%2 else lin(0xb07a56)); add([e.P(*A[k],.1),e.P(*A[k+1],.1),e.P(*A[k+1],-.5),e.P(*A[k],-.5)],[(0,1,2,3)],WH)
    for u in (.0,e.L-.8): quoin(e,u,.8,0,PH)
    e.box(0,e.L,5.35,5.6,0,.14,WH); e.box(-.1,e.L+.1,PH-.2,PH+.1,-.6,.22,WH); e.box(0,e.L,PH+.1,PH+.3,-.35,.05,WH); e.box(0,e.L,PH+1.0,PH+1.2,-.35,.08,WH); n=max(3,round(e.L/1.15))
    for k in range(n+1): u=k*e.L/n; e.box(u-.14,u+.14,PH+.3,PH+1.0,-.3,.02,WH)
porch(e,((e.L/2-2.1,1.8),(e.L/2+2.1,1.8))); e.box(1.2,e.L-1.2,5.85,6.75,0,.08,lin(0x8a7d6c)); [e.box(1.7+k*.52,1.7+k*.52+.3,6.05,6.55,.08,.12,WH) for k in range(14)]
for e2 in (Edge((PW,PF),(PW,YF)),Edge((-PW,YF),(-PW,PF))): porch(e2,((e2.L/2,1.7),))
add([(-PW,PF,PH),(PW,PF,PH),(PW,YF,PH),(-PW,YF,PH)],[(0,1,2,3)],lin(0xa89c8c))
# lantern on the ridge
z=RZ-.6; bx((0,RY,z+.9),(1.5,1.5,1.0),WD); bx((0,RY,z+1.95),(1.75,1.75,.1),WH)
for dx in (-1,1):
    for dy in (-1,1): bx((dx*1.25,RY+dy*1.25,z+2.9),(.13,.13,.95),WD)
bx((0,RY,z+2.3),(1.25,1.25,.3),WD); bx((0,RY,z+3.0),(.7,.7,.5),GLOW)
q=[(-2.1,RY-2.1,z+3.8),(2.1,RY-2.1,z+3.8),(2.1,RY+2.1,z+3.8),(-2.1,RY+2.1,z+3.8)]
for k in range(4): add([q[k],q[(k+1)%4],(0,RY,z+5.7)],[(0,1,2)],TIL)
add(q,[(3,2,1,0)],WD); rod((0,RY,z+5.5),(0,RY,z+7.4),.06,WD); rod((-.5,RY,z+6.7),(.5,RY,z+6.7),.05,WD)
emit('BandraStn',(2121,-9404),[])
# Auto-rickshaw, front towards -y (about 2.7 m long)
BK,YL,GL=lin(0x17171b),lin(0xe9b21f),lin(0x2c3a48); P0=[(-1.35,.38),(-1.22,.95),(-.98,1.12),(-.62,1.70),(1.2,1.72),(1.32,1.5),(1.34,.38)]
for s_ in (-1,1):
    w=.62; add([(s_*w,-1.0,.34),(s_*w,-.55,.34),(s_*w,-.55,.78),(s_*w*.8,-1.0,.82)],[(0,1,2,3)],YL); add([(s_*w,-.55,.30),(s_*w,1.3,.30),(s_*w,1.3,.48),(s_*w,-.55,.48)],[(0,1,2,3)],YL)
    add([(s_*w,.25,.48),(s_*w,1.3,.48),(s_*w,1.3,1.72),(s_*w,.75,1.72)],[(0,1,2,3)],BK); rod((s_*.55,-.82,.85),(s_*.6,-.5,1.68),.03,BK); rod((s_*.6,.25,.48),(s_*.6,.5,1.7),.025,BK)
bx((0,.4,.34),(.6,.95,.06),BK); add([(-.62,-.62,1.70),(.62,-.62,1.70),(.62,1.3,1.74),(-.62,1.3,1.74)],[(0,1,2,3)],BK); bx((0,-.56,1.66),(.6,.06,.07),YL); bx((0,.34,1.75),(.58,.9,.05),BK)
add([(-.62,1.3,.3),(.62,1.3,.3),(.62,1.3,1.74),(-.62,1.3,1.74)],[(0,1,2,3)],BK); bx((0,1.32,1.35),(.34,.02,.14),GL); bx((0,1.33,.5),(.58,.02,.12),YL); [bx((x,1.34,.62),(.07,.03,.05),lin(0xb3231c)) for x in (-.5,.5)]
add([(-.5,-.96,.84),(.5,-.96,.84),(.56,-.56,1.62),(-.56,-.56,1.62)],[(0,1,2,3)],GL); add([(-.42,-1.24,.36),(.42,-1.24,.36),(.5,-.97,.84),(-.5,-.97,.84)],[(0,1,2,3)],BK); add([(-.42,-1.24,.36),(-.5,-.97,.84),(-.6,-.95,.36)],[(0,1,2)],BK); add([(.42,-1.24,.36),(.5,-.97,.84),(.6,-.95,.36)],[(0,1,2)],BK)
bx((0,-1.24,.62),(.1,.05,.09),GLOW); bx((0,.85,.62),(.54,.24,.1),lin(0x4a2a22)); bx((0,1.1,.92),(.54,.07,.26),lin(0x4a2a22)); bx((0,.0,.6),(.28,.2,.08),lin(0x4a2a22)); rod((-.3,-.6,1.0),(.3,-.6,1.0),.025,BK)
for x,y in ((0,-1.1),(-.5,.95),(.5,.95)): lathe_w(x,y,.2)
bx((0,-1.1,.44),(.14,.26,.03),YL)
emit('Auto',(0,0),[])
'''+a)
open(R0+'landmarks.py','w').write(s)
