# The three showroom cars, modelled in Blender: our own designs and names (Vayu GT, Shahi Grand, Sahyadri X4), no real makes,
# badges or logos. Same proportions as the code-made cars they replace (blender/real_lux.js), with much more to them:
#   a smooth lofted body with real wheel wells cut in and lined, panel seams, a flush glasshouse with pillars and window trim,
#   lamp clusters (lens, chrome reflector, light strip), a grille, mirrors on stalks, handles, a diffuser and exhaust tips;
#   wheels with a rounded tyre, a multi-spoke rim, a brake disc and caliper;
#   and a full cabin for the inside view: the cabin is hollowed out of the body, with a dashboard, gauges, a centre screen,
#   a steering wheel on the right (Indian cars are right-hand drive), seats with headrests, a console, door cards and a headliner.
# Every face picks a cell of the cars' 16-colour palette (paint, glass, chrome, ...), written as its UV, so the game draws them
# with the same paint-and-glass shader as everything else and the traffic colours, dents and scrapes all still work.
#   blender -b --factory-startup -P blender/cars_build.py -- <out folder> [preview]
# Out: cars.glb with, per car, <Car>_hi (body and cabin, no wheels), <Car>_mid (body only, lighter, for traffic) and <Car>_wheel
# (one wheel, centred, axle along x). Three.js frame: x the car's left, y up, nose to +z, ground at y=0.
# With 'preview' it also renders PNGs of the cars and the cabin into the out folder.
import bpy,bmesh,math,sys,os
from mathutils import Vector,Matrix
argv=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
OUT=os.path.abspath(argv[0] if argv else 'cars_out');PREVIEW='preview' in argv;os.makedirs(OUT,exist_ok=True)

# ---- palette: colour, roughness, glass, paint (cells 0-11 as in real_lux.js; 12-15 are new, for the cabin)
PAL=[[.74,.74,.74,.16,0,1],[.035,.04,.05,.04,1,0],[.82,.82,.84,.08,0,0],[.045,.045,.05,.65,0,0],[.03,.03,.03,.92,0,0],[.96,.95,.90,.04,0,0],[.72,.04,.03,.18,0,0],
  [.92,.48,.06,.2,0,0],[.02,.02,.025,.30,0,0],[.06,.06,.07,.14,0,0],[.55,.56,.58,.30,0,0],[.80,.66,.30,.12,0,0],
  [.16,.085,.05,.55,0,0],[.028,.028,.032,.85,0,0],[.80,.92,1.0,.30,0,0],[.20,.19,.18,.95,0,0]]
PAINT,GLASS,CHROME,TRIM,TYRE,LAMP,TAIL,AMBER,GRILLE,GLOSS,RIM,GOLD,LEATHER,DASH,GAUGE,CLOTH=range(16)
NCELL=16

# ---- the designs (as in real_lux.js; z runs rear -L/2 to nose +L/2, t 0 at the tail, 1 at the nose)
D={
 'Vayu':dict(L=4.52,W=.94,n=4.6,pn=4,sill=.24,R=.335,tw=.26,ax=[1.24,-1.28],
   belt=[[0,.70],[.06,.86],[.22,.90],[.40,.86],[.62,.82],[.80,.70],[.94,.62],[1,.52]],bot=[[0,.36],[.05,.26],[.94,.26],[1,.30]],
   wid=[[0,.86],[.18,.95],[.32,.95],[.52,.90],[.72,.91],[.86,.92],[1,.84]],
   cab=[.07,.67],roof=[[.07,.90],[.18,1.05],[.34,1.20],[.47,1.29],[.52,1.28],[.67,.80]],taper=.72,rc=.12,ws=.525,rg=.30,pil=[],rearSide='paint',
   seats=2,spokes=10,caliper=TAIL,doors=[.36,.60],extra='wing'),
 'Shahi':dict(L=5.60,W=.99,n=6.5,pn=9,sill=.30,R=.40,tw=.26,ax=[1.78,-1.58],
   belt=[[0,.98],[.08,1.03],[.30,1.06],[.62,1.06],[.85,1.04],[1,1.00]],bot=[[0,.42],[.04,.32],[.96,.32],[1,.42]],
   wid=[[0,.95],[.2,.99],[.8,.99],[1,.97]],
   cab=[.14,.60],roof=[[.14,1.06],[.20,1.44],[.26,1.58],[.50,1.60],[.55,1.56],[.60,1.06]],taper=.88,rc=.10,ws=.535,rg=.215,pil=[[.40,.012]],rearSide='paint',roofCol=GLOSS,pilCol=GLOSS,
   seats=5,spokes=14,caliper=GRILLE,doors=[.255,.40,.555],extra='chromebelt'),
 'Sahyadri':dict(L=4.62,W=.97,n=16,pn=16,sill=.50,R=.42,tw=.30,ax=[1.44,-1.40],
   belt=[[0,1.22],[.5,1.22],[.78,1.20],[1,1.16]],bot=[[0,.56],[.04,.50],[.96,.50],[1,.58]],
   wid=[[0,.96],[1,.96]],
   cab=[.02,.74],roof=[[.02,1.22],[.035,1.92],[.66,1.95],[.70,1.86],[.74,1.22]],taper=.95,rc=.05,ws=.672,rg=.03,pil=[[.45,.012],[.20,.014]],rearSide='glass',
   seats=5,spokes=6,caliper=AMBER,doors=[.30,.47,.64],extra='offroad')}

def crv(K):
    def f(t):
        if t<=K[0][0]:return K[0][1]
        for i in range(1,len(K)):
            if t<=K[i][0]:
                a,b=K[i-1],K[i];u=(t-a[0])/(b[0]-a[0]);s=u*u*(3-2*u);return a[1]+(b[1]-a[1])*s
        return K[-1][1]
    return f
def se(c,n):return math.copysign(abs(c)**(2/n),c)

# ---- building: everything is made in the three.js frame and turned to Blender's (x,-z,y) as it goes in, so the glTF
# exporter's turn (Blender z up to glTF y up) brings it back exactly.
def B(x,y,z):return Vector((x,-z,y))
class Mesh:
    def __init__(s):s.bm=bmesh.new()
    def face(s,pts,cell,smooth=True):
        vs=[s.bm.verts.new(B(*p)) for p in pts];f=s.bm.faces.new(vs);f.material_index=cell;f.smooth=smooth;return f
    def grid(s,rings,cellf,closed=False,smooth=True,flip=False):
        # rings: list of rows of points; quads between rows; closed joins each row's last point to its first
        V=[[s.bm.verts.new(B(*p)) for p in r] for r in rings];na=len(rings[0]);F=[]
        for i in range(len(rings)-1):
            for j in range(na if closed else na-1):
                j2=(j+1)%na;q=[V[i][j],V[i][j2],V[i+1][j2],V[i+1][j]]
                if flip:q.reverse()
                try:f=s.bm.faces.new(q)
                except ValueError:continue
                f.material_index=cellf(i,j);f.smooth=smooth;F.append(f)
        return V,F
    def box(s,c,size,cell,rot=None,bev=0):
        r=bmesh.ops.create_cube(s.bm,size=1.0);vs=r['verts']
        M=Matrix.Translation(B(*c))@(rot or Matrix())@Matrix.Diagonal((size[0],size[2],size[1],1))
        bmesh.ops.transform(s.bm,matrix=M,verts=vs)
        fs={f for v in vs for f in v.link_faces}
        for f in fs:f.material_index=cell;f.smooth=False
        if bev>0:
            es=list({e for v in vs for e in v.link_edges})
            r2=bmesh.ops.bevel(s.bm,geom=es,offset=bev,segments=2,affect='EDGES',profile=.5)
            for f in r2['faces']:f.material_index=cell;f.smooth=True
        return vs
    def cyl(s,c,r,h,cell,axis='x',seg=24,r2=None,smooth=True,caps=True):
        res=bmesh.ops.create_cone(s.bm,cap_ends=caps,cap_tris=False,segments=seg,radius1=r,radius2=r if r2 is None else r2,depth=h)
        vs=res['verts'];rot={'x':Matrix.Rotation(math.pi/2,4,'Y'),'y':Matrix(),'z':Matrix.Rotation(math.pi/2,4,'X')}[axis]
        bmesh.ops.transform(s.bm,matrix=Matrix.Translation(B(*c))@rot,verts=vs)
        for f in {f for v in vs for f in v.link_faces}:f.material_index=cell;f.smooth=smooth
        return vs
    def revolve(s,prof,cells,c,seg=40,axis='x'):
        # a profile [(radius, offset along the axle)] spun round the axle; cells: one per profile segment
        rings=[]
        for k in range(seg):
            a=k/seg*math.tau;ca,sa=math.cos(a),math.sin(a);rings.append([(c[0]+o,c[1]+r*ca,c[2]+r*sa) for r,o in prof])
        # rows are angles here, so faces are made the other way round: by profile segment
        V=[[s.bm.verts.new(B(*p)) for p in r] for r in rings]
        for k in range(seg):
            k2=(k+1)%seg
            for j in range(len(prof)-1):
                q=[V[k][j],V[k][j+1],V[k2][j+1],V[k2][j]]
                try:f=s.bm.faces.new(q)
                except ValueError:continue
                f.material_index=cells[j];f.smooth=True
        return V
    def obj(s,name,mats):
        me=bpy.data.meshes.new(name);s.bm.normal_update();s.bm.to_mesh(me);s.bm.free()
        o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o)
        for m in mats:o.data.materials.append(m)
        return o

def tube(M,pts,r,cell,seg=8):
    # a round bar along a polyline (three.js frame)
    rings=[]
    for i,p in enumerate(pts):
        a=Vector(pts[max(0,i-1)]);b=Vector(pts[min(len(pts)-1,i+1)]);d=(b-a).normalized()
        up=Vector((0,1,0)) if abs(d.y)<.9 else Vector((1,0,0));u=d.cross(up).normalized();v=d.cross(u).normalized()
        rings.append([tuple(Vector(p)+(u*math.cos(k/seg*math.tau)+v*math.sin(k/seg*math.tau))*r) for k in range(seg)])
    M.grid(rings,lambda i,j:cell,closed=True)

def shape(d):
    L=d['L'];belt=crv(d['belt']);bot=crv(d['bot']);wid=crv(d['wid'])
    z=lambda t:(t-.5)*L
    def pw(t):e=abs(2*t-1);return max(0,1-e**(d['pn']*2))**(1/(d['pn']*2))
    def arch(t,yb):
        y=yb
        for a in d['ax']:
            dz=z(t)-a;r=d['R']+.07
            if abs(dz)<r:y=max(y,d['R']+math.sqrt(r*r-dz*dz)*.92)
        return min(y,belt(t)-.08)
    return belt,bot,wid,z,pw,arch

def body(k,d,M,hi):
    belt,bot,wid,z,pw,arch=shape(d);L=d['L'];NZ=110 if hi else 46;NA=72 if hi else 28;yl=d['sill']+(.03 if k=='Shahi' else .06)
    rings=[]
    for i in range(NZ+1):
        # more rings near the ends where the shape turns fastest
        u=i/NZ;t=.5-.5*math.cos(u*math.pi)*1.0 if False else u
        t=u+.035*math.sin(u*math.tau)
        w=max(.002,d['W']*wid(t)*pw(t));yt=belt(t);yb=bot(t)
        yc=(yb+yt)/2;H=(yt-yb)/2;r=[]
        for j in range(NA):
            th=-math.pi/2+j/NA*math.tau;r.append((w*se(math.cos(th),d['n']),yc+H*se(math.sin(th),d['n']),z(t)))
        rings.append(r)
    def cell(i,j):
        y=(rings[i][j][1]+rings[i+1][j][1])/2
        return TRIM if y<yl else PAINT
    V,F=M.grid(rings,cell,closed=True)
    # caps at both ends
    for row,rev in((V[0],True),(V[-1],False)):
        try:
            f=M.bm.faces.new(list(reversed(row)) if rev else row);f.material_index=TRIM;f.smooth=False
        except ValueError:pass
    return yl

def glasshouse(k,d,M,hi):
    belt,bot,wid,z,pw,arch=shape(d);roof=crv(d['roof']);c0,c1=d['cab'];NC=48 if hi else 16;NS=8 if hi else 3;NK=6 if hi else 2;NR=8 if hi else 3;rc=d['rc']
    cr=[]
    for i in range(NC+1):
        t=c0+(c1-c0)*i/NC;yb=belt(t)-.012;yt=max(yb+.004,roof(t));wb=d['W']*wid(t)*pw(t)*.965;wt=wb*d['taper'];h=yt-yb;k2=min(rc,h*.45)
        side=[]
        for j in range(NS+1):
            f=j/NS;yy=yb+(h-k2)*f;side.append((-(wb+(wt-wb)*(yy-yb)/(h or 1)),yy))
        for j in range(1,NK+1):
            a=j/NK*math.pi/2;side.append((-(wt-k2)-k2*math.cos(a),yt-k2+k2*math.sin(a)))
        for j in range(1,NR+1):side.append((-(wt-k2)+(wt-k2)*j/NR,yt))
        full=side+[(-p[0],p[1]) for p in reversed(side[:-1])];cr.append([(p[0],p[1],z(t)) for p in full])
    NA2=len(cr[0])-1;tOf=lambda i:c0+(c1-c0)*i/NC;ws,rg=d['ws'],d['rg']
    def cell(i,j):
        t=(tOf(i)+tOf(i+1))/2;jj=j if j<NA2/2 else NA2-1-j;zone='w' if t>ws else 'r' if t<rg else 'm'
        if jj<NS:
            if jj==0:return PAINT
            if zone=='r' and d['rearSide']=='paint':return PAINT
            for pc,pw2 in d['pil']:
                if abs(t-pc)<pw2*(1.4 if hi else 1):return d.get('pilCol',PAINT)
            # window rubber: a thin dark line round the side glass
            if hi and jj in(1,NS-1):return TRIM
            if hi and (abs(t-ws)<.012 or abs(t-rg)<.012):return TRIM
            return GLASS
        if jj<NS+NK:return PAINT
        if zone=='m':return d.get('roofCol',PAINT)
        return GLASS
    M.grid(cr,cell)
    return cr,NS,NK

def reach(d,x,y,end):
    belt,bot,wid,z,pw,arch=shape(d)
    for i in range(301):
        t=1-i/300*.3 if end=='f' else i/300*.3
        w=d['W']*wid(t)*pw(t);yt=belt(t);yb=bot(t);yc=(yb+yt)/2;H=(yt-yb)/2
        if H>0 and w>0 and abs(x/w)**d['n']+abs((y-yc)/H)**d['n']<=1:return z(t)
    return z(.7 if end=='f' else .3)

def patch(M,d,end,x0,x1,y0,y1,cell,off=.004,slant=0,nx=8,ny=3):
    # a thin panel lying on the nose (end 'f') or tail ('r') surface over x0..x1, y0..y1; slant raises the outer end
    s=1 if end=='f' else -1;rows=[]
    for j in range(ny+1):
        r=[]
        for i in range(nx+1):
            x=x0+(x1-x0)*i/nx;y=y0+(y1-y0)*j/ny+slant*(abs(x)-min(abs(x0),abs(x1)));r.append((x,y,reach(d,x,y,end)+s*off))
        rows.append(r)
    M.grid(rows,lambda i,j:cell,smooth=False,flip=(end=='r')!=(x1<x0))
def seam(M,d,t,y0,y1,cell=GRILLE,side=(-1,1)):
    # a panel seam: a thin dark line on the body surface at t, from y0 up to y1 (both sides)
    belt,bot,wid,z,pw,arch=shape(d)
    for s in side:
        pts=[];N=10
        for i in range(N+1):
            y=y0+(y1-y0)*i/N;w=d['W']*wid(t)*pw(t);yt=belt(t);yb=bot(t);yc=(yb+yt)/2;H=(yt-yb)/2
            q=max(0,1-abs((y-yc)/H)**d['n'])**(1/d['n']);pts.append((s*(w*q+.0015),y,z(t)))
        for i in range(N):
            a,b=pts[i],pts[i+1];M.face([(a[0],a[1],a[2]-.003),(a[0],a[1],a[2]+.003),(b[0],b[1],b[2]+.003),(b[0],b[1],b[2]-.003)],cell,smooth=False)

def beltline(M,d,t0,t1,y_off,cell,h=.02,out=.004):
    belt,bot,wid,z,pw,arch=shape(d)
    for s in(-1,1):
        N=40;pts=[]
        for i in range(N+1):
            t=t0+(t1-t0)*i/N;pts.append((s*(d['W']*wid(t)*pw(t)+out),belt(t)+y_off,z(t)))
        rows=[[(p[0],p[1]-h/2,p[2]) for p in pts],[(p[0]+s*.004,p[1],p[2]) for p in pts],[(p[0],p[1]+h/2,p[2]) for p in pts]]
        M.grid([list(r) for r in zip(*rows)],lambda i,j:cell)

def details(k,d,M,hi):
    belt,bot,wid,z,pw,arch=shape(d);L=d['L']
    # ---- lamps: a clear lens over a chrome bowl, with a light strip
    def lamp(end,x,y,rx,ry,cell,shape_,dep):
        zz=reach(d,x,y,end);s=1 if end=='f' else -1
        if shape_=='lens':
            r=bmesh.ops.create_uvsphere(M.bm,u_segments=24,v_segments=12,radius=1);vs=r['verts']
            bmesh.ops.transform(M.bm,matrix=Matrix.Translation(B(x,y-.012,zz-s*dep*3.2))@Matrix.Diagonal((rx,dep*3.4,ry*.62,1)),verts=vs)
            for f in {f for v in vs for f in v.link_faces}:f.material_index=cell;f.smooth=True
            if hi:
                for ox in(-rx*.45,rx*.1):M.cyl((x+ox,y-.012,zz-s*dep*1.2),ry*.32,dep*.5,CHROME,axis='z',seg=16)
        elif shape_=='round':
            M.cyl((x,y,zz-s*dep*.3),rx*1.08,dep*1.8,CHROME,axis='z',seg=24)
            M.cyl((x,y,zz+s*dep*.62),rx*.92,dep*.2,cell,axis='z',seg=24)
            if hi:M.cyl((x,y,zz+s*dep*.55),rx*.98,dep*.08,CHROME,axis='z',seg=24,caps=False)
        else:
            M.box((x,y,zz-s*dep*.35),(rx*2,ry*2,dep*2),cell)
    if k=='Vayu':
        for sx in(1,-1):
            # slim swept-back headlamps: a dark recess with a light strip and two small projector lenses in it
            patch(M,d,'f',sx*.36,sx*.68,.44,.51,GRILLE,off=.003,slant=.06,nx=10,ny=4)
            patch(M,d,'f',sx*.38,sx*.66,.488,.502,LAMP,off=.006,slant=.06,nx=10,ny=1)
            if hi:
                for ox in(.45,.57):patch(M,d,'f',sx*(ox-.035),sx*(ox+.035),.452+.06*(ox-.36),.478+.06*(ox-.36),CHROME,off=.006,nx=3,ny=1)
        # full-width tail bar of segments
        for i in range(-8,9):
            x=i*.062;zz=reach(d,x,.80,'r');M.box((x,.80,zz+.004),(.056,.034,.04),TAIL)
        # front grille: a mesh of small dark slats in a chrome-less opening
        zz=reach(d,0,.40,'f')
        M.box((0,.40,zz-.05),(.9,.14,.1),GRILLE)
        for i in range(-6,7):M.box((i*.065,.40,zz-.005),(.012,.12,.03),TRIM)
        M.box((0,.28,zz-.02),(1.0,.02,.12),TRIM)  # splitter lip
        # rear diffuser fins and twin exhausts
        zr=reach(d,0,.34,'r');M.box((0,.31,zr+.06),(1.1,.06,.14),TRIM)
        for i in range(-3,4):M.box((i*.12,.30,zr-.01),(.012,.08,.16),TRIM)
        for sx in(1,-1):M.cyl((sx*.40,.31,zr-.02),.05,.14,CHROME,axis='z',seg=20);M.cyl((sx*.40,.31,zr-.085),.038,.02,GRILLE,axis='z',seg=20)
    elif k=='Shahi':
        # tall chrome grille with vertical bars
        zz=reach(d,0,.78,'f');M.box((0,.78,zz-.06),(.62,.48,.12),CHROME,bev=.01 if hi else 0);M.box((0,.78,zz-.05),(.52,.38,.12),GRILLE)
        for i in range(-9,10):M.box((i*.026,.78,zz-.0),(.008,.37,.03),CHROME)
        for sx in(1,-1):
            M.box((sx*.70,.90,zz-.03),(.36,.10,.06),CHROME);M.box((sx*.70,.90,zz-.0),(.32,.07,.04),LAMP)
            M.box((sx*.70,.84,zz-.0),(.28,.015,.04),LAMP)
            zr=reach(d,sx*.80,.86,'r');M.box((sx*.80,.86,zr+.02),(.16,.30,.06),TAIL);M.box((sx*.80,.86,zr-.005),(.17,.02,.05),CHROME)
        M.box((0,.40,reach(d,0,.40,'f')-.02),(1.72,.07,.06),CHROME);M.box((0,.45,reach(d,0,.45,'r')+.02),(1.6,.05,.06),CHROME)
        M.box((0,belt(.97)+.03,z(.965)),(.05,.06,.05),CHROME)
        for sx in(1,-1):M.cyl((sx*.55,.40,reach(d,0,.40,'r')-.02),.042,.12,CHROME,axis='z',seg=16)
    else:
        zz=reach(d,0,.98,'f')
        for sx in(1,-1):lamp('f',sx*.66,.98,.12,.12,LAMP,'round',.05)
        M.box((0,.98,zz-.02),(.88,.34,.06),GRILLE)
        for i in range(-3,4):M.box((i*.12,.98,zz+.01),(.05,.30,.03),TRIM)
        for sx in(1,-1):
            zr=reach(d,sx*.80,1.00,'r');M.box((sx*.80,1.00,zr+.02),(.14,.32,.06),TAIL);M.box((sx*.80,.86,zr+.01),(.14,.06,.05),AMBER)
        # chunky bumpers with a skid plate
        M.box((0,.58,reach(d,0,.58,'f')+.04),(1.96,.22,.20),TRIM,bev=.02 if hi else 0);M.box((0,.48,reach(d,0,.58,'f')+.02),(1.0,.04,.3),RIM)
        M.box((0,.62,reach(d,0,.62,'r')-.04),(1.96,.20,.20),TRIM,bev=.02 if hi else 0)
    # mirrors on a stalk
    t=d['cab'][1]-.035;yb=belt(t)
    for sx in(-1,1):
        w=d['W']*wid(t)*pw(t);M.box((sx*(w+.03),yb+.06,z(t)),(.06,.03,.05),TRIM)
        M.box((sx*(w+.10),yb+.12,z(t)-.03),(.17,.10,.12),CHROME if k=='Shahi' else PAINT,bev=.02 if hi else 0)
        if hi:M.box((sx*(w+.10),yb+.12,z(t)-.093),(.15,.085,.01),GLASS)
    # door seams and handles
    if hi:
        lo=d['sill']+.08
        for t in d['doors']:seam(M,d,t,lo,belt(t)-.02)
        # bonnet and boot shut lines (across the top)
        for t in((d['ws']+.04 if k!='Sahyadri' else .78),(d['rg']-.04 if k!='Sahyadri' else None)):
            if t is None:continue
            w=d['W']*wid(t)*pw(t)*.9;y=belt(t)+.002;M.face([(-w,y,z(t)-.003),(w,y,z(t)-.003),(w,y,z(t)+.003),(-w,y,z(t)+.003)],GRILLE,smooth=False)
    hs=[.47] if k=='Vayu' else ([.33,.49] if k=='Shahi' else [.40,.57])
    for sx in(-1,1):
        for t in hs:
            w=d['W']*wid(t)*pw(t);M.box((sx*(w+.006),belt(t)-.10,z(t)),(.022,.028,.16),CHROME if k!='Vayu' else TRIM,bev=.006 if hi else 0)
    if k=='Shahi':beltline(M,d,.06,.94,-.025,CHROME,h=.022)
    if k=='Vayu':
        # rear wing on stalks, side intakes
        yy=belt(.06)+.03;M.box((0,yy+.08,z(.05)),(1.14,.022,.22),TRIM,bev=.006 if hi else 0)
        for sx in(-1,1):M.box((sx*.45,yy+.03,z(.06)),(.03,.09,.10),TRIM);M.box((sx*.57,yy+.06,z(.05)),(.01,.08,.24),TRIM)
        for sx in(-1,1):
            w=d['W']*wid(.34)*pw(.34);M.box((sx*(w-.005),.62,z(.34)),(.03,.11,.38),GRILLE)
            for i in range(4):M.box((sx*(w+.004),.585+i*.024,z(.34)),(.01,.006,.36),TRIM)
    if k=='Sahyadri':
        zr=z(0)-.14
        M.cyl((.12,1.08,zr),.39,.26,TYRE,axis='z',seg=28);M.cyl((.12,1.08,zr-.01),.30,.27,RIM,axis='z',seg=28);M.cyl((.12,1.08,zr-.14),.34,.02,PAINT,axis='z',seg=28)
        for sx in(-1,1):
            M.box((sx*.66,1.99,z(.40)),(.05,.05,2.5),TRIM)
            for t in(.1,.4,.66):M.box((sx*.66,1.96,z(t)),(.05,.06,.05),TRIM)
            M.box((sx*(d['W']+.02),.44,(d['ax'][0]+d['ax'][1])/2),(.16,.045,1.5),TRIM)
            # black arch flares
            for a in d['ax']:
                pts=[];r=d['R']+.11
                for i in range(13):
                    q=math.pi*i/12;pts.append((sx*(d['W']*.96+.03),d['R']+.04+math.sin(q)*r,a+math.cos(q)*r))
                tube(M,pts,.045,TRIM,seg=6)
        M.box((0,1.99,z(.69)),(1.0,.07,.07),TRIM)
        for i in range(5):M.box((-.4+i*.2,1.99,z(.69)+.04),(.13,.045,.02),LAMP)
    # underbody: a flat dark tray so the car never shows sky underneath
    M.box((0,d['sill']-.02,0),(d['W']*1.7,.02,L*.86),TRIM)

def cabin(k,d,M,S=None):
    # the cabin, inside the hollow cut by cab_cut(). Right-hand drive: the driver sits at x<0 (the car's right).
    belt,bot,wid,z,pw,arch=shape(d);c0,c1=d['cab'];ws=d['ws'];zf=z(ws-.02);floor=d['sill']+.12
    W=d['W']*wid((c0+c1)/2)*.93;yb=belt(ws)
    if k=='Vayu':floor=d['sill']+.02
    roofmax=max(p[1] for p in d['roof']);hs=min(1.,(roofmax-floor-.10)/1.06)
    dx=-.37*W/.9  # driver's seat x
    # floor carpet and tunnel
    M.box((0,floor,(zf+z(c0))/2),(W*2-.1,.03,zf-z(c0)),CLOTH)
    M.box((0,floor+.1,(zf+z(c0+.12))/2),(.22,.2,zf-z(c0+.12)),DASH)
    # dashboard: a soft top sweeping across, a lower face, the binnacle and a centre screen
    dz=zf-.06;top=yb+.05
    M.box((0,top-.02,dz),(W*2-.06,.06,.36),DASH,bev=.02)
    M.box((0,top-.20,dz+.05),(W*2-.1,.34,.26),DASH)
    M.box((0,top-.05,dz-.17),(W*2-.1,.03,.05),RIM if k!='Shahi' else GOLD)   # trim strip
    # gauges behind the wheel: two dials in a hood
    M.box((dx,top+.035,dz-.10),(.36,.08,.16),DASH,bev=.015)
    for ox in(-.085,.085):
        M.cyl((dx+ox,top-.01,dz-.175),.065,.01,GAUGE,axis='z',seg=24);M.cyl((dx+ox,top-.01,dz-.169),.072,.012,CHROME,axis='z',seg=24,caps=False)
        M.box((dx+ox-.015,top-.0,dz-.182),(.05,.006,.004),TAIL,rot=Matrix.Rotation(.6,4,'Y'))
    # centre screen and vents
    M.box((0,top-.05,dz-.17),(.30,.17,.02),GLASS);M.box((0,top-.05,dz-.165),(.32,.19,.015),TRIM)
    for ox in(-.26,.26,dx-.25,-dx+.25):
        if abs(ox)<W-.08:M.box((ox,top-.10,dz-.17),(.12,.05,.02),CHROME)
    # steering wheel on its column, tilted towards the driver
    # the wheel itself goes in its own mesh S (if given), built round its own centre with the axle along z, so the game can turn it
    SW=Vector((dx,top-.07,dz-.34));tilt=Matrix.Rotation(math.radians(-22),4,'X')
    M.cyl((dx,top-.12,dz-.24),.028,.22,DASH,axis='z',seg=12)
    T=S or M;sw=Vector((0,0,0)) if S else SW;tl=Matrix() if S else tilt
    ring=[]
    for i in range(33):
        a=i/32*math.tau;p=Vector((math.cos(a)*.18,math.sin(a)*.18,0));p=(tl@p.to_4d()).xyz;ring.append(tuple(sw+p))
    tube(T,ring,.018,LEATHER,seg=10)
    for a in(math.pi*.0,math.pi,math.pi*1.5):
        p=Vector((math.cos(a)*.17,math.sin(a)*.17,0));p=(tl@p.to_4d()).xyz;tube(T,[tuple(sw),tuple(sw+p)],.012,DASH,seg=6)
    T.cyl(tuple(sw),.05,.04,DASH,axis='z',seg=16)
    if S:T.box((0,.17,-.005),(.04,.02,.02),TAIL)  # a red mark at the top, so you can see it turn
    # seats: cushion, backrest (raked), headrest; leather with a darker side bolster
    def seat(x,zs,wide=.50):
        M.box((x,floor+.20*hs,zs),(wide,.12,.50),LEATHER,bev=.03)
        for s in(-1,1):M.box((x+s*(wide/2-.04),floor+.25*hs,zs),(.08,.10,.48),DASH,bev=.02)
        rake=Matrix.Rotation(math.radians(14 if k!='Vayu' else 20),4,'X')
        M.box((x,floor+.55*hs,zs-.27),(wide,.62*hs,.12),LEATHER,rot=rake,bev=.03)
        for s in(-1,1):M.box((x+s*(wide/2-.03),floor+.55*hs,zs-.25),(.07,.58*hs,.16),DASH,rot=rake,bev=.02)
        M.box((x,floor+.95*hs,zs-.36),(.26,.17,.09),LEATHER,rot=rake,bev=.03)
    zs=dz-(.80 if k=='Vayu' else .95);roof=crv(d['roof'])
    hs=min(hs,(roof((zs-.36)/d['L']+.5)-.06-floor)/1.04)
    seat(dx,zs);seat(-dx,zs)
    if d['seats']>2:
        zr=zs-.95
        if zr>z(c0)+.25:
            M.box((0,floor+.20*hs,zr),(W*2-.22,.12,.50),LEATHER,bev=.03)
            M.box((0,floor+.55*hs,zr-.26),(W*2-.22,.62*hs,.12),LEATHER,rot=Matrix.Rotation(math.radians(12),4,'X'),bev=.03)
            for x in(-W*.6,0,W*.6):M.box((x,floor+.92*hs,zr-.33),(.24,.14,.08),LEATHER,bev=.02)
    # console with the gear lever and an armrest
    M.box((0,floor+.25,dz-.62),(.20,.30,.62),DASH,bev=.02)
    M.cyl((0,floor+.45,dz-.50),.012,.12,CHROME,axis='y',seg=8);M.cyl((0,floor+.52,dz-.50),.03,.04,LEATHER,axis='y',seg=12)
    M.box((0,floor+.42,zs+.05),(.20,.06,.30),LEATHER,bev=.02)
    # door cards along both inner walls: armrest, a pull, a speaker grille
    for s in(-1,1):
        x=s*(W-.01)
        for zc in([zs+.05] if d['seats']==2 else [zs+.05,zs-.90]):
            M.box((x,floor+.45,zc),(.03,.08,.60),LEATHER if k=='Shahi' else DASH,bev=.01)
            M.box((x,floor+.20,zc+.15),(.02,.14,.16),GRILLE)
            M.box((x,yb-.06,zc),(.025,.025,.70),RIM if k!='Shahi' else GOLD)
    cabin.sw=(SW,math.radians(-22))
    # rear view mirror
    M.box((0,top+.30 if k!='Sahyadri' else top+.55,dz-.15),(.24,.06,.02),GLASS);M.box((0,top+.30 if k!='Sahyadri' else top+.55,dz-.14),(.25,.07,.02),DASH)

def headliner(k,d,M,cr,NS,NK):
    # a cloth lining under the roof and round the pillars, a little inside the glasshouse, so from the seat you see cloth not paint
    belt,bot,wid,z,pw,arch=shape(d);c0,c1=d['cab'];ws,rg=d['ws'],d['rg']
    rows=[];NC=len(cr)-1;n=len(cr[0])
    for i,r in enumerate(cr):
        t=c0+(c1-c0)*i/NC
        if t<rg-.01 or t>ws+.01:continue
        rows.append([(p[0]*.97,p[1]-.025,p[2]) for p in r[NS:n-NS]])
    if len(rows)>1:M.grid(rows,lambda i,j:CLOTH,flip=True)

def cab_cut(k,d,mats):
    # the hollow for the cabin: a box between the doors, from the floor up past the belt, front to rear seats
    belt,bot,wid,z,pw,arch=shape(d);c0,c1=d['cab'];ws,rg=d['ws'],d['rg']
    W=d['W']*wid((c0+c1)/2)*.93;floor=d['sill']+.12;zf=z(ws-.02);zr=z(max(c0+.02,rg-.04)) if k!='Sahyadri' else z(c0+.03)
    M=Mesh();M.box((0,(floor+belt(.5)+.6)/2,(zf+zr)/2),(W*2,belt(.5)+.6-floor,zf-zr),CLOTH);o=M.obj(k+'_cut',mats);return o

def arch_cut(k,d,mats):
    # wheel wells: a short cylinder at each wheel, from outside the body in towards the middle
    M=Mesh();R=d['R']+.06
    for a in d['ax']:
        for s in(-1,1):
            M.cyl((s*(d['W']+.05),d['R'],a),R,.62,TRIM,axis='x',seg=40)
    return M.obj(k+'_arch',mats)

def boolean(o,cutter,op='DIFFERENCE'):
    m=o.modifiers.new('b','BOOLEAN');m.operation=op;m.object=cutter;m.solver='EXACT'
    try:m.material_mode='INDEX'
    except Exception:pass
    bpy.context.view_layer.objects.active=o;o.select_set(True);bpy.ops.object.modifier_apply(modifier=m.name);o.select_set(False)
    bpy.data.objects.remove(cutter,do_unlink=True)

def wheel(k,d,mats):
    M=Mesh();R=d['R'];w=d['tw'];ri=R*(.60 if k=='Sahyadri' else .72);h=w/2
    # tyre: rounded shoulders, tread face, sidewalls into the rim
    prof=[(ri*.98,-h*.92),(R*.86,-h),(R*.97,-h*.86),(R,-h*.6),(R,h*.6),(R*.97,h*.86),(R*.86,h),(ri*.98,h*.92)]
    M.revolve(prof,[TYRE]*7,(0,0,0),seg=48 if True else 24)
    # tread grooves: dark rings round the face
    for o in(-h*.3,h*.3):M.revolve([(R+.002,o-.006),(R+.002,o+.006)],[GRILLE],(0,0,0),seg=48)
    # rim barrel, dish and spokes (outer face at +x; the game mirrors it for the left side)
    M.revolve([(ri,-h*.85),(ri,h*.75),(ri*.93,h*.80)],[GRILLE,RIM],(0,0,0),seg=40)
    M.revolve([(ri*.98,h*.80),(ri*.86,h*.86)],[RIM],(0,0,0),seg=40)
    ns=d['spokes'];sc=CHROME if k=='Shahi' else RIM
    for i in range(ns):
        a=i/ns*math.tau;ca,sa=math.cos(a),math.sin(a)
        rot=Matrix.Rotation(-a,4,'Y')  # around the axle (three x is Blender x)
        if k=='Sahyadri':M.box((h*.78,ri*.5*ca,ri*.5*sa),(.03,ri*.86,.075),sc,rot=Matrix.Rotation(a,4,'X'),bev=.008)
        else:
            tw=.024 if ns>8 else .05
            M.box((h*.84,ri*.52*ca,ri*.52*sa),(.018,ri*.88,tw),sc,rot=Matrix.Rotation(a,4,'X'))
    # hub cap with lug nuts
    M.cyl((h*.84,0,0),ri*.24,.04,CHROME if k!='Vayu' else GRILLE,axis='x',seg=24)
    for i in range(5):
        a=i/5*math.tau;M.cyl((h*.88,ri*.16*math.cos(a),ri*.16*math.sin(a)),.011,.03,CHROME,axis='x',seg=8)
    # brake disc and caliper behind the spokes
    M.cyl((h*.35,0,0),ri*.82,.025,RIM,axis='x',seg=36);M.cyl((h*.36,0,0),ri*.3,.03,GRILLE,axis='x',seg=24)
    M.box((h*.42,ri*.55,-ri*.25),(.07,ri*.45,.11),d['caliper'],rot=Matrix.Rotation(.45,4,'X'),bev=.01)
    return M.obj(k+'_wheel',mats)

def eye(k):
    d=D[k];belt,bot,wid,z,pw,arch=shape(d);c0,c1=d['cab'];W=d['W']*wid((c0+c1)/2)*.93;floor=d['sill']+(.02 if k=='Vayu' else .12)
    roofmax=max(p[1] for p in d['roof']);hs=min(1.,(roofmax-floor-.10)/1.06);dz=z(d['ws']-.02)-.06;zs=dz-(.80 if k=='Vayu' else .95)
    roof=crv(d['roof']);hs=min(hs,(roof((zs-.36)/d['L']+.5)-.06-floor)/1.04)
    y=min(floor+.26*hs+.70,roof((zs-.1)/d['L']+.5)-.10)
    return(-.37*W/.9,y,zs-.10)
def wheel_pos(k,d):
    belt,bot,wid,z,pw,arch=shape(d);out=[]
    for i in range(4):
        a=d['ax'][i>>1];t=a/d['L']+.5;out.append(((-1 if i&1 else 1)*(d['W']*wid(t)-d['tw']/2-.025),d['R'],a))
    return out

# ---- materials: one per palette cell for the previews; on export all faces get the palette picture and a UV per cell
def mats_preview():
    M=[]
    for i,p in enumerate(PAL):
        m=bpy.data.materials.new('c%02d'%i);m.use_nodes=True;n=m.node_tree.nodes['Principled BSDF']
        n.inputs['Base Color'].default_value=(p[0],p[1],p[2],1);n.inputs['Roughness'].default_value=p[3]
        if i in(CHROME,RIM,GOLD):n.inputs['Metallic'].default_value=1
        if p[5]:n.inputs['Coat Weight'].default_value=1;n.inputs['Coat Roughness'].default_value=.05
        if p[4]:n.inputs['Roughness'].default_value=.02;n.inputs['Base Color'].default_value=(.01,.012,.015,1)
        if i in(LAMP,TAIL,GAUGE):n.inputs['Emission Color'].default_value=(p[0],p[1],p[2],1);n.inputs['Emission Strength'].default_value=.6
        M.append(m)
    return M
def palette_uv(o):
    me=o.data;uv=me.uv_layers.new(name='UVMap') if not me.uv_layers else me.uv_layers[0]
    for poly in me.polygons:
        u=(poly.material_index+.5)/NCELL
        for li in poly.loop_indices:uv.data[li].uv=(u,.5)

def build_car(k,mats):
    d=D[k];out={}
    # hi: body with real wells and a hollow cabin, glasshouse, details, cabin, headliner
    M=Mesh();body(k,d,M,True);b=M.obj(k+'_hi',mats)
    boolean(b,arch_cut(k,d,mats));boolean(b,cab_cut(k,d,mats))
    M=Mesh();S=Mesh();cr,NS,NK=glasshouse(k,d,M,True);details(k,d,M,True);cabin(k,d,M,S);headliner(k,d,M,cr,NS,NK);g=M.obj(k+'_hi_parts',mats)
    join(b,[g]);out['hi']=b
    st=S.obj(k+'_steer',mats);sw,tl=cabin.sw;st.location=B(*sw);st.rotation_euler=(tl,0,0);out['steer']=st
    # where the driver's eyes are: an empty the game reads for the inside view
    e=bpy.data.objects.new(k+'_eye',None);e.location=B(*eye(k));bpy.context.collection.objects.link(e);out['eye']=e
    if k=='Shahi':
        # a cockpit on its own (dash, gauges, seats, console, no body) for the inside view of the downloaded traffic cars
        M=Mesh();cabin(k,d,M);c=M.obj('Cockpit',mats);out['cockpit']=c
    # mid: lighter body with wells, glass, the main details, no cabin
    M=Mesh();body(k,d,M,False);m=M.obj(k+'_mid',mats);boolean(m,arch_cut(k,d,mats))
    M=Mesh();glasshouse(k,d,M,False);details(k,d,M,False);g=M.obj(k+'_mid_parts',mats);join(m,[g]);out['mid']=m
    out['wheel']=wheel(k,d,mats)
    for o in out.values():
        if o.type=='MESH' and hasattr(o.data,'shade_smooth_by_angle'):o.data.shade_smooth_by_angle(angle=math.radians(38))
    return out
def join(a,others):
    bpy.ops.object.select_all(action='DESELECT')
    for o in others:o.select_set(True)
    a.select_set(True);bpy.context.view_layer.objects.active=a;bpy.ops.object.join();a.select_set(False)

def clean():
    for o in list(bpy.data.objects):bpy.data.objects.remove(o,do_unlink=True)

clean();MATS=mats_preview();CARS={k:build_car(k,MATS) for k in D}
for k,o in CARS.items():
    print('TRIS',k,{n:sum(len(p.vertices)-2 for p in ob.data.polygons) for n,ob in o.items() if ob.type=='MESH'})

# ---- previews: each car with its wheels on, three-quarter views, plus the driver's view of the Vayu's cabin
def preview():
    sc=bpy.context.scene;sc.render.engine='BLENDER_EEVEE' if 'BLENDER_EEVEE' in [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items] else 'BLENDER_EEVEE_NEXT'
    sc.render.resolution_x,sc.render.resolution_y=1400,800;sc.view_settings.view_transform='AgX' if 'AgX' in [v.identifier for v in sc.view_settings.bl_rna.properties['view_transform'].enum_items] else 'Filmic'
    w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;bg=w.node_tree.nodes['Background'];bg.inputs['Color'].default_value=(.55,.6,.68,1);bg.inputs['Strength'].default_value=.9
    sun=bpy.data.objects.new('sun',bpy.data.lights.new('sun','SUN'));sun.data.energy=3.2;sun.rotation_euler=(math.radians(50),0,math.radians(35));sc.collection.objects.link(sun)
    gm=bpy.data.materials.new('ground');gm.use_nodes=True;gm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.18,.18,.19,1)
    bpy.ops.mesh.primitive_plane_add(size=60);bpy.context.object.data.materials.append(gm)
    cols={'Vayu':(.72,.04,.03),'Shahi':(.06,.08,.14),'Sahyadri':(.22,.28,.21)}
    placed=[]
    for i,(k,o) in enumerate(CARS.items()):
        x=(i-1)*7.0
        for part in('hi',):
            ob=o[part].copy();ob.data=o[part].data.copy();sc.collection.objects.link(ob);ob.location=(x,0,0);placed.append(ob)
            pm=MATS[PAINT].copy();pm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(*cols[k],1);ob.data.materials[PAINT]=pm
        for (px,py,pz) in []:pass
    for i,(k,o) in enumerate(CARS.items()):
      x=(i-1)*7.0
      st=o['steer'].copy();sc.collection.objects.link(st);st.location.x+=x
      for (px,py,pz) in wheel_pos(k,D[k]):
        wb=o['wheel'].copy();sc.collection.objects.link(wb);v=B(px,py,pz);wb.location=(x+v.x,v.y,v.z)
        if px<0:wb.scale=(-1,1,1)
    for o in CARS.values():
        for ob in o.values():ob.hide_render=True
    cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam'));sc.collection.objects.link(cam);sc.camera=cam
    def shot(name,loc,look,lens=50):
        cam.location=loc;d=Vector(look)-Vector(loc);cam.rotation_euler=d.to_track_quat('-Z','Y').to_euler();cam.data.lens=lens
        sc.render.filepath=os.path.join(OUT,name+'.png');bpy.ops.render.render(write_still=True)
    shot('all_front',(9,-17,4.2),(0,0,.7),40)
    shot('all_rear',(-9,15,4.2),(0,0,.7),40)
    for i,k in enumerate(CARS):
        x=(i-1)*7.0;shot(k+'_34',(x+4.6,-5.4,1.6),(x,0,.65),45)
    # the Vayu's cabin from the driver's eyes (driver on the right: three x<0, Blender x<0)
    d=D['Vayu'];belt,bot,wid,z,pw,arch=shape(d);dx=-.37*d['W']*wid(.37)*.93/.9
    for ob in placed:
        if ob.name.startswith('Vayu'):
            # hide the glass for the inside look, as the game will
            ob.data.materials[GLASS]=bpy.data.materials.new('clear');m=ob.data.materials[GLASS];m.use_nodes=True;n=m.node_tree.nodes['Principled BSDF'];n.inputs['Alpha'].default_value=0.0
            try:m.surface_render_method='BLENDED'
            except Exception:pass
    for i,k in enumerate(CARS):
        d=D[k];belt,bot,wid,z,pw,arch=shape(d);x=(i-1)*7.0;e=eye(k)
        for ob in placed:
            if ob.name.startswith(k):ob.data.materials[GLASS]=m
        v=B(*e);shot(k+'_cabin',(x+v.x,v.y,v.z),(x+v.x*.7,v.y-3,v.z-.3),20)
if PREVIEW:preview()

# ---- debug cutaway (only with 'cut' in the arguments): the Vayu from above with the roof clipped away
if 'cut' in argv:
    sc=bpy.context.scene;cam=sc.camera
    for k in ('Vayu','Shahi','Sahyadri'):
        x={'Vayu':-7,'Shahi':0,'Sahyadri':7}[k];top=max(p[1] for p in D[k]['roof'])
        cam.location=(x,0,top+2.2);cam.rotation_euler=(0,0,0);cam.data.lens=28;cam.data.clip_start=2.2+.06
        sc.render.filepath=os.path.join(OUT,k+'_cut.png');bpy.ops.render.render(write_still=True)
        cam.location=(x+3.2,-.4,1.05);d=Vector((x,-.4,.9))-cam.location;cam.rotation_euler=d.to_track_quat('-Z','Y').to_euler();cam.data.lens=24;cam.data.clip_start=2.6
        sc.render.filepath=os.path.join(OUT,k+'_side.png');bpy.ops.render.render(write_still=True)

# ---- export: palette UVs and one material, the cars only
for o in CARS.values():
    for ob in o.values():
        if ob.type=='MESH':palette_uv(ob)
pal=bpy.data.materials.new('pal')
bpy.ops.object.select_all(action='DESELECT')
for o in CARS.values():
    for ob in o.values():
        ob.hide_render=False;ob.select_set(True)
        if ob.type!='MESH':continue
        ob.data.materials.clear();ob.data.materials.append(pal)
        for p in ob.data.polygons:p.material_index=0
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT,'cars.glb'),use_selection=True,export_format='GLB',export_materials='PLACEHOLDER',export_normals=True,export_texcoords=True,export_apply=False,export_yup=True)
print('WROTE',os.path.join(OUT,'cars.glb'))
