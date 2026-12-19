# marine-drive.html: a soft, painted sky (swingverse.io was the cue). Run last (blender/md.sh does).
# Sunset is dusty violet into rose and peach with a big glowing sun; day a soft blue; dawn peach and lilac; night deep indigo
# with a faint city glow, stars and a hazy moon. Clouds come from a painted cloud picture (assets/sky/clouds.webp, made by
# blender/paint_sky.py) in three painted tones, undersides catching a low sun, and a light brush grain over the whole sky; thin edges glow near the sun and far clouds melt into the horizon.
# No noise in the sky shader any more, so it is cheaper than before. The photographed sky (assets/real/sky.hdr, 4.4 MB) is no longer loaded, so phones carry less.
import os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P=ROOT+'/marine-drive.html'; s=open(P).read()
def R(a,b,n=1):
    global s
    c=s.count(a)
    if c!=n: raise SystemExit('patch_sky: expected %d, found %d: %r'%(n,c,a[:90]))
    s=s.replace(a,b)
def between(a,b,new):
    global s
    i=s.find(a); j=s.find(b,i)
    if i<0 or j<0 or s.find(a,i+1)>=0: raise SystemExit('patch_sky: block not found: %r'%a[:60])
    s=s[:i]+new+s[j+len(b):]

# no photo sky; a morning flag for the dawn colours
R("""// The photographed sky, turned so its sun sits where the page's sun is
new THREE.RGBELoader().setDataType(THREE.HalfFloatType).load('assets/real/sky.hdr',t=>{t.wrapS=THREE.RepeatWrapping;t.minFilter=t.magFilter=THREE.LinearFilter;t.generateMipmaps=false;if(LITE)halfSky(t);U.tSky.value=t;U.uSkyOn.value=1});
""","""U.uMorn={value:0};
// the painted clouds (blender/paint_sky.py): red thickness, green and blue which way it thickens, for lighting
U.tCl={value:new THREE.DataTexture(new Uint8Array([0,128,128,128]),1,1,THREE.RGBAFormat)};U.tCl.value.needsUpdate=true;
new THREE.TextureLoader().load('assets/sky/clouds.webp',t=>{t.wrapS=THREE.RepeatWrapping;t.minFilter=t.magFilter=THREE.LinearFilter;t.generateMipmaps=false;U.tCl.value=t});
""")
R("if(m!==dayM){dayM=m;","if(m!==dayM){dayM=m;U.uMorn.value=m;")
R("uDay:U.uDay,uT:U.uT,uCo:","uDay:U.uDay,uMorn:U.uMorn,uT:U.uT,uCo:")

# palettes behind fog, windows and haze: a bluer day, a violet dusk, an indigo night
R("day:{zen:0x6a82a0,hor:0xdcd8cc,fog:0xd2cec2,","day:{zen:0x6086b8,hor:0xd8dde6,fog:0xc9cfdc,")
R("dusk:{zen:0x566a94,hor:0xff9a62,fog:0xa98aa6,","dusk:{zen:0x55608f,hor:0xff9468,fog:0xa889ac,")
R("night:{zen:0x03050f,hor:0x2a2350,fog:0x17152e,","night:{zen:0x070818,hor:0x30234f,fog:0x1b1733,")

# the gradient everything shares: sky, sea reflections, far haze
between("vec3 skyB(vec3 d,vec3 sun,float n){","return mix(c,nt,smoothstep(.05,1.,n));}`;",r"""#ifndef UMORN
#define UMORN
uniform float uMorn;
#endif
vec3 skyB(vec3 d,vec3 sun,float n){float y=max(d.y,0.),w=pow(max(dot(normalize(d.xz+1e-5),normalize(sun.xz)),0.),1.6);
vec3 lo=mix(vec3(1.00,.54,.62),vec3(1.42,.78,.44),w),mi=mix(vec3(.76,.48,.64),vec3(1.12,.56,.52),w),hi=mix(vec3(.48,.40,.68),vec3(.60,.42,.66),w*.8),tp=vec3(.22,.23,.46);
lo=mix(lo,mix(vec3(1.12,.80,.76),vec3(1.38,.88,.62),w),uMorn);mi=mix(mi,mix(vec3(.82,.68,.82),vec3(1.06,.76,.72),w),uMorn);hi=mix(hi,vec3(.56,.56,.80),uMorn);tp=mix(tp,vec3(.32,.38,.66),uMorn);
lo=mix(lo,mix(vec3(.82,.88,.96),vec3(1.02,.97,.88),w),uDay);mi=mix(mi,mix(vec3(.56,.72,.92),vec3(.80,.84,.90),w),uDay);hi=mix(hi,vec3(.38,.56,.86),uDay);tp=mix(tp,vec3(.24,.40,.78),uDay);
vec3 c=mix(lo,mi,smoothstep(.0,.13,y));c=mix(c,hi,smoothstep(.10,.34,y));c=mix(c,tp,smoothstep(.30,.80,y));
vec3 nt=mix(vec3(.12,.075,.18),vec3(.025,.025,.075),smoothstep(0.,.42,y))+(vec3(.06,.025,.04)+vec3(.035,.015,0.)*(1.-smoothstep(0.,.04,y)))*(1.-smoothstep(0.,.14,y))+vec3(.08,.03,.04)*w*(1.-smoothstep(0.,.2,y));
return mix(c,nt,smoothstep(.05,1.,n));}`;""")

# the sky dome
between("vec2 cp=d.xz/(max(y,0.)+.20)+vec2(uT*.0022,0.);","gl_FragColor=vec4(c,1.);}`}));",r"""vec3 c=skyB(d,uSun,uNight);
float az=atan(d.z,d.x),el=asin(clamp(y,0.,1.));vec4 ct=texture2D(tCl,vec2(fract(az/6.2831853+uT*.00004),(1.-exp(-3.8*el))/.99744));
c*=1.+(ct.a-.5)*.05*(1.-.5*uNight)*smoothstep(0.,.05,y);
vec2 rd=normalize(d.xz+1e-5),gw=(ct.g*2.-1.)*vec2(-rd.y,rd.x)-(ct.b*2.-1.)*rd;
float hz=smoothstep(0.,.03,y),cv=ct.r*hz,lt=clamp(.45-dot(gw,normalize(uSun.xz+1e-5))*1.+(ct.b*2.-1.)*1.4*(1.-uDay),0.,1.);lt=mix(mix(lt,1.,.30*w),.8,uDay*.4);
vec3 cs=mix(vec3(.34,.24,.50),vec3(.46,.26,.48),w),cm=mix(vec3(.80,.46,.66),vec3(1.05,.52,.54),w),cl=mix(vec3(1.30,.62,.66),vec3(1.62,.76,.46),w);
cs=mix(cs,vec3(.60,.52,.74),uMorn);cm=mix(cm,vec3(.95,.78,.84),uMorn);cl=mix(cl,vec3(1.30,.95,.82),uMorn);
cs=mix(cs,vec3(.66,.72,.86),uDay);cm=mix(cm,vec3(.86,.90,.96),uDay);cl=mix(cl,vec3(1.02,1.02,1.),uDay);
cs=mix(vec3(.04,.035,.08),cs,dk);cm=mix(vec3(.09,.06,.12),cm,dk);cl=mix(vec3(.17,.10,.16),cl,dk);
vec3 cc=mix(mix(cs,cm,smoothstep(.15,.5,lt)),cl,smoothstep(.5,.85,lt))*(1.+(ct.a-.5)*.18);
cc+=cl*.5*pow(s,6.)*(1.-smoothstep(0.,.6,cv))*dk;cc=mix(c,cc,.35+.65*smoothstep(0.,.35,y));
c=mix(c,cc,cv*mix(.95,.55,uNight));
float sd=smoothstep(.9972,.9977,s);c+=dk*(mix(vec3(1.3,.6,.4)*.45,vec3(.30,.26,.18)*.7,uDay)*pow(s,12.)+mix(vec3(1.5,.9,.55),vec3(1.2,1.1,.9),uDay)*pow(s,60.)*.6+vec3(1.6,.95,.45)*pow(s,300.)*.8);
c=mix(c,mix(vec3(3.,2.6,1.9),vec3(3.2,3.,2.6),uDay),sd*dk*(1.-cv*.8));
vec3 q=floor(d*400.);c+=step(.9982,fract(sin(dot(q,vec3(12.9,78.2,37.7)))*43758.5))*smoothstep(.35,1.,uNight)*smoothstep(.05,.3,y)*(1.-cv)*.9;
float mo=max(dot(d,normalize(vec3(.62,.32,.2))),0.);c+=(vec3(.95,.93,1.)*(smoothstep(.9993,.9995,mo)*1.7+pow(mo,80.)*.16)+vec3(.50,.45,.75)*pow(mo,12.)*.08)*smoothstep(.3,.9,uNight);
c=pow(max(c,vec3(0.)),vec3(2.2));
gl_FragColor=vec4(c,1.);}`}));""")

R("fragmentShader:`uniform sampler2D tSky;uniform float uSkyOn;uniform vec3 uSun","fragmentShader:`uniform sampler2D tSky,tCl;uniform float uSkyOn;uniform vec3 uSun")
# the comic look (pause menu switch), a notch quieter: softer colour steps, lighter dots, fainter colour fringes and ink
R("c=mix(c,hu*max(lq,.04),.75);l=lu3(c);","c=mix(c,hu*max(lq,.04),.55);l=lu3(c);")
R("c=mix(vec3(l),c,1.3);","c=mix(vec3(l),c,1.18);")
R("c*=1.-dt*.38*smoothstep(.55,.15,l);","c*=1.-dt*.24*smoothstep(.55,.15,l);")
R("c=mix(c,vec3(.98,.22,.58),m*.5);c=mix(c,vec3(.10,.78,.92),y*.5);","c=mix(c,vec3(.98,.22,.58),m*.3);c=mix(c,vec3(.10,.78,.92),y*.3);")
R("c=mix(c,vec3(.05,.03,.08),ink(uw,w));","c=mix(c,vec3(.05,.03,.08),ink(uw,w)*.8);")
# reflections: the painted sky only
R("if(uSkyOn>.5&&uDay>0.){float az=atan(d.z,d.x)-atan(s.z,s.x);c=mix(c,min(texture2D(tSky,vec2(fract(az/6.2831853+.6001),.5+asin(clamp(d.y,-1.,1.))/3.1415927)).rgb,vec3(5.)),uDay);}","")
open(P,'w').write(s); print('patch_sky ok',len(s))
