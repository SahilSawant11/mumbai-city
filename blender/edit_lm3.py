p='/Users/sahil/mumbai-city/blender/landmarks.py';s=open('/Users/sahil/mumbai-city/blender/old/landmarks.v2.py').read()
i=s.index("# ---- The Trident and the Oberoi at Nariman Point");j=s.index("# ---- Wankhede: two seating decks")
new=r'''# ---- Nariman Point, from photographs: Air India, Express Towers, Trident, Oberoi, NCPA. Local origin at each tower's centre
DK=[lin(h) for h in (0x27313f,0x2f3b4b,0x1f2833,0x364557)]; WARM=lin(0x9d7a4a)
def ax(dx,dz): return math.atan2(-dz,dx)
class Slab:
    def __init__(s,rz,w,d,cx=0,cy=0):
        c,n=math.cos(rz),math.sin(rz); s.rz,s.w,s.d=rz,w,d; s.P=lambda a,b:(cx+a*c-b*n,cy+a*n+b*c); q=[s.P(-w/2,-d/2),s.P(w/2,-d/2),s.P(w/2,d/2),s.P(-w/2,d/2)]; s.q=q; s.E=[Edge(q[i],q[(i+1)%4]) for i in range(4)]
    def shell(s,z0,z1,c,ce=None,roof=None):
        for i,e in enumerate(s.E): add([e.P(0,z0,0),e.P(e.L,z0,0),e.P(e.L,z1,0),e.P(0,z1,0)],[(0,1,2,3)],ce if ce and i%2 else c)
        add([(*v,z1) for v in s.q],[(0,1,2,3)],roof or lin(0x8f8a88))
    def box(s,a,b,z0,z1,w,d,c): bx((*s.P(a,b),(z0+z1)/2),(w/2,d/2,(z1-z0)/2),c,s.rz)
class Lit:  # lit rooms come in short runs, not a checkerboard
    def __init__(s,p): s.p=p; s.n=0; s.on=False
    def __call__(s):
        if s.n<=0: s.on=random.random()<s.p; s.n=random.randint(1,3) if s.on else random.randint(2,7)
        s.n-=1; return GLOW if s.on and random.random()<.85 else random.choice(DK)
def grid(e,z0,z1,fh,bay,lit,a=0,b=None,fr=(.22,.88),gap=.14,sill=None,fin=None,sd=.5,fd=.7):
    b=e.L if b is None else b; nf=max(1,round((z1-z0)/fh)); fh=(z1-z0)/nf; n=max(1,round((b-a)/bay)); w=(b-a)/n
    for f in range(nf):
        z=z0+f*fh
        for k in range(n): e.box(a+k*w+gap*w,a+(k+1)*w-gap*w,z+fh*fr[0],z+fh*fr[1],0,.06,lit())
        if sill: e.box(a,b,z-.05,z+fh*fr[0],0,sd,sill)
    if fin:
        for k in range(n+1): e.box(a+k*w-.17,a+k*w+.17,z0,z1,0,fd,fin)
def podium(k,at,H,wall,band,lit):
    b=D['b'][k]; p=ccw([(x-at[0],-(z-at[1])) for x,z in zip(b[2::2],b[3::2])]); q=[]
    for v in p:
        if not q or math.hypot(v[0]-q[-1][0],v[1]-q[-1][1])>1.2: q.append(v)
    if math.hypot(q[0][0]-q[-1][0],q[0][1]-q[-1][1])<1.2: q.pop()
    add([(x,y,H) for x,y in q],[tuple(range(len(q)))],lin(0x9a928c))
    for i in range(len(q)):
        e=Edge(q[i],q[(i+1)%len(q)]); add([e.P(0,-2,0),e.P(e.L,-2,0),e.P(e.L,H,0),e.P(0,H,0)],[(0,1,2,3)],wall)
        e.box(-.2,e.L+.2,H-1.1,H+.5,-.2,.6,band); e.box(0,e.L,H*.47,H*.47+.5,0,.45,band)
        if e.L>5:
            for z0,z1 in ((.8,H*.44),(H*.54,H-1.5)): grid(e,z0,z1,z1-z0,3.6,lit,.5,e.L-.5,(.04,.96),.05)
def emit(nm,at,sol): o=done(nm,0); o['at']=at; o['sol']=sol; objs.append((o,0,0))
# Air India, 105 m: white slab, thin dark window slots, open loggia at the top, ring sign on a mast
at=(224,4558); WHT,WH2=lin(0xeeebe4),lin(0xd9d8d8); lit=Lit(.10); podium(3916,at,11,lin(0xd8d2c8),WHT,Lit(.5)); S=Slab(ax(.85,.52),64,19); S.shell(10,96,WHT,lin(0x3a424e))
for i in (0,2):
    e=S.E[i]; n=23; fh=(96-13)/n
    for f in range(n):
        z=13+f*fh; m=44; w=(e.L-4)/m
        for k in range(m): e.box(2+k*w+.10,2+(k+1)*w-.10,z+fh*.38,z+fh*.66,0,.05,lit())
        e.box(1.6,e.L-1.6,z+fh*.66,z+fh*.72,0,.35,WH2)
    e.box(0,1.5,10,97,0,.5,WHT); e.box(e.L-1.5,e.L,10,97,0,.5,WHT)
for i in (1,3):
    e=S.E[i]; e.box(0,4.6,10,96,0,.6,WHT); e.box(e.L-4.6,e.L,10,96,0,.6,WHT); grid(e,13,96,3.6,2.4,lit,5,e.L-5,(.12,.9),.05)
S.box(0,0,96,97,65,20,WHT); S.box(0,0,97,102.4,54,11,lin(0x3c434f))
for k in range(17):
    for b in (-9,9): S.box(-31.4+k*62.8/16,b,97,102.4,.45,.6,WHT)
for b in (-4.5,0,4.5): S.box(-31.4,b,97,102.4,.5,.5,WHT); S.box(31.4,b,97,102.4,.5,.5,WHT)
S.box(0,0,102.4,103.6,68,23,WHT); S.box(0,0,103.6,104.4,64,19,lin(0xc9b79a)); S.box(17,0,104,109,2.2,2.2,lin(0xe0c994))
c=Ve((*S.P(17,0),113.2)); t=Ve((math.cos(S.rz),math.sin(S.rz),0)); RR=[c+t*math.cos(2*pi*k/20)*4.2+Ve((0,0,math.sin(2*pi*k/20)*3.6)) for k in range(20)]
for k in range(20): rod(RR[k],RR[(k+1)%20],.28,lin(0x8a2f28))
rod(c-t*5.6+Ve((0,0,-.8)),c+t*5.6+Ve((0,0,.9)),.34,lin(0x8a2f28)); rod(c+Ve((0,0,-3.4)),c+Ve((0,0,-4.4)),.4,lin(0x8a2f28))
emit('AirIndia',at,[[64,19,S.rz,104],[78,52,S.rz,11]])
# Express Towers, 105 m, 25 storeys: dark glass, pale floor lines, concrete end walls
at=(228,4634); lit=Lit(.16); podium(3146,at,9,lin(0x8f8a88),lin(0xc9c3ba),Lit(.5)); S=Slab(ax(.97,-.22),56,22); CON=lin(0xb9b2a8); S.shell(9,103,lin(0x2b3444),CON)
for i in (0,2): grid(S.E[i],11,101,3.65,2.2,lit,1.6,S.E[i].L-1.6,(.16,.97),.04,sill=lin(0x9fa6ae),sd=.28); [S.E[i].box(u,u+1.6,9,103,0,.6,CON) for u in (0,S.E[i].L-1.6)]
for i in (1,3): grid(S.E[i],11,101,3.65,3,lit,S.E[i].L*.38,S.E[i].L*.62,(.2,.9),.05)
S.box(0,0,103,105,56.6,22.6,CON); S.box(-8,0,105,109,20,12,lin(0x8d8a90)); emit('Express',at,[[56,22,S.rz,105]])
# Trident, 117 m: cream, long side to the sea, narrow blank end with two window strips, finned crown
at=(106,4684); CR,CR2=lin(0xe3d8c0),lin(0xf1e9d6); lit=Lit(.17); podium(4735,at,10,lin(0xd9cdb5),CR2,Lit(.6)); S=Slab(ax(.62,-.78),62,21); S.shell(10,117,CR,CR)
for i in (0,2):
    e=S.E[i]; grid(e,13,106,2.9,3.5,lit,1.2,e.L-1.2,(.24,.86),.07,sill=CR2,fin=CR2,sd=.55,fd=.95)
    for k in range(37): e.box(.4+k*(e.L-.8)/36-.22,.4+k*(e.L-.8)/36+.22,106,117.6,0,.95,CR2)
    e.box(0,e.L,105.6,106.6,0,1.0,CR2); e.box(0,e.L,116.8,117.8,0,1.0,CR2)
for i in (1,3):
    e=S.E[i]; grid(e,13,108,2.9,3,lit,1.4,4.6,(.28,.8),.06); grid(e,13,108,2.9,3,lit,e.L*.56,e.L*.56+3.6,(.28,.8),.06); e.box(e.L*.5,e.L*.5+.4,10,117.4,0,.25,CR2); e.box(0,e.L,108.6,109.2,0,.3,CR2); e.box(e.L*.42,e.L*.58,111.6,115.2,0,.2,lin(0x35507a))
S.box(0,0,117,120.5,34,12,CR); S.box(-34,6,0,4.6,10,14,CR2); emit('Trident',at,[[62,21,S.rz,118]])
# The Oberoi: the lower white slab beside it, strong horizontal bands (height estimated from photographs)
at=(50,4752); lit=Lit(.22); podium(4734,at,10,lin(0xdcd5c8),WHT,Lit(.6)); S=Slab(ax(.62,-.78),58,22); S.shell(10,52,WHT,WH2)
for i in range(4): e=S.E[i]; grid(e,12.5,50,3.15,3.4,lit,1,e.L-1,(.34,.90),.05,sill=WHT,sd=.8)
S.box(0,0,51.6,53.2,59.6,23.6,WHT); S.box(6,0,53.2,57,22,11,WH2); emit('Oberoi',at,[[58,22,S.rz,53]])
# NCPA apartments, 23 storeys: brown piers, dark recessed floors, ochre crown
at=(-30,4838); lit=Lit(.24); BR,BR2,OC=lin(0x94674a),lin(0x6d4c3b),lin(0xc08a4e); PX=ax(.65,-.76)
for u,v,w,h in ((-17,4,26,77),(13,-4,32,80)):
    c=Slab(PX,1,1).P(u,v); S=Slab(PX,w,25,*c); S.shell(0,h,BR2,BR)
    for i in (0,2): e=S.E[i]; grid(e,4,h-8,3.2,3.2,lit,2,e.L-2,(.30,.95),.05,sill=lin(0xd8c6ae),sd=.7); [e.box(q,q+1.5,0,h,0,1.3,BR) for q in [.0+k*(e.L-1.5)/3 for k in range(4)]]; e.box(0,e.L,h-8,h,0,1.35,OC)
    for i in (1,3): e=S.E[i]; grid(e,4,h-8,3.2,3,lit,e.L*.3,e.L*.7,(.3,.85),.08); e.box(0,e.L,h-8,h,0,.5,OC)
    S.box(0,0,h,h+3.5,12,10,BR2)
emit('NCPA',at,[[58,30,PX,80]])
# The Ambassador: white hotel with a round restaurant at the top (height estimated)
at=(506,4004); lit=Lit(.22); S=Slab(ax(1,.1),30,27); S.shell(0,43,WHT)
for e in S.E: grid(e,4,42,3.4,3.1,lit,1,e.L-1,(.28,.84),.12,sill=WH2,sd=.55); e.box(0,e.L,0,3.6,0,.5,lin(0x5b4a44)); e.box(0,e.L,42.4,44,0,.6,WHT)
lathe(0,0,[(6,43),(6,47),(5.2,47),(5.2,49.5),(11.5,51.2),(11.5,52)],WHT,24); lathe(0,0,[(11.1,52),(11.1,54.8)],GLOW,24,smooth=False); lathe(0,0,[(11.7,54.8),(11.7,56),(8.2,56.8),(8.2,57)],WHT,24); lathe(0,0,[(7.8,57),(7.8,59.4)],lin(0x35404f),20,smooth=False); lathe(0,0,[(8.6,59.4),(8.4,60.2),(3,61.6),(.4,62),(.2,69)],WHT,20)
for k in range(24): a=2*pi*k/24; rod((math.cos(a)*11.3,math.sin(a)*11.3,52),(math.cos(a)*11.3,math.sin(a)*11.3,54.8),.14,WHT)
emit('Ambassador',at,[[30,27,S.rz,44]])
# Soona Mahal: two-tone streamlined block with the round turret at its prow
b=D['b'][390]; pts=list(zip(b[2::2],b[3::2])); at=(sum(x for x,_ in pts)/len(pts),sum(z for _,z in pts)/len(pts)); p=ccw([(x-at[0],-(z-at[1])) for x,z in pts]); p=[v for k,v in enumerate(p) if math.hypot(v[0]-p[k-1][0],v[1]-p[k-1][1])>1]
YE,CR=lin(0xe3b04f),lin(0xf3e8cd); lit=Lit(.4); H=21.5; add([(x,y,H) for x,y in p],[tuple(range(len(p)))],lin(0xa39a90))
for k in range(len(p)):
    e=Edge(p[k],p[(k+1)%len(p)]); add([e.P(0,-2,0),e.P(e.L,-2,0),e.P(e.L,H,0),e.P(0,H,0)],[(0,1,2,3)],CR); e.box(0,e.L,H-.4,H+.9,-.2,.5,YE)
    if e.L>7:
        grid(e,4,H-.6,3.5,3.2,lit,1.2,e.L-1.2,(.30,.86),.14)
        for f in range(5): z=4+f*3.4; e.box(1,e.L-1,z+.1,z+1.0,0,1.3,YE if f%2 else CR); e.box(.8,e.L-.8,z-.1,z+.1,0,1.45,CR)
        e.box(.5,e.L-.5,0,3.5,0,.2,lin(0x4a3c3a)); e.box(0,e.L,3.4,3.9,0,1.8,YE)
x,y=min(p,key=lambda v:v[0]-v[1]*-.6); m=Ve((x,y,0))*.86; x,y=m.x,m.y
lathe(x,y,[(5.4,0),(5.4,3.6),(6.3,3.6),(6.3,4.1),(5.4,4.1),(5.4,24)],CR,24)
for f in range(5): z=4.6+f*3.5; lathe(x,y,[(5.5,z+1.2),(5.5,z+2.9)],DK[0] if f%2 else GLOW,24,smooth=False); lathe(x,y,[(5.4,z-.2),(6.5,z-.1),(6.5,z+.9),(5.4,z+1)],YE if f%2 else CR,24)
lathe(x,y,[(5.4,24),(7,24.3),(7,25),(6.8,26.1),(6.6,26.1),(6.6,25),(3.9,25),(3.9,29),(4.9,29.2),(4.9,29.8),(3.1,30.4),(2.4,30.5),(2.4,32.4),(3,32.6),(2.2,33.4),(.4,34.2),(.12,40)],CR,24); lathe(x,y,[(3.95,26.3),(3.95,28.2)],GLOW,20,smooth=False)
emit('Soona',[round(v,1) for v in at],[])
J_SOONA=H

'''
s=s[:i]+new+s[j:]
s=s.replace("J[o.name].update(at=list(o['at'])) if 'at' in o else None","J[o.name].update(at=list(o['at'])) if 'at' in o else None; J[o.name].update(sol=[list(v) for v in o['sol']]) if 'sol' in o and len(o['sol']) else None")
open(p,'w').write(s)
