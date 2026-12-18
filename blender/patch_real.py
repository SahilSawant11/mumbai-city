# core-real.html: the full South Mumbai map of core.html with the photographic look of marine-real.html.
# Step 1: light, sky, haze, sea, shadows, film curve, and scanned tar / paving / plaster / stone on every street and building.
# Run after patch_core.py. core.html is only read.
import os,re
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); s=open(ROOT+'/core.html').read()
def R(a,b,n=1):
    global s
    c=s.count(a); assert c==n,(c,a[:110]); s=s.replace(a,b)
# ---------------------------------------------------------------- one light for everything
# The page lights its surfaces in display values. LIN turns the finished surface colour into linear light at the very end of every shader,
# which is the same as lighting in linear with the lamps squared up; the film curve in the last pass brings it back.
GL='''
uniform sampler2D tRd,tR2,tPr,tFo,tPl,tSt,tCo,tGr,nRd,nPr,nFo,nPl,nCo;
vec3 LIN(vec3 c){return pow(max(c,vec3(0.)),vec3(2.2));}
float lu(vec3 c){return dot(c,vec3(.3,.6,.1));}
vec3 det(sampler2D t,vec2 p,float av,float sat){vec3 c=texture2D(t,p).rgb/av;return mix(vec3(lu(c)),c,sat);}
// how much more or less sun a bump catches, for flat ground and for walls (T runs along the wall)
float bumpG(sampler2D t,vec2 p,vec3 sun,float k){vec2 m=(texture2D(t,p).xy*2.-1.)*k;return clamp(dot(normalize(vec3(m.x,1.,-m.y)),sun)/max(sun.y,.12),.25,2.1);}
vec3 bumpW(sampler2D t,vec2 p,vec3 n,float k){vec2 m=(texture2D(t,p).xy*2.-1.)*k;vec3 T=vec3(n.z,0.,-n.x);return normalize(n+T*m.x+vec3(0.,m.y,0.));}
'''
R("float fogF(vec3 w){float d=length(w-cameraPosition);return 1.-exp(-pow(d*uFogD,2.));}`;",GL+"`;")
s,n=re.subn(r"gl_FragColor=vec4\(mix\((.+?),uFog,fogF\(vW\)\),",lambda m:"gl_FragColor=vec4(LIN("+m.group(1)+"),",s); print('shaders converted',n); assert n==14 and 'fogF' not in s
R("const cv=$('#c');","THREE.ShaderChunk.fog_fragment='gl_FragColor.rgb=pow(max(gl_FragColor.rgb,vec3(0.)),vec3(2.2));';\nconst cv=$('#c');")
R('<script src="https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/loaders/GLTFLoader.js"></script>','<script src="https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/loaders/GLTFLoader.js"></script>\n<script src="https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/loaders/RGBELoader.js"></script>')
R("const FOG=`","""for(const[k,f,c]of[['tRd','road_d',0x5a5a55],['tR2','road2_d',0x86817e],['tPr','prom_d',0x806c56],['tFo','foot_d',0x726050],['tPl','plaster_d',0xaba3a0],['tSt','stain_d',0x8d816c],['tCo','conc_d',0x898378],['tGr','grass_d',0x6e603e],['nRd','road_n',0x8080ff],['nPr','prom_n',0x8080ff],['nFo','foot_n',0x8080ff],['nPl','plaster_n',0x8080ff],['nCo','conc_n',0x8080ff]]){
  const t=new THREE.DataTexture(new Uint8Array([c>>16,c>>8&255,c&255,255]),1,1,THREE.RGBAFormat);t.needsUpdate=true;U[k]={value:t};   // plain average colour until the scan arrives
  new THREE.TextureLoader().load('assets/real/'+f+'.jpg',q=>{q.wrapS=q.wrapT=THREE.RepeatWrapping;q.anisotropy=8;U[k].value=q})}
U.tSky={value:new THREE.DataTexture(new Uint8Array([200,200,195,255]),1,1,THREE.RGBAFormat)};U.tSky.value.needsUpdate=true;U.uSkyOn={value:0};
// The photographed sky, turned so its sun sits where the page's sun is
new THREE.RGBELoader().setDataType(THREE.HalfFloatType).load('assets/real/sky.hdr',t=>{t.wrapS=THREE.RepeatWrapping;t.minFilter=t.magFilter=THREE.LinearFilter;t.generateMipmaps=false;U.tSky.value=t;U.uSkyOn.value=1});
const FOG=`""")
# ---------------------------------------------------------------- sun, sky and sea
R("S_DAY=new THREE.Vector3(-.74,.50,.45)","S_DAY=new THREE.Vector3(-.80,.36,.48)")
R("day:{zen:0x4f7cae,hor:0xd9dfe0,fog:0xaebbc4,sun:0xffe0b4,amb:0xa2adb8,br:0xc9c6bf,rk:0x8b8780,hs:0xc4d6ec,hg:0x948876,sl:0xffedd2}",
  "day:{zen:0x6a82a0,hor:0xdcd8cc,fog:0xd2cec2,sun:0x9c7f57,amb:0xa3aab2,br:0xc9c6bf,rk:0x8b8780,hs:0xdfe6ee,hg:0xb3a894,sl:0xffe2b8}")
R("sunL.intensity=1.95*(1-n)+.1-.25*d","sunL.intensity=1.95*(1-n)+.1-1.0*d")
R("""lo=mix(lo,mix(vec3(.66,.74,.80),vec3(.92,.86,.74),w),uDay);mi=mix(mi,mix(vec3(.46,.61,.76),vec3(.70,.75,.78),w),uDay);hi=mix(hi,vec3(.27,.46,.70),uDay);tp=mix(tp,vec3(.13,.29,.56),uDay);""",
  """lo=mix(lo,mix(vec3(.84,.83,.80),vec3(1.02,.93,.78),w),uDay);mi=mix(mi,mix(vec3(.74,.80,.86),vec3(.94,.92,.88),w),uDay);hi=mix(hi,vec3(.50,.66,.83),uDay);tp=mix(tp,vec3(.32,.47,.66),uDay);""")
R("uniform vec3 uSun,uSunCol,uZen,uHor,uFog;uniform float uNight,uT;varying vec3 vD;","uniform sampler2D tSky;uniform float uSkyOn;uniform vec3 uSun,uSunCol,uZen,uHor,uFog;uniform float uNight,uT;varying vec3 vD;")
R("smoothstep(.3,.9,uNight);\ngl_FragColor=vec4(c,1.);}`","""smoothstep(.3,.9,uNight);
c=pow(max(c,vec3(0.)),vec3(2.2));if(uSkyOn>.5&&uDay>0.){float az=atan(d.z,d.x)-atan(uSun.z,uSun.x);vec2 q=vec2(fract(az/6.2831853+.6001),.5+asin(clamp(d.y,-1.,1.))/3.1415927);vec3 sk=min(texture2D(tSky,q).rgb,vec3(14.));float sl=dot(sk,vec3(.2126,.7152,.0722));sk=max(mix(vec3(sl),sk,1.55),0.)*mix(vec3(1.),vec3(.86,1.,1.14),smoothstep(.05,.4,d.y)*(1.-smoothstep(1.,4.,sl)));c=mix(c,sk,uDay);}
gl_FragColor=vec4(c,1.);}`""")
R("deep=mix(mix(vec3(.055,.135,.165),vec3(.105,.185,.185),uDay),vec3(.008,.015,.04),uNight)","deep=mix(mix(vec3(.10,.18,.21),vec3(.15,.30,.32),uDay),vec3(.03,.04,.08),uNight)")
R("fr=.05+.95*pow(1.-max(dot(-V,N),0.),4.2)","fr=.12+.88*pow(1.-max(dot(-V,N),0.),3.6)")
R("(1.-smoothstep(.1,.8,uNight));\ngl_FragColor=vec4(c,1.);}`","(1.-smoothstep(.1,.8,uNight));\ngl_FragColor=vec4(LIN(c),1.);}`")
# ---------------------------------------------------------------- open ground
R("vec3 pv=vec3(.50,.475,.46)*(.88+.22*z3)*(1.-.2*jt)*(1.+.12*(hs(floor(gp/1.6))-.5)*nG),er=mix(vec3(.50,.39,.30),vec3(.42,.33,.27),z3)*(.9+.2*vn(gp*3.)),gr=mix(vec3(.27,.36,.19),vec3(.36,.42,.22),vn(gp*1.3))*(.86+.28*vn(gp*5.));",
  "vec3 gs=det(tGr,gp/2.3,.39,.8),pv=vec3(.54,.525,.495)*mix(vec3(1.),det(tCo,gp/3.7,.52,.5)*det(tCo,gp.yx/8.9+.37,.52,.3),.62)*(.88+.2*z3),er=vec3(.47,.40,.32)*gs,gr=mix(vec3(.30,.35,.19),vec3(.38,.40,.23),vn(gp*1.3))*gs;")
R("t.rgb=mix(t.rgb,t.rgb*(.80+.42*vn(gp*.5))*(.9+.2*vn(gp*4.)),gn);}","t.rgb=mix(t.rgb,mix(t.rgb*vec3(.98,.86,.80),vec3(.44,.38,.28),.5*smoothstep(.45,.75,vn(gp*.35)))*gs*(.85+.3*vn(gp*.5)),gn);}")
R("vec3 c=t.rgb*(uAmb*.8+uSunCol*(.3+max(dot(normalize(vN),uSun),0.))*.9*shF(vW+vec3(0.,.06,0.)));","vec3 c=t.rgb*(uAmb*1.08+vec3(.03)+uSunCol*mix((.3+max(dot(normalize(vN),uSun),0.))*.9,.75,uDay)*mix(1.,bumpG(nCo,vW.xz/3.7,normalize(uSun),.8),nG)*shF(vW+vec3(0.,.06,0.)));")
# ---------------------------------------------------------------- roads and pavements
R("uniform vec3 uSunCol,uAmb,uFog;uniform float uNight,uFogD;varying vec4 vR;","uniform vec3 uSun,uSunCol,uAmb,uFog;uniform float uNight,uFogD;varying vec4 vR;")
R("void main(){float u=vR.x,v=vR.y,w=vR.z,k=vR.w,pool=0.;vec3 c;","""float f4(vec2 p){return vn(p)*.5+vn(p*2.03+7.1)*.27+vn(p*4.1+3.7)*.15+vn(p*8.3+1.9)*.08;}
  void main(){float u=vR.x,v=vR.y,w=vR.z,k=vR.w,pool=0.,bu=1.,dV=length(vW-cameraPosition),nB=1.-smoothstep(25.,110.,dV);vec3 c,S0=normalize(uSun);""")
# promenade slabs
a=s.index("float m=(v*.5+.5)*w,nr=1.-smoothstep(14.,55.,"); b=s.index("pool=pow(max(0.,cos(u/25.*3.14159)),4.)"); 
s=s[:a]+"""float m=(v*.5+.5)*w,e=step(m,.5)+step(w-.6,m);e=min(e,1.);vec2 q=vec2(u,m)/2.6;vec3 a=det(tPr,q,.425,.35);float g1=f4(vec2(u,m)*.35),g2=f4(vec2(u,m)*1.3+4.);
    c=mix(vec3(.62,.60,.57)*a,vec3(.66,.64,.60)*det(tCo,vec2(u,m)/2.4,.515,.4),e)*(.82+.36*g1);c*=1.-.16*smoothstep(.54,.70,g2);c*=1.-.18*smoothstep(.80,.86,vn(vec2(u,m)*3.7))*step(.55,vn(vec2(u,m)*.6+8.));bu=mix(1.,bumpG(nPr,q,S0,.9),nB*(1.-e));"""+s[b:]
# footpaths
a=s.index("vec2 t=fract(vW.xz/.9),ft=fwidth(vW.xz/.9);"); b=s.index("    float kb=abs(abs(v)*w*.5-(w*.5-2.35));")
s=s[:a]+"""vec2 q=vec2(u,v*w*.5)/2.2;float g1=f4(vW.xz*.35),g2=f4(vW.xz*1.3+4.);c=vec3(.50,.475,.445)*det(tFo,q,.39,.45)*(.80+.40*g1);c*=1.-.15*smoothstep(.54,.70,g2);bu=mix(1.,bumpG(nFo,q,S0,.9),nB);
"""+s[b:]
R("mix(mix(vec3(.86,.64,.16),vec3(.84,.83,.80),step(-220.,vW.x)*step(vW.x,545.)*step(1950.,vW.z)*step(vW.z,4960.)),vec3(.13,.12,.14),step(.5,fract(u/2.4))),step(kb,.14)*.85)",
  "mix(mix(vec3(.66,.57,.38),vec3(.68,.67,.63),step(-220.,vW.x)*step(vW.x,545.)*step(1950.,vW.z)*step(vW.z,4960.)),vec3(.25,.245,.24),step(.5,fract(u/2.4)))*(.8+.35*g2),step(kb,.14)*.85)")
R("c=mix(vec3(.25,.245,.265),vec3(.84,.82,.78),st*(.6+.4*wr));","c=mix(vec3(.31,.31,.30)*det(tRd,vW.xz/3.4,.35,.3),vec3(.74,.73,.69),st*(.35+.6*wr)*smoothstep(.25,.6,f4(vW.xz*3.)));bu=mix(1.,bumpG(nRd,vW.xz/3.4,S0,.8),nB);")
# tar: two scans blended so the repeat never shows, oil, wheel tracks, trench repairs, dust in the gutter, worn paint
R("c=vec3(.255,.25,.268)*(.93+.14*vn(vW.xz*.13))*(1.+.13*nr*(vn(vW.xz*7.)-.5));\n","""vec2 p=vW.xz;float big=f4(p*.09),md=f4(p*.45+3.);vec3 ra=mix(vec3(1.),max(det(tRd,p/3.4,.35,.3),vec3(.5)),.72),rb=det(tR2,p/5.3,.51,.3);float far=smoothstep(60.,240.,dV);
    c=vec3(.395,.390,.380)*mix(mix(ra,rb*.96,smoothstep(.35,.65,big)),vec3(1.),far*.6)*(.84+.32*md);bu=mix(1.,bumpG(nRd,p/3.4,S0,.8),nB);
    vec2 ce=floor(vec2(u,v*w*.5)/vec2(19.,3.4)),cf=fract(vec2(u,v*w*.5)/vec2(19.,3.4)),cr=vec2(hs(ce+1.),hs(ce+9.)),ee=min(cf-cr*.3-.08,cr*.25+.66-cf)*vec2(19.,3.4);float ed=min(ee.x,ee.y)+(vn(p*6.)-.5)*.08,pt=step(.76,hs(ce+3.));
    c=mix(c,vec3(.25,.25,.252)*(.9+.2*vn(p*30.)),pt*smoothstep(0.,.06,ed)*.65);c*=1.-.22*pt*smoothstep(.06,.0,abs(ed));
    float gt=w*.5-abs(v)*w*.5;c=mix(c,vec3(.46,.43,.39),.45*smoothstep(.9,0.,gt+(md-.5)*1.1));
""")
R("c*=1.-.11*smoothstep(.42,.12,abs(abs(fract(q)-.5)*lw-.85));","float lf=abs(fract(q)-.5)*lw;c*=1.-.06*smoothstep(.42,.12,abs(lf-.85));c*=1.-.15*smoothstep(.5,.0,lf)*smoothstep(.35,.7,f4(vec2(u*.12,q*3.)));")
R("c=mix(c,vec3(.80,.78,.72),mk*fa*(.65+.35*vn(vW.xz*3.)));","c=mix(c,vec3(.74,.73,.69),mk*fa*.9*mix(.30+.70*smoothstep(.24,.50,f4(vW.xz*3.1)+.2*vn(vW.xz*21.)),.9,far));")
a=s.index("  if(k>.5&&k<6.8){float gr2="); b=s.index("  vec3 col=c*(uAmb*1.05+vec3(.04,.04,.07)+uSunCol*.75*shF(vW+vec3(0.,.06,0.)))"); s=s[:a]+s[b:]
R("uSunCol*.75*shF(vW+vec3(0.,.06,0.)))+vec3(1.,.62,.3)*pool","uSunCol*.75*bu*shF(vW+vec3(0.,.06,0.)))+vec3(1.,.62,.3)*pool")
# ---------------------------------------------------------------- everyday buildings
R("  vec3 lt=uAmb*(1.0+.3*vN.y)+vec3(.05,.05,.09)*(1.-uNight*.6)+uSunCol*max(dot(vN,uSun),0.)*1.5*shF(vW+vN*.14);","""  float dW=length(vW-cameraPosition),nW=1.-smoothstep(30.,140.,dW);vec3 Nb=vN;
  if(roof<.5){vec2 wp=vec2(u,v);float big=vn(wp*.16+sd)*.6+vn(wp*.4+sd)*.4;vec3 pl=det(tPl,wp/3.1,.645,.6),st=det(tSt,wp/4.7+sd*.31,.515,.6);base=mix(vec3(lu(base)),base,.86);base*=pl*mix(vec3(1.),st,(.25+.4*smoothstep(.45,.7,big))*(1.-.5*lmk));
    float fy=fract((v-1.)/3.3),run=smoothstep(.42,.78,vn(vec2(u*2.6,v*.10+sd))*.65+vn(vec2(u*9.,v*.35))*.35);base*=1.-.30*run*(.25+.75*smoothstep(.2,1.,fy))*(1.-.6*aa);
    base=mix(base,base*vec3(.74,.71,.66),smoothstep(1.7,.1,v+(big-.5)*1.8)*.8);float pe=smoothstep(.70,.73,vn(wp*.75+sd)*.6+vn(wp*2.1+sd)*.4);base=mix(base,vec3(.64,.62,.585)*pl,pe*.5*(1.-lmk));Nb=normalize(mix(vN,bumpW(nPl,wp/3.1,vN,1.),nW));}
  else base*=mix(vec3(1.),det(tCo,vW.xz/3.3,.515,.5),.8);
  vec3 lt=uAmb*(1.06+.12*vN.y)+vec3(.04,.04,.05)*(1.-uNight*.6)+uSunCol*max(dot(Nb,uSun),0.)*1.5*shF(vW+vN*.14);""")
R("vec3 gs=mix(vec3(.035,.045,.06),vec3(.42,.36,.30)*lt*.35,cu*(1.-aa))+rs2*fz*.8;","vec3 gs=mix(vec3(.13,.145,.15),mix(vec3(.60,.56,.50),vec3(.42,.36,.30),step(.5,h(cell+9.)))*lt*.62,cu*(1.-aa))+rs2*fz*mix(.8,.62,uDay);")
# ---------------------------------------------------------------- the Girgaon / Marine Lines block: brush marks out, plaster in
R("vec3 a=vC,g0=n;","vec3 a=vC,g0=n;float brk=mix(1.,.12,uDay);")
R("+vn(s1*vec2(1.2,6.))*.4,lf)-.5;\n    if(row>-.5)","+vn(s1*vec2(1.2,6.))*.4,lf)-.5;br*=brk;\n    if(row>-.5)")
R("float nd=dot(n,uSun),sh=d<45.?","""if(abs(g0.y)<.6&&row>-1.5){vec3 pl=det(tPl,wq/3.1,.645,.6),st=det(tSt,wq/4.7+seed*.31,.515,.6);float bg=vn(wq*.16+seed),run=smoothstep(.42,.78,vn(vec2(wq.x*2.6,wq.y*.10+seed))*.65+vn(vec2(wq.x*9.,wq.y*.35))*.35);a=mix(vec3(lu(a)),a,.84);a*=mix(pl*mix(vec3(1.),st,.2+.4*smoothstep(.45,.7,bg))*(1.-.24*run),vec3(1.),gl);n=normalize(mix(n,bumpW(nPl,wq/3.1,n,.8),(1.-gl)*(1.-smoothstep(30.,140.,d))));}
    else if(row>-1.5)a*=det(tCo,vW.xz/3.3,.515,.5);
    float nd=dot(n,uSun),sh=d<45.?""")
R("vec3 shade=mix(vec3(.52,.36,.58),vec3(.50,.53,.96),sk)*","vec3 shade=mix(mix(vec3(.52,.36,.58),vec3(.50,.53,.96),sk),mix(vec3(.60,.61,.62),vec3(.64,.69,.76),sk),uDay)*")
R("warm=vec3(1.22,.76,.43)*(1.-smoothstep(.2,.95,uNight));","warm=mix(vec3(1.22,.76,.43),vec3(.98,.84,.62),uDay)*(1.-smoothstep(.2,.95,uNight));")
R("(s0.y-s0.x)*5.5)))*(1.-s);","(s0.y-s0.x)*5.5)))*(1.-s)*(1.-uDay);")
R("c+=a*vec3(.95,.42,.20)*(1.-up)*.16*(1.-s);","c+=a*vec3(.95,.42,.20)*(1.-up)*.16*(1.-s)*(1.-uDay);")
R("ed*mix(.16,.34,s)*(1.-.6*uNight));","ed*mix(.16,.34,s)*(1.-.6*uNight)*(1.-uDay));")
# ---------------------------------------------------------------- landmarks, Marine Drive row, flyovers
R("attribute vec3 aC;varying vec3 vW,vC;void main(){vec4 p=vec4(position*.01,1.);\n    #ifdef USE_INSTANCING\n    p=instanceMatrix*p;","attribute vec3 aC;varying vec3 vW,vC;varying float vI;void main(){vec4 p=vec4(position*.01,1.);vI=0.;\n    #ifdef USE_INSTANCING\n    vI=1.;p=instanceMatrix*p;")
R("uniform vec3 uSun,uSunCol,uAmb,uFog,uZen;uniform float uNight,uFogD;varying vec3 vW,vC;","uniform vec3 uSun,uSunCol,uAmb,uFog,uZen;uniform float uNight,uFogD;varying float vI;varying vec3 vW,vC;")
R("float s1=smoothstep(-.12,.55,dot(n,normalize(uSun)))*shF(vW+n*.42),up1=","""{vec2 wp=wl>.5?vec2(al,vW.y):vW.xz;float paint=(1.-step(vC.r*1.5,vC.b))*(1.-vI),lf=1.-step(vC.r*1.12,vC.g);vec3 pl=wl>.5?det(tPl,wp/3.1,.645,.6)*mix(vec3(1.),det(tSt,wp/4.7,.515,.6),.22+.3*smoothstep(.4,.7,blot)):det(tCo,wp/3.3,.515,.5);c=mix(c,c*pl,paint*lf);c=mix(vec3(lu(c)),c,mix(1.,.88,uDay));
    float run2=smoothstep(.45,.8,vn(vec2(al*2.6,vW.y*.10))*.65+vn(vec2(al*9.,vW.y*.35))*.35)*wl;c*=1.-.24*run2*pale*paint;if(lf<.5&&vI<.5)c=(c*1.5+vec3(.035,.045,.015))*(.72+.56*vn(vW.xz*7.+vW.y*5.))*det(tGr,(wl>.5?vec2(al,vW.y):vW.xz)/1.3,.39,.4);n=normalize(mix(n,wl>.5?bumpW(nPl,wp/3.1,n,.9):n,paint*lf*nr));}
    float s1=smoothstep(-.12,.55,dot(n,normalize(uSun)))*shF(vW+n*.42),up1=""")
R("mix(vec3(.47,.44,.41),vec3(.50,.58,.70),.55+.45*n.y),uDay)*mix(.80,1.,up1)","mix(vec3(.60,.60,.60),vec3(.64,.69,.75),.55+.45*n.y),uDay)*mix(.90,1.,up1)")
R("mix(vec3(1.16,.73,.42),vec3(1.02,.90,.72),uDay)","mix(vec3(1.16,.73,.42),vec3(.95,.82,.61),uDay)",2)
R("vec3(1.,.66,.36)*(.10*(1.-s1)*(1.-up1)+","vec3(1.,.66,.36)*(.10*(1.-uDay)*(1.-s1)*(1.-up1)+")
R("vec3 col=c*(mix(vec3(.48,.38,.52),vec3(.50,.52,.84),.55+.45*n.y)*","c*=abs(n.y)>.6?det(tCo,vW.xz/2.6,.515,.5):det(tCo,vec2(aw,vW.y)/2.6,.515,.5);\n   vec3 col=c*(mix(mix(vec3(.48,.38,.52),vec3(.50,.52,.84),.55+.45*n.y),mix(vec3(.60),vec3(.64,.69,.75),.55+.45*n.y),uDay)*")
R("ex*.85);","ex*.30);")
R("base=mix(base,base*.52,jt*nr);","base=mix(base,base*.76,jt*nr);")
R("base*(uAmb*.75+vec3(.08,.06,.1)),jam)","base*(uAmb*.75+mix(vec3(.08,.06,.1),vec3(.03),uDay)),jam)")
# ---------------------------------------------------------------- built-in materials: plaster and concrete on ledges, stair rooms, sea wall and tetrapods; neutral contact shade; leaves and black cloth that read in shade
R("THREE.Material.prototype.onBeforeCompile=shRecv;","THREE.Material.prototype.onBeforeCompile=shRecv;\nconst shWall=q=>{shRecv(q);for(const k of['tPl','tSt','tCo'])q.uniforms[k]=U[k];q.fragmentShader=q.fragmentShader.replace('void main() {',`uniform sampler2D tPl,tSt,tCo;vec3 dt(sampler2D t,vec2 p,float a){vec3 c=texture2D(t,p).rgb/a;return mix(vec3(dot(c,vec3(.3,.6,.1))),c,.5);}void main() {`).replace('#include <color_fragment>',`#include <color_fragment>\n{vec3 n=normalize(cross(dFdx(vWs),dFdy(vWs)));vec2 w=vec2(vWs.x*n.z-vWs.z*n.x,vWs.y);diffuseColor.rgb*=abs(n.y)>.6?dt(tCo,vWs.xz/2.9,.515):dt(tPl,w/3.1,.645)*mix(vec3(1.),dt(tSt,w/4.7,.515),.42);}`)};\nconst wallL=o=>{const m=new THREE.MeshLambertMaterial(o);m.extensions={derivatives:true};m.onBeforeCompile=shWall;return m};")
R("const vm=k=>{const m=new T3.MeshLambertMaterial({vertexColors:true,side:T3.DoubleSide});m.onBeforeCompile=q=>{shRecv(q);","const vm=(k,mv)=>{const m=new T3.MeshLambertMaterial({vertexColors:true,side:T3.DoubleSide});m.onBeforeCompile=q=>{(mv?shRecv:shWall)(q);")
R("m.customProgramCacheKey=()=>'vm","m.customProgramCacheKey=()=>(mv?'mv':'')+'vm"); R("bM=vm(.06);","bM=vm(.06,1);")   # things that move keep plain paint: the textures are laid out in world space   # station floors, sheds, jetty
R("L1=()=>new THREE.MeshLambertMaterial({color:0xffffff});","L1=()=>wallL({color:0xffffff});")
R("const M0=new THREE.MeshLambertMaterial({color:0xffffff});M0.onBeforeCompile=q=>shRecv(q);","const M0=wallL({color:0xffffff});")
R("gl_FragColor=vec4(.05,.03,.09,e.x*e.y*","gl_FragColor=vec4(.012,.012,.014,e.x*e.y*")
R("color:0x8f9a86,emissive:0x070906","color:0xc9cdb4,emissive:0x0c0e0a")
R("*vec3(1.04,1.,.98),1.-skin);","*vec3(1.04,1.,.98)*1.9,1.-skin);")
R("gl_FragColor=vec4(vec3(1.,.60,.24)*a*(.12+r*1.5)*vF*","gl_FragColor=vec4((1.-uDay)*vec3(1.,.60,.24)*a*(.12+r*1.5)*vF*"); R("fragmentShader:`uniform float uNight,uT;varying vec2 vQ;varying vec3 vW;varying float vF;","fragmentShader:`uniform float uDay,uNight,uT;varying vec2 vQ;varying vec3 vW;varying float vF;")
R("zb.a.push(0,0,9,7)","zb.a.push(0,0,9,6.7)",2)   # junction discs are tar; 7 is the promenade
# ---------------------------------------------------------------- night: round lamp glows, readable unlit streets
R("gl_FragColor=vec4(vC*a*uI*vF*(.16+.84*smoothstep(0.,.5,uNight))*(1.-uDay),1.);}`});","a*=1.-smoothstep(.28,.5,length(q));gl_FragColor=vec4(pow(vC*a*uI*vF*(.16+.84*smoothstep(0.,.5,uNight))*(1.-uDay),vec3(1.7)),1.);}`});")
R("amb:0x1c2038,br:0x3a3550","amb:0x3d4566,br:0x3a3550"); R("hemi.intensity=.82-.42*n+.08*d","hemi.intensity=.82-.22*n+.08*d")
R("pool*uNight*.45;","pool*(k>6.6&&k<6.8?.18:1.)*uNight*.38;")
# ================================================================ step 2: real shapes
# vehicles: textured models with paint, glass, chrome and the photographed sky in the panels
R("const vehLoad=G=>","""const ENV=SKYB+`uniform sampler2D tSky;uniform float uSkyOn;
vec3 envR(vec3 r,vec3 s,float n){vec3 d=normalize(vec3(r.x,max(r.y,.015),r.z)),c=pow(max(skyB(d,s,n),vec3(0.)),vec3(2.2));if(uSkyOn>.5&&uDay>0.){float az=atan(d.z,d.x)-atan(s.z,s.x);c=mix(c,min(texture2D(tSky,vec2(fract(az/6.2831853+.6001),.5+asin(clamp(d.y,-1.,1.))/3.1415927)).rgb,vec3(5.)),uDay);}
return c*mix(vec3(.16,.15,.14),vec3(1.),smoothstep(-.02,.16,r.y));}`;
const RVM={},vTex=(n,k)=>{const u={value:new THREE.DataTexture(new Uint8Array(k?[90,0,0,255]:[128,128,128,255]),1,1,THREE.RGBAFormat)};u.value.needsUpdate=true;new THREE.TextureLoader().load('assets/real/veh/'+n+(k?'_m':'_d')+'.jpg',t=>{t.flipY=false;t.anisotropy=8;u.value=t});return u};
const vehMat=n=>RVM[n]||(RVM[n]=new THREE.ShaderMaterial({uniforms:{...U,uTl:{value:/Bench|Cart/.test(n)||n==='Bus'||n==='Scooter'||n==='Bike'?0:1},vD:vTex(n,0),vM:vTex(n,1)},side:THREE.DoubleSide,vertexShader:`varying vec3 vW,vN,vC;varying vec2 vT;varying float vH;void main(){vec4 p=vec4(position,1.);vec3 n=normal;vC=vec3(1.);vH=position.y;
  #ifdef USE_INSTANCING
  p=instanceMatrix*p;n=mat3(instanceMatrix)*n;
  #endif
  #ifdef USE_INSTANCING_COLOR
  vC=instanceColor;
  #endif
  p=modelMatrix*p;vW=p.xyz;vN=mat3(modelMatrix)*n;vT=uv;gl_Position=projectionMatrix*viewMatrix*p;}`,
 fragmentShader:`uniform sampler2D vD,vM;uniform vec3 uSun,uSunCol,uAmb;uniform float uNight,uT,uTl;varying vec3 vW,vN,vC;varying vec2 vT;varying float vH;${FOG}${NOISE}${SHF}${ENV}
 void main(){vec3 N=normalize(vN),V=normalize(cameraPosition-vW),S=normalize(uSun);if(!gl_FrontFacing)N=-N;vec3 d=texture2D(vD,vT).rgb,m=texture2D(vM,vT).rgb;float pt=smoothstep(.4,.6,m.b),gs=smoothstep(.4,.6,m.g),ro=m.r,nv=max(dot(N,V),0.);
 d=mix(d,d*vC*1.1,pt);float du=smoothstep(.75,.1,vH)*(1.-gs);d=mix(d,vec3(.40,.36,.31),du*.28);ro=mix(ro,.8,du*.5);
 float sh=shF(vW+N*.12+vec3(0.,.04,0.)),oc=mix(.45,1.,smoothstep(.05,.7,vH)*.6+.4*clamp(N.y*.5+.5,0.,1.));
 vec3 c=LIN(d*(uAmb*(.86+.26*N.y)*mix(oc,1.,.3)+vec3(.02)+uSunCol*max(dot(N,S),0.)*1.45*sh));
 float ch=(1.-pt)*(1.-gs)*step(ro,.32)*smoothstep(.35,.6,lu(d)),g=pow(1.-ro,1.5),F=mix(.045,.55,ch)+(1.-mix(.045,.55,ch))*pow(1.-nv,5.);F=mix(F,max(F,.10),gs);vec3 R=reflect(-V,N);
 c=mix(c,envR(R,S,uNight)*mix(1.,.8,du),F*g);float sp=max(dot(R,S),0.);c+=LIN(uSunCol)*(pow(sp,900.)*26.+pow(sp,60.)*.35)*g*sh*(1.-smoothstep(.1,.8,uNight));
 c+=vec3(1.,.07,.03)*step(.5,uTl)*smoothstep(1.5,2.1,d.r/max(max(d.g,d.b),.03))*step(.18,d.r)*(1.-pt)*(1.-gs)*smoothstep(.25,.8,uNight)*1.6;
 gl_FragColor=vec4(c,1.);}`}));
const vehLoad=G=>""")
R("const streetLoad=G=>G.scene.children.slice().forEach(o=>{if(o.geometry)PROPS","const streetLoad=G=>G.scene.children.slice().forEach(o=>{if(o.geometry&&!PROPS[o.name])PROPS")
R("new THREE.InstancedMesh(PROPS[k],M,cp);for(let j=0;j<cp;j++)","new THREE.InstancedMesh(PROPS[k],vehMat(n),cp);for(let j=0;j<cp;j++)")
R("getGLB('models/vehicles-ml.gltf.json?v=1')","getGLB('assets/real/veh/vehicles.glb?v=1')")
R("SZ=[[1.62,.8,3.85,1.4,.6,2.1],[1.5,.8,3.95,1.3,.6,1.6],[2.5,3,10.4,0,0,0],[1.7,.8,4.35,1.4,.6,2.1],[1.78,.95,4.15,1.5,.65,2.6],[1.92,.7,4.5,1.4,.5,1.8],[1.9,.8,5.15,1.4,.6,2.4]]",
  "SZ=[[1.55,.8,3.1,1.4,.6,1.9],[1.7,.8,4.3,1.3,.6,1.6],[2.6,2.7,10.9,0,0,0],[1.72,.8,4.45,1.4,.6,2.1],[1.5,.95,3.45,1.4,.75,2.6],[1.82,.7,4.6,1.4,.5,1.8],[1.75,.7,4.75,1.4,.55,2.2]]")
R("stream(PROPS[k+'Far'],A,320,60,PM2)","stream(PROPS[k+'Far'],A,320,60,vehMat(k))"); R("stream(PROPS[k],A,45,16,PM2)","stream(PROPS[k],A,45,16,vehMat(k))")
R("stream(PROPS[k+'Far'],pk[i],190,90,PM2)","stream(PROPS[k+'Far'],pk[i],190,90,vehMat(k))"); R("stream(PROPS[k],pk[i],34,16,PM2)","stream(PROPS[k],pk[i],34,16,vehMat(k))")
R("for(const k in It){if(PROPS[k+'Far']){stream(PROPS[k+'Far'],It[k],RAD[k],CAP[k]);near[near.length-1].min2=48*48;stream(PROPS[k],It[k],48,60)}","It.Bike=[];RAD.Bike=RAD.Scooter;CAP.Bike=70;CAP.Scooter=110;It.Scooter=It.Scooter.filter((t,i)=>{if((i*7+3)%5<3)return true;It.Bike.push({...t,c:0xffffff});return false});\n  for(const k in It){const vm=k==='Scooter'||k==='Bike'?vehMat(k):undefined,nr=vm?26:48;if(PROPS[k+'Far']){stream(PROPS[k+'Far'],It[k],RAD[k],CAP[k],vm);near[near.length-1].min2=nr*nr;stream(PROPS[k],It[k],nr,vm?24:60,vm)}")
# people: 14 characters with skeletons, motion read from a texture, and their behaviour (blender/real_crowd.js, blender/real_people.py)
CR=open(ROOT+"/blender/real_crowd.js").read().split("//@@\n")
R("const vehLoad=G=>",CR[0]+"""const pplMat=g=>{const i=parseInt(g.name.slice(1));if(PPM[i])return PPM[i];const D={value:new THREE.DataTexture(new Uint8Array([110,90,80,255]),1,1,THREE.RGBAFormat)};D.value.needsUpdate=true;new THREE.TextureLoader().load('assets/real/people/'+i+'.webp?v=2',t=>{t.anisotropy=4;t.format=THREE.RGBAFormat;t.needsUpdate=true;D.value=t});
 const m=PPM[i]=new THREE.ShaderMaterial({uniforms:{...U,...PPU,uHd:{value:new THREE.Vector4(...PPJ.neck[i].map((v,q)=>q===3?v+1:v))},vD:D,uTn:{value:[0,6,10,13].includes(i)?0:1}},side:THREE.DoubleSide,vertexShader:PPV+`varying vec3 vW,vN,vC;varying vec2 vT;varying float vH,vS;void main(){vec3 q,n;pose(q,n);vec4 p=instanceMatrix*vec4(q,1.);vC=vec3(1.);
  #ifdef USE_INSTANCING_COLOR
  vC=instanceColor;
  #endif
  vS=fract(dot(vC,vec3(7.31,3.17,5.73))+length(instanceMatrix[0].xyz)*37.);vH=position.y;p=modelMatrix*p;vW=p.xyz;vN=mat3(modelMatrix)*mat3(instanceMatrix)*n;vT=uv;gl_Position=projectionMatrix*viewMatrix*p;}`,
 fragmentShader:`uniform sampler2D vD;uniform vec3 uSun,uSunCol,uAmb;uniform float uNight,uT,uTn;varying vec3 vW,vN,vC;varying vec2 vT;varying float vH,vS;${FOG}${NOISE}${SHF}
 void main(){vec4 t=texture2D(vD,vT);if(t.a<.45)discard;vec3 N=normalize(vN),V=normalize(cameraPosition-vW),S=normalize(uSun),d=t.rgb;if(!gl_FrontFacing)N=-N;float body=step(vT.x,.664),cl=body*(1.-smoothstep(.8,.95,t.a));
  float av=max(lu(textureLod(vD,vec2(.33,.6),6.).rgb),.12);d=mix(d,vC*clamp(lu(d)/av,.35,1.35)*.8,cl*uTn*step(.4,vS)*smoothstep(.93,.96,vH));
  float sk=1.-cl,nd=dot(N,S),sh=shF(vW+N*.06+vec3(0.,.04,0.)),df=mix(max(nd,0.),max((nd+.25)/1.25,0.),sk*.6),oc=mix(.62,1.,smoothstep(0.,.9,vH));
  vec3 c=d*(uAmb*(.84+.28*N.y)*oc+vec3(.02)+uSunCol*df*1.4*sh);float f=pow(1.-max(dot(N,V),0.),4.);c+=uAmb*f*.10+uSunCol*pow(max(dot(normalize(S+V),N),0.),28.)*.10*sk*sh;gl_FragColor=vec4(LIN(c),1.);}`});m.ppl=true;return m};
const pplDep=()=>PPD||(PPD=new THREE.ShaderMaterial({uniforms:{...U,...PPU,uHd:{value:new THREE.Vector4(0,0,0,0)}},side:THREE.DoubleSide,vertexShader:PPV+`void main(){vec3 q,n;pose(q,n);gl_Position=projectionMatrix*viewMatrix*modelMatrix*instanceMatrix*vec4(q,1.);}`,fragmentShader:`void main(){gl_FragColor=vec4(1.);}`}));
"""+CR[1]+"const vehLoad=G=>")
R("getGLB('models/people-core.gltf.json?v=1')])","getGLB('models/people-core.gltf.json?v=1'),pplLoad()])")
R("walkMat=()=>{const m=","walkMat=g0=>{if(g0)return pplMat(g0);const m=")
R("['ManFar','KurtaFar','SareeFar'].forEach((k,j)=>{","PPF.forEach((k,j)=>{",2)
L=s.split("\n")
def ln(key,subs):
    i=[k for k,l in enumerate(L) if key in l]; assert len(i)==1,(key,len(i)); i=i[0]
    for x,y,n in subs:
        assert L[i].count(x)==n,(key,x,L[i].count(x)); L[i]=L[i].replace(x,y)
ln("people=(S,W,walkMat)=>",[("i%3===j","i%14===j",2),("walkMat(),n","walkMat(g),n",1)])
ln("A=PP.filter(",[("i%3===j","i%14===j",1),("walkMat(),A","walkMat(g),A",1)])
ln("PROPS.ManFar.clone()",[("PROPS.ManFar","PROPS.P4Far",1),("walkMat(),PS","walkMat(pg),PS",1)])
ln("const mkW=(k,n)=>",[("walkMat(),n","walkMat(g),n",1),("PK=['Man','Kurta','Saree','Office','Salwar','Worker']","PK=PPK",1),("NP/6","NP/14",1)])
ln("PM[i%6].setColorAt(i/6|0",[("PM[i%6].setColorAt(i/6|0","PM[i%14].setColorAt(i/14|0",1)])
ln("Math.ceil((NP-i)/6)",[("(NP-i)/6","(NP-i)/14",1)])
ln("h=PN[k%6],m=PM[k%6],j=k/6|0",[("h=PN[k%6],m=PM[k%6],j=k/6|0","h=PN[k%14],m=PM[k%14],j=k/14|0",1)])
ln("peds=dt=>{if(",[("a.ph+=dt*a.v*5","a.ph+=dt*a.v*4.1",1)])
ln("(a.sit?0:Math.abs(Math.sin(a.ph))*.04)",[("+(a.sit?0:Math.abs(Math.sin(a.ph))*.04)","",1)])
ln("const KD=[",[("KD=['Man','Kurta','Saree','Office','Salwar','Worker']","KD=PPK",1),("NC2=366,NW=330","NC2=378,NW=336",1)])
ln("const mkP=(k,cp)=>",[("walkMat(),cp","walkMat(g),cp",1),("mkP(k,14)","mkP(k,8)",1)])
ln("const Q=[];for(let i=0;i<NC2;i++)",[("i<14","i<8",1)])
ln("if(sc&&H3[ty].count<14",[("H3[ty].count<14","H3[ty].count<8",1)])
s="\n".join(L)
R("a.ph+=dt*a.v*6;a.amp=1","a.ph+=dt*a.v*4.8;a.amp=1"); R("a.s+=a.dir*a.v*dt;a.ph+=dt*a.v*5;if(a.s<0","a.s+=a.dir*a.v*dt;a.ph+=dt*a.v*4.1;if(a.s<0")
R("y=hgt(x,z)+.54+Math.abs(Math.sin(a.ph))*.04","y=hgt(x,z)+.54")
# people cast the shadow of the pose they are in
R("hid.length=0;for(const o of scene.children)if((o.isPoints||o.userData.noCast||o===hero)&&o.visible)","hid.length=0;const pl=[];for(const o of scene.children)if((o.isPoints||o.userData.noCast||o===hero||(o.material&&o.material.ppl&&pl.push(o)))&&o.visible)")
R("scene.overrideMaterial=null;for(const o of hid)o.visible=true;","scene.overrideMaterial=null;for(const o of hid)o.visible=true;if(small){const ac=ren.autoClear;ren.autoClear=false;for(const o of pl)if(o.visible&&o.count){const m=o.material;o.material=pplDep();ren.render(o,cm);o.material=m}ren.autoClear=ac}")
# Marine Drive row: buildings with real recesses, balconies, cages, ACs and rooms behind the glass; gardens and gates stay
R("const vehLoad=G=>",open(ROOT+'/blender/real_deco.js').read()+"const vehLoad=G=>")
R("const du=-W/2+rL+(door-f0);","door=f0+W/2-rL;const du=-W/2+rL+(door-f0);")
R("    // garden: low wall with coping","    P.length=K.length=I.length=0;nV=0;b.nt=mdBuild(b,y0);\n    // garden: low wall with coping")
R("const post=()=>{","const post=()=>{mdLOD();")
# trees, palms and hedges leaf by leaf: three distances for trees, two for palms
R("const vehLoad=G=>",open(ROOT+'/blender/real_leaf.js').read()+"const vehLoad=G=>")
R("pplLoad()])","pplLoad(),plantLoad()])"); R("streetLoad(RG);build(C,img)","streetLoad(RG);leafInit();build(C,img)")
R("const treeM=()=>{const m=new","const treeM=()=>leafMt(0),treeOld=()=>{const m=new")
R("const tMat=treeM(),TM=['RainFar','Palm','GulFar','Rain','Gul'].map((k,i)=>{const m=new THREE.InstancedMesh(PROPS[k],tMat,i<3?700:60)",
  "const TC=[600,500,300,46,30,10,6,24],TM=['RainMid','Palm','GulMid','RainFar','GulFar','Rain','Gul','PalmNear'].map((k,i)=>{const m=new THREE.InstancedMesh(PROPS[k],leafMt(k[0]==='R'?2:k[0]==='G'?1:0),TC[i])")
R("const cn=[0,0,0,0,0],R=c.y<250?230*230:0,H2=c.y<60?42*42:0;","const cn=[0,0,0,0,0,0,0,0],R=c.y<250?230*230:0,H2=c.y<60?70*70:0,H3=c.y<40?24*24:0;")
R("if(!t.pm&&d2<H2&&cn[gu?4:3]<60)k=gu?4:3;const near=d2<R&&cn[k]<(k<3?700:60),","if(t.pm){if(d2<H2&&cn[7]<TC[7])k=7}else if(d2<H3&&cn[gu?6:5]<TC[gu?6:5])k=gu?6:5;else if(d2<H2&&cn[gu?4:3]<TC[gu?4:3])k=gu?4:3;const near=d2<R&&cn[k]<TC[k],")
R("stream(PROPS.Palm,MDpalm,520,140,treeM());","stream(PROPS.Palm,MDpalm,520,140,treeM());near[near.length-1].min2=70*70;stream(PROPS.PalmNear,MDpalm,70,26,treeM());")
R("box(u,u+.8,0,h,V0-1.15+rr()*.1,V0-.32+rr()*.1,GD[rr()*3|0])}","box(u+.05,u+.75,0,h-.1,V0-1.05,V0-.42,LN(0x1c2a14))}for(let u=u0+.6;u<u1-.3;u+=1){const p=b.P(u,V0-.73);for(const q of[0,.72])hedgeL.push([p[0],y0+q,p[1],a,.95,.78])}for(const u of[u0+.36,u1-.36]){const p=b.P(u,V0-.73);for(const q of[0,.72])hedgeL.push([p[0],y0+q,p[1],a+Math.PI/2,.8,.78])}")
R("H1.setMatrixAt(i,o.matrix);H1.setColorAt(i,tmp.setHSL(.25+(i%5)*.008,.34,.21+(i%7)*.010));","o.position.y=1.13;o.scale.set(w*.92,.92,1);o.updateMatrix();H1.setMatrixAt(i,o.matrix);H1.setColorAt(i,tmp.setHSL(.25+(i%5)*.008,.30,.105+(i%7)*.005));for(let q=-2.5;q<3;q++)hedgeL.push([x+dx*q*1.02,.84,z+dz*q*1.02,a,w,.74]);for(const q of[-2.72,2.72])for(const k of w>1.5?[-.25,.25]:[0])hedgeL.push([x+dx*q+dz*k*w,.84,z+dz*q-dx*k*w,a+Math.PI/2,.8,.74]);")
R("const post=()=>{mdLOD();","const post=()=>{mdLOD();hedgeLOD();")
R("c*=1.+n2*(legs2*.22*(step(.5,tw)-.5)+tee*.07*kn);hB+=legs2*.0002*step(.5,tw);","n2*=1.-smoothstep(.12,.35,fwidth((b.x*.8+b.y+b.z*.8)*210.));c*=1.+n2*(legs2*.22*(step(.5,tw)-.5)+tee*.07*kn);hB+=legs2*.0002*step(.5,tw)*n2;")
# the player: a realistic body on the old skeleton and clips
R("const heroLoad=G=>","""const heroSkin=n=>{const tx=f=>{const t=new THREE.TextureLoader().load('assets/real/hero/'+f+'.webp?v=1');t.flipY=false;t.anisotropy=8;return t},m=new THREE.MeshStandardMaterial({map:tx(n+'_c'),normalMap:tx(n+'_n'),normalScale:new THREE.Vector2(.9,-.9),skinning:true,side:THREE.FrontSide,roughness:n==='head'?.62:.86,metalness:0,color:0xe6e6ea});
  m.onBeforeCompile=q=>{shStd(q);q.uniforms.uZen=U.uZen;q.fragmentShader=q.fragmentShader.replace('#include <common>','#include <common>\\nvarying vec3 vWs,vBp;uniform vec3 uZen;'+SHF).replace('#include <lights_fragment_end>',`#include <lights_fragment_end>
    {float s=shF(vWs+vec3(0.,.05,0.));reflectedLight.directDiffuse*=s;reflectedLight.directSpecular*=s;reflectedLight.indirectDiffuse*=.82+.18*normal.y;vec3 V=normalize(vViewPosition);reflectedLight.indirectDiffuse+=uZen*pow(1.-max(dot(V,normal),0.),4.)*.10;}`)};return m};
const heroLoad=G=>""")
R("heroMat();HA.meshes.push(o)}","heroSkin(o.material.name==='head'?'head':'body');HA.meshes.push(o)}")
R("getGLB('models/hero-core.gltf.json?v=1')","getGLB('assets/real/hero/hero.glb?v=1')")
R("cl*uTn*step(.4,vS)","cl*uTn*step(uTs,vS)"); R("uTn:{value:[0,6,10,13].includes(i)?0:1}}","uTn:{value:[0,6,10,13].includes(i)?0:1},uTs:{value:i===7?-1:.4}}"); R("uniform float uNight,uT,uTn;","uniform float uNight,uT,uTn,uTs;")
# ================================================================ step 3: street things
R("const vehLoad=G=>",open(ROOT+'/blender/real_street.js').read()+"const vehLoad=G=>")
R("new THREE.TextureLoader().load('assets/real/veh/'+n","new THREE.TextureLoader().load('assets/real/'+(/Cart|Bench|Crow|Pigeon/.test(n)?'prop/':'veh/')+n")
R("pplLoad(),plantLoad()","pplLoad(),plantLoad(),getGLB('assets/real/prop/props.glb?v=1').then(g=>g.scene.children.forEach(o=>{if(o.geometry)PROPS[o.name]=o.geometry}))")
R("leafInit();build(C,img)","leafInit();streetKit();build(C,img)")
R("solid(p.x-p.nx*.1,p.z-p.nz*.1,p.a,1.25,3.2,y+.77)","solid(p.x-p.nx*.1,p.z-p.nz*.1,p.a,1.25,4.6,y+.77)")
R("const vm=k==='Scooter'||k==='Bike'?vehMat(k):undefined","const vm=/Scooter|Bike|Cart|Bench/.test(k)?vehMat(k):k==='Bin'||k==='Rail'?mdMat('c'):undefined")
R("stream(PROPS[k],It[k],nr,vm?24:60,vm)}else stream(PROPS[k],It[k],RAD[k],CAP[k])}","stream(PROPS[k],It[k],nr,vm?24:60,vm)}else stream(PROPS[k],It[k],RAD[k],CAP[k],vm)}")
# lamp posts
a0=s.index("     const gp=[new THREE.CylinderGeometry(.09,.17,11.5,7)"); b0=s.index("     [K1,H1,...gp].forEach(",a0)
s=s[:a0]+"     const gp=[PROPS.KIT.twin].map(g=>{const m=new THREE.InstancedMesh(g,mdMat(),twin.length);twin.forEach(([x,z,a],i)=>{o.position.set(x,.5,z);o.rotation.set(0,a,0);o.scale.set(1,1,1);o.updateMatrix();m.setMatrixAt(i,o.matrix)});return m});\n"+s[b0:]
R("new THREE.InstancedMesh(gk,lm(0xffffff),hedge.length*4)","new THREE.InstancedMesh(PROPS.KIT.kerb,mdMat('c'),hedge.length*4)")
R("tmp.set(q%2?0x232327:0xe9e7e1)","tmp.set(q%2?0x2e2d2c:0xd9d5ca)")
R("new THREE.InstancedMesh(new THREE.CylinderGeometry(.1,.16,10,6).translate(0,5,0),poleM,posts.length/3)","new THREE.InstancedMesh(PROPS.KIT.one,mdMat(),posts.length/3)")
R("new THREE.BoxGeometry(1.9,.12,.12).translate(.95,9.9,0)","new THREE.BoxGeometry(.01,.01,.01)")
R("stream(g,LP,330,500);","stream(PROPS.KIT.road,LP,330,500,mdMat('c'));")
R("else if(r<.16)put('Bin',ix,iz,a);continue}","else if(r<.16)put('Bin',ix,iz,a);else if(r<.36)put('Bench',ix,iz,a);continue}")
R("  It.Bike=[];RAD.Bike=RAD.Scooter;","  spaceCarts(It,MDR,onRoad,promP,promW0);It.Bike=[];RAD.Bike=RAD.Scooter;")
# very dark brown hair went red in direct sun
R("  vec3 c=d*(uAmb*(.84+.28*N.y)*oc","  {float hl=lu(d);d=mix(d,vec3(hl)*vec3(1.1,1.,.9),sk*smoothstep(.26,.12,hl)*.85);}\n  vec3 c=d*(uAmb*(.84+.28*N.y)*oc")
R(".replace('#include <lights_fragment_end>',`#include <lights_fragment_end>\n    {float s=shF(vWs+vec3(0.,.05,0.))",(".replace('#include <map_fragment>','#include <map_fragment>\\nfloat hl=dot(diffuseColor.rgb,vec3(.3,.59,.11));'+(n==='head'?'diffuseColor.rgb=mix(diffuseColor.rgb,vec3(hl)*vec3(1.1,1.,.9),smoothstep(.26,.12,hl)*.85);':''))"+".replace('#include <lights_fragment_end>',`#include <lights_fragment_end>\n    {float s=shF(vWs+vec3(0.,.05,0.))"))
# people next to the camera were cut open by its near limit (2 m): closer on foot, and a soft fade right at the lens
R("mFinal.uniforms.uN.value=cam.near;","{const n=walk.on&&cam.position.y<14?.4:2;if(cam.near!==n){cam.near=n;cam.updateProjectionMatrix()}}mFinal.uniforms.uN.value=cam.near;")
R("void main(){vec4 t=texture2D(vD,vT);if(t.a<.45)discard;vec3 N=normalize(vN)","void main(){vec4 t=vT.x>.9997?vec4(mix(vec3(.02),vec3(.25,.3,.36)*(.25+uNight*3.),step(.5,vT.y)),1.):texture2D(vD,vT);if(t.a<.45||distance(cameraPosition,vW)<.75+.7*fract(52.98*fract(dot(gl_FragCoord.xy,vec2(.0671,.00584)))))discard;vec3 N=normalize(vN)")
# sea wall in worn concrete
R("m.onBeforeCompile=q=>shRecv(q);const w=new THREE.Mesh(g,m);w.frustumCulled=false;scene.add(w)}\n    // tetrapods","const w=toMd(new THREE.Mesh(g,m));w.frustumCulled=false;scene.add(w)}\n    // tetrapods")
R("  // people on the pavements, recycled around the camera\n","  streetExtras({twin,MDR,promP,promW0,isLand,inB,onRoad,solid,WL});\n  // people on the pavements, recycled around the camera\n")
R("if(crowd)crowd(dt);","if(crowd)crowd(dt);if(birds)birds(Math.min(dt,.05),performance.now()/1e3);")
# tail lights read the lens colour before the dust goes on
R("float du=smoothstep(.75,.1,vH)*(1.-gs);d=mix(d,vec3(.40,.36,.31),du*.28);","vec3 d0=d;float du=smoothstep(.75,.1,vH)*(1.-gs);d=mix(d,vec3(.40,.36,.31),du*.28);")
R("smoothstep(1.5,2.1,d.r/max(max(d.g,d.b),.03))*step(.18,d.r)*(1.-pt)","smoothstep(1.25,1.6,d0.r/max(max(d0.g,d0.b),.03))*step(.30,d0.r)*(1.-pt)")
# what people do: the promenade gets its own crowd, the older one keeps the other promenades
R("const NP=n?Math.min(1500,n*5):0","const NP=promW0?Math.min(1500,promW0*5):0"); R("P.push({i:rnd()*n|0,","P.push({i:rnd()*promW0|0,")
R("  streetExtras({twin,MDR,promP","  mdPeople=mdCrowd({promP,promW0,objTop,onRoad});\n  streetExtras({twin,MDR,promP")
R("if(crowd)crowd(dt);if(birds)","if(crowd)crowd(dt);if(mdPeople)mdPeople(dt);if(birds)")
R("new Float32Array(cp*2),2));m.frustumCulled","new Float32Array(cp*4),4));m.frustumCulled")
R("h.geometry.attributes.aP.setXY(n,a.ph,amp);sc=0}","pSet(h.geometry.attributes.aP,n,a,amp);sc=0}")
R("m.setMatrixAt(j,co.matrix);m.geometry.attributes.aP.setXY(j,a.ph,amp)}","m.setMatrixAt(j,co.matrix);pSet(m.geometry.attributes.aP,j,a,amp)}")
R("   crowd=(dt,first)=>{","   let pdt=.016;const pSet=(at,n,a,amp)=>{if(a.wk==null)a.wk=Math.random()<.14?7:1;const p=co.position,d=(p.x-cam.position.x)**2+(p.z-cam.position.z)**2;at.setXYZW(n,a.ph,amp>.5?a.wk:8,d<1600?heedHero(a,p.x,p.y,p.z,co.rotation.y,pdt):0,1)};\n   crowd=(dt,first)=>{pdt=Math.min(dt,.05);")
R("sc&&walk.on&&(co.position.x-c.x)**2+(co.position.z-c.z)**2<2.9*2.9","sc&&walk.on&&(co.position.x-c.x)**2+(co.position.z-c.z)**2<.6*.6")
# ---------------------------------------------------------------- last pass: no ink, no brush; haze, bloom, film curve
a=s.index("const mFinal=shm("); b=s.index("let bw=1,bh=1,rs=1,ftA=16")
old=s[a:b]; i=old.index("vec2 ud=(floor("); j=old.index("for(int i=0;i<2;i++){vec2 o=(i==0?"); k=old.index("float wet=1.-"); l=old.index("// painted finish"); head=old[:i]; mid=old[i:j]+old[k:l]
head=head.replace("vec3 fxaa(vec2 uv)","vec3 LIN(vec3 c){return pow(max(c,vec3(0.)),vec3(2.2));}\nvec3 TX(vec2 p){return sqrt(clamp(texture2D(tS,p).rgb,0.,24.));}\nvec3 fxaa(vec2 uv)")
f0=head.index("vec3 fxaa(vec2 uv)"); head=head[:f0]+re.sub(r"texture2D\(tS,((?:[^()]|\([^()]*\))*)\)\.rgb",r"TX(\1)",head[f0:])
head=head.replace("void main(){","AGXvoid main(){").replace("c=max(c+clamp(df*.55,-.12,.12),0.);}","c=max(c+clamp(df*.35,-.10,.10),0.);c*=c;}")
mid=mid.replace("for(int i=0;i<6;i++){float aa=an+float(i)*1.0472*.5","for(int i=0;i<10;i++){float aa=an+float(i)*.31416").replace("*.52;for","*.31;for").replace("ao/=6.;c*=1.-.62*ao","ao/=10.;c*=1.-.5*ao")
mid=mid.replace("mix(uFog,uZen,clamp(Rr.y*1.6,0.,1.))*.9","LIN(mix(uFog,uZen,clamp(Rr.y*1.6,0.,1.)))")
AGX="""float lu3(vec3 c){return dot(c,vec3(.2126,.7152,.0722));}
vec3 agx(vec3 c){const mat3 a=mat3(.856627153315983,.137318972929847,.11189821299995,.0951212405381588,.761241990602591,.0767994186031903,.0482516061458583,.101439036467562,.811302368396859),b=mat3(1.1271005818144368,-.1413297634984383,-.14132976349843826,-.11060664309660323,1.157823702216272,-.11060664309660294,-.016493938717834573,-.016493938717834257,1.2519364065950405),S=mat3(.6274,.0691,.0164,.3293,.9195,.0880,.0433,.0113,.8956),Q=mat3(1.6605,-.1246,-.0182,-.5876,1.1329,-.1006,-.0728,-.0083,1.1187);
c=a*(S*c);c=clamp((log2(max(c,vec3(1e-10)))+12.47393)/16.5,0.,1.);vec3 x2=c*c,x4=x2*x2;c=15.5*x4*x2-40.14*x4*c+31.96*x4-6.868*x2*c+.4298*x2+.1191*c-.00232;
c=pow(max(c,vec3(0.)),vec3(1.22));c=mix(vec3(dot(c,vec3(.2126,.7152,.0722))),c,1.22);c=b*c;c=pow(max(c,vec3(0.)),vec3(2.2));return clamp(Q*c,0.,1.);}
"""
end="""{vec3 P=wp(vU),D=normalize(P-uCam),S1=normalize(uSun);float s0=max(dot(D,S1),0.),dk=1.-smoothstep(.1,.9,uNight);vec3 hz=LIN(skyB(normalize(vec3(D.x,.02,D.z)),S1,uNight))*mix(1.,.92,uDay)+vec3(1.,.72,.42)*(pow(s0,6.)*.22+pow(s0,60.)*.4)*dk;
 if(d<24000.){float hh2=exp(-max(0.,(P.y+uCam.y)*.5)/600.);c=mix(c,hz,(1.-exp(-pow(d/mix(3400.,4300.,uDay),1.15)))*hh2);}else c=mix(c,hz,.75*uDay*exp(-max(D.y,0.)*11.));}
c=mix(c,texture2D(tB,vU).rgb*1.6+c,mix(.10,.16,uNight));
c*=mix(mix(1.45,3.0,smoothstep(.1,.9,uNight)),1.95,uDay);vec2 q=vU-.5;c*=1.-.5*dot(q,q);c=mix(vec3(lu3(c)),c,mix(.86,1.,max(uDay,smoothstep(.2,.8,uNight))));c=agx(c);c=mix(c,c*c*(3.-2.*c),.2);
c=mix(c*12.92,1.055*pow(max(c,vec3(0.)),vec3(.41666))-.055,step(.0031308,c));
c+=(hh(vU*1000.+fract(uT))-.5)*.016;
gl_FragColor=vec4(clamp(c,0.,1.),1.);}`);
"""
s=s[:a]+head.replace("AGXvoid",AGX+"void")+mid+end+s[b:]
R("max(c*.25-.8,0.)","min(max(c*.25-1.1,0.),vec3(8.))")
s=re.sub(r"<title>.*?</title>","<title>Mumbai, South Mumbai core</title>",s,count=1)
# by day the glow of sunlit walls is close to neutral (it painted dark hair red); at night lamps keep their colour
R("c=mix(c,texture2D(tB,vU).rgb*1.6+c,mix(.10,.16,uNight));","{vec3 gl=texture2D(tB,vU).rgb;gl=mix(vec3(dot(gl,vec3(.25,.6,.15))),gl,mix(.25,1.,uNight));c=mix(c,gl*1.6+c,mix(.075,.16,uNight));}")
# ================================================================ step 3: better evenings
# lamps: a small hot core with a soft falloff; lamps too far to cover a pixel get dimmer instead of piling up into a blob
R("varying vec3 vC;varying float vF;\nvoid main(){vec4 mv=modelViewMatrix*vec4(position,1.);float d=-mv.z;gl_PointSize=","varying vec3 vC;varying float vF,vE;\nvoid main(){vec4 mv=modelViewMatrix*vec4(position,1.);float d=-mv.z;vE=min(1.,uSize*437./d);gl_PointSize=")
R("uniform float uStreak,uI,uNight,uDay;varying vec3 vC;varying float vF;","uniform float uStreak,uI,uNight,uDay;varying vec3 vC;varying float vF,vE;")
R("exp(-dot(q,q)*14.)+exp(-dot(q,q)*160.);\na*=1.-smoothstep(.28,.5,length(q));","(exp(-dot(q,q)*420.)*2.2+.085/(dot(q,q)*30.+.10))*pow(max(0.,1.-length(q)*2.),1.3);\na*=mix(.35,1.,vE)*vE;")
# bloom: a second, much wider blur under the tight one
R("rtA=mkRT(0),rtB=mkRT(0);","rtA=mkRT(0),rtB=mkRT(0),rtC=mkRT(0),rtD=mkRT(0);")
R("tB:{value:rtA.texture},","tB:{value:rtA.texture},tB2:{value:rtC.texture},")
R("uniform sampler2D tS,tD,tB;","uniform sampler2D tS,tD,tB,tB2;")
R("vec3 gl=texture2D(tB,vU).rgb;","vec3 gl=texture2D(tB,vU).rgb*.6+texture2D(tB2,vU).rgb*.8;")
R("rtA.setSize(bw,bh);rtB.setSize(bw,bh);","rtA.setSize(bw,bh);rtB.setSize(bw,bh);{const a=Math.max(1,bw>>2),b=Math.max(1,bh>>2);rtC.setSize(a,b);rtD.setSize(a,b)}")
R("  quad.material=mFinal;ren.setRenderTarget(null);","""  {const w=rtC.width,h=rtC.height,B=(i,o,x,y)=>{mBlur.uniforms.tI.value=i.texture;mBlur.uniforms.uDir.value.set(x,y);quad.material=mBlur;ren.setRenderTarget(o);ren.render(qs,qc)};
    B(rtA,rtD,1/w,0);B(rtD,rtC,0,1/h);B(rtC,rtD,2.2/w,0);B(rtD,rtC,0,2.2/h)}
  quad.material=mFinal;ren.setRenderTarget(null);""")
# puddles: keep looking past a near miss, and blur the reflection in both directions
R("if(abs(q.w-ld(uv))>.12+d*.012)break;","if(abs(q.w-ld(uv))>.12+d*.012){t*=1.27;continue;}")
R("*(1.+t*.35),1.,9.);for(int k=0;k<7;k++){float o=float(k)-3.;sc+=min(texture2D(tS,uv+uPx*br*vec2(mod(float(k),2.)*.8-.4,o)).rgb,3.);}rc=mix(sc/7.,","*(1.+t*.35),1.2,12.);for(int k=0;k<14;k++){float o=sqrt((float(k)+.5)/14.),an2=float(k)*2.39996;sc+=min(texture2D(tS,uv+uPx*br*o*vec2(cos(an2)*1.5,sin(an2)*3.4)).rgb,3.);}rc=mix(sc/14.,")
# street lamps light cars and people from above, and slide over paint and glass
SL="""float nt=smoothstep(.2,.9,uNight),lp=.45+.75*vn(vW.xz*.07+3.);vec3 sl=vec3(1.,.60,.30)*nt*lp;"""
R("*smoothstep(.25,.8,uNight)*1.6;\n gl_FragColor=vec4(c,1.);}`","*smoothstep(.25,.8,uNight)*1.6;\n "+SL+"""c+=LIN(d)*sl*(.02+.12*max(N.y,0.)+.03*(1.-abs(N.y)))*oc;
 {vec2 lq=R.xz/max(R.y,.15)*.55+vW.xz*.10,lf=fract(lq)-.5;c+=sl*exp(-dot(lf,lf)*70.)*smoothstep(.12,.35,R.y)*g*(F+.05)*3.5;}
 gl_FragColor=vec4(c,1.);}`""")
R("*.10*sk*sh;gl_FragColor=vec4(LIN(c),1.);}`});m.ppl=true;","*.10*sk*sh;"+SL+"gl_FragColor=vec4(LIN(c)+LIN(d)*sl*(.07+.17*max(N.y,0.)+.05*(1.-abs(N.y))),1.);}`});m.ppl=true;")
# paving was as bright as a floodlit stage at night
R("*smoothstep(0.,w,m)*1.3+.42;}","*smoothstep(0.,w,m)*1.15+.34;}")
# sunset: less violet, more warm haze into blue
R("vec3 lo=mix(vec3(.78,.50,.56),","vec3 lo=mix(vec3(.86,.62,.55),"); R("mi=mix(vec3(.46,.40,.66),","mi=mix(vec3(.58,.51,.62),"); R("hi=mix(vec3(.20,.27,.56),","hi=mix(vec3(.28,.37,.57),"); R("tp=vec3(.085,.16,.40);","tp=vec3(.13,.22,.40);")
R("amb:0x5f68a4","amb:0x70769a"); R("amb:0x3d4566","amb:0x3b404e"); R("dusk:{zen:0x3a44a0","dusk:{zen:0x566a94")
# tar: cracks less black
R("max(det(tRd,p/3.4,.35,.3),vec3(.5)),.72)","max(det(tRd,p/3.4,.35,.3),vec3(.66)),.66)")
# far buildings at night: separate lit and dark window clusters, never smaller than a couple of pixels, instead of one even glow
R("  col+=on*wc*(1.1+.9*r)*(.7+.6*uNight);","""  vec3 em=on*wc*(1.1+.9*r)*(.7+.6*uNight);float aN=aa*smoothstep(.15,.8,uNight);
  if(aN>0.){vec2 cs=exp2(ceil(log2(max(fw*1.6,vec2(1.))))),cl=floor(g/cs);float q1=h(cl+vec2(sd*.917,3.)),q2=h(cl.yx+sd*.31);vec3 w2=mix(vec3(1.,.64,.30),vec3(.78,.86,1.),step(.84,q2));em=mix(em,w2*wall*(.05+step(.76,q1)*(.30+.55*q2)),aN);}
  col+=em;""")
# the player stands under the same street lamps as everyone else
R("*pow(1.-max(dot(V,normal),0.),4.)*.10;}`)};return m};\nconst heroLoad","""*pow(1.-max(dot(V,normal),0.),4.)*.10;
    float up=dot(normal,normalize((viewMatrix*vec4(0.,1.,0.,0.)).xyz));reflectedLight.indirectDiffuse+=diffuseColor.rgb*vec3(1.,.66,.38)*smoothstep(.2,.9,uNight)*(.22+.30*max(up,0.)+.10*(1.-abs(up)));}`)};return m};\nconst heroLoad""")
R("uniform vec3 uZen;'+SHF).replace('#include <map_fragment>'","uniform vec3 uZen;uniform float uNight;'+SHF).replace('#include <map_fragment>'")
s=s.replace("m.onBeforeCompile=q=>{shStd(q);q.uniforms.uZen=U.uZen;q.fragmentShader","m.onBeforeCompile=q=>{shStd(q);q.uniforms.uZen=U.uZen;q.uniforms.uNight=U.uNight;q.fragmentShader")
# lamp streaks on the sea: soft ragged edges broken up by ripples, not solid white bars
R("float a=exp(-vQ.x*vQ.x*3.2)*pow(max(0.,1.-vQ.y*vQ.y),1.1),r=","float qx=vQ.x+(vn(vec2(vW.x*.5-uT*.4,vW.z*1.4+uT*.3))-.5)*.9*(1.-vQ.x*vQ.x),a=exp(-qx*qx*5.)*pow(max(0.,1.-vQ.x*vQ.x),1.5)*pow(max(0.,1.-vQ.y*vQ.y),1.6),r=")
R("*a*(.12+r*1.5)*vF*","*a*(.03+r*r*.42)*vF*")
# ================================================================ step 4: Nariman Point
R("  for(let i=trees.length-3;i>=0;i-=3)if(inMD(trees[i],trees[i+1],.5))trees.splice(i,3);\n",open(ROOT+'/blender/real_infill.js').read()+"  for(let i=trees.length-3;i>=0;i-=3)if(inMD(trees[i],trees[i+1],.5))trees.splice(i,3);\n")
R("  yard.forEach(([x,z,k,al,a,r])=>{","  infill.forEach(([k,x,z,a])=>put(k,x,z,a,k==='Cart'||k==='Tea'?AW[Math.abs(x*7+z|0)%AW.length]:0xffffff));\n  yard.forEach(([x,z,k,al,a,r])=>{")
# towers after dark: offices lit in runs along a floor, some warm, some tube light; walls less violet
R("gl_FragColor=vec4(LIN(col),1.);}`});\n  const lmG=","""float ow=step(vC.r*1.12,vC.b)*step(max(vC.r,max(vC.g,vC.b)),.34)*step(abs(n.y),.3)*(1.-vI)*step(3900.,vW.z)*step(4.,vW.y);
    if(ow*uNight>.12){vec3 fn=normalize(cross(dFdx(vW),dFdy(vW)));vec2 pc=floor(vec2((abs(fn.x)>abs(fn.z)?vW.z:vW.x)/2.4,vW.y/3.5));float r1=hs(vec2(floor(pc.x/4.),pc.y*1.7)),r2=hs(pc+3.7),r3=hs(vec2(pc.y,floor(pc.x/12.)+5.));col=mix(col,mix(vec3(1.,.76,.46),vec3(.80,.92,1.),step(.62,r3))*(.50+.45*r2)*(.8+.3*rm),step(.60,r1)*step(.18,r2)*smoothstep(.12,.8,uNight));}
    gl_FragColor=vec4(LIN(col),1.);}`});\n  const lmG=""")
R("*mix(.90,1.,up1)*mix(1.,.34,uNight);","*mix(.90,1.,up1)*mix(vec3(1.),vec3(.38,.36,.33),uNight);")
# ================================================================ step 5: Wankhede rebuilt (blender/wankhede.py): solid parts to match, tall at the ends, low at the sides
R("f=(r,t)=>[x+Math.cos(t)*r*.97,z-Math.sin(t)*r*1.03];for(const[r0,r1,h]of[[78,86,9],[86,95,20],[95,103,26]])","f=(r,t)=>[x+Math.cos(t)*r,z-Math.sin(t)*r],dg=k*10+5;for(const[r0,r1,h]of dg>55&&dg<151||dg>221&&dg<347?[[72,84,6],[84,96,21],[96,108,32]]:[[72,83,6],[83,93.5,14],[93.5,97,26]])")
s=s.replace("landmarks-core.json?v=1","landmarks-core.json?v=2")
# ================================================================ step 6: tidy terraces, fewer and more varied people, life behind the windows
R("Man:[.4,.4],Kurta:[.4,.4],Saree:[.4,.4]},Rf={};for(const k in X)Rf[k]=[];","Man:[.4,.4],Kurta:[.4,.4],Saree:[.4,.4]},Rf={};for(const k in X)Rf[k]=[];Object.assign(X,{Lift:[2.5,2],Perg:[2.5,1.7],Acs:[1.8,.5]});for(const k of['Solar','SolarFar']){const c=PROPS[k]&&PROPS[k].attributes.color;if(c&&!c.dk){c.dk=1;for(let i=0;i<c.count;i++)if(c.getZ(i)>c.getX(i)*1.25)c.setXYZ(i,c.getX(i)*.45,c.getY(i)*.38,c.getZ(i)*.30)}}const NB=[],posh=(x,z)=>x<1250&&z>2850||MDR.some(b=>Math.hypot(b.x-x,b.z-z)<230);")
R("     const low=h<32,want=",open(ROOT+'/blender/real_roofs.js').read()+"     const low=h<32,want=")
R("low?['Tarp','Tarp','Tarp','Shed','Shed','Line','Line','Tank','Junk','Cot','Pots','Dish','Dish']:['Line','Line','Solar','Solar','Tank','Dish','Pots','Pots','Cot','Tarp','Junk']","low?['Tarp','Shed','Line','Line','Tank','Solar','Solar','Pots','Pots','Pots','Cot','Dish','Dish']:['Line','Solar','Solar','Solar','Tank','Dish','Pots','Pots']")
R("   [fm,tm].forEach(m=>{m.frustumCulled=false;m.userData.noCast=true;","""   {const nm=new THREE.InstancedMesh(new THREE.BoxGeometry(1,1,1).translate(0,.5,0),wallL({color:0xffffff}),NB.length);NB.forEach(([x,y,z,w,h,d,a,c],i)=>{fo.position.set(x,y,z);fo.rotation.set(0,a,0);fo.scale.set(w,h,d);fo.updateMatrix();nm.setMatrixAt(i,fo.matrix);nm.setColorAt(i,tmp.set(c))});nm.frustumCulled=false;scene.add(nm);details.push(nm)}
   [fm,tm].forEach(m=>{m.frustumCulled=false;m.userData.noCast=true;""")
# roof surfaces: less grime inland, pale laid tiles on the Marine Drive row
R("rc*vec3(.62,.60,.62),smoothstep(.50,.72,","rc*vec3(.80,.78,.78),smoothstep(.50,.72,")
R("col('#8b857a'));\n  P.box(-3, 2, H","col('#c9bfae'));\n  P.box(-3, 2, H")
R(" float mt=step(.75,vK.a),wl=1.-smoothstep(.3,.7,abs(N.y));vec3 d=vK.rgb;"," float mt=step(.75,vK.a),wl=1.-smoothstep(.3,.7,abs(N.y));vec3 d=vK.rgb;if(N.y>.97&&y>18.){vec2 tq=vT/.6,tb=abs(fract(tq)-.5);d*=.93+.12*h2(floor(tq)+3.);d*=1.-.20*nr*step(.472,max(tb.x,tb.y));d=mix(d,vec3(.63,.36,.26)*(.9+.2*h2(floor(tq))),step(.62,vI)*.75);}")
# a person seen in a room: p in metres from the floor under the feet, w 0..1 walking, t stride
NF="""
float prs(vec2 p,float w,float t){float s=sin(t)*w,b=.015;p.y-=abs(cos(t))*w*.03;float a=1.-smoothstep(.10,.10+b,length((p-vec2(0.,1.60))*vec2(1.12,.92)));a=max(a,step(abs(p.x),.045)*step(1.4,p.y)*step(p.y,1.52));
 float tw=mix(.15,.205,smoothstep(.85,1.38,p.y))*(1.-smoothstep(1.36,1.48,p.y)*.75);a=max(a,(1.-smoothstep(tw,tw+b,abs(p.x)))*step(.82,p.y)*step(p.y,1.48));
 float l=clamp((.86-p.y)/.86,0.,1.);a=max(a,(1.-smoothstep(.075,.075+b,min(abs(p.x-.07-s*.30*l),abs(p.x+.07+s*.30*l))))*step(0.,p.y)*step(p.y,.87));
 float m=clamp((1.40-p.y)/.62,0.,1.);return max(a,(1.-smoothstep(.045,.045+b,min(abs(p.x-.215-.03*m+s*.22*m),abs(p.x+.215+.03*m+s*.22*m))))*step(.80,p.y)*step(p.y,1.41));}
// x 0..1 across the room, y walking now, z stride angle: walks over, waits, walks back
vec3 prw(float t,float r){float q=fract(t/(9.+9.*r)+r*7.31),a=clamp(q/.28,0.,1.),b=clamp((q-.5)/.28,0.,1.),w=smoothstep(0.,.05,a)*smoothstep(1.,.95,a)+smoothstep(0.,.05,b)*smoothstep(1.,.95,b);return vec3(a-b,w,(a-b)*11.);}"""
R("return s;}`;\n// Sky: a painted monsoon sunset.","return s;}"+NF+"`;\n// Sky: a painted monsoon sunset.")
# Marine Drive rooms: someone crossing or standing in most lit ones, a television here and there, shadows on drawn curtains
R("  float cu=smoothstep(.22,.3,lu(vK.rgb)),fo=","""  float fg=0.,tv=step(.86,h2(id+2.2+vI*9.))*lit;em=mix(em,rc*vec3(.45,.62,1.)*uNight*(.35+.5*vn(vec2(uT*2.3,id.x*7.+id.y)))*fall,tv);
  if(dV<150.&&h2(id+5.9+vI*13.)<.30+.35*lit){float pr=h2(id+1.3+vI*23.);for(int k=0;k<2;k++){if(k==1&&pr<.6)break;float q=fract(pr*(5.7+float(k)*3.1));vec3 m=prw(uT,q);float zp=.55+1.5*fract(q*9.7),tp=zp/D.z;vec2 p=f+D.xy*tp;p.x-=.5+(cs.x-1.)*mix(.15+.7*q,m.x,step(.35,q));float wk=m.y*step(.35,q);p.x+=.02*sin(uT*1.1+q*40.)*(1.-wk);
    float a=tp<tm?prs(p/(.94+.1*q),wk,m.z):0.;vec3 sc=.5+.45*cos(6.283*(fract(q*17.)+vec3(0.,.33,.67)));sc=mix(vec3(lu(sc)),sc,.42)*(.72+.28*smoothstep(-.25,.2,p.x-0.));sc=p.y>1.47?(p.y>1.64?vec3(.05,.04,.035):vec3(.42,.27,.18)):p.y<.86?vec3(.16,.17,.22):sc*.75;inn=mix(inn,sc*(uAmb*.7+uSunCol*.12),a);em=mix(em,sc*lamp*max(lit,tv*.4)*uNight*.75,a);fg=max(fg,a);}}
  float cu=smoothstep(.22,.3,lu(vK.rgb)),fo=""")
R("em=mix(em,cc*lamp*lit*uNight*.55,cu);","em=mix(em,cc*lamp*lit*uNight*.55*(1.-.55*fg),cu);")
# every other building: simpler figures on the far side of the pane
R("uniform float uNight,uFogD;varying vec3 vW,vN,vC;varying vec2 vUV,vB;\n  float h(vec2 p)","uniform float uNight,uFogD,uT;varying vec3 vW,vN,vC;varying vec2 vUV,vB;\n  float h(vec2 p)")
R("jam=0.,fr=0.;\n","jam=0.,fr=0.,fg=0.;\n")
R("fr=win*(1.-jam)*mix(m1,m2,lmk)*(1.-gl)*nearW;on*=1.-max(jam,fr);}","""fr=win*(1.-jam)*mix(m1,m2,lmk)*(1.-gl)*nearW;on*=1.-max(jam,fr);
    float nP=1.-smoothstep(.03,.07,max(fw.x,fw.y)),q=h(cell+vec2(sd*.37,5.));if(nP>0.&&lmk<.5&&q<.42){q=fract(q*23.7);vec3 m=prw(uT,q);float wk=m.y*step(.3,q);vec2 p=f*vec2(3.2,3.3)+du/.32*(.5+.5*q);p.x-=.45+2.3*mix(.2+.6*q,m.x,step(.3,q));p.x+=.02*sin(uT*1.2+q*40.)*(1.-wk);fg=prs(p,wk,m.z)*win*(1.-jam)*(1.-fr)*nP;}}""")
R("  col+=em;\n  if(shop>0.)","  {float q=h(cell+sd*.7);vec3 sc=mix(vec3(.55,.5,.44),.4+.35*cos(6.283*(q+vec3(0.,.33,.67))),.6);col=mix(col,sc*(uAmb*.55+uSunCol*.12),fg*.85);em*=1.-.82*fg;}\n  col+=em;\n  if(shop>0.)")
# people: half as many on the pavements; nearly everyone gets their own clothes, trousers, skin and hair
R("NC2=378,NW=336","NC2=126,NW=112")
R("const CL=[0xf1efe9,0x1c1d22,0x2b2d35,0xd9d5cb,0x6f7a63,0x8f9bb0,0xb9563c,0x3a4a6b,0xc9b79c,0xe7c14f,0x7e6aa0,0x9fc0c4,0xf1efe9,0x26272d];","const CL=PCL;")
R("varying vec2 vT;varying float vH,vS;void main(){vec3 q,n;pose(q,n);","varying vec2 vT;varying float vH,vS;varying vec4 vQ;void main(){vec3 q,n;pose(q,n);")
R("length(instanceMatrix[0].xyz)*37.);vH=position.y;","length(instanceMatrix[0].xyz)*37.);{float e=floor(vS*4096.);vQ=fract(vec4(.6180,.7549,.5698,.8191)*e+vec4(.1,.3,.7,.9));}vH=position.y;")
R("varying vec2 vT;varying float vH,vS;${FOG}${NOISE}${SHF}\n void main(){vec4 t=vT.x>.9997?","""varying vec2 vT;varying float vH,vS;varying vec4 vQ;${FOG}${NOISE}${SHF}
 vec3 hue(vec3 c,float a){const vec3 k=vec3(.57735);float q=cos(a);return max(c*q+cross(k,c)*sin(a)+k*dot(k,c)*(1.-q),0.);}
 void main(){vec4 t=vT.x>.9997?""")
R("cl*uTn*step(uTs,vS)*smoothstep(.93,.96,vH));","""cl*uTn*step(uTs,vS)*smoothstep(.93,.96,vH));
  {float nd0=1.-smoothstep(14.,40.,distance(cameraPosition,vW)),up=smoothstep(.93,.96,vH)*cl*uTn;d*=1.-up*nd0*step(vQ.x,.22)*.45*smoothstep(.35,.45,abs(fract(vH*13.)-.5));
   vec3 tr=vQ.y<.22?vec3(.12,.13,.17):vQ.y<.42?vec3(.22,.29,.42):vQ.y<.58?vec3(.55,.47,.35):vQ.y<.70?vec3(.33,.34,.34):vQ.y<.80?vec3(.36,.27,.20):vec3(-1.);if(tr.x>=0.)d=mix(d,tr*clamp(lu(d)/max(lu(textureLod(vD,vec2(.33,.3),6.).rgb),.1),.5,1.5),cl*uTn*(1.-smoothstep(.90,.95,vH))*.9);
   d=mix(d,mix(vec3(lu(d)),hue(d,(vQ.z-.5)*3.2),.62)*(.70+.5*vQ.x),cl*(1.-uTn));}""")
R("sk*smoothstep(.26,.12,hl)*.85);}","sk*smoothstep(.26,.12,hl)*.85);float ha=sk*smoothstep(1.48,1.58,vH);d=mix(d,d*mix(vec3(.66,.60,.56),vec3(1.16,1.12,1.08),vQ.w),sk*smoothstep(.16,.30,hl));d=mix(d,vec3(.42,.41,.40)*(.5+2.2*hl),ha*smoothstep(.24,.12,hl)*step(.86,vQ.z));}")
R("uTs:{value:i===7?-1:.4}","uTs:{value:i===7?-1:.06}")
# the tint was lost whenever a mesh without colours compiled this shader first: always declare it, and invent a colour where there is none
i=s.index("const pplMat=g=>"); j=s.index("const pplDep=",i); b=s[i:j]
for a,c in [("vertexShader:PPV+`varying vec3 vW,vN,vC;","vertexShader:`#ifndef USE_INSTANCING_COLOR\nattribute vec3 instanceColor;\n#endif\n`+PPV+`varying vec3 vW,vN,vC;"),("#ifdef USE_INSTANCING_COLOR\n  vC=instanceColor;\n  #endif","vC=instanceColor;if(dot(vC,vC)<1e-5){float e=length(instanceMatrix[0].xyz)*61.;vC=mix(vec3(.5),.5+.4*cos(6.283*(e+vec3(0.,.33,.67))),.55)*(.45+.8*fract(e*3.7));}")]:
    assert b.count(a)==1,a[:40]; b=b.replace(a,c)
s=s[:i]+b+s[j:]
R("build(C,img);slim();","build(C,img);scene.traverse(m=>{if(m.isInstancedMesh&&m.material.ppl&&!m.instanceColor)m.instanceColor=new THREE.InstancedBufferAttribute(new Float32Array(m.instanceMatrix.count*3),3)});slim();")
# ================================================================ step 7: inland windows: a lit room with depth, or a glowing curtain, instead of a white pane
R("jam=0.,fr=0.,fg=0.;\n","jam=0.,fr=0.,fg=0.;vec3 rm=vec3(0.);\n")
R("fg=prs(p,wk,m.z)*win*(1.-jam)*(1.-fr)*nP;}}","""fg=prs(p,wk,m.z)*win*(1.-jam)*(1.-fr)*nP;}
    if(on>0.&&lmk<.5){float q1=h(cell*1.3+sd*.41),q2=h(cell.yx+sd*1.9),q3=h(cell+sd*2.3);vec3 D=vec3(dot(vd,tg)*su,vd.y,vn0),cs=vec3(3.2,3.3,3.2+1.6*q2),o=vec3(f*cs.xy,0.);
      vec3 tt=vec3(((D.x>0.?cs.x:0.)-o.x)/(abs(D.x)<1e-3?1e-3:D.x),((D.y>0.?cs.y:0.)-o.y)/(abs(D.y)<1e-3?1e-3:D.y),cs.z/D.z);float tm=min(tt.x,min(tt.y,tt.z));vec3 hp=o+D*tm;
      vec3 wl=q1<.3?vec3(.62,.72,.66):q1<.55?vec3(.74,.62,.50):q1<.8?vec3(.76,.72,.62):vec3(.60,.66,.74),rc=tm==tt.y?(D.y>0.?vec3(.82,.80,.76):vec3(.34,.27,.21)):wl;
      if(tm==tt.z){float cb=step(abs(hp.x-.75-1.6*q2),.55)*step(hp.y,2.05),pc=step(abs(hp.x-2.5+1.6*q2),.34)*step(abs(hp.y-1.75),.26);rc=mix(rc,vec3(.30,.20,.13)*(.8+.5*step(.04,abs(hp.x-.75-1.6*q2))),cb);rc=mix(rc,vec3(.22,.27,.30)+.35*q3,pc*(1.-cb));}
      if(tm==tt.x)rc=mix(rc,vec3(.36,.25,.17),step(abs(hp.z-cs.z*.55),.5)*step(hp.y,.85+1.2*q3));
      vec3 lp=vec3(1.6,3.0,1.5),ld=hp-lp;float tube=step(q3,.34),fl=1./(1.+.42*dot(ld,ld));vec3 lc=tube>.5?vec3(.80,.92,1.):q3<.8?vec3(1.,.74,.44):vec3(1.,.60,.30);
      rm=rc*lc*(.20+1.15*fl);rm+=lc*1.5*(tube>.5?step(abs(hp.y-2.75),.045)*step(abs(hp.x-1.6),.6)*step(tt.z,tm+1e-4):smoothstep(.20,.10,length(hp.xz-lp.xz))*step(tt.y,tm+1e-4)*step(0.,D.y));
      float dr=step(.66,q2),sw=.28+.10*q3,fo=.80+.20*sin(u*38.+sin(u*7.)*2.),sc2=max(dr,step(sw,abs(f.x-.5))*step(.35,q1));vec3 cc=q3<.35?vec3(.80,.42,.22):q3<.6?vec3(.74,.66,.48):q3<.8?vec3(.42,.58,.50):vec3(.72,.36,.34);
      rm=mix(rm,cc*lc*fo*(.50+.30*smoothstep(1.4,.2,length(f-vec2(.5,.62))*2.)),sc2);rm*=1.-.10*sin(q1*40.);}}""")
R("vec3 em=on*wc*(1.1+.9*r)*(.7+.6*uNight);","vec3 em=on*wc*(.42+1.05*pow(h(cell+sd*3.1),1.6))*(.7+.6*uNight);em=mix(em,on*rm*(.68+.80*uNight),nearW*(1.-lmk)*(1.-aa));")
# ================================================================ step 8: trees from the air, and Wankhede under lights
# far crowns: one lumpy, ragged-edged mound of leaves instead of a smooth gem; far palms get fronds
R("canM=new THREE.InstancedMesh(new THREE.IcosahedronGeometry(1,0),new THREE.MeshLambertMaterial({color:0xffffff}),nt);","""canM=new THREE.InstancedMesh((()=>{const g0=new THREE.IcosahedronGeometry(1,2).attributes.position,mp=new Map(),vp=[],ix=[];for(let i=0;i<g0.count;i++){const v=[g0.getX(i),g0.getY(i),g0.getZ(i)],k=v.map(x=>Math.round(x*1e3)).join();if(!mp.has(k)){mp.set(k,vp.length/3);vp.push(...v)}ix.push(mp.get(k))}const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(vp,3));g.setAttribute('normal',new THREE.Float32BufferAttribute(vp.slice(),3));g.setIndex(ix);const P=g.attributes.position,N=g.attributes.normal,L=[];for(let i=0;i<11;i++){const a=i*2.4,y=i<7?.12+.1*(i%3):.62,q=Math.sqrt(1-y*y);L.push([Math.cos(a)*q,y,Math.sin(a)*q])}
      for(let i=0;i<P.count;i++){const x=P.getX(i),y=P.getY(i),z=P.getZ(i);let b=-1;for(const l of L)b=Math.max(b,x*l[0]+y*l[1]+z*l[2]);const k=.56+.56*Math.pow(Math.max(0,b),6);P.setXYZ(i,x*k,y<0?y*k*.45:y*k*1.12,z*k);N.setXYZ(i,x,y*1.5+.25,z)}return g})(),
      new THREE.ShaderMaterial({uniforms:U,side:THREE.DoubleSide,extensions:{derivatives:true},vertexShader:`#ifndef USE_INSTANCING_COLOR
attribute vec3 instanceColor;
#endif
varying vec3 vW,vN,vC,vO;void main(){vO=position;vC=instanceColor;vec4 w=modelMatrix*instanceMatrix*vec4(position,1.);vW=w.xyz;vec3 s=vec3(length(instanceMatrix[0].xyz),length(instanceMatrix[1].xyz),length(instanceMatrix[2].xyz));vN=normalize(mat3(instanceMatrix)*(normal/max(s*s,vec3(1e-8))));gl_Position=projectionMatrix*viewMatrix*w;}`,
      fragmentShader:`uniform vec3 uSun,uSunCol,uAmb;uniform float uNight;varying vec3 vW,vN,vC,vO;${FOG}${NOISE}${SHF}
      void main(){vec3 N=normalize(vN),V=normalize(cameraPosition-vW),S=normalize(uSun);float px=length(fwidth(vW)),fi=1.-smoothstep(.35,1.6,px);vec2 a=vW.xz*1.5+vW.y*vec2(.9,-.7),b=vW.xz*.62+vW.y*.5;float n1=vn(a),n2=vn(b+9.),n3=vn(a*2.7+3.);
      float ed=abs(dot(N,V));if(ed<.10+.50*n1*n2+.18*(n3-.5)*fi)discard;if(n1*.6+n3*.4<.22*fi)discard;
      N=normalize(N+(vec3(vn(a+21.),vn(a+37.),vn(a+53.))-.5)*(.7+.6*fi));float up=clamp(vO.y*1.2+.25,0.,1.),ao=mix(.42,1.,up)*mix(.50,1.15,n2)*mix(.45,1.1,smoothstep(.62,1.02,length(vec3(vO.x,vO.y*(vO.y<0.?2.2:.9),vO.z))));
      vec3 d=mix(vec3(.27,.36,.12),vec3(.40,.45,.17),fract(vC.r*97.+vC.g*41.))*(.80+.40*n3*fi+.2*n1);float nl=dot(N,S),sh=shF(vW+S*.6);
      vec3 c=LIN(d*(uAmb*(.78+.26*N.y)*ao+vec3(.012)+uSunCol*max((nl+.3)/1.3,0.)*1.25*sh*mix(.55,1.,ao)))+LIN(d)*vec3(1.,.62,.30)*smoothstep(.2,.9,uNight)*.05*(1.2-up);gl_FragColor=vec4(c,1.);}`}),nt),
    plF=(()=>{const P=[],N=[],I=[];for(let f=0;f<11;f++){const a=f*2.4,c=Math.cos(a),q=Math.sin(a),e=.5-(f%3)*.35;for(let i=0;i<=4;i++){const t=i/4,r=t*2.9*(.85+.15*(f%2)),y=r*e*(1-t*.5)-t*t*1.5,w=.34*Math.sin(Math.PI*(.12+.86*t));for(const z of[-1,1]){P.push(c*r-q*w*z,y-.10*w,q*r+c*w*z);N.push(c*.3,.95,q*.3)}const k=2*i;if(i)I.push(f*10+k-2,f*10+k-1,f*10+k+1,f*10+k-2,f*10+k+1,f*10+k)}}
      const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(P,3));g.setAttribute('normal',new THREE.Float32BufferAttribute(N,3));g.setIndex(I);const m=new THREE.InstancedMesh(g,new THREE.MeshLambertMaterial({color:0x6b7a3a,side:THREE.DoubleSide}),Math.max(1,nt));m.count=0;m.frustumCulled=false;m.userData.noCast=true;scene.add(m);return m})();""")
R("o.updateMatrix();canM.setMatrixAt(i,o.matrix)}\n    TM.forEach","o.updateMatrix();if(t.pm){o.scale.setScalar(1e-4);o.updateMatrix();canM.setMatrixAt(i,o.matrix);o.position.y=t.y+8.6*t.s;o.scale.setScalar(t.s*q)}else{o.position.y-=r*.12;o.scale.set(r*1.32*q,r*1.12*q,r*1.32*q)}o.updateMatrix();if(t.pm){if(t.pi==null)t.pi=plF.count++;plF.setMatrixAt(t.pi,o.matrix)}else canM.setMatrixAt(i,o.matrix)}\n    TM.forEach")
R("if(ch)trunkM.instanceMatrix.needsUpdate=canM","if(ch)trunkM.instanceMatrix.needsUpdate=plF.instanceMatrix.needsUpdate=canM")
# floodlights: four masts shining inwards on field and stands, and on anybody standing there
FL="""
// Wankhede's four masts: light arriving at p with normal n
vec3 fld(vec3 p,vec3 n){vec2 q=p.xz-vec2(611.,3439.);float r=length(q);if(r>110.)return vec3(0.);float m=(1.-smoothstep(91.,93.4,r))*(1.-smoothstep(37.,39.,p.y))+.10*step(93.,r)*step(.4,n.y),s=0.;
 for(int i=0;i<4;i++){float a=i==0?.8378:i==1?2.7402:i==2?3.7350:6.1785;vec3 L=normalize(vec3(611.+cos(a)*113.,63.,3439.-sin(a)*113.)-p);s+=max(dot(n,L),0.)*.8+.10;}
 return vec3(.93,.98,1.)*s*m;}"""
R("return s;}"+NF+"`;","return s;}"+NF+FL+"`;")
i=s.index("const lmMat=new THREE.ShaderMaterial"); j=s.index("const lmG=k=>",i); b=s[i:j]; a="gl_FragColor=vec4(LIN(col),1.);}`});"; assert b.count(a)==1
b=b.replace(a,"vec3 fo=LIN(col);if(uNight>.15){float on=smoothstep(.3,.85,uNight);vec2 wq=vW.xz-vec2(611.,3439.);fo+=LIN(c)*fld(vW,n)*.46*on;if(dot(wq,wq)<120.*120.&&vW.y>46.)fo+=gl*vec3(5.,5.4,6.)*on;}gl_FragColor=vec4(fo,1.);}`});")
s=s[:i]+b+s[j:]
R("vec3 sl=vec3(1.,.60,.30)*nt*lp;c+=LIN(d)*sl*","vec3 sl=vec3(1.,.60,.30)*nt*lp;c+=LIN(d)*fld(vW,N)*nt*.5;c+=LIN(d)*sl*")
R("vec3 sl=vec3(1.,.60,.30)*nt*lp;gl_FragColor=vec4(LIN(c)+LIN(d)*sl*","vec3 sl=vec3(1.,.60,.30)*nt*lp;gl_FragColor=vec4(LIN(c)+LIN(d)*fld(vW,N)*nt*.5+LIN(d)*sl*")
# halos round the lamp banks and the haze they light up above the ground
R("  // ---- The row itself: curved balconies","""  if(LM3.Wankhede){const g=new THREE.BufferGeometry(),P=[],Z=[],y0=hgt(611,3439)+.5;for(const d of[48,157,214,354]){const a=d*Math.PI/180;P.push(611+Math.cos(a)*111.6,y0+57,3439-Math.sin(a)*111.6);Z.push(34,1)}P.push(611,y0+26,3439);Z.push(230,.085);g.setAttribute('position',new THREE.Float32BufferAttribute(P,3));g.setAttribute('aZ',new THREE.Float32BufferAttribute(Z,2));
    const m=new THREE.Points(g,new THREE.ShaderMaterial({uniforms:U,transparent:true,depthWrite:false,blending:THREE.AdditiveBlending,vertexShader:`attribute vec2 aZ;uniform float uPR;varying float vA;void main(){vec4 p=viewMatrix*modelMatrix*vec4(position,1.);vA=aZ.y;gl_Position=projectionMatrix*p;gl_PointSize=min(aZ.x*projectionMatrix[1][1]*400.*uPR/max(1.,-p.z),900.);if(aZ.y<.5)vA*=smoothstep(140.,260.,-p.z);}`,
      fragmentShader:`uniform float uNight;varying float vA;void main(){float r=length(gl_PointCoord-.5)*2.,f=max(0.,1.-r);float g=vA>.5?f*f*f*.30+pow(f,14.)*1.6:f*f;gl_FragColor=vec4(vec3(.82,.91,1.)*g*vA*smoothstep(.3,.85,uNight),1.);}`}));m.frustumCulled=false;m.renderOrder=5;scene.add(m)}
  // ---- The row itself: curved balconies""")
# ================================================================ step 9: cricket grounds, games on them, and a crowd at Wankhede
R("  const cuts=(a,b,c,d)=>{const o=[],f=(p,q,s)=>",open(ROOT+'/blender/real_grounds.js').read()+"  const cuts=(a,b,c,d)=>{const o=[],f=(p,q,s)=>")
R("fragmentShader:`uniform sampler2D uTex,uTex2;uniform vec4 uB2;uniform vec3 uSun,uSunCol,uAmb,uFog;","fragmentShader:`uniform sampler2D uTex,uTex2;uniform vec4 uB2,uOv[32];uniform vec3 uSun,uSunCol,uAmb,uFog;")
R("   t.rgb=mix(t.rgb,mix(t.rgb*vec3(.98,.86,.80),vec3(.44,.38,.28),.5*smoothstep(.45,.75,vn(gp*.35)))*gs*(.85+.3*vn(gp*.5)),gn);}","""   if(gn>.01){float px=length(fwidth(gp)),f1=1.-smoothstep(.15,.7,px),w1=vn(gp*.045+8.),w2=vn(gp*.16+31.),w3=vn(gp*.9)*f1+.5*(1.-f1);vec3 g=t.rgb*vec3(.93,.86,.82)*(.86+.24*w1)*(.92+.16*w2);g=mix(g,vec3(.47,.42,.27),.42*smoothstep(.50,.78,w1*.45+w2*.35+w3*.2));
     for(int i=0;i<32;i++){vec4 o=uOv[i];if(o.z<1.)break;vec2 q=gp-o.xy;float r=length(q);if(r>o.z+1.)continue;float ca=cos(o.w),sa=sin(o.w);q=vec2(q.x*ca+q.y*sa,q.y*ca-q.x*sa);float in1=1.-smoothstep(o.z-.6,o.z,r),s=smoothstep(-.12,.12,sin(q.x*3.14159/5.2));
      vec3 m=mix(vec3(.275,.365,.185),vec3(.335,.43,.225),s)*(.90+.2*w2)*(.94+.12*w3);m=mix(m,vec3(.47,.42,.27),.34*smoothstep(.5,.8,w1*.5+w2*.5));
      vec2 b=abs(q);float sq=(1.-smoothstep(12.2,13.4,b.x+w2))*(1.-smoothstep(11.6,12.8,b.y+w2));m=mix(m,vec3(.47,.44,.27)*(.9+.2*w3),sq*.75);
      float ln=q.x/3.3,id=floor(ln+.5),st=step(abs(ln-id),.42)*step(b.x,11.4)*step(b.y,11.1),fr=hs(vec2(id,o.x));m=mix(m,mix(vec3(.60,.50,.34),vec3(.72,.63,.47),fr)*(.92+.16*w3),st*(id==0.?1.:.35+.5*fr));
      float run=exp(-pow((b.y-15.)/6.,2.))*exp(-pow(q.x/1.5,2.));m=mix(m,vec3(.56,.46,.32),run*.65);m=mix(m,vec3(.53,.44,.30),.55*(1.-smoothstep(1.,3.2,length(vec2(q.x,b.y-9.)))));
      float lw=max(.07,px*.45),al=min(1.,.07/lw*1.6);m=mix(m,vec3(.90,.89,.84),al*step(b.x,1.4)*min(1.,step(abs(b.y-8.84),lw)+step(abs(b.y-10.06),lw)));
      float lb=max(.14,px*.6),rb=abs(r-o.z+1.6);m=mix(m,vec3(.92,.91,.86),min(1.,.14/lb*1.8)*(1.-smoothstep(lb*.7,lb,rb)));
      float rc=abs(length(vec2(q.x,max(b.y-10.06,0.)))-min(27.4,o.z*.48));m=mix(m,vec3(.90,.89,.84),.8*min(1.,.16/lb)*step(rc,lb)*step(.5,fract(atan(q.y,q.x)*9.)));g=mix(g,m,in1);}
     t.rgb=mix(t.rgb,g*mix(1.,lu(gs),.75),gn);}}""")
R("  if(location.hash==='#walk')window.yardStats",open(ROOT+'/blender/real_match.js').read()+"  if(location.hash==='#walk')window.yardStats")
s=s.replace("landmarks-core.json?v=2","landmarks-core.json?v=3")
# ================================================================ step 10: the south end put right (blender/south_map.py, south.py): missing blocks, Brabourne, Vidhan Bhavan, Coastal Road ramps, metro, Churchgate's glass front
s=s.replace("landmarks-core.json?v=3","landmarks-core.json?v=4"); R("data/city-core.json?v=1","data/city-core.json?v=2")
R("'HotelBlue','Wankhede']","'HotelBlue','Wankhede','Brabourne','Vidhan']")
R("if(!S0||n==='Wankhede Stadium'&&LM3.Wankhede)return;","if(!S0||n==='Wankhede Stadium'&&LM3.Wankhede||n==='Brabourne Stadium'&&LM3.Brabourne)return;")
R("(LM3[k].sol||[]).forEach(([w,d,a,h])=>rect(LM3[k].at[0],LM3[k].at[1],w,d,a,h));","(LM3[k].sol||[]).forEach(v=>v.length===6?rect(v[0],v[1],v[2],v[3],-v[4],v[5]):rect(LM3[k].at[0],LM3[k].at[1],...v));")
R("[4608,'band',0,3]].map(a=>[a[0],a])","[4608,'band',0,3]].concat(C.npx||[]).map(a=>[a[0],a])")
R("[986,'A',2],[969,'B',1]];","[986,'A',2],[969,'B',1],...(C.mdx||[])];")
R("    U.uOv={value:Array.from(","    for(let i=OVALS.length;i--;)if(Math.hypot(OVALS[i].x-505,OVALS[i].z-4178)<150)OVALS.splice(i,1);OVALS.splice(31);OVALS.push({x:506,z:4177,R:65,a:.38});\n    U.uOv={value:Array.from(")
# ramps: the ground height itself goes down, so roads and cars follow; ground and crossing paving are cut open over them
R("const hgt=(x,z)=>{","""let RAMP=null;const rampD=(x,z)=>{if(!RAMP||x<120||x>310||z<2590||z>2860)return 0;for(const R of RAMP){let s=0;for(let i=1;i<R.length-2;i+=2){const ax=R[i],az=R[i+1],dx=R[i+2]-ax,dz=R[i+3]-az,n=Math.hypot(dx,dz),u=((x-ax)*dx+(z-az)*dz)/n;if(u>(i<2?-6:-1)&&u<n+1&&Math.abs((x-ax)*dz-(z-az)*dx)/n<R[0]){const k=Math.max(0,Math.min(1,1-(s+u-14)/(R.len-14)));return 7.6*k*(.35+.65*k)*Math.min(1,k*4+.2)}s+=n}}return 0};
const hgt=(x,z)=>hgt0(x,z)-rampD(x,z),hgt0=(x,z)=>{""")
R("gp.setY(i,.5+hgt(gp.getX(i),gp.getZ(i)))","gp.setY(i,.5+hgt0(gp.getX(i),gp.getZ(i)))")
R("  // ---- Ground texture painted from the map:","""  if(C.ramp){RAMP=C.ramp;RAMP.forEach(R=>{R.len=0;for(let i=1;i<R.length-2;i+=2)R.len+=Math.hypot(R[i+2]-R[i],R[i+3]-R[i+1])})}
  {const A=[],B=[];(RAMP||[]).forEach(R=>{let s=0;for(let i=1;i<R.length-2;i+=2){A.push(new THREE.Vector4(R[i],R[i+1],R[i+2],R[i+3]));B.push(new THREE.Vector4(R[0],s,R.len,0));s+=Math.hypot(R[i+2]-R[i],R[i+3]-R[i+1])}});while(A.length<8){A.push(new THREE.Vector4(0,0,1,0));B.push(new THREE.Vector4(-1,0,1,0))}U.uRa={value:A};U.uRb={value:B}}
  // ---- Ground texture painted from the map:""")
CUT="""uniform vec4 uRa[8],uRb[8];
  // depth of the Coastal Road ramp below this spot where it lies open to the sky, else 0
  float rampO(vec2 p){if(p.x<120.||p.x>310.||p.y<2590.||p.y>2860.)return 0.;for(int i=0;i<8;i++){vec2 d=uRa[i].zw-uRa[i].xy,q=p-uRa[i].xy;float n=length(d),u=dot(q,d)/n;if(u>-1.&&u<n+1.&&abs(q.x*d.y-q.y*d.x)/n<uRb[i].x){float s=uRb[i].y+u;if(s<12.)return 0.;float k=clamp(1.-(s-14.)/(uRb[i].z-14.),0.,1.);return 7.6*k*(.35+.65*k)*min(1.,k*4.+.2);}}return 0.;}
"""
R("  void main(){vec2 cu=vec2((vW.x-uB2.x)/uB2.z",CUT+"  void main(){if(rampO(vW.xz)>.06)discard;vec2 cu=vec2((vW.x-uB2.x)/uB2.z")
R("  void main(){float u=vR.x,v=vR.y,w=vR.z,k=vR.w,pool=0.",CUT+"  void main(){{float o=rampO(vW.xz);if(o>.3&&(vW.y>.5-o+clamp(o*.5,.32,1.5)||vR.w>4.5&&vR.w<5.5))discard;}float u=vR.x,v=vR.y,w=vR.z,k=vR.w,pool=0.")
R("l.one=!!f}))}","l.one=!!f}));if(C.ramp)C.roads.motorway.forEach(l=>{l.w=9.2})}")
R("NPtree.forEach(v=>trees.push(v));","NPtree.forEach(v=>trees.push(v));if(RAMP)for(let i=trees.length-3;i>=0;i-=3)if([[0,0],[5,0],[-5,0],[0,5],[0,-5]].some(([a,b])=>rampD(trees[i]+a,trees[i+1]+b)>0)||METRO.some(m=>Math.hypot(m[0]-trees[i],m[1]-trees[i+1])<9.5))trees.splice(i,3);")
R("  // Mumbai locals: rakes run along",open(ROOT+'/blender/real_south.js').read()+"  // Mumbai locals: rakes run along")
# Churchgate from the west: bands of glass and slanted louvres with the station's diamond sign
R("        const ds=F(0,hl+.1);","""        {const west=F(-hw,0)[0]<F(hw,0)[0]?-1:1,c=document.createElement('canvas');c.width=1536;c.height=672;const g=c.getContext('2d'),r=(()=>{let q=77;return()=>(q=(q*16807)%2147483647)/2147483647})();g.fillStyle='#8f9496';g.fillRect(0,0,1536,672);
          for(let f=0;f<7;f++){const y=f*96,G=g.createLinearGradient(0,y,0,y+52);G.addColorStop(0,'#7fa0ad');G.addColorStop(1,'#b9cdd2');g.fillStyle=G;g.fillRect(0,y,1536,52);for(let i=0;i<32;i++){const t=r();if(t<.34){g.fillStyle=t<.17?'rgba(38,58,68,.55)':'rgba(230,240,240,.45)';g.fillRect(i*48+2,y+2,44,48)}if(t>.93){g.fillStyle='#e8edec';g.fillRect(i*48+8,y+16,32,30)}g.fillStyle='#54616a';g.fillRect(i*48-1,y,2,52)}
            g.fillStyle='#5b5f62';g.fillRect(0,y+52,1536,44);g.save();g.beginPath();g.rect(0,y+54,1536,40);g.clip();g.strokeStyle='#d5d7d6';g.lineWidth=6;for(let i=-4;i<130;i++){g.beginPath();g.moveTo(i*12,y+94);g.lineTo(i*12+34,y+54);g.stroke()}g.restore();g.fillStyle='#c9cbc9';g.fillRect(0,y+50,1536,4);g.fillRect(0,y+93,1536,3)}
          const t=new T3.CanvasTexture(c);t.encoding=T3.sRGBEncoding;t.anisotropy=8;const m=new T3.MeshLambertMaterial({map:t,emissiveMap:t,emissive:0x14161a});m.onBeforeCompile=q=>shRecv(q);const sd=new T3.MeshLambertMaterial({color:0xb9bcbc});sd.onBeforeCompile=q=>shRecv(q);
          const L=2*hl-26,B2=new T3.Mesh(new T3.BoxGeometry(2.2,Hh+1.2,L),[west>0?m:sd,west>0?sd:m,sd,sd,sd,sd]),p=F(west*(hw-1.6),4.6);B2.position.set(p[0],y0+Hh/2+.4,p[1]);B2.rotation.y=a;scene.add(B2);ox.box(p[0],y0+Hh+1.7,p[1],2.6,1.8,L+.6,a,0xd2d3d0);
          const dc=document.createElement('canvas');dc.width=dc.height=256;const d=dc.getContext('2d');d.translate(128,128);d.rotate(Math.PI/4);d.fillStyle='#e9c067';d.fillRect(-88,-88,176,176);d.fillStyle='#2f3f86';d.fillRect(-78,-78,156,156);d.rotate(-Math.PI/4);d.strokeStyle='#c23b34';d.lineWidth=20;d.beginPath();d.arc(0,0,56,0,7);d.stroke();d.fillStyle='#f3f0e6';d.fillRect(-84,-18,168,36);d.fillStyle='#22306e';d.textAlign='center';d.textBaseline='middle';d.font='700 30px "Mukta",sans-serif';d.fillText('चर्चगेट',0,2);
          const dt=new T3.CanvasTexture(dc);dt.encoding=T3.sRGBEncoding;const dm=new T3.Mesh(new T3.PlaneGeometry(6.4,6.4),new T3.MeshLambertMaterial({map:dt,transparent:true,emissiveMap:dt,emissive:0x333333})),e=F(west*(hw-.42),5);dm.position.set(e[0],y0+Hh*.66,e[1]);dm.rotation.y=a+west*Math.PI/2;scene.add(dm)}
        const ds=F(0,hl+.1);""")
# ================================================================ step 11: air (mist, sun shafts, dust), a painted finish, loose things with physics, a black hole
R("// ---- Post-processing: HDR scene",open(ROOT+'/blender/real_physics.js').read()+"// ---- Post-processing: HDR scene")
R("if(birds)birds(Math.min(dt,.05),performance.now()/1e3);","if(birds)birds(Math.min(dt,.05),performance.now()/1e3);phys(dt);")
R("const dt=Math.min(clk.getDelta(),.05),nowT","const dt=Math.min(clk.getDelta(),.05)*slow(),nowT")
R("['E','Swing'],['G','Board or leave a train or ferry'],","['E','Swing'],['G','Board or leave a train or ferry'],['B','Black hole'],")
# sun shafts: how much open sky lies between each spot and the sun, at quarter size, blurred along with the glow in its spare channel
R("const mBright=shm({tS:{value:rtS.texture},","const mBright=shm({tD:{value:rtS.depthTexture},uSS:{value:new THREE.Vector4()},tS:{value:rtS.texture},")
R("`uniform sampler2D tS;uniform vec2 uPx;varying vec2 vU;\nvoid main(){vec3 c=","`uniform sampler2D tS,tD;uniform vec4 uSS;uniform vec2 uPx;varying vec2 vU;\nvoid main(){float sh=0.;if(uSS.z>.01){vec2 v=(uSS.xy-vU);float L=length(v*vec2(uSS.w,1.)),j=fract(52.98*fract(dot(floor(gl_FragCoord.xy),vec2(.0671,.00584))));v*=min(1.,.75/max(L,.001));for(int i=0;i<16;i++){vec2 p=vU+v*(float(i)+j)/16.;if(p.x>0.&&p.x<1.&&p.y>0.&&p.y<1.)sh+=smoothstep(.99990,.99998,texture2D(tD,p).x)*(1.-float(i)/24.);else sh+=.45;}sh=sh/11.*uSS.z*exp(-L*1.7);}vec3 c=")
R("gl_FragColor=vec4(min(max(c*.25-1.1,0.),vec3(8.)),1.);}","gl_FragColor=vec4(min(max(c*.25-1.1,0.),vec3(8.)),sh);}")
R("void main(){vec3 c=texture2D(tI,vU).rgb*.227+(texture2D(tI,vU+uDir*1.385).rgb+texture2D(tI,vU-uDir*1.385).rgb)*.316+(texture2D(tI,vU+uDir*3.231).rgb+texture2D(tI,vU-uDir*3.231).rgb)*.07;gl_FragColor=vec4(c,1.);}","void main(){gl_FragColor=texture2D(tI,vU)*.227+(texture2D(tI,vU+uDir*1.385)+texture2D(tI,vU-uDir*1.385))*.316+(texture2D(tI,vU+uDir*3.231)+texture2D(tI,vU-uDir*3.231))*.07;}")
R("const mFinal=shm({uSp:{value:0},","const mFinal=shm({uBH:{value:new THREE.Vector4(0,0,0,0)},uSunCol:U.uSunCol,uSp:{value:0},")
R("`uniform float uSp,uFoc;","`uniform vec4 uBH;uniform vec3 uSunCol;uniform float uSp,uFoc;")
R("float lu3(vec3 c){","""// light near the hole: each ray is followed through x'' = -1.5 rs h^2 x / r^5, the exact path in Schwarzschild's space. Adds the hot disc, returns how much of the far view is left
float hole(inout vec3 V,out vec3 em){em=vec3(0.);vec3 C=uBH.xyz-uCam;float rs=uBH.w,al=dot(C,V);vec3 x=-C/rs;float b=length(cross(V,x));if(al<0.||b>24.)return 1.;float D=length(x);if(D>26.){float s=al/rs-sqrt(max(0.,676.-b*b));x+=V*s;}
vec3 v=V,up=normalize(vec3(.30,1.,.22)),e1=normalize(cross(up,vec3(0.,0.,1.))),e2=cross(up,e1);float h2=dot(cross(x,v),cross(x,v)),T=1.;
for(int i=0;i<90;i++){float r=length(x);if(r<1.){T=0.;break;}if(r>27.&&dot(x,v)>0.)break;float dt=clamp(r*.09,.05,1.6);vec3 a=-1.5*h2*x/pow(r,5.),xo=x;v+=a*dt*.5;x+=v*dt;r=length(x);v+=-1.5*h2*x/pow(r,5.)*dt*.5;
 float y0=dot(xo,up),y1=dot(x,up);if(y0*y1<0.){vec3 p=mix(xo,x,y0/(y0-y1));float q=length(p);if(q>2.7&&q<10.5){vec2 pl=vec2(dot(p,e1),dot(p,e2));float an=atan(pl.y,pl.x),sw=an*1.+uT*5.5/pow(q,1.5),st=vn(vec2(cos(sw)*q*1.1+q*2.4,sin(sw)*q*1.1))*.55+vn(vec2(q*7.,sw*1.2+3.))*.45;vec3 vd=normalize(cross(up,p));float be=.72/sqrt(q),dp=1./max(.35,1.+be*dot(normalize(v),vd)*1.35),I=smoothstep(2.7,3.3,q)*pow(3.2/q,2.1)*smoothstep(10.5,6.5,q)*(.35+1.15*st);em+=T*mix(vec3(1.,.36,.10),vec3(1.,.86,.66),clamp(I*dp*.8,0.,1.))*I*dp*dp*dp*2.6;T*=1.-clamp(I*1.3,0.,.82);}}}
V=normalize(mix(v,V,smoothstep(13.,24.,b)));return T;}
float lu3(vec3 c){""")
R("void main(){vec2 res=1./uPx,uw=vU;\nvec3 c=fxaa(uw);","""void main(){vec2 res=1./uPx,uw=vU;vec3 bE=vec3(0.),bV=vec3(0.);float bT=1.,bO=0.;
if(uBH.w>.5){vec3 P=wp(vU),V=normalize(P-uCam),V0=V,C=uBH.xyz-uCam;if(length(P-uCam)>dot(C,V)-uBH.w*3.){bT=hole(V,bE);if(distance(V,V0)>1e-5){vec4 q=uPV*vec4(uCam+V*30000.,1.);vec2 u2=q.xy/q.w*.5+.5;bV=V;if(q.w>0.&&u2.x>0.&&u2.x<1.&&u2.y>0.&&u2.y<1.&&ld(u2)>dot(C,V0))uw=u2;else bO=1.;}}}
vec3 c=fxaa(uw);""")
R("c=max(c+clamp(df*.35,-.10,.10),0.);c*=c;}","c=max(c+clamp(df*.35,-.10,.10),0.);c*=c;}if(bO>.5)c=LIN(skyB(bV,normalize(uSun),uNight));")
R("float wet=1.-clamp(texture2D(tS,vU).a,0.,1.);","float wet=1.-clamp(texture2D(tS,uw).a,0.,1.);")
R("if(wet>.03&&d<260.){vec3 P=wp(vU)","if(wet>.03&&d<260.){vec3 P=wp(uw)")
R("{vec3 P=wp(vU),D=normalize(P-uCam),S1=","{vec3 P=wp(uw),D=normalize(P-uCam),S1=")
R("else c=mix(c,hz,.75*uDay*exp(-max(D.y,0.)*11.));}","""else c=mix(c,hz,.75*uDay*exp(-max(D.y,0.)*11.));
 // sea air: mist that thins with height and drifts in banks, and shafts of sun where the sky shows through
 {float dm=min(d,5000.),H=34.,y0=max(uCam.y,0.),dy=D.y*dm,k=abs(dy)>.5?(1.-exp(-clamp(dy/H,-30.,30.)))/(dy/H):1.;vec2 w=P.xz*.0042+vec2(uT*.010,-uT*.004);float bk=.45+1.1*vn(w)*vn(w*2.7+4.);float tau=exp(-y0/H)*k*dm*mix(.00062,.00038,uNight)*(d<24000.?bk:.9);vec3 mc=mix(hz*1.06,vec3(.030,.024,.030)+vec3(.05,.028,.012)*exp(-max(P.y,0.)*.03),smoothstep(.2,.9,uNight));c=mix(c,mc,1.-exp(-min(tau,2.2)));
 float sf=texture2D(tB2,vU).a;c+=vec3(1.,.80,.52)*sf*(d<24000.?.5+.5*smoothstep(5.,220.,d):.55)*dk*mix(.62,.40,uDay);}}
c=c*bT+bE*mix(1.7,.85,uNight);""")
R("mFinal.uniforms.uN.value=cam.near;","{const q=mBright.uniforms.uSS.value,v=tmpV.copy(U.uSun.value).normalize().multiplyScalar(2e4).add(cam.position).project(cam),f=v3b.setFromMatrixColumn(cam.matrixWorld,2).dot(U.uSun.value)<0;q.set(v.x*.5+.5,v.y*.5+.5,f?Math.max(0,1-U.uNight.value*2.2)*Math.max(0,1-Math.max(0,Math.max(Math.abs(v.x),Math.abs(v.y))-1)/1.2):0,cam.aspect);mFinal.uniforms.uBH.value.set(HOLE.x,HOLE.y,HOLE.z,HOLE.rs*HOLE.k)}mFinal.uniforms.uN.value=cam.near;")
R("const post=()=>{","const tmpV=new THREE.Vector3(),v3b=new THREE.Vector3();\nconst post=()=>{")
open(ROOT+'/core-real.html','w').write(s); print('ok',len(s))
