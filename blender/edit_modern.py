import re
p='blender/hero.py';s=open(p).read()
def R(a,b,c=1):
    global s
    assert s.count(a)==c,(s.count(a),a[:100]);s=s.replace(a,b)
R("(0x18203e,0x2f4187,0xf58a1f,0x565064,0x9a5c3a,0x17121b,0xc9973f,0x6b3a26,0xe2d3b8)","(0x101014,0x1b1b20,0x1a1a1f,0x1d1d23,0xa9693f,0x15100f,0x8d9096,0x1a1819,0x101012)")
R("def finish(name,V,F,col,bones,sub=1,wr=0,m=None,power=7,thick=0,defo=None):\n","""SKIP=('Coat','Lining','Belt','Buckle','Collar','Btn','Pouch','Flap','Stud','Flask','Gaunt','Sleeve','Pad','Rim','Lens','Bridge','Strap','St','Fr','Tie','Knot','Ring','Wrap','Tail')
def finish(name,V,F,col,bones,sub=1,wr=0,m=None,power=7,thick=0,defo=None):
    if name.startswith(SKIP): return None
""")
R("LEATH,['hand'+s],n=14)","SKIN,['hand'+s],n=14)")
R("loft('Neck',","""# --- plain black tee, boxy cut, over belted trousers
TEE=lin(0x1b1b20); STEEL=lin(0x8d9096)
def teef(p,n):
    a=math.atan2(p.x,-p.y); k=ss(1.12,.93,p.z); o=n*(.010*k*math.sin(a*5+1.3+p.z*6)+.0035*k*math.sin(a*11+p.z*10))
    for x in (1,-1): o+=n*.0065*math.sin((p.z*1.1-abs(p.x)*1.5+.4*noise.noise(p*6))*58)*G(p.z-1.35,.07)*G(p.x-.15*x,.06)
    o+=n*.0055*math.sin((p.z+.5*p.x+.03*noise.noise(p*7))*78)*G(p.z-1.10,.09)+n*.0040*math.sin((p.z-.4*p.x)*95)*G(p.z-1.0,.05)
    return o
def ss(a,b,x): t=max(0,min(1,(x-a)/(b-a))); return t*t*(3-2*t)
loft('TeeBody',[((0,.004,.915),.165,.126),((0,.004,.93),.171,.131),((0,.003,1.0),.165,.126),((0,0,1.09),.160,.120),((0,-.002,1.18),.168,.123),((0,-.006,1.27),.186,.130),((0,-.004,1.34),.194,.126),((0,.002,1.40),.170,.104),((0,.004,1.445),.118,.082),((0,.004,1.474),.078,.070),((0,.002,1.482),.070,.063)],
     TEE,['hips','spine','chest'],n=44,capa=False,capb=False,power=5,sup=.95,sub=2,defo=teef,wr=.0015)
loft('TeeNeck',[((0,.003,1.470),.079,.071),((0,.002,1.484),.075,.068),((0,.002,1.490),.069,.062)],lin(0x141418),['chest'],n=28,capa=False,capb=False,thick=.004)
loft('Bltt',[((0,0,.945),.146,.110),((0,0,.975),.146,.110)],lin(0x101012),['hips'],n=30,sup=.94)
for s,x in (('L',1),('R',-1)):
    A,E,W=map(Ve,(J['arm'+s][0],J['arm'+s][1],J['fore'+s][1])); L=lambda a,b,t:a+(b-a)*t
    loft('Arm'+s,[(L(A,E,.1),.050,.053),(L(A,E,.35),.050,.055),(L(A,E,.62),.045,.050),(L(A,E,.92),.037,.041),(L(E,W,.08),.038,.042),(L(E,W,.30),.041,.044),(L(E,W,.62),.034,.037),(L(E,W,.95),.025,.030),(L(E,W,1.05),.024,.031)],SKIN,['arm'+s,'fore'+s,'hand'+s],n=20,sub=1,
        defo=lambda p,n:n*(.0035*G(p.z-1.30,.05)*(1 if n.y<0 else .6)+.003*G(p.z-1.09,.04)))
    loft('TeeArm'+s,[(A+Ve((-.050*x,0,.012)),.048,.054),(A+Ve((.0,0,.002)),.070,.075),(L(A,E,.25),.067,.072),(L(A,E,.55),.064,.069),(L(A,E,.66),.064,.069),(L(A,E,.67),.060,.065)],TEE,['chest','arm'+s],n=24,capb=False,sub=2,wr=.0015,defo=lambda p,n,x=x:n*(.006*math.sin((p.z+.5*x*p.x+.03*noise.noise(p*9))*90)*G(p.z-1.33,.06)))
    if s=='L': loft('Watch',[(L(E,W,.86),.030,.034),(L(E,W,.88),.032,.036),(L(E,W,.96),.031,.035),(L(E,W,.98),.028,.032)],lin(0x101012),['fore'+s],n=16)
loft('Neck',""")
# boots: laced, all black, slight sheen on the toe
R("if p.z<.028: return SOLE\n        if p.z>.325: return SAFF","if p.z<.028: return SOLE\n        if p.z>.325: return tuple(q*.8 for q in LEATH)")
# hair: short textured crop, longer on top, pushed forward and to one side
a=s.index("loft('Hair',");b=s.index("K=Ve((0,.098,1.822))")
s=s[:a]+"""loft('Crop',[((0,.040,1.668),.060,.058),((0,.034,1.70),.0765,.078),((0,.024,1.745),.0835,.0915),((0,.010,1.79),.081,.097),((0,.002,1.825),.064,.080),((0,.002,1.845),.036,.046),((0,.003,1.851),.01,.012)],capc,['head'],n=36,wr=.004)
for i in range(230):
    u=random.random(); a=random.uniform(-pi,pi); f=abs(a)/pi; z=1.735+.112*math.sqrt(u) if f<.75 else 1.70+.14*u
    z=min(1.846,max(z,1.792 if abs(a)<.85 else 1.725 if abs(a)<1.7 else 1.675)); t=ss(1.74,1.85,z); rr=1-.92*max(0,(z-1.79)/.06)**2 if z>1.79 else 1; rr=max(.08,rr)
    b=Ve((math.sin(a)*.083*rr,.008-math.cos(a)*.096*rr,z)); out=Ve((math.sin(a)*(1-t),-math.cos(a)*(1-t),.25+t)).normalized(); fw=Ve((.35,-1,.10)).normalized()
    l=(.020+.034*t)*random.uniform(.7,1.3); d=(out*.55+fw*(.35+.5*t)+Ve([random.uniform(-.35,.35) for _ in range(3)])).normalized()
    loft('Cl%d'%i,[(b-out*.006,.0085,.006),(b+out*.006+d*l*.35,.0095,.0055),(b+out*.004+d*l*.75+Ve((0,0,-.003)),.0062,.004),(b+d*l*1.1+Ve((0,0,-.010*t-.004)),.0007,.0007)],lambda p,n,g=random.uniform(.7,1.8):tuple(q*g*(1+1.1*max(0,n.z)) for q in HAIR),['head'],n=6,sub=0)
"""+s[b:]
open(p,'w').write(s)

p='blender/props.py';s=open(p).read()
R("    if hair in('short','bald'):","""    if hair=='cap':
        C1=lin(0x23252c); cloth([(T(Ve((0,.040,1.680))),.058,.054),(T(Ve((0,.034,1.715))),.075,.076),(T(Ve((0,.024,1.745))),.080,.086)],hc,16,2,strands)
        cloth([(T(Ve((0,.006,1.752))),.087,.103),(T(Ve((0,.004,1.79))),.085,.100),(T(Ve((0,.004,1.828))),.066,.078),(T(Ve((0,.004,1.848))),.030,.036),(T(Ve((0,.004,1.853))),.006,.006)],C1,20,2)
        V=[];F=[]
        for i in range(9):
            a=-.95+1.9*i/8
            for k,dz in ((1.0,0),(1.78-.42*abs(a)**2,-.012)): V.append(T(Ve((math.sin(a)*.086,.006-math.cos(a)*.102*k,1.762+dz-.012*abs(a)))))
        for i in range(8): F.append((2*i,2*i+2,2*i+3,2*i+1))
        mesh(V,F,C1); return
    if hair in('long','pony','bob'):
        HC=lin(0x1d1310); cloth([(T(Ve((0,.040,1.680))),.064,.060),(T(Ve((0,.032,1.715))),.083,.084),(T(Ve((0,.020,1.765))),.088,.096),(T(Ve((0,.008,1.812))),.077,.090),(T(Ve((0,.004,1.842))),.044,.052),(T(Ve((0,.004,1.852))),.010,.012)],hc,22,2,strands)
        if hair=='pony': cloth([(T(Ve((0,.100,1.780))),.020,.020),(T(Ve((0,.140,1.785))),.032,.028),(T(Ve((0,.168,1.72))),.034,.028),(T(Ve((0,.165,1.62))),.028,.024),(T(Ve((.01,.150,1.53))),.016,.014),(T(Ve((.012,.145,1.49))),.004,.004)],hc,10,3,strands)
        else:
            lo=1.40 if hair=='long' else 1.575
            cloth([(T(Ve((0,.052,1.74))),.084,.066),(T(Ve((0,.066,1.66))),.092,.056),(T(Ve((0,.080,(1.66+lo)/2))),.094,.048),(T(Ve((0,.086,lo+.04))),.086,.040),(T(Ve((0,.084,lo))),.060,.022)],hc,22,3,lambda p:.006*math.sin(p.x*150+p.z*22)+strands(p))
            for x in (1,-1): cloth([(T(Ve((.070*x,-.030,1.775))),.016,.030),(T(Ve((.087*x,-.018,1.70))),.013,.032),(T(Ve((.090*x,-.010,1.63))),.015,.030),(T(Ve((.088*x,-.012 if hair=='bob' else -.035,lo+.07))),.016,.026),(T(Ve((.080*x,-.01 if hair=='bob' else -.05,lo+.02))),.004,.006)],hc,8,3,strands)
        return
    if hair in('short','bald'):""")
R("objs=[man(),kurta(),saree(),office(),salwar(),worker(),","""SNK=lin(0xe4e2dc)
def tee(hem,loose=1.0,col=W,neckskin=None):
    cloth([((0,0,hem),.172*loose,.132*loose),((0,0,hem+.05),.170*loose,.131*loose),((0,0,1.05),.158*loose,.119*loose),((0,-.003,1.18),.163*loose,.118*loose),((0,-.004,1.27),.172,.121),((0,0,1.345),.168,.107),((0,.002,1.395),.120,.083),((0,.002,1.422),.066,.062)],col,24,3,add(wrk(1.02,.10,.0065,72),lambda p:.007*math.sin(math.atan2(p.x,-p.y)*6+p.z*9)*ss(1.05,hem,p.z)))
def phones(h=0,c=0x2a2c33):
    f=lambda x,y,z:Ve((x,y,1.463+(z-1.572)*.955+h)); c=lin(c)
    loft([(f(.094*math.cos(a),.002,1.742+.118*math.sin(a)),.005,.011) for a in [pi*q/10 for q in range(11)]],c,6)
    for x in (1,-1): loft([(f(.080*x,.002,1.712),.020,.026),(f(.092*x,.002,1.712),.025,.031),(f(.104*x,.002,1.712),.022,.028),(f(.107*x,.002,1.712),.012,.016)],c,10)
def phone(x=1):   # held at chest height in the lowered hand
    mesh([(.222*x,-.075,.775),(.244*x,-.075,.775),(.244*x,-.060,.90),(.222*x,-.060,.90)],[(0,1,2,3)],lin(0x15171c))
def man():    # student: oversized tee, slim jeans, backpack, headphones
    s=lin(0xa06a44); legs(lin(0x3c4c66),SNK,.92,.94); tee(.80,1.06); arms(s,W,1.16,1,.03); head(s,hair='short'); phones()
    BP=lin(0x25282e); cloth([((0,.165,.98),.100,.045),((0,.180,1.02),.122,.066),((0,.182,1.16),.125,.072),((0,.172,1.28),.112,.060),((0,.155,1.345),.060,.030)],BP,16,2,wrk(1.1,.1,.004,60)); cloth([((0,.238,1.0),.082,.020),((0,.250,1.04),.090,.026),((0,.246,1.13),.084,.022)],lin(0x3a3f48),12,2)
    for x in (1,-1): loft([((.085*x,.135,1.34),.020,.008),((.098*x,.02,1.412),.020,.007),((.104*x,-.090,1.34),.020,.007),((.118*x,-.108,1.20),.018,.007),((.145*x,-.02,1.05),.014,.007),((.10*x,.135,1.03),.014,.007)],lin(0x1b1d22),6)
    return done('Man')
def kurta():  # hoodie, black joggers, cap
    s=lin(0x8a5633); legs(lin(0x20222a),SNK,.92,1.02)
    cloth([((0,0,.84),.160,.122),((0,0,.87),.166,.127),((0,0,.90),.178,.138),((0,0,1.05),.172,.130),((0,-.004,1.24),.178,.126),((0,0,1.345),.172,.112),((0,.002,1.395),.126,.088),((0,.002,1.43),.074,.070)],lambda p,n:(W if p.z>.885 else W),24,3,add(wrk(1.0,.10,.009,66),wrk(1.2,.07,.004,80)))
    cloth([((0,.070,1.30),.085,.030),((0,.092,1.36),.108,.050),((0,.070,1.43),.104,.062),((0,.030,1.462),.084,.066),((0,.010,1.470),.066,.058)],W,18,2,wrk(1.38,.06,.005,70))
    cloth([((0,-.128,.95),.095,.012),((0,-.134,1.0),.088,.013),((0,-.128,1.08),.060,.010)],W,12,2)
    for x in (1,-1): loft([((.026*x,-.098,1.42),.0032,.0032),((.030*x,-.126,1.34),.0032,.0032),((.031*x,-.133,1.24),.0032,.0032)],SNK,5)
    arms(s,W,.90,1.02,.03); head(s,hair='cap',beard=.55); phone(); return done('Kurta')
def saree():  # cropped tee, wide-leg jeans, tote, long hair
    s=lin(0xb07a52); D=lin(0x6f87a6)
    for x in (1,-1):
        cloth([((.070*x,0,1.02),.070,.094),((.076*x,0,.90),.086,.100),((.084*x,-.002,.70),.088,.092),((.092*x,0,.45),.092,.092),((.098*x,.004,.20),.104,.104),((.100*x,.006,.045),.112,.114)],D,14,2,add(wrk(.5,.12,.006,70),lambda p:.008*math.sin(math.atan2(p.y,p.x)*5)*ss(.5,.05,p.z)))
        loft([((.096*x,-.06,.035),.044,.030),((.098*x,-.14,.030),.040,.024),((.098*x,-.180,.022),.020,.012)],SNK,9)
    loft([((0,0,.985),.140,.108),((0,0,1.03),.134,.104)],D,20)
    cloth([((0,0,1.00),.128,.098),((0,0,1.10),.130,.098)],s,18,1)
    cloth([((0,0,1.055),.142,.110),((0,-.004,1.12),.145,.112),((0,-.018,1.245),.158,.128),((0,-.006,1.335),.160,.103),((0,.002,1.395),.112,.078),((0,.002,1.42),.072,.064)],W,22,3,wrk(1.12,.05,.005,90))
    arms(s,W,1.18,.95,.015); head(s,-.015,'long',wide=.94); T=lin(0xe2d8c2); cloth([((-.235,.02,.66),.030,.130),((-.242,.02,.69),.040,.150),((-.238,.02,.90),.030,.150),((-.235,.02,.96),.022,.140)],T,14,2)
    for y in (.09,-.06): loft([((-.235,y,.95),.005,.010),((-.170,y*.8,1.28),.005,.011),((-.110,y*.2,1.432),.005,.012)],T,5)
    return done('Saree')
def salwar(): # open shirt over a top, black leggings, sling bag, bob
    s=lin(0x9a6543); legs(lin(0x1e2027),SNK,.94,.82)
    cloth([((0,0,.90),.142,.112),((0,0,1.03),.134,.104),((0,-.018,1.245),.150,.122),((0,-.006,1.335),.150,.096),((0,.002,1.39),.100,.072)],lin(0xe6e2da),20,2,wrk(1.05,.07,.004,90))
    V=[];F=[];nz,na=12,22
    for i in range(nz):
        z=.72+(1.40-.72)*i/(nz-1); k=ss(1.30,1.41,z); rx,ry=(.176-.024*ss(.9,1.05,z)+.022*ss(1.05,1.25,z))*(1-.34*k),(.140-.02*ss(.9,1.05,z)+.012*ss(1.05,1.25,z))*(1-.30*k)
        for j in range(na): a=.42+(2*pi-.84)*j/(na-1); r=1+.035*math.sin(a*6+z*8)*ss(1.1,.72,z); V.append((math.sin(a)*rx*r,-math.cos(a)*ry*r,z))
    for i in range(nz-1):
        for j in range(na-1): q=i*na+j; F.append((q,q+1,q+na+1,q+na))
    mesh(V,F,W); arms(s,W,1.02,.95,.02); head(s,-.02,'bob',wide=.94,glasses=True); B=lin(0x1f1b1c)
    cloth([((-.185,-.03,.90),.030,.07),((-.195,-.03,.92),.042,.085),((-.190,-.03,1.01),.036,.08)],B,12,2); loft([((-.185,-.08,1.0),.005,.008),((-.02,-.150,1.22),.005,.009),((.10,-.07,1.395),.006,.010),((.11,.04,1.39),.006,.010),((0,.135,1.2),.005,.009),((-.185,.03,1.0),.005,.008)],B,6)
    return done('Salwar')
def worker(): # evening jogger: sports tee, shorts, running shoes, ponytail, earbuds
    s=lin(0x93603d); legs(s,lin(0xff6a3c),.80,.80)
    for x in (1,-1): cloth([((.070*x,0,.97),.078,.096),((.080*x,0,.84),.088,.100),((.088*x,-.002,.66),.094,.102),((.089*x,-.002,.655),.088,.096)],lin(0x23252e),12,2,wrk(.75,.08,.006,80))
    for x in (1,-1): loft([((.089*x,.012,.10),.046,.052),((.089*x,.012,.16),.046,.052)],SNK,9)
    tee(.90,.94); arms(s,W,1.20,.97,.0); head(s,-.005,'pony',wide=.96)
    for x in (1,-1): loft([((.089*x,-.006,1.590),.006,.006),((.094*x,-.006,1.586),.007,.007)],(.85,.85,.86),6)
    return done('Worker')
objs=[man(),kurta(),saree(),office(),salwar(),worker(),""")
# office worker: keep, but lanyard-era look without the heavy belt-bag brown
R("arms(s,W,.90); head(s,glasses=True,wide=1.03)\n    B=lin(0x4a2c1c)","arms(s,W,1.06,1,.012); head(s,glasses=True,beard=.6)\n    B=lin(0x24262c)")
R("s=lin(0x7c4a2e); legs(lin(0x4b4740),lin(0x17120f),.96)","s=lin(0x94603c); legs(lin(0x2c3040),SNK0,.96,.92)")
R("def office():","SNK0=lin(0xdad6cc)\ndef office():")
R("y0+(0)","y0+(0)",0) if False else None
open(p,'w').write(s)
