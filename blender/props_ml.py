# People for Marine Lines: same generator as props.py, but garments and arms are fused into single smooth skins
# blender -b --factory-startup -P props_ml.py -- out.glb preview.png
import os
s=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'props.py')).read()
def R(a,b,c=1):
    global s
    assert s.count(a)==c,(s.count(a),a[:80]); s=s.replace(a,b)
# softer shoulder line, forearms bent a little forward, hands in front of the thigh
R("P=[(.118,0,1.350),(.172,0,1.322),(.208,.006,1.26),(.222,.012,1.13),(.226,.004,1.06),(.230,-.018,.95),(.234,-.036,.855)]; r=[.030,.052,.047,.041,.038,.033,.023]",
  "P=[(.100,0,1.362),(.158,.002,1.330),(.194,.008,1.26),(.208,.018,1.13),(.213,.010,1.06),(.216,-.030,.955),(.214,-.078,.865)]; r=[.030,.050,.045,.039,.037,.032,.022]; _n0=len(parts)")
R("H=Ve((.234*x*w,-.036,.855)); D=Ve((.02*x,-.10,-.99)).normalized()","H=Ve((.214*x*w,-.078,.865)); D=Ve((-.01*x,-.22,-.97)).normalized()")
R("b=H+D*.02+Ve((0,-.026,0)); loft([(b,.011,.011)","[o.__setitem__('arm',1+(x>0)) for o in parts[_n0:]]; b=H+D*.02+Ve((0,-.026,0)); loft([(b,.011,.011)")
R("((0,0,1.345),.168,.107),((0,.002,1.395),.120,.083),((0,.002,1.422),.066,.062)]","((0,0,1.335),.158,.104),((0,.002,1.380),.118,.084),((0,.004,1.412),.080,.068),((0,.004,1.430),.060,.058)]")
R("(.222*x,-.075,.775),(.244*x,-.075,.775),(.244*x,-.060,.90),(.222*x,-.060,.90)","(.200*x,-.135,.775),(.222*x,-.135,.775),(.222*x,-.112,.90),(.200*x,-.112,.90)")
R("((.089*x,.012,.10),.046,.052),((.089*x,.012,.16),.046,.052)","((.089*x,.011,.07),.053,.060),((.089*x,.011,.17),.052,.059)")
R("def done(name):\n","""def fuse(A,vox,tris,fold=0):
    if not A: return
    c=tuple(A[0].data.color_attributes['Col'].data[0].color)
    for o in A:
        parts.remove(o); ed={}
        for p in o.data.polygons:
            for e in p.edge_keys: ed[e]=ed.get(e,0)+1
        if any(v==1 for v in ed.values()):
            bpy.context.view_layer.objects.active=o; m=o.modifiers.new('s','SOLIDIFY'); m.thickness=.022; m.offset=0; bpy.ops.object.modifier_apply(modifier='s')
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in A]; bpy.context.view_layer.objects.active=A[0]
    if len(A)>1: bpy.ops.object.join()
    o=bpy.context.object
    for t,kw in (('REMESH',dict(mode='VOXEL',voxel_size=vox)),('SMOOTH',dict(factor=.5,iterations=5))):
        m=o.modifiers.new('m',t); [setattr(m,k,v) for k,v in kw.items()]; bpy.ops.object.modifier_apply(modifier='m')
    if fold:
        N=[v.normal.copy() for v in o.data.vertices]
        for v,n in zip(o.data.vertices,N):
            p=v.co; q=Ve((p.x*7+p.z*5,p.y*7,p.z*15)); k=.5+.8*G(p.z-1.02,.10)+.7*G(p.z-1.24,.06)*(abs(p.x)>.11)
            v.co=p+n*fold*k*(noise.noise(q)*1.1-abs(noise.noise(q*1.9))*.9)
    n=sum(len(p.vertices)-2 for p in o.data.polygons); m=o.modifiers.new('m','DECIMATE'); m.ratio=min(1,tris/n); bpy.ops.object.modifier_apply(modifier='m')
    for a in list(o.data.color_attributes): o.data.color_attributes.remove(a)
    at=o.data.color_attributes.new('Col','FLOAT_COLOR','POINT')
    for v in o.data.vertices: b=1 if c[0]>.99 else 1+.08*noise.noise(v.co*9); at.data[v.index].color=(c[0]*b,c[1]*b,c[2]*b,1)
    o.data.materials.clear(); o.data.materials.append(mat)
    for p in o.data.polygons: p.use_smooth=True
    parts.append(o)
def white(o): return all(x>.995 for x in o.data.color_attributes['Col'].data[0].color[:3])
def done(name):
    if name in('Man','Kurta','Saree','Office','Salwar','Worker'):
        fuse([o for o in parts if white(o)],.0105,2600,.0042)
        for k in (1,2): fuse([o for o in parts if o.get('arm')==k and not white(o)],.0042,620)
""")
# South Mumbai street trees: tall, round, dark and dense; gulmohar out of flower (it blooms April to June)
R("G0=(lin(0x2a5230),lin(0x8fb347))","G0=(lin(0x1f3d20),lin(0x5f8a35))")
R("gulT=tree('Gul',(lin(0x35602f),lin(0x9cba4c)),lin(0x6f6253),1.12,.46,[lin(0xe8432a),lin(0xf2662b),lin(0xd9322c)],.46)","gulT=tree('Gul',(lin(0x2b4d25),lin(0x7d9c45)),lin(0x6f6253),1.08,.62)")
R("rainT=tree('Rain',G0,lin(0x5b4638),1,.60)","rainT=tree('Rain',G0,lin(0x5b4638),1,.82)")
R("B.append(((math.cos(a)*1.0*spread,math.sin(a)*1.0*spread,5.0),1.4,flat,Ve((random.random()*50,)*3)))","B.append(((math.cos(a)*1.15*spread,math.sin(a)*1.15*spread,5.25+random.uniform(-.25,.35)),random.uniform(1.35,1.75),flat,Ve((random.random()*50,)*3)))\n    B.append(((random.uniform(-.4,.4),random.uniform(-.4,.4),6.25),1.5,flat,Ve((random.random()*50,)*3)))")
R("leaves(B,420 if far else 9000,.62 if far else .25,pal,mid,fl,ff)","leaves(B,1500 if far else 17000,.36 if far else .15,pal,mid,fl,ff)")
R("(lambda p,n:lerp(pal[0],pal[1],max(0,min(1,.5+.5*n.z)))) if far else dk","dk")
R("lin(0x5f9440)","lin(0x44732f)")
exec(compile(s,'props_ml','exec'))
