# Bandra: Mount Mary basilica, the fort's ramparts and its gate
R0='/Users/sahil/mumbai-city/blender/';s=open(R0+'old/landmarks.v4.py').read()
a="bpy.ops.object.select_all(action='SELECT')\n";assert s.count(a)==1
s=s.replace(a,'''# Mount Mary: basalt with white dressings, twin cream belfries and spires, nave running east
at=(278,-8466); WALL,TR,CRM,SL=lin(0x8d8278),lin(0xf1eadb),lin(0xeadfc4),lin(0x8a4a3c); ax0,y0,y1=-31,6.3,-11.4; TW=5.6; yc=(y0+y1)/2; NX=29
def quoin(e,u,w,z0,z1):
    z=z0; k=0
    while z<z1: e.box(u,u+(w if k%2 else w*.62),z,min(z1,z+.55),0,.12,TR); z+=.62; k+=1
def stone(e,z0,z1,c=None): courses(e,0,e.L,z0,z1,0,c or WALL)
# nave with a pitched roof
for s_ in (1,-1):
    e=Edge((NX*s_,yc-6.2*s_),(-(-ax0-4)*s_ if s_<0 else ax0+4,0)) if False else (Edge((NX,y0-1),(ax0+TW,y0-1)) if s_>0 else Edge((ax0+TW,y1+1),(NX,y1+1)))
    stone(e,-2,8.2); e.box(0,e.L,8.0,8.7,-.2,.6,TR); e.box(0,e.L,-2,.9,0,.35,TR); n=9
    for k in range(n): u=(k+.5)*e.L/n; e.arch(u,2.3,1.7,4.6,TR,lit=.75); e.box(u+e.L/n/2-.4,u+e.L/n/2+.4,0,7.4,0,.9,WALL); e.box(u+e.L/n/2-.5,u+e.L/n/2+.5,7.2,7.7,0,1.05,TR)
rx0,rx1=ax0+3,NX; ry=y0-1+.7; rz=y1+1-.7
faces([(rx0,ry,8.6),(rx1,ry,8.6),(rx1,yc,13.6),(rx0,yc,13.6),(rx0,rz,8.6),(rx1,rz,8.6)],[(0,1,2,3),(5,4,3,2)],SL)
e=Edge((NX,y1+1),(NX,y0-1)); stone(e,-2,8.6); add([e.P(0,8.6,0),e.P(e.L,8.6,0),e.P(e.L/2,13.6,0)],[(0,1,2)],WALL); e.arch(e.L/2,3,3.2,6.4,TR,lit=1)
for k in range(13): x=rx0+1.5+k*(rx1-rx0-3)/12; rod((x,yc,13.5),(x,yc,14.2),.08,TR)
rod((rx0,yc,13.7),(rx1,yc,13.7),.16,TR)
# twin towers
for ty in (y0-TW/2,y1+TW/2):
    x0=ax0; c=(x0+TW/2,ty); q=[(x0,ty-TW/2),(x0+TW,ty-TW/2),(x0+TW,ty+TW/2),(x0,ty+TW/2)]
    for i in range(4):
        e=Edge(q[i],q[(i+1)%4]); stone(e,-2,8.0); stone(e,8.0,15.0,CRM); e.box(-.2,e.L+.2,-2,.9,0,.35,TR)
        for z in (4.4,7.9,14.6): e.box(-.25,e.L+.25,z,z+.42,0,.42,TR)
        quoin(e,0,.9,.9,14.6); quoin(e,e.L-.9,.9,.9,14.6)
        e.arch(e.L/2,1.4,1.5,2.7,TR,lit=.6); e.arch(e.L/2,5.1,1.7,2.5,TR,lit=.6)
        for d in (-.85,.85): e.arch(e.L/2+d,9.2,1.25,4.2,TR,lit=.25,mull=False)
        e.box(e.L/2-1.9,e.L/2+1.9,8.7,9.0,0,.5,TR)
        for k in range(5): u=.5+k*(e.L-1)/4; e.box(u-.14,u+.14,15.0,15.9,-.15,.12,TR)
        e.box(0,e.L,15.8,16.0,-.15,.15,TR)
        add([e.P(e.L/2-1.2,16.0,-.5),e.P(e.L/2+1.2,16.0,-.5),e.P(e.L/2,18.6,-.9)],[(0,1,2)],CRM)
    for dx in (-1,1):
        for dy in (-1,1): lathe(c[0]+dx*(TW/2-.3),c[1]+dy*(TW/2-.3),[(.42,15),(.42,16.8),(.55,16.9),(.32,17.2),(.05,19.4)],TR,8,smooth=False)
    lathe(c[0],c[1],[(2.5,15.2),(2.4,16.2),(1.55,19.0),(1.62,19.15),(.75,22.0),(.82,22.15),(.1,24.4)],CRM,8,smooth=False)
    rod((c[0],c[1],24.2),(c[0],c[1],26.4),.09,TR); rod((c[0],c[1]-.6,25.6),(c[0],c[1]+.6,25.6),.09,TR)
# gabled centre with the rose window and the porch
e=Edge((ax0+.9,y0-TW),(ax0+.9,y1+TW)); L2=e.L; stone(e,-2,10.4); add([e.P(0,10.4,0),e.P(L2,10.4,0),e.P(L2/2,14.2,0)],[(0,1,2)],CRM); e.box(0,L2,10.0,10.4,0,.4,TR); e.box(0,L2,5.7,6.1,0,.4,TR)
for s_ in (-1,1): faces([e.P(L2/2+s_*(L2/2+.2),10.3,.0),e.P(L2/2,14.3,.0),e.P(L2/2,14.8,.0),e.P(L2/2+s_*(L2/2+.2),10.8,.0)]+[e.P(L2/2+s_*(L2/2+.2),10.3,.45),e.P(L2/2,14.3,.45),e.P(L2/2,14.8,.45),e.P(L2/2+s_*(L2/2+.2),10.8,.45)],[(4,5,6,7),(0,1,5,4),(3,2,6,7)],TR)
cc=Ve(e.P(L2/2,11.4,.1)); ring=lambda r,d:[(cc+e.t*math.cos(2*pi*k/20)*r+Ve((0,0,math.sin(2*pi*k/20)*r))+e.n*d)[:] for k in range(20)]
add(ring(1.0,.0),[tuple(range(20))],GLOW); V=ring(1.0,.0)+ring(1.0,.25)+ring(1.3,.25)+ring(1.3,0); faces(V,[(a_*20+k,a_*20+(k+1)%20,(a_+1)*20+(k+1)%20,(a_+1)*20+k) for a_ in range(3) for k in range(20)],TR)
for k in range(4): t=pi*k/4; e_=e.t*math.cos(t)+Ve((0,0,math.sin(t))); rod((cc+e_+e.n*.1)[:],(cc-e_+e.n*.1)[:],.07,TR)
for d in (-1.9,0,1.9): e.arch(L2/2+d,6.6,1.1,2.9,TR,lit=.8)
e.box(L2/2-2.0,L2/2+2.0,0,3.6,0,1.1,WALL); add([e.P(L2/2-2.2,3.6,1.1),e.P(L2/2+2.2,3.6,1.1),e.P(L2/2,6.6,1.1)],[(0,1,2)],CRM); faces([e.P(L2/2-2.2,3.6,1.1),e.P(L2/2,6.6,1.1),e.P(L2/2,6.6,0),e.P(L2/2-2.2,3.6,0),e.P(L2/2+2.2,3.6,1.1),e.P(L2/2+2.2,3.6,0)],[(0,1,2,3),(1,4,5,2)],TR); e.arch(L2/2,.1,2.1,4.2,TR,lit=0,d=1.1)
p_=e.P(L2/2,14.6,.2); rod(p_,(p_[0],p_[1],16.4),.08,TR); rod((p_[0],p_[1]-.5,15.7),(p_[0],p_[1]+.5,15.7),.08,TR)
for k in range(5): e.box(L2/2-4.6+k*.5-1,L2/2+4.6-k*.5+1,-2,.15+k*.0+.0 if k==0 else .15,0,3.2-k*.5,lin(0x9a9288))
emit('MountMary',at,[])
# Castella de Aguada: what is left of the ramparts, dark basalt with worn parapets
at=(-158,-7947); WALL,TR=lin(0x5f5650),lin(0x7a7068); F=[(-158.9,-7953.4),(-168.6,-7960.4),(-179.1,-7947.8),(-191.5,-7944.8),(-187.5,-7929.7),(-175.4,-7932.7),(-173.2,-7939.8),(-145.4,-7950.4),(-121.9,-7965.2),(-130.8,-7965.7)]
p=ccw([(x-at[0],-(z-at[1])) for x,z in F]); add([(x,y,4.4) for x,y in p],[tuple(range(len(p)))],lin(0x8b7f70)); rnd=random.Random(5)
for i in range(len(p)):
    e=Edge(p[i],p[(i+1)%len(p)])
    courses(e,0,e.L,-2,4.6,0,WALL); e.box(0,e.L,4.0,4.4,0,.3,TR); u=0
    while u<e.L-.2:
        w=min(e.L-u,1.8+rnd.random()*1.2); h=4.4+(.5+rnd.random()*.9)*(rnd.random()<.86); e.box(u,u+w,4.3,h,-.7,.02,tone(WALL,.2)); u+=w
    for k in range(int(e.L//4)): e.box(2+k*4-.25,2+k*4+.25,2.1,2.9,-.0,.03,lin(0x1d1a1c))
emit('BandraFort',at,[])
# Fort gate: a thick wall, square doorway in a dressed frame, rounded head with its tablet
at=(-150,-8050); t=1.5
def gate(e,side):
    P=[(-11,0),(-2.0,0),(-2.0,4.3),(2.0,4.3),(2.0,0),(6.2,0),(6.2,4.9),(3.6,5.0)]+[(3.6*math.cos(pi*k/12),5.2+2.1*math.sin(pi*k/12)) for k in range(1,12)]+[(-3.6,5.0),(-5,5.6),(-7.5,6.1),(-11,6.4)]
    O=[(x+e.L/2,z-1.5 if z==0 else z) for x,z in P]
    for x0,x1 in ((-11,-2),(2,6.2)): courses(e,e.L/2+x0,e.L/2+x1,-1.5,4.6,0,WALL)
    Q=[(-11,4.6),(-11,6.4),(-7.5,6.1),(-5,5.6),(-3.6,5.0)]+[(-3.6*math.cos(pi*k/12),5.2+2.1*math.sin(pi*k/12)) for k in range(1,12)]+[(3.6,5.0),(6.2,4.9),(6.2,4.6)]
    add([e.P(x+e.L/2,z,0) for x,z in Q],[tuple(range(len(Q)))],WALL); courses(e,e.L/2-2,e.L/2+2,4.2,4.6,0,WALL)
    for x in (-2.35,2.0): e.box(e.L/2+x,e.L/2+x+.35,0,4.2,0,.22,TR)
    e.box(e.L/2-2.7,e.L/2+2.7,4.1,4.6,0,.45,TR); e.box(e.L/2-1.1,e.L/2+1.1,5.1,6.3,0,.12,lin(0x8f8070)); [e.box(e.L/2-.8,e.L/2+.8,5.35+k*.28,5.42+k*.28,.12,.14,WALL) for k in range(3)]
    return Q
e1=Edge((-12,-t),(12,-t)); Q=gate(e1,1); e2=Edge((12,t),(-12,t)); m=len(Q)
for x0,x1 in ((-11,-2),(2,6.2)): courses(e2,12-x1,12-x0,-1.5,4.6,0,WALL)
add([(x,t,z) for x,z in Q][::-1],[tuple(range(m))],WALL); courses(e2,10,14,4.2,4.6,0,WALL); e2.box(9.3,14.7,4.1,4.6,0,.45,TR)
faces([(x,-t,z) for x,z in Q]+[(x,t,z) for x,z in Q],[(i,i+1,m+i+1,m+i) for i in range(1,m-1)],TR)
for x in (-11,-2,2,6.2): faces([(x,-t,-1.5),(x,t,-1.5),(x,t,4.7),(x,-t,4.7)],[(0,1,2,3)],WALL)
faces([(-2,-t,4.2),(2,-t,4.2),(2,t,4.2),(-2,t,4.2)],[(0,1,2,3)],TR)
emit('BandraGate',at,[])
'''+a)
open(R0+'landmarks.py','w').write(s)
