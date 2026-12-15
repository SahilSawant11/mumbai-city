p='blender/hero.py';s=open(p).read()
def R(a,b,c=1):
    global s
    assert s.count(a)==c,(s.count(a),a[:100]);s=s.replace(a,b)
def cut(a,b,new):
    global s
    i=s.index(a);j=s.index(b,i);s=s[:i]+new+s[j:]
R("SC={'sc%d'%i:((0.05,.115+.03*i,1.45-.17*i),(0.05,.115+.03*(i+1),1.45-.17*(i+1))) for i in range(4)}","SC={'sc%d'%i:((0.135,.115+.03*i,1.45-.17*i),(0.135,.115+.03*(i+1),1.45-.17*(i+1))) for i in range(4)}")
R("m=None,power=7,thick=0):","m=None,power=7,thick=0,defo=None):")
R("    me.update()\n    at=me","""    if defo:
        me.update(); N=[v.normal.copy() for v in me.vertices]
        for v,n in zip(me.vertices,N): v.co=v.co+defo(v.co.copy(),n)
    me.update()
    at=me""")
R("br=1+.16*noise.noise(Ve((p.x*14,p.y*14,p.z*45)))+.12*noise.noise(p*55)","br=1+.07*noise.noise(Ve((p.x*14,p.y*14,p.z*45)))+.05*noise.noise(p*55)")
# coat: standing collar, pleated split skirt, teal lining, cloth folds
cut("def coatc(p,n):","loft('Neck'","""TEAL=lin(0x1f7a78); CREAM=lin(0xeadfc6)
def G(x,s): return math.exp(-(x/s)**2)
def coatfold(p,n):
    a=math.atan2(p.x,-p.y); k=max(0,min(1,(1.03-p.z)/.34)); o=n*(.020*k*k*math.cos(a*8+1.1*math.sin(p.z*7))+.004*k*math.sin(a*19+p.z*13))
    for x in (1,-1): o+=n*.0055*math.sin((p.z*1.2-abs(p.x)*1.6+.4*noise.noise(p*6))*62)*G(p.z-1.36,.07)*G(p.x-.15*x,.06)
    o+=n*.0045*math.sin((p.z+.35*abs(p.x)+.02*noise.noise(p*9))*150)*G(p.z-1.125,.045)
    if p.y<0: o+=n*(-.030*k*k*G(p.x-.03,.018))
    o+=n*(-.026*k*k*G(p.x,.018) if p.y>0 else 0)
    return o
def coatc(p,n):
    if p.z<.712: return SAFF
    if n.y<-.2 and abs(p.x-.045-.10*max(0,p.z-1.2))<.010: return SAFF
    return tuple(a*.80+b*.20 for a,b in zip(COAT,INK)) if p.z<1.03 else COAT
loft('Coat',[((0,.014,.66),.232,.190),((0,.012,.70),.226,.186),((0,.008,.79),.203,.166),((0,.004,.88),.182,.145),((0,0,.96),.164,.126),((0,0,1.03),.146,.108),((0,0,1.09),.140,.102),((0,0,1.18),.156,.112),((0,-.006,1.27),.180,.124),((0,-.004,1.33),.190,.124),((0,0,1.385),.188,.114),((0,.004,1.435),.168,.097),((0,.006,1.472),.112,.078),((0,.004,1.50),.074,.068)],
     coatc,['hips','spine','chest','thighL','thighR'],n=44,capa=False,power=5,sup=.94,sub=2,defo=coatfold,wr=.002)
loft('Lining',[((0,.014,.668),.222,.180),((0,.008,.79),.194,.157),((0,.004,.90),.170,.134),((0,0,.98),.15,.11)],TEAL,['hips','spine','thighL','thighR'],n=44,capa=False,capb=False,power=5,sup=.94,sub=1,defo=coatfold)
loft('Belt',[((0,0,1.032),.150,.112),((0,0,1.036),.157,.119),((0,0,1.082),.155,.117),((0,0,1.087),.147,.109)],LEATH,['hips','spine'],n=36,sup=.94,capa=False,capb=False)
loft('Buckle',[((0,-.112,1.06),.030,.022),((0,-.126,1.06),.029,.021)],BRASS,['hips','spine'],n=12,sub=1)
loft('Collar',[((0,.004,1.478),.078,.074),((0,.002,1.50),.074,.072),((0,0,1.535),.070,.070),((0,0,1.54),.064,.064)],COAT,['chest','head'],n=24,capa=False,capb=False,thick=.006)
for k in range(5):
    z=1.135+k*.062; x=.066+.10*max(0,z-1.2); y=-.108-.020*G(z-1.28,.08); loft('Btn%d'%k,[((x,y+.008,z),.011,.011),((x,y-.004,z),.011,.011),((x,y-.009,z),.006,.006)],BRASS,['spine','chest'],n=10,sub=1)
def rbox(name,c,h,col,bones,rz=0):
    V=[];F=[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)]
    for z in (-1,1):
        for x,y in ((-1,-1),(1,-1),(1,1),(-1,1)):
            q=Ve((x*h[0],y*h[1],0)); q=Ve((q.x*math.cos(rz)-q.y*math.sin(rz),q.x*math.sin(rz)+q.y*math.cos(rz),z*h[2])); V.append(Ve(c)+q)
    return finish(name,V,F,col,bones,sub=2)
for x,w in ((.155,.052),(-.155,.052)):
    rbox('Pouch%g'%x,(x,.035,1.015),(.034,.062,.062),LEATH,['hips'],0); rbox('Flap%g'%x,(x*1.04,.035,1.052),(.037,.066,.034),tuple(q*.72 for q in LEATH),['hips'],0)
    loft('Stud%g'%x,[((x*1.20,.035,1.035),.004,.009),((x*1.27,.035,1.035),.004,.008)],BRASS,['hips'],n=8)
loft('Flask',[((.06,.128,.985),.020,.020),((.06,.131,.99),.030,.026),((.06,.131,1.05),.030,.026),((.06,.130,1.062),.014,.014),((.06,.130,1.078),.014,.014)],BRASS,['hips'],n=14)
""")
# trousers and sleeves bunch at the joints
R("((.11*x,.014,.27),.07,.074)],\n        TROU,['hips','thigh'+s,'shin'+s],n=20,wr=.007)","((.11*x,.014,.27),.07,.074)],\n        TROU,['hips','thigh'+s,'shin'+s],n=24,wr=.003,sub=2,defo=lambda p,n:n*(.0075*math.sin((p.z+.25*p.y+.03*noise.noise(p*8))*118)*(G(p.z-.49,.07)*(1 if n.y>-.3 else .5)+G(p.z-.36,.05)+.5*G(p.z-.66,.06))))")
R("COAT,['chest','arm'+s,'fore'+s],n=18,wr=.007)","COAT,['chest','arm'+s,'fore'+s],n=22,wr=.002,sub=2,defo=lambda p,n:n*(.0062*math.sin((p.z+.5*p.y+.03*noise.noise(p*9))*135)*(G(p.z-1.165,.06)+.55*G(p.z-1.34,.05))))")
# short quilted shoulder yokes in coat cloth with a brass edge
R("lambda p,n:(BRASS if p.z<1.425 else INK),['arm'+s,'chest']","lambda p,n:(SAFF if p.z<1.421 else TEAL),['arm'+s,'chest']")
# ---------- head
cut("def headc(p,n):","def band(","""HP=[(1.572,-.045,.020,.022),(1.585,-.042,.042,.044),(1.600,-.036,.056,.063),(1.62,-.028,.0645,.075),(1.645,-.021,.0705,.084),(1.685,-.014,.0765,.0925),(1.735,-.008,.0795,.0965),(1.785,-.002,.074,.09),(1.82,.004,.05,.062),(1.834,.006,.018,.022)]
def prof(z):
    for (z0,*a),(z1,*b) in zip(HP,HP[1:]):
        if z<=z1: t=max(0,(z-z0)/(z1-z0)); t2=t*t*(3-2*t)*.5+t*.5; return [u+(v-u)*t2 for u,v in zip(a,b)]
    return HP[-1][1:]
def ss(a,b,x): t=max(0,min(1,(x-a)/(b-a))); return t*t*(3-2*t)
EZ,EA=1.713,.40
def fd(a,z):
    b=abs(a); d=0
    d-=.0105*G(b-EA,.21)*G(z-EZ,.0135); d+=.0055*G(z-1.734,.0085)*G(b-.36,.34)
    nz=ss(1.742,1.684,z)*ss(1.667,1.677,z); d+=(.0045+.0235*nz)*G(a,.075+.055*nz)*ss(1.75,1.735,z)*ss(1.664,1.672,z)
    d+=.0085*G(b-.165,.055)*G(z-1.679,.0065)
    d+=.0060*G(a,.22)*G(z-1.6535,.0042)+.0075*G(a,.19)*G(z-1.6425,.0052)-.0052*G(a,.27)*G(z-1.6485,.0022)
    d+=.0085*G(a,.26)*G(z-1.602,.013)-.0045*G(a,.24)*G(z-1.629,.006)+.0050*G(b-.66,.24)*G(z-1.692,.018)-.0045*G(b-.78,.22)*G(z-1.645,.02)+.004*G(b-1.15,.25)*G(z-1.612,.016)
    return d
def fp(a,z):
    cy,rx,ry=prof(z); d=fd(a,z); return Ve((math.sin(a)*(rx+d),cy-math.cos(a)*(ry+d),z))
V=[];F=[];NA,NZ=84,74
for i in range(NZ+1):
    z=1.573+(1.833-1.573)*i/NZ
    for j in range(NA):
        u=2*j/NA-1; V.append(fp(pi*(.45*u+.55*u**3),z))
for i in range(NZ):
    for j in range(NA): q=i*NA; F.append((q+j,q+(j+1)%NA,q+NA+(j+1)%NA,q+NA+j))
F.append(tuple(range(NA))); F.append(tuple(NZ*NA+j for j in range(NA)))
LIP=lin(0x8a4038)
def headc(p,n):
    cy,_,_=prof(p.z); a=math.atan2(p.x,-(p.y-cy)); b=abs(a); c=Ve(SKIN)
    lp=G(a,.235)**.6*(G(p.z-1.6535,.0048)+G(p.z-1.6425,.006)) if p.y<-.06 else 0; c=c.lerp(Ve(LIP),min(1,lp*1.1))
    if p.y<-.06: c=c*(1-.55*G(a,.25)*G(p.z-1.6485,.0018)); c=c.lerp(Ve(lin(0x9c4a34)),.35*G(b-.62,.2)*G(p.z-1.688,.016)+.3*G(a,.14)*G(p.z-1.682,.010))
    c=c*(1-.34*G(b-EA,.24)*G(p.z-EZ,.015)); c=c*(1-.22*ss(1.668,1.61,p.z)*ss(1.9,1.2,b)*(1-min(1,lp)))
    if b>1.15 and p.z>1.66 and p.z<1.76: c=c.lerp(Ve(HAIR),.75*ss(1.15,1.5,b))
    return tuple(c)
finish('Head',V,F,headc,['head'],sub=0)
for x in (1,-1):
    c=fp(EA*x,EZ)+Ve((-.002*x,.0085,0)); r=.0128
    def eyec(p,n,c=c,x=x):
        g=c+Ve((.0005*x,-r,-.0006)); d=math.hypot(p.x-g.x,p.z-g.z); return (.004,.003,.003) if d<.0028 else lin(0x5a3218) if d<.0060 else lin(0x1c120e) if d<.0067 else lin(0xe9e2d8)
    V=[];F=[];m,k=26,18
    for i in range(k+1):
        t=pi*i/k
        for j in range(m): u=2*pi*j/m; V.append(c+Ve((math.sin(t)*math.cos(u)*r,-math.cos(t)*r,math.sin(t)*math.sin(u)*r)))
    for i in range(k):
        for j in range(m): F.append((i*m+j,i*m+(j+1)%m,(i+1)*m+(j+1)%m,(i+1)*m+j))
    finish('Eye%d'%x,V,F,eyec,['head'],sub=0)
    g=c+Ve((.004,-r-.0002,.0034)); loft('Glint%d'%x,[(g,.0012,.0012),(g-Ve((0,.0006,0)),.0008,.0008)],(1,1,1),['head'],n=6,sub=0)
    up=[];lo=[]
    for i in range(9):
        t=-1+2*i/8; q=c+Ve((t*.0168,-math.sqrt(max(0,.0150**2-(t*.0118)**2)),0)); up.append((q+Ve((0,0,.0068*(1-t*t)+.0012*t*x)),.0017+.0016*(1-t*t),.0030)); lo.append((q+Ve((0,.0008,-.0066*(1-t*t)+.0012*t*x)),.0012+.0010*(1-t*t),.0018))
    loft('LidU%d'%x,up,SKIN,['head'],n=8); loft('LidL%d'%x,lo,tuple(q*.9 for q in SKIN),['head'],n=8)
    loft('Lash%d'%x,[(a+Ve((0,-.0022,-.0016)),.0009,.0011) for a,_,_ in up],(.008,.005,.005),['head'],n=6,sub=0)
    B=[fp(x*(.15+.56*i/7),1.7365+.0075*math.sin(min(1,i/4.6)*pi/2)-.0050*max(0,i/7-.6)*2.5)+Ve((0,-.0012,0)) for i in range(8)]
    loft('Brow%d'%x,[(b,.0034*(1-.75*(i/7)**2)+.0006,.0026) for i,b in enumerate(B)],HAIR,['head'],n=8,wr=.0006)
    loft('Ear%d'%x,[((.0755*x,-.004,1.668),.005,.010),((.083*x,.000,1.685),.009,.015),((.088*x,.006,1.712),.009,.021),((.084*x,.008,1.735),.007,.016),((.079*x,.006,1.742),.003,.008)],lambda p,n:tuple(q*(.6 if abs(n.x)>.8 and 1.685<p.z<1.728 and p.y<.01 else 1) for q in SKIN),['head'],n=14)
    loft('Ring%d'%x,[((.087*x,-.004,1.672),.0035,.0035),((.0885*x,-.004,1.666),.0045,.0045),((.087*x,-.004,1.660),.003,.003)],BRASS,['head'],n=8)
""")
# goggles on the forehead, hair swept back into a knot
cut("band('Visor'","# --- scarf","""def gogg(a,z,r=1.0): cy,rx,ry=prof(z); return Ve((math.sin(a)*(rx+.011)*r,cy-math.cos(a)*(ry+.012)*r,z))
import random; random.seed(4)
for x in (1,-1):
    c=gogg(.40*x,1.772); d=(c-Ve((0,.0,1.755))).normalized(); X=d.cross(Ve((0,0,1))).normalized(); Y=X.cross(d)
    for nm,prf,cl,mt in (('Rim',[(.026,-.012),(.0285,.002),(.0285,.010),(.0235,.012),(.0225,.006)],BRASS,None),('Pad',[(.024,-.018),(.0275,-.012),(.026,-.004)],LEATH,None),('Lens',[(.0228,.007),(.016,.0098),(.007,.0112),(.0005,.0115)],SAFF,glow)):
        V=[];F=[];m=24
        for r,h in prf:
            for j in range(m): a=2*pi*j/m; V.append(c+X*math.cos(a)*r*1.12+Y*math.sin(a)*r*.92+d*h)
        for i in range(len(prf)-1):
            for j in range(m): F.append((i*m+j,i*m+(j+1)%m,(i+1)*m+(j+1)%m,(i+1)*m+j))
        finish(nm+str(x),V,F,cl,['head'],m=mt,sub=1)
a0=gogg(-.1,1.772,1.03);a1=gogg(.1,1.772,1.03); loft('Bridge',[(a0,.004,.005),((a0+a1)/2+Ve((0,-.002,0)),.004,.005),(a1,.004,.005)],BRASS,['head'],n=8)
band('Strap',1.752,1.780,1.13,LEATH,.62,2*pi-.62)
def hairp(a,t,h): # t 0 hairline .. 1 knot
    b=abs(a); return None
def capc(p,n): return tuple(q*(1+.9*max(0,n.z)) for q in HAIR)
loft('Hair',[((0,.034,1.672),.068,.068),((0,.030,1.70),.0775,.080),((0,.022,1.745),.083,.092),((0,.010,1.79),.079,.096),((0,.004,1.822),.060,.074),((0,.006,1.842),.032,.04),((0,.008,1.847),.01,.012)],capc,['head'],n=30,wr=.003)
K=Ve((0,.098,1.822))
for i in range(120):
    a=-2.35+4.7*i/119+random.uniform(-.03,.03); z=(1.800 if abs(a)<1.0 else 1.800-.075*ss(1.0,1.75,abs(a)))+random.uniform(-.006,.010); z=max(1.70,z-.05*ss(1.9,2.35,abs(a)))
    cy,rx,ry=prof(min(z,1.80)); s0=Ve((math.sin(a)*(rx+.004),cy-math.cos(a)*(ry+.003),z)); e=K+Ve((math.sin(a)*.016,-.012,random.uniform(-.012,.012)))
    P=[];lift=random.uniform(.004,.013)
    for k in range(6):
        t=k/5; q=s0.lerp(e,t); c=Ve((0,.010,1.745)); v=q-c; R0=.101+.006*math.sin(t*pi)+lift*math.sin(t*pi); v=v.normalized()*(R0*(1-t*.0)) if 0<t<1 else v; P.append((c+v,(.0062*math.sin(pi*(.18+.75*t))+.0012),.0045))
    loft('St%d'%i,P,lambda p,n,g=random.uniform(.7,1.7):tuple(q*g*(1+.8*max(0,n.z)) for q in HAIR),['head'],n=6,sub=0)
for i in range(16):
    a=random.uniform(-.9,.9); cy,rx,ry=prof(1.80); b=Ve((math.sin(a)*(rx+.004),cy-math.cos(a)*(ry+.004),1.803)); l=random.uniform(.018,.040)
    loft('Fr%d'%i,[(b+Ve((0,.012,.012)),.005,.004),(b+Ve((math.sin(a)*.012,-.014,.014)),.0055,.004),(b+Ve((math.sin(a)*.024+.006,-.020,.014-l*.6)),.0035,.003),(b+Ve((math.sin(a)*.030+.010,-.017,.012-l)),.0007,.0007)],capc,['head'],n=6,sub=1)
loft('Tie',[(K+Ve((0,-.004,-.001)),.020,.020),(K+Ve((0,.005,.002)),.022,.022),(K+Ve((0,.012,.004)),.019,.019)],SAFF,['head'],n=14)
loft('Knot',[(K+Ve((0,.008,.002)),.014,.014),(K+Ve((0,.020,.008)),.031,.030),(K+Ve((0,.040,.014)),.036,.034),(K+Ve((0,.058,.016)),.026,.025),(K+Ve((0,.066,.016)),.006,.006)],capc,['head'],n=18,wr=.006)
""")
# scarf: gathered folds, over the left shoulder so the kite shows
R("t=.034+.008*math.sin(3*a+1)","t=.031+.007*math.sin(3*a+1)+.0045*math.sin(5*b+2*a)")
R("V.append((math.sin(a)*rr*1.08,-math.cos(a)*rr-.002,1.512+","V.append((math.sin(a)*rr*1.12,-math.cos(a)*rr-.002,1.503+")
R("K,M=30,12","K,M=40,18"); R("SAFF,['chest'],wr=.012)","SAFF,['chest'],wr=.005)")
R("(((.05,.68),(-.01,.52)))","(((.145,.68),(.10,.52)))")
R(".012*math.sin(u*9+t*5),1.49-l*t))",".016*math.sin(u*13+t*4)*min(1,t*4),1.49-l*t))"); R("for j in range(6): u=j/5-.5; V","for j in range(12): u=j/11-.5; V")
R("for j in range(5): a=i*6+j; F.append((a,a+1,a+7,a+6))","for j in range(11): a=i*12+j; F.append((a,a+1,a+13,a+12))")
# preview: face and back close-ups too
R("('Swing',9,2.2))):","('Swing',9,2.2),('Idle',1,.35),('Idle',1,pi-.35))):")
R("    sc.frame_set(f); co.location","    cd.ortho_scale=2.15 if i<4 else .62; zz=1.15 if i<4 else (1.80 if i==4 else 1.58)\n    sc.frame_set(f); co.location"); R("-math.cos(a)*5,1.15)","-math.cos(a)*5,zz)")
open(p,'w').write(s)
