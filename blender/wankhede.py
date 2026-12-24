# Wankhede Stadium after the 2011 rebuild, from photographs: round 70 m field; tall three-tier north and south stands under cream fabric
# vaults on dark cantilever ribs; low east and west stands, open behind between blue-grey columns; one steel ring truss round the roof edge.
# Plain python3 (no Blender): python3 blender/wankhede.py writes the model into models/landmarks.json and models/landmarks-core.json
import json,os,math,random,base64
from array import array
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); random.seed(11); R=math.radians; pi=math.pi
P=[];C=[];I=[];seen={}
def vert(p,c):
    q=(round(p[0]*100),round(p[2]*100),round(-p[1]*100)); k=(q,c); i=seen.get(k)
    if i is None: i=seen[k]=len(P); P.append(q); C.append(c)
    return i
def col(h,j=0):
    if h=='glow': return (252,200,128)
    f=1+(random.random()-.5)*j; return tuple(min(240,round(min(1,(h>>s&255)/255*f)*63)*4) for s in (16,8,0))
def face(v,h,j=0):
    c=col(h,j); i=[vert(p,c) for p in v]
    for k in range(1,len(i)-1): I.extend((i[0],i[k],i[k+1]))
def el(r,a,z): return (math.cos(R(a))*r,math.sin(R(a))*r,z)
def band(a0,a1,r0,z0,r1,z1,h,st=2,j=0):
    n=max(1,round((a1-a0)/st))
    for k in range(n):
        a,b=a0+(a1-a0)*k/n,a0+(a1-a0)*(k+1)/n; face([el(r0,a,z0),el(r0,b,z0),el(r1,b,z1),el(r1,a,z1)],h(k) if callable(h) else h,j)
def sub(a,b): return [a[i]-b[i] for i in range(3)]
def unit(a): l=math.sqrt(sum(q*q for q in a)) or 1; return [q/l for q in a]
def cross(a,b): return [a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]]
def rod(a,b,w,h,hh=None,n=4):   # bar from a to b; hh: separate height, for box girders
    d=unit(sub(b,a)); s=unit(cross(d,[0,0,1])) if abs(d[2])<.98 else [1,0,0]; u=cross(s,d); hh=hh or w; o=[]
    for k in range(n):
        t=2*pi*(k+.5)/n; o.append([s[i]*math.cos(t)*w*.71+u[i]*math.sin(t)*hh*.71 for i in range(3)])
    for k in range(n): m=(k+1)%n; face([[a[i]+o[k][i] for i in range(3)],[a[i]+o[m][i] for i in range(3)],[b[i]+o[m][i] for i in range(3)],[b[i]+o[k][i] for i in range(3)]],h)
def box(r,a,z0,z1,wr,wt,h):     # upright box at polar r, a: wr deep, wt wide
    c=el(r,a,0); ux,uy=math.cos(R(a)),math.sin(R(a)); q=[(c[0]+ux*i*wr/2-uy*j*wt/2,c[1]+uy*i*wr/2+ux*j*wt/2) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
    for k in range(4): m=(k+1)%4; face([(*q[k],z0),(*q[m],z0),(*q[m],z1),(*q[k],z1)],h)
    face([(*p,z1) for p in q],h)
BEI,BEI2,CON,DRK=0xd9c6a2,0xc9b48f,0xb3aca2,0x55555c; STL,RIB,COL=0x6b7a8e,0x444c58,0x64768e; FAB=0xeee2c6; GRI,SLA=0xb5652f,0x9aa7b4
SEAT=[0x2b4c80,0x27477a,0x30558c]; SEATG=[0x3b6e47,0x37683f]; SEATY=[0x80868d,0x777d85]  # bucket seats in blue, green and grey, the green ones in a wave (2011 rebuild)
SH=[0xe9e6de,0x2f6fd0,0xe0a93c,0xc8483a,0x272b36,0x5f8f6a]
TALL=[(55,151),(221,347)]; LOW=[(151,221),(347,415)]
def rows(a0,a1,r,z,n,tr,rh,gaps,aisle=8):
    for i in range(n):
        r0,z0=r+i*tr,z+i*rh; band(a0,a1,r0,z0,r0+tr,z0,CON,4); band(a0,a1,r0+tr,z0,r0+tr,z0+rh,CON,4); m=round((a1-a0)/2)
        for k in range(m):
            a,b=a0+(a1-a0)*k/m,a0+(a1-a0)*(k+1)/m
            if any(g0<b%360 and a%360<g1 for g0,g1 in gaps): continue
            e=.28 if k%(aisle//2)==0 else .0
            w=math.sin(R(a)*6+z0*.22); sc=random.choice(SEATG if w>.55 else SEATY if w<-.6 else SEAT)
            face([el(r0+tr*.4,a+e,z0+.12),el(r0+tr*.4,b,z0+.12),el(r0+tr*.85,b,z0+rh*1.45),el(r0+tr*.85,a+e,z0+rh*1.45)],sc,.05)
# ---- field: long mown stripes (the page shades them, blender/patch_wankhede.py), square with nine strips, 30-yard line, rope
G=[0x5c8f3e,0x68994a,0x74a455]; S=8.7
for i in range(-8,8):
    for j in range(-8,8):
        x0,x1,y0,y1=i*S,(i+1)*S,j*S,(j+1)*S; q=[]
        for x,y in ((x0,y0),(x1,y0),(x1,y1),(x0,y1)): l=math.hypot(x,y); f=min(1,70.4/l) if l else 1; q.append((x*f,y*f,.25))
        if min(math.hypot(x,y) for x in (x0,x1) for y in (y0,y1))<70.4: face(q,[0x4f8236,0x5b8d40][i%2],.012)
band(0,360,66,.22,71.4,.22,G[0],3); band(0,360,67.8,.30,68.15,.36,0xece8dc,3)
for k in range(-4,5):
    x=k*3.1; face([(x-1.45,-11.2,.29),(x+1.45,-11.2,.29),(x+1.45,11.2,.29),(x-1.45,11.2,.29)],0xcdb589 if k in(0,-2,3) else 0x9b9a5c)
for y in (-8.84,8.84,-10.06,10.06): face([(-1.4,y-.04,.31),(1.4,y-.04,.31),(1.4,y+.04,.31),(-1.4,y+.04,.31)],0xece8dc)
for k in range(72):
    a=5*k; cy=10.06*(1 if a<180 else -1); f=lambda r,t:(math.cos(R(t))*r,math.sin(R(t))*r+cy,.31); face([f(27.3,a),f(27.3,a+2),f(27.7,a+2),f(27.7,a)],0xece8dc)
AD=[0x1c3f8c,0xe6e0d2,0xb8322c,0x20242e,0x1f7fb8,0xd8a636]; band(0,360,70.9,.2,70.9,1.25,0x15181d,2)  # LED boards: dark frame, the lit picture is drawn by the page; band(0,360,70.9,1.25,71.5,1.5,CON,4)
# ---- lower and middle tiers all the way round; sight screens and glass boxes behind the bowler at both ends
SCR=[(81,99),(261,279)]; MED=[(77,103),(257,283)]
for a0,a1 in TALL+LOW: rows(a0,a1,71.5,1.5,13,.88,.40,SCR); rows(a0+.5,a1-.5,82.5,9.6,10,.95,.52,MED)
for a in (90,270):
    band(a-8.5,a+8.5,72.3,.3,72.3,6.6,0x1d2127,4); band(a-8.5,a+8.5,72.3,6.6,83,6.6,DRK,4)
    for q in (-9,9): rod(el(71.6,a+q,1.6),el(83,a+q,7.6),.35,CON)
    band(a-13,a+13,82.2,9.6,82.2,15.4,lambda k:'glow' if k%4==1 else 0x1c2836,1.6); band(a-13,a+13,82.2,15.4,93,15.6,CON,4); band(a-13,a+13,81.9,12.3,81.9,12.7,0xe6e0d2,4)
band(0,360,83,6.7,83,8.2,DRK,4); band(0,360,82.3,8.1,82.3,9.7,lambda k:0x1d5fa8 if (k//3)%4 else 0xe6e0d2,2); band(0,360,82.3,8.1,92,12.8,CON,4)
# ---- tall north and south stands: upper tier, beige back wall with louvred bands, raked end walls, stair blocks
for a0,a1 in TALL:
    rows(a0+1,a1-1,84.5,18,23,.94,.56,[]); band(a0+1,a1-1,84.3,16.4,84.3,18.2,lambda k:0x1d5fa8 if (k//4)%3 else 0xe6e0d2,2); band(a0+1,a1-1,84.3,16.4,106,29.2,CON,3)
    band(a0,a1,107,0,107,32.2,BEI,2,.03); band(a0,a1,106.1,31,107,32.2,CON,4)
    for z0,z1 in ((1,4.4),(7.6,11),(14.4,17.8),(21.2,24.6)):
        n=round((a1-a0)/6)
        for k in range(n):
            a=a0+(a1-a0)*k/n+.7; b=a+4.6
            if z0==1: band(a,b,107.12,.3,107.12,z1,0x3a3a42,2.4); continue
            band(a,b,107.1,z0,107.1,z1,0x4a3a34,2.4)
            for q in range(6): z=z0+.25+q*.58; band(a,b,107.25,z,107.25,z+.24,GRI,2.4)
        band(a0,a1,107.0,z1+.5,107.5,z1+.5,BEI2,3); band(a0,a1,107.5,z1+.5,107.5,z1+1.2,BEI2,3)
    for e in (a0,a1):
        face([el(107,e,0),el(107,e,32.2),el(104,e,31.4),el(84,e,18.2),el(84,e,16.2),el(93,e,14),el(93,e,0)],BEI); box(110.5,e+(4 if e==a0 else -4),0,31,8,9,BEI2); box(110.5,e+(4 if e==a0 else -4),31,32,9,10,CON)
# ---- low east and west stands: wall with orange grilles, then daylight between big columns
for a0,a1 in LOW:
    band(a0,a1,93.5,0,93.5,15.2,BEI,2,.03); band(a0,a1,92,14.8,96.5,14.8,CON,4); band(a0,a1,96.5,10.4,96.5,15.6,BEI,2,.03); band(a0,a1,93.5,10.4,96.5,10.4,CON,4); n=8
    for k in range(n+1):
        a=a0+1.5+(a1-a0-3)*k/n; box(95,a,0,26.4,2.6,2.0,COL); t=el(95,a,26.2)
        for r,z in ((88.5,33.4),(97.5,33.6)):
            for s in (-.5,.5): rod(el(95,a+s,26.2),el(r,a+s,z),.34,STL)
            for q in (.35,.7): rod(*[tuple(t0+(t1-t0)*q for t0,t1 in zip(el(95,a+s,26.2),el(r,a+s,z))) for s in (-.5,.5)],.2,STL)
        rod(el(99,a,33.4),el(79,a,34.9),.5,STL,.9)
        if k<n:
            b=a0+1.5+(a1-a0-3)*(k+1)/n; g0,g1=a+.75,b-.75; band(g0,g1,93.7,4.2,93.7,8.4,0x4a3a34,2.4)
            for q in range(7): band(g0,g1,93.85,4.4+q*.56,93.85,4.65+q*.56,GRI,2.4)
            for z in (16.6,21,25.4): band(a,b,94.3,z,94.3,z+.9,COL,2.4); band(a,b,95.6,z,95.6,z+.9,COL,2.4); band(a,b,94.3,z+.9,95.6,z+.9,COL,2.4)
            for q in range(11):
                z=17.9+q*.66
                if not 20.8<z<22: band(g0,g1,95,z,95,z+.12,SLA,4.2)
            for q in range(1,4): rod(el(95,a+(b-a)*q/4,17.4),el(95,a+(b-a)*q/4,25.4),.14,SLA)
            for r in (82.5,85.5,88.5,91.5,94.5,97.5): z=34.9-(r-79)*.075+.5; rod(el(r,a,z),el(r,b,z),.22,STL)
# ---- roof: ribs, fabric vaults between them, ring truss along the inner edge, pipe round the outside
def top(r): return 34.6-(r-79)*.055
for a0,a1 in TALL:
    n=round((a1-a0)/6)
    for k in range(n+1):
        a=a0+(a1-a0)*k/n; rod(el(109,a,top(109)-.9),el(79.5,a,top(79)-.2),.75,RIB,1.5); rod(el(107,a,26),el(99,a,top(99)-1.2),.42,RIB)
        if k<n:
            w=(a1-a0)/n; M=6; Q=7; g=[[el(r,a+w*m/M,top(r)+.1+2.1*math.sin(pi*m/M)*(.55+.45*(r-80)/28)) for m in range(M+1)] for r in [80+28.6*q/Q for q in range(Q+1)]]
            for q in range(Q):
                for m in range(M): face([g[q][m],g[q][m+1],g[q+1][m+1],g[q+1][m]],FAB,.02)
            for r in (84,90,96,102): rod(el(r,a,top(r)-.4),el(r,a+w,top(r)-.4),.14,STL)
    band(a0,a1,109,32.3,109,33.4,STL,2)
chord=[(78.4,34.0),(78.4,36.6),(81,35.5)]; N=120
for k in range(N):
    a,b=360*k/N,360*(k+1)/N; m=(a+b)/2; A=[el(r,a,z) for r,z in chord]; B=[el(r,b,z) for r,z in chord]; M=[el(r,m,z) for r,z in chord]
    for q in range(3): rod(A[q],B[q],.30,STL)
    rod(A[0],M[1],.17,STL); rod(M[1],B[0],.17,STL); rod(M[1],A[2],.15,STL); rod(M[1],B[2],.15,STL)
    if k%4==0: face([el(78.2,a+.2,34.2),el(78.2,a+1.6,34.2),el(78.2,a+1.6,35.1),el(78.2,a+.2,35.1)],0x1d5fa8)
# ---- two big screens in the open sides, four floodlight poles
for a in (186,21):
    w=6.3; band(a-w,a+w,92.6,17.2,92.6,25.2,0x1c2028,3); band(a-w+.3,a-.2,92.4,17.8,92.4,24.6,0x2f66b4,3); band(a+.2,a+w-.3,92.4,17.8,92.4,24.6,0x1d3c74,3)
    for q in range(5): band(a+.8,a+w-1,92.3,18.6+q*1.2,92.3,19.1+q*1.2,0xd8d4c8 if q%2 else 0xd8a636,3)
for a in (48,157,214,354):
    x,y,_=el(113,a,0); rod((x,y,0),(x,y,52),1.1,0xd4d4d0,None,8); ux,uy=-math.cos(R(a)),-math.sin(R(a)); tx,ty=-uy,ux
    f=lambda u,z,d:(x+tx*u+ux*(d+(62-z)*.0),y+ty*u+uy*d,z); face([f(-3,51,.6),f(3,51,.6),f(3,63,.6),f(-3,63,.6)],0x5a5f66)
    for j in range(9):
        for i in range(4): u=-2.2+i*1.47; z=51.9+j*1.25; face([f(u-.5,z-.42,.85),f(u+.5,z-.42,.85),f(u+.5,z+.42,.75),f(u-.5,z+.42,.75)],'glow')
pk=lambda t,d:base64.b64encode(array(t,d).tobytes()).decode(); D=dict(p=pk('h',[v for q in P for v in q]),c=pk('B',[v for q in C for v in q]),i=pk('I',I),core=[0,0],at=[611,3439])
for n in ('landmarks','landmarks-core'):
    f=f'{ROOT}/models/{n}.json'; L=json.load(open(f)); L['Wankhede']=D; json.dump(L,open(f,'w'),separators=(',',':'))
print('Wankhede verts',len(P),'tris',len(I)//3)
