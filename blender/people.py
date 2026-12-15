# Present-day South Mumbai crowd. blender -b --factory-startup -P people.py -- out.glb preview.png
import sys,os
import bpy
OUT,PRE=sys.argv[sys.argv.index('--')+1:][:2]; bpy.ops.wm.read_factory_settings(use_empty=True)
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from human import *
BLK=lin(0x17181c); HAIR=lin(0x17110f); SN=lin(0xdad7cf); LE=lin(0x3a241a)
def vis(b,collar_,sl,ankle=None):
    z=b.V[:,2]; k=((b.arm<.5)&(z>collar_-.05))|((b.arm>=.5)&(b.t>sl-.18)&(z<collar_-.1))
    if ankle: k|=(b.arm<.5)&(z<ankle+.04)
    return k
def man():   # student: boxy tee, straight jeans, white sneakers, backpack
    b=Body('m',slim=.90,arm=((.17,.03,-1),(.07,-.20,-1)),leg=(.040,.018,0)); J=b.J; s=lin(0x9a6544); skin(b,vis(b,1.44,.72),s,3800,beard=.35)
    legwear(b,lin(0x34465f),.93,.05,.011,((.0,.080),(.30,.072),(.48,.076),(.70,.085)),1500); shoes(b,SN,lin(0xf0ede6))
    T_=top(b,W,.865,1.385,.62,.011,((.85,.196,.146,-.005),(.97,.180,.134,-.006),(1.1,.166,.122,-.008),(1.25,.168,.125,-.012)),.020); hairdo(b,HAIR,.012,.032,tris=2400,fr=13,am=.0045)
    P=lin(0x23262c); o=solid([loft([(0,.135,.96,.10,.035),(0,.155,1.0,.135,.062),(0,.165,1.16,.140,.070),(0,.150,1.32,.125,.058),(0,.130,1.39,.07,.03)],18,3,None,.8),loft([(0,.205,1.0,.09,.02),(0,.225,1.03,.10,.030),(0,.220,1.13,.095,.026),(0,.205,1.15,.08,.015)],14,2,None,.8)],.009,4,lambda p,n:.003*noise.noise(p*14),750); put(o,P,w=(0,0))
    for x in(1,-1): strap(b,[(.085*x,.11,1.36),(.095*x,.03,1.43),(.105*x,-.09,1.34),(.125*x,-.10,1.20),(.150*x,0,1.06),(.11*x,.11,1.02)],.040,lin(0x15171b),on=T_)
    return done('Man',.012,1.02)
def kurta(): # shop-and-errands uncle: loose half-sleeve shirt worn out, chinos, moustache, glasses, sandals as dark shoes
    b=Body('m',slim=.90,arm=((.17,.03,-1),(.07,-.20,-1)),leg=(.040,.018,0)); s=lin(0x86543a); skin(b,vis(b,1.46,.72),s,3800,beard=.18); legwear(b,lin(0x6d6250),.90,.05,.016,((0,.078),(.3,.074),(.48,.078),(.7,.088)),1400); shoes(b,LE,lin(0x191210))
    belly=((.82,.200,.158,-.012),(.98,.184,.162,-.030),(1.10,.180,.158,-.032),(1.25,.176,.134,-.016)); T_=top(b,'shirt',.83,1.385,.72,.013,belly,.026); collar(b,'shirt',1.392,1.436)
    hairdo(b,mix(HAIR,lin(0x8a8684),.35),.009,.012,tris=1700,fr=22,am=.002,recede=.012)
    M=[]
    for i in range(7): t=-1+2*i/6; h,n=b.hit((t*.026,-.3,b.mz+.0135-.006*t*t),(0,1,0)); M.append((*(h+n*.0018),.0048*(1-.6*abs(t))+.0008,.0040))
    V,F=loft(M,6,2); put(obj(V,F),HAIR,w=(0,0)); specs(b); return done('Kurta',.012,.985)
def specs(b):
    C=(.015,.015,.018); ez=b.ez-.001
    for x in(1,-1):
        c=Ve((.034*x,-.150,ez)); V=[];F=[];n=18
        for k,(r,y) in enumerate(((1.0,0),(1.10,0),(1.10,.003),(1.0,.003))):
            for j in range(n): a=2*pi*j/n; V.append((c.x+math.copysign(abs(math.cos(a))**.75,math.cos(a))*.024*r,c.y+y+.10*abs(math.cos(a)*.024-.0)**1.5,c.z+math.copysign(abs(math.sin(a))**.75,math.sin(a))*.0175*r))
        for k in range(4):
            for j in range(n): F.append((k*n+j,k*n+(j+1)%n,((k+1)%4)*n+(j+1)%n,((k+1)%4)*n+j))
        put(obj(V,F),C,w=(0,0)); V,F=loft([(.060*x,-.146,ez+.004,.0018,.0022),(.078*x,-.10,ez+.006,.0016,.0020),(.086*x,-.035,ez+.004,.0016,.0020)],5,2); put(obj(V,F),C,w=(0,0))
    V,F=loft([(-.011,-.152,ez+.004,.0016,.0016),(0,-.156,ez+.006,.0016,.0016),(.011,-.152,ez+.004,.0016,.0016)],5,2); put(obj(V,F),C,w=(0,0))
def office(): # tucked formal shirt with sleeves down, belt, dark trousers, polished shoes, laptop bag, lanyard
    b=Body('m',slim=.90,arm=((.17,.03,-1),(.07,-.20,-1)),leg=(.040,.018,0)); s=lin(0xa06c48); skin(b,vis(b,1.46,1.92),s,3600,beard=.12); legwear(b,lin(0x262a36),1.02,.045,.013,((0,.078),(.3,.074),(.48,.076),(.7,.085)),1500,.8); shoes(b,lin(0x1c1412),lin(0x0d0a09))
    T_=top(b,'shirt',.985,1.385,1.97,.010,((.95,.152,.108,-.012),(1.10,.160,.118,-.012),(1.25,.166,.124,-.014)),.013,tris=2300); collar(b,'shirt',1.392,1.438)
    V,F,u=patch(b.V+b.N*.019,b.F,(b.arm<.5)&(b.V[:,2]>.975)&(b.V[:,2]<1.012)); o=obj(V,F); mod(o,'SMOOTH',factor=.5,iterations=10); mod(o,'SOLIDIFY',thickness=.008,offset=0); put(o,lin(0x120d0b),w=(0,0))
    hairdo(b,HAIR,.010,.022,tris=2200,fr=17,am=.0028,part=1)
    B=lin(0x1b1c21); o=solid([loft([(.262,.02,.66,.028,.150),(.266,.02,.68,.042,.172),(.266,.02,.88,.040,.170),(.262,.02,.90,.024,.150)],16,2,None,.55)],.009,3,None,420); put(o,B,w=(0,0)); strap(b,[(.245,.10,.88),(.17,.12,1.15),(.06,.085,1.42),(-.02,.02,1.46),(-.085,-.08,1.38),(.03,-.16,1.18),(.15,-.13,1.02),(.245,-.06,.88)],.036,lin(0x101115),n=40,on=T_)
    return done('Office',.014,1.03)
def longhair(b,lo,rx=.088,ry=.040,plait=False):
    ez=b.ez; 
    if plait: return [loft([(0,.045,ez+.01,.060,.035),(0,.070,ez-.07,.040,.032),(0,.082,ez-.14,.027,.024),(.01,.098,ez-.24,.023,.021),(.015,.104,ez-.36,.019,.018),(.02,.100,ez-.46,.013,.013),(.02,.100,ez-.50,.006,.006)],12,5,lambda p:.0045*math.sin(p.z*115)*(p.z<ez-.10))]
    E=[loft([(0,.030,ez+.05,.080,.050),(0,.045,ez-.02,.092,.050),(0,.062,ez-.11,rx+.006,ry+.008),(0,.085,ez-.20,rx+.012,ry),(0,.095,lo+.05,rx,ry-.008),(0,.092,lo,rx-.02,.016)],20,4)]
    for x in(1,-1): E.append(loft([(.070*x,-.055,ez+.045,.014,.026),(.088*x,-.040,ez-.02,.011,.030),(.090*x,-.020,ez-.09,.016,.030),(.092*x,.020,ez-.16,.020,.034),(.085*x,.055,ez-.23,.018,.028)],10,3))
    return E
def skirtw(b,z0,z1):
    def w(p):
        a,l=b.weights(p); a=a if p.z>1.02 else 0; k=float(ss(z0,z1,p.z)); s=max(-1,min(1,p.x/.10)); return (a if abs(a)>.05 and p.z>.95 or abs(p.x)>.19 and p.z>.75 else 0,(l*(1-k)+s*.92*k) if p.z<z0 else l*.5)
    return w
def saree(): # everyday kurti over leggings, long open hair, tote
    b=Body('f',slim=.95,arm=((.17,.03,-1),(.07,-.20,-1)),leg=(.040,.018,0)); s=lin(0xa97452); skin(b,vis(b,1.40,1.28),s,3800,lip=0x9a4640,bindi=True); legwear(b,lin(0xe2dacb),.74,.07,.006,None,1100,.6); shoes(b,lin(0x9a6a44),lin(0x4b3424),.006,600,cut=.06)
    GD=lin(0xc99a3e); hem=.50; pl=lambda p:float(ss(.95,.5,p.z))*.010*math.sin(math.atan2(p.x,-p.y)*7+1.2*math.sin(p.z*7)); E=[loft([(0,-.004,hem,.198,.150),(0,-.004,hem+.03,.198,.150),(0,-.006,.70,.190,.143),(0,-.008,.86,.180,.136),(0,-.008,.96,.158,.116),(0,-.008,1.02,.136,.098)],30,4,pl)]
    T_=top(b,W,.90,1.350,1.30,.008,((.9,.172,.130,-.008),(1.0,.150,.118,-.012),(1.1,.142,.122,-.020),(1.2,.138,.124,-.022)),.014,E,tris=3400,w=skirtw(b,.92,.60))
    band(b,hem+.004,hem+.030,((hem,.198,.150,-.004),(.6,.194,.147,-.005)),GD,56,lambda p:pl(p)*.6+.004,lambda p:(0,max(-1,min(1,p.x/.10))*.92))
    hairdo(b,lin(0x1c120f),.011,.018,longhair(b,1.16),.006,2700,24,.0032,part=1,smooth=3)
    T=lin(0xd3c5a6); o=solid([loft([(-.262,.02,.60,.025,.13),(-.268,.02,.63,.040,.155),(-.262,.02,.86,.030,.155),(-.258,.02,.92,.016,.145)],14,2,None,.6)],.009,3,lambda p,n:.004*noise.noise(p*11),420); put(o,T,w=(0,0))
    for y in(.09,-.05): strap(b,[(-.255,y,.91),(-.20,y*.9,1.18),(-.135,y*.3+.01,1.385)],.016,T,n=16,on=T_)
    return done('Saree',.010,1.0)
def salwar(): # office-going: short top, blue jeans, hair tied low, sling bag, glasses
    b=Body('f',slim=.95,arm=((.17,.03,-1),(.07,-.20,-1)),leg=(.040,.018,0)); s=lin(0x8f5d40); skin(b,vis(b,1.40,.80),s,3800,lip=0x7e3d38); legwear(b,lin(0x3d5676),.93,.05,.009,((0,.070),(.25,.066),(.46,.066),(.6,.07)),1400); shoes(b,SN,lin(0xefece5))
    T_=top(b,W,.865,1.362,.80,.010,((.85,.188,.146,-.004),(1.0,.158,.122,-.012),(1.1,.150,.124,-.020),(1.2,.140,.124,-.022)),.020,tris=2000)
    ez=b.ez; hairdo(b,lin(0x1a110e),.010,.015,longhair(b,0,plait=True),.006,2400,26,.0026,part=1); specs(b)
    B=lin(0x5a2430); o=solid([loft([(.225,-.02,.80,.026,.075),(.230,-.02,.82,.038,.095),(.228,-.02,.93,.034,.092),(.224,-.02,.95,.018,.080)],14,2,None,.6)],.008,3,None,320); put(o,B,w=(0,0)); strap(b,[(.215,.05,.93),(.12,.11,1.15),(-.04,.08,1.37),(-.095,.0,1.40),(-.07,-.10,1.30),(.07,-.15,1.10),(.205,-.07,.93)],.014,B,n=40,on=T_)
    return done('Salwar',.012,1.0)
def worker(): # saree, pleated, pallu over the left shoulder, hair in a bun
    b=Body('f',slim=.95,arm=((.17,.03,-1),(.07,-.20,-1)),leg=(.040,.018,0)); s=lin(0x8a573a); BL=lin(0x6e2036); GD=lin(0xcf9f3f); V,F,u=patch(b.V,b.F,(b.arm<.5)&(b.V[:,2]>.97)&(b.V[:,2]<1.24)); put(obj(V,F),s,w=(0,0),flag=.5); skin(b,vis(b,1.40,.60),s,3800,lip=0x84403a,bindi=True); shoes(b,lin(0x6b4630),None,.004,500,cut=.05)
    top(b,BL,1.13,1.335,.62,.006,None,.009,tris=900,fold=.3)
    def pl(p): a=math.atan2(p.x,-p.y); k=float(ss(1.0,.35,p.z)); return k*(.010*math.sin(a*24)*float(G(a-.06,.50))+.009*math.sin(a*7+p.z*8+1))
    o=solid([loft([(0,0,.030,.200,.180),(0,0,.07,.198,.176),(0,-.002,.30,.186,.160),(0,-.004,.58,.182,.150),(0,-.004,.80,.180,.142),(0,-.006,.94,.164,.122),(0,-.006,1.02,.140,.102)],56,4,pl)],.0085,2,None,3000)
    put(o,W,w=lambda p:(0,max(-1,min(1,p.x/.10))*.60*float(ss(.90,.55,p.z))))
    band(b,.034,.085,((.03,.200,.180,0),(.07,.198,.176,0),(.1,.197,.174,0)),GD,84,lambda p:pl(p)*.6+.005,lambda p:(0,max(-1,min(1,p.x/.10))*.60))
    # pallu: from the right hip across the chest, over the left shoulder and down the back
    P=[(-.175,-.01,.92),(-.11,-.13,1.03),(.0,-.165,1.17),(.07,-.135,1.28),(.105,-.03,1.395),(.105,.085,1.30),(.115,.130,1.10),(.12,.150,.90),(.12,.155,.70)]; C=[];Q=[Ve(p) for p in P]
    for i in range(len(Q)-1):
        p0,p1,p2,p3=Q[max(i-1,0)],Q[i],Q[i+1],Q[min(i+2,len(Q)-1)]
        for k in range(5): t=k/5; C.append(.5*(2*p1+(p2-p0)*t+(2*p0-5*p1+4*p2-p3)*t*t+(3*p1-p0-3*p2+p3)*t**3))
    C.append(Q[-1]); V=[];F=[];nu=13
    for i,c in enumerate(C):
        t=i/(len(C)-1); d=(C[min(i+1,len(C)-1)]-C[max(i-1,0)]).normalized(); out=Ve((c.x*.4,c.y,0)).normalized() if t<.40 or t>.60 else Ve((.25,c.y*2,1)).normalized(); sd=d.cross(out).normalized(); w=.21-.11*math.sin(min(1,t/.5)*pi/2)+.12*max(0,t-.55)/.45
        for j in range(nu):
            u=j/(nu-1)-.5; q=c+sd*u*w; h=b.bvh.find_nearest(q); 
            if t<.62 and h[0] is not None: g=h[0]+h[1]*(.017+.004*math.sin(u*26+t*5)); q=q.lerp(g,.85) if (q-h[0]).length<.09 else q
            else: q=q+out*(.012*math.sin(u*22+t*4))
            V.append(tuple(q))
    for i in range(len(C)-1):
        for j in range(nu-1): a=i*nu+j; F.append((a,a+1,a+nu+1,a+nu))
    o=obj(V,F); mod(o,'SMOOTH',factor=.4,iterations=2); mod(o,'SOLIDIFY',thickness=.004,offset=0); n_=len(C)
    ends=lambda p,n:GD if (p.y>.1 and p.z<.76) else W
    put(o,ends,w=(0,0)); ez=b.ez
    hairdo(b,lin(0x17100e),.009,.013,[loft([(0,.040,ez-.005,.030,.020),(0,.068,ez-.015,.048,.034),(0,.078,ez-.04,.046,.034),(0,.062,ez-.07,.024,.018)],14,3)],.006,2000,28,.0024,part=1); return done('Worker',.008,.985)
KIND=dict(man=man,kurta=kurta,saree=saree,office=office,salwar=salwar,worker=worker); only=os.environ.get('ONLY'); objs=[KIND[k]() for k in KIND if not only or k in only.split(',')]
def light(o,n):
    act(o); q=o.copy(); q.data=o.data.copy(); q.name=o.name+'Far'; sc.collection.objects.link(q); t=sum(len(p.vertices)-2 for p in q.data.polygons); mod(q,'DECIMATE',ratio=n/t); print(q.name,sum(len(p.vertices)-2 for p in q.data.polygons)); return q
far=[light(o,1300) for o in objs]
bpy.ops.object.select_all(action='SELECT'); bpy.ops.export_scene.gltf(filepath=OUT,export_format='GLB',use_selection=True,export_vertex_color='MATERIAL',export_yup=True)
# preview
TC=[0x8fa7b8,0xe9e6df,0xa33b34,0xb9c8dc,0xd8a43a,0x2c6e62]
m2=bpy.data.materials.new('P2'); m2.use_nodes=True; nt=m2.node_tree; bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'); bs.inputs['Roughness'].default_value=.85; vc=nt.nodes.new('ShaderNodeVertexColor'); vc.layer_name='Cp'; nt.links.new(vc.outputs[0],bs.inputs['Base Color'])
for i,o in enumerate(objs+far):
    me=o.data; a=me.color_attributes.new('Cp','FLOAT_COLOR','CORNER'); u=me.uv_layers['UV1']; c=me.color_attributes['Col']; t=lin(TC[i%len(objs)])
    for l in me.loops: q=u.data[l.index].uv; k=c.data[l.vertex_index].color; a.data[l.index].color=(*[(t[j] if q[0]>.8 else k[j])*q[1] for j in range(3)],1)
    me.materials.clear(); me.materials.append(m2)
sc.render.engine='BLENDER_EEVEE' if 'BLENDER_EEVEE' in [i.identifier for i in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items] else 'BLENDER_EEVEE_NEXT'
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.50,.58,.68,1)
l=bpy.data.lights.new('s','SUN'); l.energy=3.6; l.color=(1,.92,.80); o=bpy.data.objects.new('s',l); o.rotation_euler=(.85,.1,-.6); sc.collection.objects.link(o)
cd=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cd); sc.collection.objects.link(co); sc.camera=co; sc.view_settings.view_transform='Standard'
n=len(objs)
def shot(fn,oo,rz,res,orth,z,dx=.78):
    for o in objs+far: o.hide_render=True
    for i,o in enumerate(oo): o.hide_render=False; o.location=((i-(len(oo)-1)/2)*dx,0,0); o.rotation_euler=(0,0,rz)
    cd.type='ORTHO'; cd.ortho_scale=orth; co.location=(0,-6,z); co.rotation_euler=(pi/2-.02,0,0); sc.render.resolution_x,sc.render.resolution_y=res; sc.render.filepath=PRE.replace('.png',fn+'.png'); bpy.ops.render.render(write_still=True)
shot('_a',objs,-.35,(1800,760),n*.78+.1,.93); shot('_b',objs,pi-.4,(1800,760),n*.78+.1,.93); shot('_c',far,-.35,(1800,760),n*.78+.1,.93); shot('_f',objs,-.40,(1800,420),n*.36,1.60,.36)
