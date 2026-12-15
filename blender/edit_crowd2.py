p='blender/props.py';s=open(p).read()
def R(a,b,c=1):
    global s
    assert s.count(a)==c,(s.count(a),a[:100]);s=s.replace(a,b)
R("cloth([((a*x*w,b,c),q,q*1.08) for (a,b,c),q in zip(P,r)],skin,9,1)","cloth([((a*x*w,b,c),q*.93,q) for (a,b,c),q in zip(P,r) if c<cut+.09],skin,9,1)")
R("cloth([((0,0,.80),.160,.122),((0,0,.86),.158,.120),((0,0,1.0),.150,.112)","cloth([((0,0,.80),.176,.134),((0,0,.86),.172,.131),((0,0,1.0),.156,.117)")
R("bpy.ops.object.select_all(action='SELECT')\nbpy.ops.export_scene","""def light(o,r):
    bpy.ops.object.select_all(action='DESELECT'); q=o.copy(); q.data=o.data.copy(); q.name=o.name+'Far'; sc.collection.objects.link(q); q.select_set(True); bpy.context.view_layer.objects.active=q
    k=q.modifiers.new('d','DECIMATE'); k.ratio=r; bpy.ops.object.modifier_apply(modifier='d'); print(q.name,len(q.data.polygons)); return q
far=[light(o,.20) for o in objs[:6]]
bpy.ops.object.select_all(action='SELECT')
bpy.ops.export_scene""")
R("for o,(x,y) in zip(objs,","for i,q in enumerate(far): q.location=(-1.75+.7*i,-3.2,1.0)\nfor o,(x,y) in zip(objs,")
open(p,'w').write(s)
p='blender/street.py';s=open(p).read()
i=s.index("def shopframe():");j=s.index("def cart():")
s=s[:i]+'''GLASS=lin(0x24343c); STONE=lin(0x8d8078); PAPER=lin(0xf0e6cf)
def rnd(a,b): return random.uniform(a,b)
def vary(c,k=.25): q=rnd(1-k,1+k); return tuple(min(.92,x*q) for x in c)
def shopframe(col=CREAM,trim=WOOD):
    for x in (-1.76,1.76):
        box(x,-.30,1.5,.17,.60,3.0,col); box(x,-.31,.16,.21,.66,.32,trim); box(x,-.31,2.92,.21,.66,.10,trim); box(x,-.612,1.5,.09,.02,2.2,trim)
    box(0,-.30,3.06,3.70,.62,.14,col); box(0,-.36,.09,3.5,.78,.18,STONE); box(0,-.70,.05,2.2,.30,.10,STONE)
    box(0,-.60,3.46,3.62,.10,.72,DARK); box(0,-.645,3.46,3.70,.05,.78,trim); box(0,-.655,3.46,3.56,.06,.68,DARK)
    for x in (-1.2,0,1.2): tube([(x,-.64,3.86),(x,-.80,3.98),(x,-.98,3.94)],.012,DARK,5); ball(x,-1.0,3.90,.045,GLOW,6)
def lampsN(y=-.42):
    for x in (-.95,.95): tube([(x,y,2.98),(x,y,2.70)],.007,DARK,4); loft([((x,y,2.72),.02,.02),((x,y,2.66),.10,.10),((x,y,2.64),.10,.10)],lin(0x2d5a50),9); ball(x,y,2.625,.05,GLOW,7)
def keeper(x,y,z0,skin,shirt,hair=(.012,.008,.010)):
    loft([((x,y,z0),.16,.11),((x,y,z0+.22),.165,.115),((x,y,z0+.36),.17,.10),((x,y,z0+.42),.10,.075),((x,y,z0+.44),.05,.05)],shirt,12)
    loft([((x,y,z0+.43),.045,.046),((x,y-.004,z0+.51),.045,.047)],skin,8); loft([((x,y-.03,z0+.50),.035,.04),((x,y-.018,z0+.54),.062,.074),((x,y-.01,z0+.60),.074,.088),((x,y-.004,z0+.67),.072,.086),((x,y,z0+.72),.035,.045)],skin,12)
    loft([((x,y+.030,z0+.57),.060,.055),((x,y+.018,z0+.64),.079,.084),((x,y+.002,z0+.70),.074,.090),((x,y+.002,z0+.735),.030,.040)],hair,12)
    for q in (1,-1): ball(x+.028*q,y-.088,z0+.615,.011,(.01,.008,.008),6); loft([(Ve((x+.16*q,y,z0+.36)),.045,.05),(Ve((x+.205*q,y-.04,z0+.20)),.042,.045),(Ve((x+.18*q,y-.20,z0+.10)),.034,.034)],shirt,8); loft([(Ve((x+.18*q,y-.19,z0+.10)),.028,.028),(Ve((x+.12*q,y-.30,z0+.09)),.024,.024)],skin,7)
    loft([((x-.03,y-.098,z0+.573),.006,.005),((x,y-.104,z0+.578),.008,.007),((x+.03,y-.098,z0+.573),.006,.005)],hair,5)
def jar(x,y,z,c,r=.065,h=.17): loft([((x,y,z),r*.92,r*.92),((x,y,z+.01),r,r),((x,y,z+h*.8),r,r),((x,y,z+h*.88),r*.75,r*.75)],c,9); loft([((x,y,z+h*.87),r*.82,r*.82),((x,y,z+h),r*.82,r*.82)],lin(0xb8322e),9)
def tins(x0,x1,y,z,h,P,dep=.16):
    x=x0
    while x<x1-.06: w=min(rnd(.07,.17),x1-x); k=h*rnd(.6,1); c=vary(random.choice(P)); box(x+w/2,y,z+k/2,w*.92,dep,k,c); box(x+w/2,y-dep/2-.003,z+k*.55,w*.66,.006,k*.34,PAPER); x+=w
def shop():      # general store: shelves, jars, sachet strips, grain sacks
    random.seed(5); shopframe(lin(0xd8cba8),lin(0x3d6a5c)); box(0,-.03,1.6,3.36,.04,2.8,lin(0xe0a860)); P=FR+[CREAM,lin(0x3f78a8),lin(0x4c9a8a),lin(0x8a4a7e)]
    for z in (1.18,1.55,1.92,2.29): box(0,-.13,z,3.34,.22,.035,WOOD); tins(-1.6,1.6,-.15,z+.02,.30,P)
    for x in (-.85,0,.85): box(x,-.13,1.75,.035,.22,1.2,WOOD)
    box(.30,-.55,.60,2.5,.40,.84,lin(0x6f4a30)); box(.30,-.76,.60,2.3,.02,.62,lin(0x8a6040)); box(.30,-.57,1.04,2.62,.48,.05,CREAM)
    for i in range(8): jar(-.72+i*.17,-.66,1.065,vary(random.choice(FR)))
    keeper(.95,-.36,1.02,lin(0x7c4a2e),lin(0x4f7fa8))
    box(1.32,-.60,1.17,.22,.18,.20,lin(0x9aa39a))
    for i in range(11):
        x=-1.5+i*.185; c=vary(random.choice(P)); 
        if abs(x-.95)>.25:
            for k in range(6): box(x,-.60,2.86-k*.105,.085,.010,.095,c if k%2 else lerp2(c))
    for x,c in ((-1.45,0xe6cf9a),(-1.05,0xb8612f)):
        loft([((x,-.66,.18),.17,.15),((x,-.66,.30),.20,.18),((x,-.66,.50),.18,.165),((x,-.66,.56),.20,.18),((x,-.66,.55),.16,.15)],lin(0xb79a6a),11); loft([((x,-.66,.52),.165,.15),((x,-.66,.60),.09,.08),((x,-.66,.64),.02,.02)],lin(c),10)
    lampsN(); awning(3.7,-.66,3.08,-1.65,2.66); return done('Shop')
def lerp2(c): return tuple(x*.55+.4 for x in c)
def shopcloth(): # saree and fabric shop
    random.seed(9); shopframe(lin(0xc9a2a0),lin(0x6a2438)); box(0,-.03,1.6,3.36,.04,2.8,lin(0xf0c48a)); P=[lin(c) for c in (0xb8243c,0xe0772c,0xe9b83a,0x2f7d55,0x245f94,0x7a3a86,0xd84f86,0x1f8f8a,0xf0e2c8)]
    for z in (1.0,1.42,1.84,2.26):
        box(0,-.14,z,3.34,.24,.03,lin(0x5a3524)); x=-1.62
        while x<1.5:
            y=z+.02
            for k in range(random.choice((5,6,7))): c=vary(random.choice(P),.15); box(x+.13,-.17,y+.024,.235,.22,.042,c); box(x+.13,-.282,y+.024,.235,.006,.012,lin(0xe6bf5a)); y+=.047
            x+=.272
    for i in range(7):  # draped lengths at the front
        x=-1.5+i*.155 if i<4 else .95+(i-4)*.2; c=random.choice(P); V=[];F=[];n=9
        for r in range(8):
            for q in range(n): u=q/(n-1)-.5; V.append((x+u*.15*(1+.25*r/7),-.60-.03*math.sin(u*14)-.02*r/7,2.88-r*.20))
        for r in range(7):
            for q in range(n-1): a=r*n+q; F.append((a,a+1,a+n+1,a+n))
        mesh(V,F,lambda p,nn,c=c:(lin(0xe6bf5a) if p.z<1.60 else c))
    for x,c in ((-.62,P[0]),(.48,P[7])):  # dress stands
        loft([((x,-.48,.18),.16,.16),((x,-.48,.21),.15,.15),((x,-.48,.23),.02,.02),((x,-.48,.80),.02,.02)],DARK,10)
        loft([((x,-.48,.32),.22,.18),((x,-.48,.55),.18,.15),((x,-.48,.95),.145,.115),((x,-.48,1.08),.112,.09),((x,-.49,1.24),.14,.112),((x,-.48,1.36),.135,.08),((x,-.48,1.42),.05,.045),((x,-.48,1.50),.042,.042),((x,-.48,1.52),.01,.01)],lambda p,n,c=c:(lin(0xe6bf5a) if p.z<.38 or abs((p.z-1.1)-p.x*1.4+x*1.4)<.02 else lin(0xd9b48c) if p.z>1.38 else c),14)
    box(-.05,-.50,.36,.70,.42,.36,lin(0x5a3524)); box(-.05,-.50,.56,.76,.46,.05,PAPER)
    for k,c in enumerate((2,4,6)): box(-.05+.02*k,-.50,.61+.05*k,.40,.26,.045,P[c])
    keeper(-.05,-.22,1.02,lin(0x9a6040),lin(0xe9e2d0)); lampsN(); awning(3.7,-.66,3.08,-1.65,2.66); return done('ShopCloth')
def shopfruit(): # fruit and juice stall with stepped crates
    random.seed(12); shopframe(lin(0xa9c4a0),lin(0xb5552c)); box(0,-.03,1.6,3.36,.04,2.8,lin(0xe8b060)); FC=[lin(c) for c in (0xf08a1e,0xc8242a,0xf2c62e,0x79a83a,0xe9a23a,0x6a2a5a)]
    for r in range(3):
        y,z=-.86+r*.20,.34+r*.22
        for k in range(5):
            x=-1.28+k*.64; c=FC[(k+r*2)%6]; box(x,y+.02,z-.02,.60,.24,.03,WOOD); box(x,y-.10,z+.03,.60,.02,.12,lin(0xa9794a)); 
            for i in range(6):
                for j in range(2): ball(x-.235+i*.094,y-.04+j*.095,z+.055+.012*((i+j)%2),.050,vary(c,.14),6)
            for i in range(4): ball(x-.15+i*.10,y+.005,z+.125,.048,vary(c,.14),6)
    box(0,-.42,.50,3.2,.50,.62,lin(0x7a5236)); box(0,-.28,1.02,3.3,.34,.05,CREAM)
    for x in (-1.2,-1.0,-.8): loft([((x,-.26,1.05),.06,.06),((x,-.26,1.22),.075,.075),((x,-.26,1.30),.06,.06)],lin(0xd9dde0),9); ball(x,-.26,1.27,.05,FC[int((x+1.2)*5+.1)%6],7)
    for i in range(6):   # hanging banana bunches and garlands
        x=-1.5+i*.6
        for k in range(7): a=k*.9; loft([((x,-.56,2.92-.03*k),.012,.012),((x+.07*math.cos(a),-.56+.05*math.sin(a),2.84-.035*k),.022,.022),((x+.08*math.cos(a),-.56+.06*math.sin(a),2.74-.035*k),.009,.009)],lin(0xe9c03a),5)
    for z in (1.60,2.02): box(0,-.12,z,3.3,.20,.03,WOOD); [jar(-1.5+i*.2,-.14,z+.015,vary(FC[i%6]),.07,.25) for i in range(16)]
    keeper(.45,-.20,1.04,lin(0x6a3c26),lin(0xe0c24a)); lampsN(); awning(3.7,-.66,3.08,-1.75,2.60); return done('ShopFruit')
def shopbrass(): # vessels and hardware
    random.seed(21); shopframe(lin(0xbfb6a6),lin(0x2f4a66)); box(0,-.03,1.6,3.36,.04,2.8,lin(0xd89a58)); BR,CU,ST=lin(0xd0a040),lin(0xb5643a),lin(0xc3c8cc)
    def pot(x,y,z,r,c): loft([((x,y,z),r*.55,r*.55),((x,y,z+r*.45),r,r),((x,y,z+r*.95),r*.88,r*.88),((x,y,z+r*1.25),r*.5,r*.5),((x,y,z+r*1.42),r*.68,r*.68),((x,y,z+r*1.43),r*.5,r*.5)],c,11)
    for z in (1.05,1.48,1.91,2.34):
        box(0,-.15,z,3.34,.26,.035,WOOD); x=-1.5
        while x<1.5: r=rnd(.07,.125); pot(x+r,-.17,z+.02,r,vary(random.choice((BR,BR,CU,ST)),.15)); x+=2*r+.03
    for i in range(12):
        x=-1.55+i*.282; r=rnd(.08,.13); c=vary(random.choice((BR,CU,ST)),.15); z=2.82-rnd(0,.22); tube([(x,-.58,2.98),(x,-.58,z)],.005,DARK,4); loft([((x,-.575,z-r),r,r*.0+.004),((x,-.60,z-r),r*1.0,.02)],c,12); loft([((x-r,-.60,z-r),.006,.006),((x,-.60,z-.0),.006,.006)],c,4); V=[(x+math.cos(a)*r,-.60,z-r+math.sin(a)*r) for a in [2*pi*q/16 for q in range(16)]]; mesh(V+[(x,-.565,z-r)],[(q,(q+1)%16,16) for q in range(16)],c)
    for k,(x,r) in enumerate(((-1.35,.24),(-.85,.20),(1.30,.25),(.85,.17))): pot(x,-.62,.18,r,(BR,CU,ST,BR)[k])
    for k in range(6): loft([((-.35,-.58,.18+k*.055),.17-.012*k,.17-.012*k),((-.35,-.58,.225+k*.055),.19-.012*k,.19-.012*k)],ST,12)
    box(.30,-.46,.56,.80,.36,.76,lin(0x3c5878)); box(.30,-.47,.96,.88,.42,.05,CREAM); keeper(.30,-.24,1.0,lin(0x8a5233),lin(0xa8563f)); lampsN(); awning(3.7,-.66,3.08,-1.65,2.66); return done('ShopBrass')
def shutter():
    shopframe(lin(0xb9b0a0),lin(0x5a5550)); box(0,-.12,1.58,3.36,.10,2.8,lin(0x6d7178))
    for i in range(26): box(0,-.19,.25+i*.108,3.36,.05,.088,W)
    box(0,-.26,.30,.5,.05,.07,STEEL); box(1.45,-.50,.45,.4,.35,.55,lin(0x8a6a48)); box(1.45,-.50,.74,.44,.39,.04,lin(0x6a4a30)); box(-1.3,-.215,1.7,.34,.012,.46,PAPER); box(-.95,-.215,1.62,.28,.012,.38,lin(0xe0b040)); tube([(-.2,-.24,.40),(.0,-.25,.34),(.2,-.24,.40)],.014,STEEL,5); return done('Shutter')
'''+s[j:]
R("objs=[shop(),shutter()","objs=[shop(),shopcloth(),shopfruit(),shopbrass(),shutter()")
R("((-3.6,2,0),(.2,2,0)","((-5.9,2,0),(-2.0,2,0),(1.9,2,0),(5.8,2,0),(9.7,2,0)")
R("co.location=(0,-10,2.7)","co.location=(0,-12,2.2)")
open(p,'w').write(s)
