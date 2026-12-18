# Brabourne Stadium and Vidhan Bhavan, from photographs, on their mapped footprints. Plain python3 (no Blender): python3 blender/south.py
# writes Brabourne and Vidhan into models/landmarks.json and models/landmarks-core.json. Uses the helpers at the top of wankhede.py.
import os,json
H0=os.path.dirname(os.path.abspath(__file__)); src=open(H0+'/wankhede.py').read(); __file__=H0+'/wankhede.py'; exec(src[:src.index('BEI,BEI2')])
OUT={}
def start(x,z):
    global AT
    P.clear();C.clear();I.clear();seen.clear();AT=(x,z)
def done(n,sol):
    pk=lambda t,d:base64.b64encode(array(t,d).tobytes()).decode()
    OUT[n]=dict(p=pk('h',[v for q in P for v in q]),c=pk('B',[v for q in C for v in q]),i=pk('I',I),core=[0,0],at=list(AT),sol=sol); print(n,'verts',len(P),'tris',len(I)//3)
W=lambda x,z,h:(x-AT[0],-(z-AT[1]),h)                       # map metres, height -> model space
def wall(a,b,h0,h1,c,j=0): face([W(*a,h0),W(*b,h0),W(*b,h1),W(*a,h1)],c,j)
def prism(q,h0,h1,c,top=None):
    for i in range(len(q)): wall(q[i-1],q[i],h0,h1,c)
    face([W(*p,h1) for p in q],top or c)
def walk(q,n):                                              # n points evenly along a line
    L=[0]
    for a,b in zip(q,q[1:]): L.append(L[-1]+math.dist(a,b))
    o=[]
    for k in range(n):
        s=L[-1]*k/(n-1); i=max(1,next((i for i in range(1,len(L)) if L[i]>=s-1e-6),len(L)-1)); t=(s-L[i-1])/(L[i]-L[i-1] or 1); o.append(tuple(q[i-1][d]+(q[i][d]-q[i-1][d])*t for d in (0,1)))
    return o,L[-1]
CRM,CRM2,CON,ROOF,UND,SEAT,DRK=0xe9e0cb,0xd8cbb0,0xb9b1a5,0xc9c3b6,0x6f7270,[0x66706c,0x5d6866,0x6f7975],0x3c4048
# ================================ Brabourne, 1937: low cream stands, two banks of grey-green benches under one long thin roof on slim posts
start(505,4178)
def stand(inner,outer,deep=1.,roof=True):
    n=max(8,round(walk(inner,2)[1]/3.4))+1; A,_=walk(inner,n); B,_=walk(outer,n); at=lambda k,t:(A[k][0]+(B[k][0]-A[k][0])*t,A[k][1]+(B[k][1]-A[k][1])*t)
    def strip(t0,h0,t1,h1,c,j=0,skip=0):
        for k in range(n-1):
            if skip and k%skip==0: continue
            face([W(*at(k,t0),h0),W(*at(k+1,t0),h0),W(*at(k+1,t1),h1),W(*at(k,t1),h1)],random.choice(c) if isinstance(c,list) else c,j)
    strip(0,0,0,1.25,CRM)
    def bank(t0,h0,t1,h1,r):
        for i in range(r):
            a,b=t0+(t1-t0)*i/r,t0+(t1-t0)*(i+1)/r; y,z=h0+(h1-h0)*i/r,h0+(h1-h0)*(i+1)/r
            strip(a,y,b,y,CON); strip(b,y,b,z,CON); strip(a+(b-a)*.35,y+.42,b,y+.46,SEAT,.05,7); strip(a+(b-a)*.35,y+.42,a+(b-a)*.35,y+.12,SEAT,.05,7)
    bank(.02,1.2,.40,5.0,9); strip(.40,5,.40,6.6,CRM); strip(.40,6.6,.43,6.6,CRM); strip(.43,6.6,.43,6.0,CRM2); bank(.43,6.0,.86,11.4,11)
    strip(.86,11.4,.86,16.2,CRM2); strip(1,0,1,12.6,CRM,.01); strip(1,12.6,.86,12.6,CON)
    for h in (3.2,7.0,10.4):                                 # arcaded back wall: dark openings floor by floor, thin ledges
        for k in range(n-1):
            a,b=at(k,1.0),at(k+1,1.0); d=math.dist(at(k,0),at(k,1)) or 1; o=lambda p,q,e:(p[0]+(p[0]-q[0])/d*e,p[1]+(p[1]-q[1])/d*e); a,b=o(a,at(k,0),.06),o(b,at(k+1,0),.06); m=lambda t:(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t)
            wall(m(.14),m(.86),h-2.4,h-.5,DRK if (k*7+int(h))%5 else 'glow'); face([W(*m(0),h),W(*m(1),h),W(*o(m(1),at(k+1,0),.7),h),W(*o(m(0),at(k,0),.7),h)],CRM)
    if roof:
        for t0,h0,t1,h1 in ((.22,15.3,.62,15.9),(.62,15.9,1.01,16.7)): strip(t0,h0,t1,h1,UND); strip(t0,h0+.35,t1,h1+.35,ROOF)
        strip(.22,15.1,.22,15.8,CRM); strip(1.01,16.5,1.01,17.2,CRM)
        for k in range(0,n,2):
            for t,h,z in ((.43,6.6,15.6),): p=W(*at(k,t),h); rod(p,(p[0],p[1],z),.22,CRM)
            rod(W(*at(k,.23),15.2),W(*at(k,1),16.5),.16,UND,.34)
    for k in (0,n-1):
        for t0,t1,z0,z1 in ((0,.40,1.2,5.6),(.40,.86,6.6,12),(.86,1,12.6,12.6)): face([W(*at(k,t0),0),W(*at(k,t1),0),W(*at(k,t1),z1),W(*at(k,t0),z0)],CRM)
    return at,n
OI=[(425.8,4215.9),(421.7,4201.8),(424.4,4183.7),(454.6,4110),(464.9,4098.9),(482.2,4091.4),(503.2,4092.5),(580.6,4126),(587.7,4136)]
OO=[(396,4224.2),(393.4,4199.7),(397.8,4175.3),(435,4091.3),(456.3,4069.5),(481.9,4062.1),(531,4067.6),(597.8,4103.8),(611,4118.7)]
stand(OI,OO)
CI=[(430.9,4217.3),(437.3,4227),(448.2,4234.5),(507.3,4259.4),(523,4261.1),(536.1,4257.8)]; CO=[(416.3,4226.4),(430.6,4243.4),(441,4252),(500,4279),(524.5,4283),(543.6,4276.6)]
stand(CI,CO)
# the club's pavilion behind the south stand
q=[(448,4258),(497.4,4277),(493.8,4300.4),(434.3,4280)]; prism([(436,4268),(498,4291),(502,4281),(440,4257)],0,17.5,CRM,CON)
for h in (4,7.6,11.2,14.8):
    for k in range(15): a=(436.3+k*4.1,4268.5+k*1.52); wall((a[0]+.5,a[1]+.35),(a[0]+3.1,a[1]+1.32),h-2,h-.2,DRK if (k*3+int(h))%4 else 'glow')
EI=[(591.7,4146),(591.4,4167.4),(580.2,4195.1),(557.9,4248.6),(546,4257)]; EO=[(620,4143),(619.5,4176.3),(606,4209),(583.2,4261),(560,4281)]
stand(EI,EO)
for x,z in ((428,4077),(592,4092),(407,4238),(571,4262)):           # floodlight masts
    p=W(x,z,0); rod(p,(p[0],p[1],44),.9,0xd4d4d0,None,8); d=unit([-p[0],-p[1],0]); s=(-d[1],d[0]); g=lambda u,h,o:(p[0]+s[0]*u+d[0]*o,p[1]+s[1]*u+d[1]*o,h); face([g(-2.6,43,.6),g(2.6,43,.6),g(2.6,52,.6),g(-2.6,52,.6)],0x5a5f66)
    for j in range(6):
        for i in range(4): u=-1.9+i*1.27; h=44+j*1.35; face([g(u-.42,h-.42,.8),g(u+.42,h-.42,.8),g(u+.42,h+.42,.72),g(u-.42,h+.42,.72)],'glow')
sol=[]
for a,b,h in ((OI,OO,14),(CI,CO,14),(EI,EO,14)):
    m=max(4,round(walk(a,2)[1]/9)); A,_=walk(a,m+1); B,_=walk(b,m+1)
    for k in range(m):
        x=(A[k][0]+A[k+1][0]+B[k][0]+B[k+1][0])/4; z=(A[k][1]+A[k+1][1]+B[k][1]+B[k+1][1])/4; w=math.dist(A[k],A[k+1])/2+math.dist(B[k],B[k+1])/2; d=math.dist(A[k],B[k]); sol.append([round(v,2) for v in (x,z,w,d,math.atan2(A[k+1][1]-A[k][1],A[k+1][0]-A[k][0]),h)])
done('Brabourne',sol)
# ================================ Vidhan Bhavan, 1981: a slab behind a honeycomb screen, and the round assembly hall: pleated cream shell on a glazed ring and a wide podium
start(440,4862)
HW,SC,SC2,TC,GLZ,SLT=0xe4e0d4,0xd9cfb9,0xc4b79c,0xa5684c,0x2c3846,0x2a3546
T=[(411.2,4884.2),(467.2,4893.4),(470.6,4873.9),(414.8,4864.9)]; prism(T,0,71.3,HW,CON)
def jali(a,b,h0,h1,nu,nv,out):
    f=lambda u,h:W(a[0]+(b[0]-a[0])*u+out[0],a[1]+(b[1]-a[1])*u+out[1],h); g=lambda u,h,e:W(a[0]+(b[0]-a[0])*u+out[0]*e,a[1]+(b[1]-a[1])*u+out[1]*e,h)
    face([f(0,h0),f(1,h0),f(1,h1),f(0,h1)],SC); dh=(h1-h0)/nv
    for v in range(nv):
        for u in range(nu):
            c=(u+.5+(v%2)*.5)/nu; h=h0+(v+.5)*dh; w=.36/nu
            if c+w>1: continue
            face([g(c-w,h-dh*.22,1.3),g(c,h-dh*.52,1.3),g(c+w,h-dh*.22,1.3),g(c+w,h+dh*.22,1.3),g(c,h+dh*.52,1.3),g(c-w,h+dh*.22,1.3)],SLT if (u*5+v*3)%7 else 0x4a4f55)
sx,sz=T[1][0]-T[0][0],T[1][1]-T[0][1]; l=math.hypot(sx,sz); nx,nz=-sz/l,sx/l
lerp=lambda p,q,t:(p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*t)
jali(lerp(T[0],T[1],.035),lerp(T[0],T[1],.965),9,64,30,36,(nx*.25,nz*.25)); jali(lerp(T[3],T[2],.035),lerp(T[3],T[2],.965),9,64,30,36,(-nx*.25,-nz*.25))
for p,q,s in ((T[0],T[1],1),(T[3],T[2],-1)):                  # open gallery under the roof slab
    o=(nx*.3*s,nz*.3*s); m=lambda t:(p[0]+(q[0]-p[0])*t+o[0],p[1]+(q[1]-p[1])*t+o[1]); wall(m(.03),m(.97),66,69.2,GLZ)
    for k in range(13): wall(m(.03+k*.94/12-.004),m(.03+k*.94/12+.004),66,69.2,HW)
big=[(T[0][0]-1.2,T[0][1]+1),(T[1][0]+.8,T[1][1]+1.6),(T[2][0]+1.2,T[2][1]-1),(T[3][0]-.8,T[3][1]-1.6)]; prism(big,69.4,71.6,HW,CON); prism([lerp(T[0],T[2],.35),lerp(T[0],T[2],.35+.0)]+[(436,4886),(452,4888.6),(453.6,4879),(437.6,4876.4)],71.6,76,HW,CON) if 0 else prism([(436,4886),(452,4888.6),(453.6,4879),(437.6,4876.4)],71.6,76,HW,CON)
cx,cz=446.5,4849; E=lambda r,a,h:W(cx+math.cos(R(a))*r,cz+math.sin(R(a))*r,h)
def ring(r0,h0,r1,h1,c,n=72):
    for k in range(n): a,b=360*k/n,360*(k+1)/n; face([E(r0,a,h0),E(r0,b,h0),E(r1,b,h1),E(r1,a,h1)],c(k) if callable(c) else c)
ring(31.5,0,31.5,6.2,SC); ring(31.5,6.2,33,6.2,HW); ring(33,6.2,33,7.6,HW); ring(33,7.6,20,7.6,CON)
for k in range(120):
    for v in range(4): a=3*k+(v%2)*1.5; face([E(31.56,a-.8,1.2+v*1.15),E(31.56,a+.8,1.2+v*1.15),E(31.56,a+.8,1.9+v*1.15),E(31.56,a-.8,1.9+v*1.15)],SLT)
ring(19,7.6,19,13,lambda k:'glow' if k%5==0 else GLZ); ring(19.06,10.1,19.06,10.3,HW); ring(19.06,12.2,19.06,12.4,HW)
F=24
for k in range(F):
    a=360*k/F; w=360/F; e=1.1; m=a+w/2
    p0,p1,pm=E(22.6,a+e,12.6),E(22.6,a+w-e,12.6),E(24.6,m,12.2); q0,q1,qm=E(11.6,a+e,27.0),E(11.6,a+w-e,27.0),E(12.8,m,27.6); s0,s1,sm=E(18.6,a+e,20.4),E(18.6,a+w-e,20.4),E(20.3,m,20.6)
    for A,B2 in ((p0,s0),(s0,q0)): pass
    for lo,hi,ml,mh in ((p0,s0,pm,sm),(s0,q0,sm,qm)): face([lo,ml,mh,hi],HW)
    for lo,hi,ml,mh in ((p1,s1,pm,sm),(s1,q1,sm,qm)): face([ml,lo,hi,mh],HW)
    face([E(21.6,a-e,12.6),E(21.6,a+e,12.6),E(17.8,a+e,20.4),E(17.8,a-e,20.4)],SLT); face([E(17.8,a-e,20.4),E(17.8,a+e,20.4),E(11.2,a+e,27),E(11.2,a-e,27)],SC2)
    face([p0,pm,E(19,m,12.9),E(19,a+e,12.9)],SC2); face([pm,p1,E(19,a+w-e,12.9),E(19,m,12.9)],SC2); rod(E(19.5,a,7.6),E(19.5,a,12.9),1.0,TC)
    face([q0,qm,E(5,m,28.6),E(5,a+e,28.6)],HW); face([qm,q1,E(5,a+w-e,28.6),E(5,m,28.6)],HW); face([E(11.2,a-e,27),E(11.2,a+e,27),E(5,a+e,28.6),E(5,a-e,28.6)],SC2)
ring(6.6,27.8,6.6,31.4,HW,36); ring(6.6,31.4,0,31.7,HW,36); ring(1.7,31.6,1.2,32.4,0x4a4a48,12); ring(.9,32.4,1.15,34.2,0x3d3e3e,10); ring(1.15,34.2,.2,35.2,0x3d3e3e,10)
for k in range(5): wall((444+k*1.0,4817.2-k*.0),(448+k*0,4817.2),0,0,HW) if 0 else None
prism([(439,4817),(454,4817),(454,4808),(439,4808)],4.6,5.4,HW)                                # porch
for x in (440,453): rod(W(x,4809,0),W(x,4809,4.6),.7,TC)
sa=math.atan2(sz,sx); done('Vidhan',[[441,4879,57,20.4,round(sa,3),71.6],[cx,cz,56,30,0,7.6],[cx,cz,30,56,0,7.6],[cx,cz,44,44,.785,7.6],[cx,cz,34,34,0,24],[cx,cz,13,13,0,31.5]])
for n in ('landmarks','landmarks-core'):
    f=f'{ROOT}/models/{n}.json'; L=json.load(open(f)); L.update(OUT); json.dump(L,open(f,'w'),separators=(',',':'))
