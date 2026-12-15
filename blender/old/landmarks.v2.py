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
# Taj: pale stone, stacked bay windows, red domes
p,H,_=foot('Taj'); WALL,TR,RED=lin(0xd6cab8),lin(0xf1e9d8),lin(0xa8402f)
E=facade(p,H,[6.2,5.2,5.0,4.8,4.8],4.6,WALL,TR,pointed=False,bayw=True,crest=False,pil=3,lit=.55)
for x,y in extremes(p): lathe(x,y,[(4.4,0),(4.4,H+3)],WALL,14,smooth=False); dome(x,y,H+3,4.1,RED,WALL,TR,3.4,rib=.02,n=20,win=8)
for e in sorted(E,key=lambda e:-e.L)[:2]:
    for q in (.28,.72): c=e.P(e.L*q,0,-1); turret(c[0],c[1],0,2.2,H+5,WALL,TR,RED,'onion',10)
r,x,y=core(p); lathe(x,y,[(10.5,H),(10.5,H+5)],WALL,16,smooth=False); dome(x,y,H+5,8.6,RED,WALL,TR,6,rib=.03,win=14); objs.append((done('Taj',0),x,y))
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
# Gateway: a triumphal arch you can see straight through, flanking halls, four turrets
p,H,_=foot('Gateway'); WALL,TR=lin(0xcaa468),lin(0xe9d3a2); best=max((math.hypot(b[0]-a[0],b[1]-a[1]),math.atan2(b[1]-a[1],b[0]-a[0])) for a,b in zip(p,p[1:]+p[:1])); A=best[1]+pi/2   # broad face to the harbour
W2,T2=19.5,7.5; rot=lambda x,y:(x*math.cos(A)-y*math.sin(A),x*math.sin(A)+y*math.cos(A))
def arcpts(c,w,hs,h,k=12): return [(c-w/2,0)]+[(c-w/2*math.cos(pi*i/k),hs+(h-hs)*math.sin(pi*i/k)**1.15) for i in range(k+1)]+[(c+w/2,0)]
OP=[(-13.2,5.4,6.2,9.6),(0,10.6,11,17.2),(13.2,5.4,6.2,9.6)]; HT=lambda u:23.5 if abs(u)<8.6 else 18.0
for side in (1,-1):
    e=Edge(rot(-W2*side,-T2*side),rot(W2*side,-T2*side))
    xs=[-W2,-16.2,-10.2,-8.6,-5.3,5.3,8.6,10.2,16.2,W2]
    for a,b in ((-W2,-15.9),(-10.5,-5.3),(5.3,10.5),(15.9,W2)):
        for q0,q1 in ((a,min(b,max(a,-8.6))),(max(a,-8.6) if a<-8.6<b else a,b)) if a<-8.6<b else (((a,8.6),(8.6,b)) if a<8.6<b else ((a,b),)): add([e.P(q0+W2,-2,0),e.P(q1+W2,-2,0),e.P(q1+W2,HT((q0+q1)/2),0),e.P(q0+W2,HT((q0+q1)/2),0)],[(0,1,2,3)],WALL)
    for c,w,hs,h in OP:
        P=arcpts(c,w,hs,h); t=HT(c)
        for (x0,z0),(x1,z1) in zip(P[1:-1],P[2:-1]): add([e.P(x0+W2,z0,0),e.P(x1+W2,z1,0),e.P(x1+W2,t,0),e.P(x0+W2,t,0)],[(0,1,2,3)],WALL)
        Q=arcpts(c,w+1.6,hs,h+.8)
        faces([e.P(a+W2,z,.35) for a,z in P]+[e.P(a+W2,z,.35) for a,z in Q]+[e.P(a+W2,z,0) for a,z in Q],[q for i in range(len(P)-1) for q in ((i,i+1,len(P)+i+1,len(P)+i),(len(P)+i,len(P)+i+1,2*len(P)+i+1,2*len(P)+i))],TR)
        if side==1:
            V=[e.P(a+W2,z,0) for a,z in P]+[e.P(a+W2,z,-2*T2) for a,z in P]; m=len(P); faces(V,[(i,i+1,m+i+1,m+i) for i in range(m-1)],tuple(q*.72 for q in WALL))
    for u0,u1 in ((0,W2-8.6),(W2+8.6,2*W2)): e.box(u0,u1,16.6,17.3,0,.8,TR); e.box(u0,u1,10.9,11.3,0,.4,TR); [e.arch(u0+(u1-u0)*(k+.5)/4,12.2,1.5,3.6,TR,lit=.3,mull=False) for k in range(4)]
    e.box(W2-8.6,W2+8.6,21.8,22.6,0,.9,TR); e.box(W2-8.6,W2+8.6,18.5,18.9,0,.5,TR); [e.arch(W2-7+k*2,19.2,1.1,2.1,TR,lit=.2,mull=False) for k in range(8)]
for s in (1,-1):
    e=Edge(rot(W2*s,-T2*s),rot(W2*s,T2*s)); add([e.P(0,-2,0),e.P(2*T2,-2,0),e.P(2*T2,18,0),e.P(0,18,0)],[(0,1,2,3)],WALL); [e.arch(u,1,3.2,8.5,TR,lit=.5) for u in (4,11)]; e.box(0,2*T2,16.6,17.3,0,.8,TR)
    e=Edge(rot(8.6*s,-T2*s),rot(8.6*s,T2*s)); add([e.P(0,18,0),e.P(2*T2,18,0),e.P(2*T2,23.5,0),e.P(0,23.5,0)],[(0,1,2,3)],WALL)
    add([(*rot(8.6*s,-T2),18),(*rot(W2*s,-T2),18),(*rot(W2*s,T2),18),(*rot(8.6*s,T2),18)],[(0,1,2,3)],TR)
add([(*rot(a,b),23.5) for a,b in ((-8.6,-T2),(8.6,-T2),(8.6,T2),(-8.6,T2))],[(0,1,2,3)],TR)
for a in (-8,8):
    for b in (-T2+.4,T2-.4): turret(*rot(a,b),0,1.7,25,WALL,TR,TR,'onion',10)
for a in (-W2,W2):
    for b in (-T2,T2): turret(*rot(a,b),0,1.2,18.5,WALL,TR,TR,'onion',8)
objs.append((done('Gateway',0),0,0))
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
    J[o.name]=dict(p=pack(P[ix]),c=pack(K[ix]),i=pack(inv[t].astype(np.uint32)),core=[round(x,1),round(-y,1)]); J[o.name].update(at=list(o['at'])) if 'at' in o else None
gr=lambda a,b,h:[h]+[round(v,2) for (x,y) in (rot(a,-T2),rot(b,-T2),rot(b,T2),rot(a,T2)) for v in (x,-y)]
J['Gateway']['solid']=[gr(-W2,-15.9,18),gr(-10.5,-5.3,23.5),gr(5.3,10.5,23.5),gr(15.9,W2,18)]
json.dump(J,open(HERE+'/../models/landmarks.json','w'),separators=(',',':'))
sc.render.engine='BLENDER_EEVEE' if 'BLENDER_EEVEE' in [i.identifier for i in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items] else 'CYCLES'
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.35,.3,.45,1)
l=bpy.data.lights.new('s','SUN'); l.energy=3.2; l.color=(1,.82,.6); lo=bpy.data.objects.new('s',l); lo.rotation_euler=(.9,.1,-.6); sc.collection.objects.link(lo)
cd=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cd); sc.collection.objects.link(co); sc.camera=co; cd.lens=34; cd.clip_end=2000
sc.render.resolution_x=640; sc.render.resolution_y=480; sc.view_settings.view_transform='Standard'
for o,*_ in objs:
    for k,*_ in objs: k.hide_render=k is not o
    R=max(o.dimensions.x,o.dimensions.y)*1.05+18; co.location=(-R*.75,-R*.8,R*.42); co.rotation_euler=(Ve((0,0,17))-co.location).to_track_quat('-Z','Y').to_euler(); sc.render.filepath=PRE.replace('.png','_%s.png'%o.name); bpy.ops.render.render(write_still=True)
