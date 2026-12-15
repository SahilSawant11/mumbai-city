# Mumbai 2090 vehicles, our own unbadged designs. blender -b --factory-startup -P vehicles_future.py -- out.glb preview.png
import os
HERE=os.path.dirname(os.path.abspath(__file__)); src=open(HERE+'/vehicles.py').read(); exec(src[:src.index("objs=[car('Car'")])
AQ=lin(0x7ff5ea); HOT=lin(0xffd9a0); GL=lin(0x16222d); SAF=lin(0xff9a3c)
def sq(t,n): c,s=math.cos(t),math.sin(t); return (math.copysign(abs(c)**(2/n),c),math.copysign(abs(s)**(2/n),s))
def pod(L,Wf,bot,belt,top,body,roof=None,glass=(-.9,.9),N=44,n=2.7,x0=0,y0=0,roofw=.34,pill=(),stripe=None,trim=True,nu=2.5,bar=.90):
    """smooth shell: Wf,bot,belt,top are curves over -1..1 (front is -1)"""
    M=12; ts=[-math.cos(pi*i/N) for i in range(N+1)]; V=[];F=[];K=[]
    for t in ts:
        w=max(.012,cr(Wf,t)); b,m,h=cr(bot,t),cr(belt,t),cr(top,t); h=max(h,m+.004); row=[]
        for j in range(M+1): a=-pi/2+pi/2*j/M; c,s=sq(a,n); row.append((c*w,m+s*(m-b)))
        for j in range(1,M+1): a=pi/2*j/M; c,s=sq(a,nu); row.append((c*w*(1-.0*j),m+s*(h-m)))
        row+= [(-x,z) for x,z in reversed(row[1:-1])]; V+=[(x0+x,y0+t*L/2,z) for x,z in row]
    R=len(row)
    for i in range(N):
        for j in range(R): F.append((i*R+j,i*R+(j+1)%R,(i+1)*R+(j+1)%R,(i+1)*R+j)); K.append((i,j if j<2*M else R-1-j))
    F+= [tuple(range(R)),tuple(N*R+j for j in range(R))]; idx={tuple(round(sum(V[v][c] for v in f)/len(f),4) for c in range(3)):q for q,f in enumerate(F)}
    def colr(p,nn):
        q=idx.get(tuple(round(c,4) for c in p),-1)
        if q<0 or q>=len(K): return body
        i,j=K[q]; t=(ts[i]+ts[i+1])/2
        if j<3: return TRIM
        if j==3 and trim and abs(t)<.93: return AQ
        if bar and j in(9,10) and abs(t)>bar: return LAMP if t<0 else TAIL
        if stripe and j==7: return stripe
        if j<M: return body
        if glass[0]<t<glass[1]:
            if any(abs(t-q)<.022 for q in pill): return body
            return (roof or body) if j>=2*M-roofw*M and t>glass[0]+.34 else GL
        return body
    return mesh(V,F,colr)
def ringm(c,r,tube,col,ax='z',n=28,m=8):
    V=[];F=[]
    for i in range(n):
        a=2*pi*i/n
        for j in range(m):
            b=2*pi*j/m; q=(r+math.cos(b)*tube[0]); z=math.sin(b)*tube[1]
            V.append((c[0]+math.cos(a)*q,c[1]+math.sin(a)*q,c[2]+z) if ax=='z' else (c[0]+z,c[1]+math.cos(a)*q,c[2]+math.sin(a)*q))
    for i in range(n):
        for j in range(m): F.append((i*m+j,i*m+(j+1)%m,((i+1)%n)*m+(j+1)%m,((i+1)%n)*m+j))
    return mesh(V,F,col)
def pads(W,L,y=.33,z=.20):
    for s in (1,-1):
        for e in (1,-1): pod(L*.27,[(-1,.03),(-.6,W*.16),(.6,W*.16),(1,.03)],[(-1,z),(0,z-.07),(1,z)],[(-1,z+.05),(1,z+.05)],[(-1,z+.08),(0,z+.15),(1,z+.08)],TRIM,glass=(2,2),N=12,x0=s*W*.33,y0=e*L*y); box((s*W*.33,e*L*y,z-.065),(W*.20,L*.19,.03),AQ,0)
def lights(L,W,z,zr,w=.36):
    for s in (1,-1): box((s*W*w*.62,-L/2+.16+.05,z),(W*.26,.10,.035),LAMP,.012); box((s*W*w*.62,L/2-.13,zr),(W*.28,.09,.035),TAIL,.012)
def hover(name,body,roof,L,W,H,nose=.62,cab=(-.62,.86),seats=1,stripe=None,sign=False,pill=(.12,),rw=.40):
    w=W/2; pod(L,[(-1,.02),(-.93,w*.60),(-.75,w*.88),(-.3,w),(.45,w),(.8,w*.90),(.95,w*.62),(1,.02)],[(-1,.46),(-.85,.30),(-.4,.25),(.6,.25),(.88,.34),(1,.52)],[(-1,.52),(-.7,nose+.02),(-.2,nose+.17),(.5,nose+.22),(.85,nose+.15),(1,.66)],
        [(-1,.54),(-.78,nose+.12),(cab[0],nose+.19),((cab[0]*.6+cab[1]*.4)-.22,H-.10),(.12,H),(.42,H-.03),(cab[1],nose+.30),(1,.69)],body,roof,glass=cab,pill=pill,stripe=stripe,roofw=rw)
    pads(W,L)
    for s in (1,-1): box((s*(w-.02),.15,nose-.02),(.05,L*.42,.022),CHROME,.008)
    if sign: box((0,-.05,H+.07),(.62,.16,.13),lin(0xffc23a),.05); box((0,-.135,H+.07),(.50,.01,.06),BLACK,0)
    return done(name)
def airtaxi():
    pod(5.0,[(-1,.02),(-.9,.42),(-.55,.80),(0,.88),(.4,.66),(.8,.26),(1,.02)],[(-1,.80),(-.7,.48),(0,.38),(.5,.62),(1,1.22)],[(-1,.86),(-.6,.86),(0,.98),(.5,1.18),(1,1.30)],[(-1,.90),(-.72,1.22),(-.2,1.86),(.2,1.84),(.6,1.52),(1,1.38)],BLACK,YEL,glass=(-.93,.34),pill=(-.08,),stripe=YEL,roofw=.42)
    for s in (1,-1):
        for y,x,r in ((-1.25,1.75,.62),(1.45,1.95,.74)):
            ringm((s*x,y,1.06),r,(.10,.17),YEL); ringm((s*x,y,.90),r-.02,(.05,.03),AQ); box((s*(x*.5+.12),y*.72,1.05),(x*.95,.30,.09),BLACK,.04)
            lathe_=[(s*x,y,1.0)]; box((s*x,y,1.02),(.2,.2,.18),TRIM,.07)
            for k in range(3): a=k*2*pi/3+.4; mesh([(s*x+math.cos(a)*.08-math.sin(a)*.07,y+math.sin(a)*.08+math.cos(a)*.07,1.08),(s*x+math.cos(a)*(r-.1)-math.sin(a)*.04,y+math.sin(a)*(r-.1)+math.cos(a)*.04,1.05),(s*x+math.cos(a)*(r-.1)+math.sin(a)*.07,y+math.sin(a)*(r-.1)-math.cos(a)*.07,1.01),(s*x+math.cos(a)*.08+math.sin(a)*.07,y+math.sin(a)*.08-math.cos(a)*.07,1.02)],[(0,1,2,3)],CHROME)
        prism([(1.75,1.2),(2.5,1.25),(2.75,1.95),(2.45,1.95)],.06,YEL,x=s*.30,bev=.02); box((s*.46,.1,.20),(.07,2.1,.06),TRIM,.03); box((s*.46,.1,.32),(.05,.10,.26),TRIM,0)
    box((0,-2.36,.86),(.50,.10,.04),LAMP,.01); box((0,2.46,1.30),(.18,.10,.06),TAIL,.01); box((0,-.1,1.93),(.6,.16,.14),lin(0xffc23a),.05); return done('SkyTaxi')
def bus():
    L,W=10.4,2.5; w=W/2
    pod(L,[(-1,.5),(-.985,w*.90),(-.95,w*.98),(0,w),(.96,w*.99),(.99,w*.9),(1,.6)],[(-1,.55),(-.95,.36),(0,.32),(.95,.36),(1,.5)],[(-1,1.15),(0,1.25),(1,1.2)],[(-1,1.5),(-.975,2.2),(-.93,2.42),(0,2.46),(.96,2.44),(1,2.0)],RED,RED,glass=(-.999,.96),n=6,nu=9,N=40,pill=(-.6,-.25,.1,.45,.8),stripe=CREAM,roofw=.5)
    pod(L*.97,[(-1,.5),(-.985,w*.88),(-.94,w*.97),(0,w*.99),(.95,w*.97),(1,.6)],[(-1,2.2),(1,2.2)],[(-1,2.82),(0,2.86),(1,2.84)],[(-1,3.1),(-.965,3.75),(-.9,4.05),(0,4.12),(.95,4.06),(1,3.5)],RED,CREAM,glass=(-.999,.95),n=5,nu=6,N=36,y0=.12,pill=(-.45,-.1,.25,.6),roofw=.45,trim=False,bar=0,stripe=CREAM)
    pads(W,L,.32,.24)
    for s in (1,-1): box((s*(w+.005),-.6,2.52),(.03,6.2,.20),lin(0xffc23a),.02)
    return done('Bus')
objs=[hover('Car',WH,WH,3.72,1.62,1.52,nose=.66,cab=(-.80,.80)),
      hover('Taxi',BLACK,YEL,3.95,1.60,1.56,nose=.66,cab=(-.78,.82),stripe=YEL,sign=True,rw=.62),
      hover('Sedan',WH,BLACK,4.35,1.70,1.40,nose=.60,cab=(-.60,.80)),
      hover('Suv',WH,WH,4.15,1.78,1.78,nose=.82,cab=(-.80,.92),pill=(.0,.5)),bus(),
      hover('Coupe',WH,BLACK,4.50,1.92,1.16,nose=.50,cab=(-.40,.80),pill=()),
      hover('Lux',WH,WH,5.15,1.90,1.44,nose=.64,cab=(-.60,.84),stripe=CHROME,pill=(.05,.4)),airtaxi()]
rest=src[src.index("far=[]"):src.index("cd=bpy.data.cameras.new")].replace("(.16,.14,.16,.14,.22,.14,.15)","(.16,.16,.16,.16,.16,.16,.16,.12)").replace("((-3.6,0),(-1.2,-.4),(1.2,-.2),(3.6,0),(7.6,4.5))","((-6,0),(-3.3,0),(-.6,0),(2.1,0),(9,4),(4.9,0),(7.7,0),(-.6,6))")
exec(rest)
cd=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cd); sc.collection.objects.link(co); sc.camera=co; cd.lens=38
for o in far: o.hide_render=True
for o in objs: o.rotation_euler[2]=-.5
co.location=(-3,-12,4.6); co.rotation_euler=(Ve((1.2,1.5,.9))-co.location).to_track_quat('-Z','Y').to_euler()
sc.render.resolution_x=1500; sc.render.resolution_y=700; sc.view_settings.view_transform='Standard'; sc.render.filepath=PRE; bpy.ops.render.render(write_still=True)
