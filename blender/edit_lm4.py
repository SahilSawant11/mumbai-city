# Gateway rebuilt as one block; Taj in grey basalt with its 1973 tower
R0='/Users/sahil/mumbai-city/blender/';s=open(R0+'old/landmarks.v3.py').read()
i=s.index('# Taj: pale stone');j=s.index('# BMC headquarters',i)
s=s[:i]+'''# Taj: dark basalt, cream dressings, stacked bay windows, red domes; the white tower of 1973 beside it
_p,H,(cx,cz)=foot('Taj'); WALL,TR,RED=lin(0x827a78),lin(0xeee4d0),lin(0x9c3a30); rl=lambda P:ccw([(x-cx,-(z-cz)) for x,z in P])
P1=[(1312.4,5373.5),(1323.2,5348.8),(1368.6,5368.5),(1391.8,5315.4),(1356.9,5300.3),(1366,5278.8),(1426,5301.5),(1381.5,5403.4)]; p=rl(P1)
E=facade(p,H,[6.2,5.2,5.0,4.8,4.8],4.6,WALL,TR,pointed=False,bayw=True,crest=False,pil=3,lit=.5)
for x,y in extremes(p): lathe(x,y,[(4.4,0),(4.4,H+3)],WALL,14,smooth=False); [lathe(x,y,[(4.4,q),(4.75,q+.15),(4.75,q+.55),(4.4,q+.7)],TR,14,smooth=False) for q in (6,11.2,16.2,21,H)]; dome(x,y,H+3,4.1,RED,WALL,TR,3.4,rib=.03,n=24,win=8)
for e in sorted(E,key=lambda e:-e.L)[:2]:
    for q in (.28,.72): c=e.P(e.L*q,0,-1); turret(c[0],c[1],0,2.2,H+5,WALL,TR,RED,'onion',10)
x,y=1388-cx,-(5345-cz); lathe(x,y,[(10.5,H),(10.5,H+5)],WALL,16,smooth=False); dome(x,y,H+5,8.6,RED,WALL,TR,6,rib=.04,win=14)
for k in range(4): a=pi/4+k*pi/2; turret(x+math.cos(a)*12,y+math.sin(a)*12,H,1.3,7,WALL,TR,RED,'onion',8)
P2=[(1375.1,5233.4),(1438,5259.5),(1430.5,5277.5),(1367.6,5251.4)]; W2c=lin(0xe6dfd2); HTW=76
facade(rl(P2),HTW,[8]+[3.4]*20,5.7,W2c,lin(0xf6f1e6),pointed=False,crest=False,pil=2,lit=.42)
q=rl([(1392,5243),(1421,5255),(1416,5267),(1387,5255)]); facade(q,HTW+6,[HTW+3],5,W2c,TR,arcade=False,crest=False)
objs.append((done('Taj',0),x,y)); TAJ=[[H]+[v for X,Z in P1 for v in (round(X-cx,2),round(Z-cz,2))],[HTW]+[v for X,Z in P2 for v in (round(X-cx,2),round(Z-cz,2))]]
'''+s[j:]
i=s.index('# Gateway: a triumphal arch');j=s.index("objs.append((done('Gateway',0),0,0))",i)
s=s[:i]+'''# Gateway: one honey basalt block, a single great arch, four ribbed turrets, bracketed cornices
p,H,_=foot('Gateway'); WALL,TR=lin(0xb08d5c),lin(0xcdae7c); DK=tuple(q*.5 for q in WALL); best=max((math.hypot(b[0]-a[0],b[1]-a[1]),math.atan2(b[1]-a[1],b[0]-a[0])) for a,b in zip(p,p[1:]+p[:1])); A=best[1]+pi/2
W2,T2=21.0,7.0; rot=lambda x,y:(x*math.cos(A)-y*math.sin(A),x*math.sin(A)+y*math.cos(A)); CW=8.0; HW,HC=18.4,23.6
def tud(w,hs,h,k=14): return [(-w/2,0)]+[(-w/2*math.cos(pi*i/k),hs+(h-hs)*(math.sin(pi*i/k)**.8*.86+.14*(1-abs(math.cos(pi*i/k))))) for i in range(k+1)]+[(w/2,0)]
ARC=tud(9.0,7.4,12.4); rnd=random.Random(7); tone=lambda c,a=.12:tuple(min(1,q*(1+rnd.uniform(-a,a))) for q in c)
def courses(e,u0,u1,z0,z1,d,c):   # ashlar, each block its own tone
    z=z0; r=0
    while z<z1-.01:
        t=min(z1,z+1.15); u=u0-(1.3 if r%2 else 0)
        while u<u1-.01:
            v=min(u1,u+2.6); a=max(u0,u)
            if v>a: add([e.P(a,z,d),e.P(v,z,d),e.P(v,t,d),e.P(a,t,d)],[(0,1,2,3)],tone(c))
            u+=2.6
        z=t; r+=1
def brackets(e,u0,u1,z,h,out,step):
    n=max(1,round((u1-u0)/step))
    for k in range(n+1): u=u0+(u1-u0)*k/n; e.box(u-.16,u+.16,z-h,z,0,out*.55,TR); e.box(u-.16,u+.16,z-h*.5,z,0,out*.9,TR)
    e.box(u0-.2,u1+.2,z,z+.35,0,out,TR); e.box(u0-.3,u1+.3,z+.35,z+.65,0,out+.25,TR)
def side_arch(e,u,w,h,dw,dh):     # blind arch with a stone lattice over a small door
    e.box(u-w/2-1.0,u+w/2+1.0,h+1.0,h+1.35,0,.35,TR)
    for k in (-1,1): e.box(u+k*(w/2+.95)-.18,u+k*(w/2+.95)+.18,.9,h+1.0,0,.3,TR)
    K=18; P=tud(w,h*.62,h); m=len(P); add([e.P(u+a,z,.06) for a,z in P],[tuple(range(m))],tuple(q*.80 for q in WALL))
    O=tud(w+.9,h*.62,h+.5); faces([e.P(u+a,z,.30) for a,z in P]+[e.P(u+a,z,.30) for a,z in O]+[e.P(u+a,z,.06) for a,z in P],[q for i in range(m-1) for q in ((i,i+1,m+i+1,m+i),(i,i+1,2*m+i+1,2*m+i))],TR)
    J=tud(w*.74,h*.62,h*.90); add([e.P(u+a,max(z,h*.58),.10) for a,z in J],[tuple(range(len(J)))],lin(0x4c4038))
    for k in range(-3,4): e.box(u+k*w*.105-.07,u+k*w*.105+.07,h*.58,h*(.88-abs(k)*.045),.08,.2,TR)
    for k in range(4): e.box(u-w*.36,u+w*.36,h*(.58+k*.075),h*(.58+k*.075)+.13,.08,.2,TR)
    D=tud(dw,dh*.7,dh); add([e.P(u+a,z,.14) for a,z in D],[tuple(range(len(D)))],lin(0x241d20)); e.box(u-dw/2-.45,u-dw/2-.1,0,dh,0,.35,TR); e.box(u+dw/2+.1,u+dw/2+.45,0,dh,0,.35,TR); e.box(u-dw/2-.6,u+dw/2+.6,dh+.1,dh+.5,0,.45,TR)
for side in (1,-1):
    e=Edge(rot(-W2*side,-T2*side),rot(W2*side,-T2*side)); c=W2
    for a,b in ((0,c-CW),(c+CW,2*W2)):
        courses(e,a,b,-2,HW,0,WALL); e.box(a,b,-2,1.0,0,.5,TR); side_arch(e,(a+b)/2,5.6,10.2,2.4,4.8)
        brackets(e,a+.2,b-.2,13.6,1.1,1.35,.95); e.box(a,b,HW-.7,HW-.1,0,.45,TR); e.box(a,b,11.9,12.2,0,.2,TR)
        for k in range(9): u=a+1.4+(b-a-2.8)*(k+.5)/9; e.box(u-.42,u+.42,15.0,16.4,0,.14,TR); e.box(u-.2,u+.2,15.3,16.1,.12,.2,DK)
    P=[(x+c,z) for x,z in ARC]; m=len(P)
    for (x0,z0),(x1,z1) in zip(P[1:-1],P[2:-1]): add([e.P(x0,z0,0),e.P(x1,z1,0),e.P(x1,HC,0),e.P(x0,HC,0)],[(0,1,2,3)],WALL)
    for a,b in ((c-CW,c-4.5),(c+4.5,c+CW)): courses(e,a,b,-2,HC,0,WALL); e.box(a,b,-2,1.0,0,.5,TR)
    courses(e,c-CW,c+CW,17.4,HC,.03,WALL)
    for g,d in ((.9,.28),(1.7,.14)):
        Q=[(x+c,z) for x,z in tud(9.0+g*2,7.4,12.4+g)]; faces([e.P(a,z,d) for a,z in P]+[e.P(a,z,d) for a,z in Q]+[e.P(a,z,0) for a,z in Q],[q for i in range(m-1) for q in ((i,i+1,m+i+1,m+i),(m+i,m+i+1,2*m+i+1,2*m+i))],TR if g<1 else WALL)
    brackets(e,c-CW+1.6,c+CW-1.6,16.7,2.3,1.5,1.0); e.box(c-CW,c+CW,HC-.7,HC,0,.5,TR); e.box(c-5.4,c+5.4,18.6,21.6,0,.1,TR); e.box(c-5.0,c+5.0,18.9,21.3,.08,.14,WALL)
    for k in range(5): e.box(c-4.2,c+4.2-(k%3)*.9,19.2+k*.4,19.35+k*.4,.13,.17,DK)
    if side==1: V=[e.P(a,z,0) for a,z in P]+[e.P(a,z,-2*T2) for a,z in P]; faces(V,[(i,i+1,m+i+1,m+i) for i in range(m-1)],tuple(q*.7 for q in WALL))
for s_ in (1,-1):
    e=Edge(rot(W2*s_,-T2*s_),rot(W2*s_,T2*s_)); courses(e,0,2*T2,-2,HW,0,WALL); e.box(0,2*T2,-2,1.0,0,.5,TR); side_arch(e,T2,5.6,10.2,2.4,4.8); brackets(e,.2,2*T2-.2,13.6,1.1,1.35,.95); e.box(0,2*T2,HW-.7,HW-.1,0,.45,TR)
    e=Edge(rot(CW*s_,-T2*s_),rot(CW*s_,T2*s_)); courses(e,0,2*T2,HW,HC,0,WALL)
    add([(*rot(CW*s_,-T2),HW),(*rot(W2*s_,-T2),HW),(*rot(W2*s_,T2),HW),(*rot(CW*s_,T2),HW)],[(0,1,2,3)],TR)
add([(*rot(a,b),HC) for a,b in ((-CW,-T2),(CW,-T2),(CW,T2),(-CW,T2))],[(0,1,2,3)],TR); lathe(0,0,[(5.4,HC),(5.2,HC+.8),(3.6,HC+1.9),(0.1,HC+2.4)],WALL,20)
for a in (-CW+.4,CW-.4):
    for b in (-T2+.2,T2-.2):
        x,y=rot(a,b); n=8; lathe(x,y,[(2.5,-2),(2.5,1.2),(2.15,1.6),(2.15,23.4)],WALL,n,smooth=False)
        for z in (5.4,9.8,13.9,16.9,20.2): lathe(x,y,[(2.15,z-.35),(2.45,z),(2.45,z+.3),(2.15,z+.6)],TR,n,smooth=False)
        lathe(x,y,[(2.15,23.2),(2.75,23.9),(2.75,24.3),(1.7,24.4),(1.7,27.0),(2.3,27.4),(2.3,27.7),(1.75,27.8)],TR,n,smooth=False)
        for k in range(n): t=2*pi*(k+.5)/n; e=Edge((x+math.cos(t-pi/n)*1.7,y+math.sin(t-pi/n)*1.7),(x+math.cos(t+pi/n)*1.7,y+math.sin(t+pi/n)*1.7),0); e.arch(e.L/2,24.6,.6,1.9,TR,lit=0,mull=False)
        lathe(x,y,[(1.8,27.8),(1.78,28.4),(1.55,29.2),(1.1,29.9),(.55,30.4),(.22,30.8),(.34,31.1),(.1,31.5),(.04,32.4)],WALL,16,.09,TR)
x,y=0,0; lathe(x,y,[(.09,HC),(.07,HC+11)],lin(0xd8d4cc),6)
for k,c in enumerate((0xe8862c,0xf2efe8,0x2c7a3c)): z=HC+10.8-k*.6; V=[(*rot(.08+i*.45,math.sin(i*1.1)*.16*i/4),z-w*.6) for i in range(6) for w in (0,1)]; add(V,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(5)],lin(c))
'''+s[j:]
a="J['Gateway']['solid']=[gr(-W2,-15.9,18),gr(-10.5,-5.3,23.5),gr(5.3,10.5,23.5),gr(15.9,W2,18)]";assert s.count(a)==1
s=s.replace(a,"J['Gateway']['solid']=[gr(-W2,-4.5,18.4),gr(4.5,W2,18.4)]; J['Taj']['solid']=TAJ; J['Gateway']['rot']=round(A,4)")
open(R0+'landmarks.py','w').write(s)
