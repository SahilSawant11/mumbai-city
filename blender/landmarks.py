# Mumbai's public landmark buildings, modelled on their OpenStreetMap footprints.
# blender -b --factory-startup -P landmarks.py -- out.glb preview.png
import bpy, math, sys, json, os, random
from mathutils import Vector as Ve, noise
OUT, PRE = sys.argv[sys.argv.index('--')+1:][:2]; HERE=os.path.dirname(os.path.abspath(__file__))
D=json.load(open(HERE+'/../data/city.json')); pi=math.pi; random.seed(3)
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
def lin(h): return tuple(((h>>s&255)/255)**2.2 for s in (16,8,0))
GLOW=(1,.60,.22)
mat=bpy.data.materials.new('Paint'); mat.use_nodes=True
bs=next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED'); vc=mat.node_tree.nodes.new('ShaderNodeVertexColor'); vc.layer_name='Col'
mat.node_tree.links.new(vc.outputs[0],bs.inputs['Base Color']); bs.inputs['Roughness'].default_value=.9
B=dict(V=[],F=[],C=[],S=[])
def add(V,F,c,smooth=False):
    o=len(B['V']); B['V']+=[tuple(v) for v in V]; B['C']+=[c]*len(V) if isinstance(c,tuple) else c; B['F']+=[tuple(o+i for i in f) for f in F]; B['S']+=[smooth]*len(F)
def faces(V,F,c):
    for f in F: add([V[i] for i in f],[tuple(range(len(f)))],c)
def lathe(x,y,pr,c,n=20,rib=0,c2=None,smooth=True):
    V=[];C=[];F=[]
    for r,z in pr:
        for j in range(n):
            a=2*pi*j/n; k=1+(rib if j%2==0 else 0); V.append((x+math.cos(a)*r*k,y+math.sin(a)*r*k,z)); C.append(c2 if c2 and j%2==0 else c)
    for i in range(len(pr)-1):
        for j in range(n): F.append((i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j))
    add(V,F,C,smooth)
class Edge:
    def __init__(s,a,b,z0=0): s.a=Ve((a[0],a[1],0)); d=Ve((b[0]-a[0],b[1]-a[1],0)); s.L=d.length; s.t=d/s.L; s.n=Ve((s.t.y,-s.t.x,0)); s.z=z0
    def P(s,u,z,d): q=s.a+s.t*u+s.n*d; return (q.x,q.y,z+s.z)
    def box(s,u0,u1,z0,z1,d0,d1,c):
        V=[s.P(u,z,d) for d in (d0,d1) for z in (z0,z1) for u in (u0,u1)]; faces(V,[(4,5,7,6),(0,1,5,4),(2,3,7,6),(0,2,6,4),(1,3,7,5)],c)
    def arch(s,uc,zb,w,h,trim,pointed=True,lit=.45,d=.0,mull=True):
        r=w/2; hs=h-(w*.85 if pointed else r); K=3; out=lambda g:[(-r-g,0),(-r-g,hs)]+[( (-(r+g)*math.cos(pi*k/(2*K)), hs+(h-hs+g)*(math.sin(pi*k/(2*K))**(1.25 if pointed else 1)))) for k in range(1,K+1)]+[(((r+g)*math.cos(pi*k/(2*K)), hs+(h-hs+g)*(math.sin(pi*k/(2*K))**(1.25 if pointed else 1)))) for k in range(K-1,0,-1)]+[(r+g,hs),(r+g,0)]
        I=out(0);O=out(.28); g=GLOW if random.random()<lit else lin(0x2c3346)
        add([s.P(uc+x,zb+z,d+.05) for x,z in I],[tuple(range(len(I)))],g)
        m=len(I); V=[s.P(uc+x,zb+z,d+.34) for x,z in I]+[s.P(uc+x,zb+z,d+.34) for x,z in O]+[s.P(uc+x,zb+z,d+.05) for x,z in I]+[s.P(uc+x,zb+z,d) for x,z in O]
        faces(V,[q for i in range(m-1) for q in ((i,i+1,m+i+1,m+i),(i,i+1,2*m+i+1,2*m+i))],trim)
        if mull:
            for q in ((uc-.06,uc+.06,zb,zb+h*.93),(uc-r,uc+r,zb+hs-.07,zb+hs+.07)): add([s.P(q[0],q[2],d+.14),s.P(q[1],q[2],d+.14),s.P(q[1],q[3],d+.14),s.P(q[0],q[3],d+.14)],[(0,1,2,3)],trim)
        s.box(uc-r-.35,uc+r+.35,zb-.22,zb,d,d+.5,trim)
def ccw(p):
    a=sum(p[i-1][0]*p[i][1]-p[i][0]*p[i-1][1] for i in range(len(p))); return p if a>0 else p[::-1]
def foot(k):
    b=D['b'][D['lm'][k]]; p=list(zip(b[2::2],b[3::2])); cx=sum(q[0] for q in p)/len(p); cz=sum(q[1] for q in p)/len(p)
    p=ccw([(x-cx,-(z-cz)) for x,z in p]); q=[]
    for v in p:
        if not q or math.hypot(v[0]-q[-1][0],v[1]-q[-1][1])>.6: q.append(v)
    return q,b[0],(cx,cz)
def inside(p,x,y):
    r=False
    for i in range(len(p)):
        (a,b),(c,d)=p[i],p[i-1]
        if (b>y)!=(d>y) and x<(c-a)*(y-b)/(d-b)+a: r=not r
    return r
def dome(x,y,z,r,dc,wc,trim,drum,rib=.03,n=32,lantern=True,win=12):
    lathe(x,y,[(r*1.12,z),(r*1.12,z+.6),(r*1.0,z+.6),(r*1.0,z+drum)],wc,n,smooth=False)
    for k in range(win):
        a=2*pi*(k+.5)/win; e=Edge((x+math.cos(a-.5*pi/win)*r*1.0,y+math.sin(a-.5*pi/win)*r*1.0),(x+math.cos(a+.5*pi/win)*r*1.0,y+math.sin(a+.5*pi/win)*r*1.0),z); e.arch(e.L/2,drum*.2,e.L*.75,drum*.65,trim,lit=.7,d=r*.02,mull=False)
    t=z+drum; lathe(x,y,[(r*1.0,t-.5),(r*1.13,t-.3),(r*1.13,t+.3),(r*1.0,t+.5)],trim,n,smooth=False)
    pr=[(r*1.0*math.cos(a)**.82,t+.5+r*1.18*math.sin(a)) for a in [pi/2*i/12 for i in range(12)]]+[(r*.10,t+.5+r*1.2)]
    lathe(x,y,pr,dc,n,rib,tuple(min(1,q*1.35) for q in dc)); top=t+.5+r*1.18
    if lantern:
        q=r*.17; lathe(x,y,[(q*1.3,top-.3),(q*1.3,top+.2),(q,top+.2),(q,top+q*2),(q*1.4,top+q*2),(q*1.2,top+q*2.6),(q*.3,top+q*4),(.05,top+q*6.5)],trim,10)
def turret(x,y,z,r,h,wc,trim,cap,kind='spire',n=8):
    lathe(x,y,[(r,z),(r,z+h)],wc,n,smooth=False)
    for q in (.0,.5,1.0): lathe(x,y,[(r,z+h*q-.2),(r*1.2,z+h*q),(r*1.2,z+h*q+.25),(r,z+h*q+.4)],trim,n,smooth=False)
    for k in range(n):
        a=2*pi*(k+.5)/n; e=Edge((x+math.cos(a-pi/n)*r,y+math.sin(a-pi/n)*r),(x+math.cos(a+pi/n)*r,y+math.sin(a+pi/n)*r),z); e.arch(e.L/2,h*.6,e.L*.6,h*.3,trim,lit=.5,mull=False)
    t=z+h+.4
    if kind=='spire': lathe(x,y,[(r*1.15,t),(r*.95,t+r*.5),(r*.5,t+r*2.2),(r*.16,t+r*3.8),(.06,t+r*5.2)],cap,n,smooth=False)
    else: lathe(x,y,[(r*1.05,t),(r*1.15,t+r*.35),(r*1.02,t+r*.85),(r*.65,t+r*1.35),(r*.2,t+r*1.65),(r*.1,t+r*2.1),(.04,t+r*3)],cap,16)
def facade(p,H,floors,bay,wall,trim,pointed=True,arcade=True,pil=1,bayw=False,lit=.45,crest=True):
    m=len(p); add([(x,y,H) for x,y in p],[tuple(range(m))],lin(0x8b7f78)); Es=[]
    for i in range(m):
        e=Edge(p[i],p[(i+1)%m]); Es.append(e); L=e.L; add([e.P(0,-2,0),e.P(L,-2,0),e.P(L,H,0),e.P(0,H,0)],[(0,1,2,3)],wall)
        e.box(-.3,L+.3,-2,.9,0,.45,tuple(q*.8 for q in trim))
        if L<2.6: e.box(0,L,H-.7,H+1.1,-.3,.6,trim); continue
        n=max(1,round(L/bay)); w=L/n; z=0
        for fi,fh in enumerate(floors):
            if fi: e.box(-.2,L+.2,z-.25,z+.15,0,.5,trim)
            for k in range(n):
                u=(k+.5)*w
                if fi==0 and arcade: e.arch(u,.9,w*.62,fh*.74,trim,pointed,lit=.6)
                elif bayw and k%3==1 and fi<len(floors)-1:
                    e.box(u-w*.42,u+w*.42,z+.2,z+fh-.1,0,1.1,wall); e.arch(u,z+fh*.24,w*.5,fh*.6,trim,False,lit,d=1.1); e.box(u-w*.46,u+w*.46,z+fh-.2,z+fh+.1,0,1.4,trim)
                elif w>3.6:
                    for s in (-.2,.2): e.arch(u+s*w,z+fh*.24,w*.25,fh*.58,trim,pointed,lit,mull=False)
                else: e.arch(u,z+fh*.24,w*.45,fh*.58,trim,pointed,lit)
            z+=fh
        for k in range(0,n+1,pil): e.box(k*w-.28,k*w+.28,0,H+1.3,0,.42,wall); e.box(k*w-.36,k*w+.36,H+1.3,H+1.7,-.3,.5,trim); 
        if crest:
            for k in range(0,n+1,pil*2): c=e.P(k*w,H+1.7,.1); lathe(c[0],c[1],[(.36,H+1.7),(.2,H+2.5),(.03,H+3.9)],trim,4,smooth=False)
        e.box(-.3,L+.3,H-.8,H-.2,0,.75,trim); e.box(0,L,H-.2,H+.15,-.3,.5,wall); e.box(0,L,H+.95,H+1.2,-.2,.3,trim)
        for k in range(int(L/1.6)): u=(k+.5)*L/int(L/1.6); add([e.P(u-.2,H+.15,.1),e.P(u+.2,H+.15,.1),e.P(u+.2,H+.95,.1),e.P(u-.2,H+.95,.1)],[(0,1,2,3)],trim)
    return Es
def gable(e,u,w,H,h,wall,trim):
    P=[(u-w/2,0),(u+w/2,0),(u+w/2,H),(u,H+h),(u-w/2,H)]; m=len(P); V=[e.P(a,z,1.6) for a,z in P]+[e.P(a,z,-2.5) for a,z in P]
    faces(V,[tuple(range(m))]+[(i,(i+1)%m,m+(i+1)%m,m+i) for i in range(m)],wall)
    for s in (-1,1):
        for k in range(8):
            a=k/8;b=(k+1)/8; u0=u+s*w/2*(1-a)*1.06; u1=u+s*w/2*(1-b)*1.06; z0=H+h*a; z1=H+h*b
            V=[e.P(u0,z0-.1,1.5),e.P(u1,z1-.1,1.5),e.P(u1,z1+.6,1.5),e.P(u0,z0+.6,1.5)]; V+=[(Ve(v)+e.n*.6)[:] for v in V]; faces(V,[(4,5,6,7),(0,1,5,4),(2,3,7,6)],trim)
    R=w*.2; c=Ve(e.P(u,H+h*.12,1.75)); ring=lambda r,d:[(c+e.t*math.cos(2*pi*k/20)*r+Ve((0,0,math.sin(2*pi*k/20)*r))+e.n*d)[:] for k in range(20)]
    add(ring(R,0),[tuple(range(20))],GLOW); V=ring(R,.0)+ring(R,.35)+ring(R*1.22,.35)+ring(R*1.22,0)
    faces(V,[(a*20+k,a*20+(k+1)%20,(a+1)*20+(k+1)%20,(a+1)*20+k) for a in range(3) for k in range(20)],trim)
    for k in range(6): a=pi*k/6; d=e.t*math.cos(a)*R+Ve((0,0,math.sin(a)*R)); o=e.t*-math.sin(a)*.07+Ve((0,0,math.cos(a)*.07)); f=c+e.n*.12; add([(f-d-o)[:],(f+d-o)[:],(f+d+o)[:],(f-d+o)[:]],[(0,1,2,3)],trim)
    for q in (-.25,.25): e.arch(u+q*w,H*.48,w*.24,H*.36,trim,d=1.6)
    e.arch(u,.9,w*.5,H*.38,trim,d=1.6,lit=1); z=H+h+.4; p=e.P(u,z,0); lathe(p[0],p[1],[(.5,z-.5),(.3,z+1.2),(.05,z+3.4)],trim,6,smooth=False)
def done(name,c):
    V=B['V']; me=bpy.data.meshes.new(name); me.from_pydata(V,[],B['F']); at=me.color_attributes.new('Col','FLOAT_COLOR','POINT')
    for i,(v,k) in enumerate(zip(V,B['C'])):
        b=1 if k==GLOW else (1+.14*noise.noise(Ve(v)*.35)+.08*noise.noise(Ve(v)*1.7))*(.80+.20*min(1,max(0,v[2])/9)); at.data[i].color=(*[max(0,min(.96 if k!=GLOW else 1,q*b)) for q in k],1)
    for p,s in zip(me.polygons,B['S']): p.use_smooth=s
    me.materials.append(mat); o=bpy.data.objects.new(name,me); sc.collection.objects.link(o); print(name,'TRIS',sum(len(p.vertices)-2 for p in me.polygons))
    for k in B: B[k].clear()
    return o
def extremes(p): return [max(p,key=lambda q:q[0]*a+q[1]*b) for a,b in ((-1,-.9),(1,-.9),(1,.9),(-1,.9))]
def core(p):  # point deepest inside the footprint
    xs=[q[0] for q in p]; ys=[q[1] for q in p]; best=(-1,0,0); x=min(xs)
    while x<max(xs):
        y=min(ys)
        while y<max(ys):
            if inside(p,x,y):
                d=min((Ve((x,y))-Ve(a)-(Ve(b)-Ve(a))*max(0,min(1,(Ve((x,y))-Ve(a)).dot(Ve(b)-Ve(a))/max(.01,(Ve(b)-Ve(a)).length_squared)))).length for a,b in zip(p,p[1:]+p[:1]))-.04*math.hypot(x,y)
                best=max(best,(d,x,y))
            y+=2
        x+=2
    return best
objs=[]
# helpers for the bigger sets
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

# ---- Nariman Point, from photographs: Air India, Express Towers, Trident, Oberoi, NCPA. Local origin at each tower's centre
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
# Taj: dark basalt, cream dressings, stacked bay windows, red domes; the white tower of 1973 beside it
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
# BMC headquarters: long gothic front and one very tall domed tower
p,H,_=foot('BMC'); WALL,TR,LEAD=lin(0xb08a5e),lin(0xe2d0ac),lin(0x8b9690)
E=facade(p,H,[8,8,8],5.0,WALL,TR)
for e in sorted(E,key=lambda e:-e.L)[:3]: gable(e,e.L/2,min(12,e.L*.4),H,7,WALL,TR)
for x,y in extremes(p): turret(x,y,0,2.5,H+7,WALL,TR,LEAD)
r,x,y=core(p); s=5; q=[(x-s,y-s),(x+s,y-s),(x+s,y+s),(x-s,y+s)]
for i in range(4):
    e=Edge(q[i],q[(i+1)%4],H); add([e.P(0,0,0),e.P(10,0,0),e.P(10,31,0),e.P(0,31,0)],[(0,1,2,3)],WALL)
    for lv in range(3): [e.arch(u,1.5+lv*10,2.6,7,TR,lit=.6) for u in (3,7)]; e.box(-.5,10.5,9.4+lv*10,10.2+lv*10,-.2,.7,TR)
    turret(*q[i],H,1.1,34,WALL,TR,LEAD)
dome(x,y,H+31,4.6,LEAD,WALL,TR,6,rib=.04,n=24,win=8); objs.append((done('BMC',0),x,y))
# Museum: dark basalt and buff trim under a broad white dome
p,H,_=foot('Museum'); WALL,TR,WH=lin(0x7d726c),lin(0xd9bf90),lin(0xd9d7cf)
facade(p,H,[8.5,7.5],4.8,WALL,TR,pointed=False,crest=False,pil=2)
for x,y in extremes(p): turret(x,y,0,2.3,H+5,WALL,TR,WH,'onion',10)
r,x,y=core(p); lathe(x,y,[(12.5,H),(12.5,H+3.5)],WALL,8,smooth=False); dome(x,y,H+3.5,9.6,WH,WALL,TR,6,rib=.015,win=16)
for k in range(8): a=2*pi*k/8+pi/8; turret(x+math.cos(a)*12,y+math.sin(a)*12,H,1.0,6,WALL,TR,WH,'onion')
objs.append((done('Museum',0),x,y))
# Gateway: one honey basalt block, a single great arch, four ribbed turrets, bracketed cornices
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
objs.append((done('Gateway',0),0,0))
# Mount Mary: basalt with white dressings, twin cream belfries and spires, nave running east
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
# Bandra station, 1888: long tiled hall, half-timbered dormers, twin-arched stone porch, lantern. Front faces -y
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
# Marine Drive hotels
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
        a0=math.atan2(cn[1],cn[0])-1.15+q*.46; m=4; G_=gp()
        for t in range(m):
            b0,b1=a0+.05+t*.36/m,a0+.05+(t+1)*.36/m; add([(cx+math.cos(b)*4.68,cy+math.sin(b)*4.68,zz) for b,zz in ((b0,z),(b1,z),(b1,z+2.5),(b0,z+2.5))],[(0,1,2,3)],G_)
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
bpy.ops.object.select_all(action='SELECT')
for o,*_ in objs: o.select_set(True)
bpy.ops.export_scene.gltf(filepath=OUT,export_format='GLB',use_selection=True,export_vertex_color='MATERIAL',export_yup=True)
import numpy as np, base64
pack=lambda a:base64.b64encode(a.tobytes()).decode(); J={}
for o,x,y in objs:
    me=o.data; me.calc_loop_triangles(); co=np.zeros(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',co); co=co.reshape(-1,3)
    cl=np.zeros(len(me.vertices)*4,np.float32); me.color_attributes['Col'].data.foreach_get('color',cl); cl=cl.reshape(-1,4)[:,:3]
    P=np.round(np.stack([co[:,0],co[:,2],-co[:,1]],1)*100).astype(np.int16); K=(np.round(np.clip(cl,0,1)**(1/2.2)*63)*4).astype(np.uint8)
    key=np.concatenate([P.astype(np.int32),K.astype(np.int32)],1); u,ix,inv=np.unique(key,axis=0,return_index=True,return_inverse=True); inv=inv.reshape(-1)
    t=np.zeros(len(me.loop_triangles)*3,np.int32); me.loop_triangles.foreach_get('vertices',t)
    J[o.name]=dict(p=pack(P[ix]),c=pack(K[ix]),i=pack(inv[t].astype(np.uint32)),core=[round(x,1),round(-y,1)]); J[o.name].update(at=list(o['at'])) if 'at' in o else None; J[o.name].update(sol=[list(v) for v in o['sol']]) if 'sol' in o and len(o['sol']) else None
gr=lambda a,b,h:[h]+[round(v,2) for (x,y) in (rot(a,-T2),rot(b,-T2),rot(b,T2),rot(a,T2)) for v in (x,-y)]
J['Gateway']['solid']=[gr(-W2,-4.5,18.4),gr(4.5,W2,18.4)]; J['Taj']['solid']=TAJ; J['Gateway']['rot']=round(A,4)
json.dump(J,open(HERE+'/../models/landmarks.json','w'),separators=(',',':'))
sc.render.engine='BLENDER_EEVEE' if 'BLENDER_EEVEE' in [i.identifier for i in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items] else 'CYCLES'
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.35,.3,.45,1)
l=bpy.data.lights.new('s','SUN'); l.energy=3.2; l.color=(1,.82,.6); lo=bpy.data.objects.new('s',l); lo.rotation_euler=(.9,.1,-.6); sc.collection.objects.link(lo)
cd=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cd); sc.collection.objects.link(co); sc.camera=co; cd.lens=34; cd.clip_end=2000
sc.render.resolution_x=640; sc.render.resolution_y=480; sc.view_settings.view_transform='Standard'
for o,*_ in objs:
    for k,*_ in objs: k.hide_render=k is not o
    R=max(o.dimensions.x,o.dimensions.y)*1.05+18; co.location=(-R*.75,-R*.8,R*.42); co.rotation_euler=(Ve((0,0,17))-co.location).to_track_quat('-Z','Y').to_euler(); sc.render.filepath=PRE.replace('.png','_%s.png'%o.name); bpy.ops.render.render(write_still=True)
