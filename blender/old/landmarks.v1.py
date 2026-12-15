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
# CST: honey stone, pale trim, tall ribbed dome, gables with rose windows, spired turrets
p,H,_=foot('CST'); WALL,TR,LEAD=lin(0xc79a62),lin(0xe6d5b2),lin(0x7e8a84)
E=facade(p,H,[8.4,7.8,7.8],5.4,WALL,TR); big=sorted(E,key=lambda e:-e.L)
for e in big[:4]: gable(e,e.L/2,min(15,e.L*.4),H,9,WALL,TR)
for x,y in extremes(p): turret(x,y,0,3.1,H+9,WALL,TR,LEAD,n=10)
r,x,y=core(p); s=7.6; q=[(x-s,y-s),(x+s,y-s),(x+s,y+s),(x-s,y+s)]
for i in range(4): e=Edge(q[i],q[(i+1)%4],H); faces([e.P(0,0,0),e.P(2*s,0,0),e.P(2*s,12,0),e.P(0,12,0)],[(0,1,2,3)],WALL); [e.arch(2*s*(k+.5)/3,2.4,3.1,7.4,TR,lit=.8) for k in range(3)]; e.box(-.6,2*s+.6,11.2,12.2,-.3,.8,TR); turret(*q[i],H,1.5,14,WALL,TR,LEAD)
dome(x,y,H+12,6.8,LEAD,WALL,TR,7,rib=.05); objs.append((done('CST',0),x,y))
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
    J[o.name]=dict(p=pack(P[ix]),c=pack(K[ix]),i=pack(inv[t].astype(np.uint32)),core=[round(x,1),round(-y,1)])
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
