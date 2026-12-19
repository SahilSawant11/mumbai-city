# marine-drive.html: a painted, Spider-Verse style sky (swingverse.io was the cue). Run last (blender/md.sh does).
# Sunset is violet into magenta, hot pink and gold, with a big glowing sun and long streaky clouds lit pink from below.
# Day is a painted comic blue with flat two-tone clouds, dawn is peach and lilac, night is deep indigo with the city's
# pink-orange glow low on the horizon, stars and a hazy moon. The gradient steps slightly, like a comic panel, and the clouds
# get a thin ink edge. The photographed sky (assets/real/sky.hdr, 4.4 MB) is no longer loaded, so phones carry less.
# Same number of noise lookups as before, no new textures or passes.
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
""")
R("if(m!==dayM){dayM=m;","if(m!==dayM){dayM=m;U.uMorn.value=m;")
R("uDay:U.uDay,uT:U.uT,uCo:","uDay:U.uDay,uMorn:U.uMorn,uT:U.uT,uCo:")

# palettes behind fog, windows and haze: a bluer day, a violet dusk, an indigo night
R("day:{zen:0x6a82a0,hor:0xdcd8cc,fog:0xd2cec2,","day:{zen:0x5a86c8,hor:0xd8dde6,fog:0xc9cfdc,")
R("dusk:{zen:0x566a94,hor:0xff9a62,fog:0xa98aa6,","dusk:{zen:0x4e4a9a,hor:0xff8a6e,fog:0xa985b8,")
R("night:{zen:0x03050f,hor:0x2a2350,fog:0x17152e,","night:{zen:0x0a0820,hor:0x3a2358,fog:0x1d1838,")

# the gradient everything shares: sky, sea reflections, far haze
between("vec3 skyB(vec3 d,vec3 sun,float n){","return mix(c,nt,smoothstep(.05,1.,n));}`;",r"""#ifndef UMORN
#define UMORN
uniform float uMorn;
#endif
vec3 skyB(vec3 d,vec3 sun,float n){float y=max(d.y,0.),w=pow(max(dot(normalize(d.xz+1e-5),normalize(sun.xz)),0.),1.6);
vec3 lo=mix(vec3(1.15,.32,.64),vec3(1.75,.72,.24),w),mi=mix(vec3(.90,.24,.68),vec3(1.45,.38,.42),w),hi=mix(vec3(.48,.20,.82),vec3(.70,.24,.74),w*.8),tp=vec3(.17,.10,.48);
lo=mix(lo,mix(vec3(1.18,.78,.74),vec3(1.46,.88,.56),w),uMorn);mi=mix(mi,mix(vec3(.86,.66,.86),vec3(1.12,.74,.70),w),uMorn);hi=mix(hi,vec3(.58,.56,.86),uMorn);tp=mix(tp,vec3(.32,.38,.72),uMorn);
lo=mix(lo,mix(vec3(.78,.90,1.02),vec3(1.04,.98,.86),w),uDay);mi=mix(mi,mix(vec3(.46,.72,1.02),vec3(.74,.84,.96),w),uDay);hi=mix(hi,vec3(.24,.52,.98),uDay);tp=mix(tp,vec3(.10,.30,.90),uDay);
vec3 c=mix(lo,mi,smoothstep(.0,.13,y));c=mix(c,hi,smoothstep(.10,.34,y));c=mix(c,tp,smoothstep(.30,.80,y));
vec3 nt=mix(vec3(.12,.065,.20),vec3(.028,.022,.085),smoothstep(0.,.42,y))+(vec3(.07,.02,.045)+vec3(.04,.015,0.)*(1.-smoothstep(0.,.04,y)))*(1.-smoothstep(0.,.14,y))+vec3(.10,.03,.04)*w*(1.-smoothstep(0.,.2,y));
return mix(c,nt,smoothstep(.05,1.,n));}`;""")

# the sky dome
between("vec2 cp=d.xz/(max(y,0.)+.20)+vec2(uT*.0022,0.);","gl_FragColor=vec4(c,1.);}`}));",r"""float yb=(floor(y*14.)+smoothstep(.35,.65,fract(y*14.)))/14.;vec3 c=skyB(vec3(d.x,mix(y,yb,.5*step(0.,y)),d.z),uSun,uNight);
vec2 cp=d.xz/(max(y,0.)+.20)+vec2(uT*.0022,0.);
vec2 cq=vec2(cp.x*.86+cp.y*.5,cp.y*.86-cp.x*.5);float c1=fbm(cq*vec2(.34,1.9)+vec2(0.,3.)),c2=fbm(cq*vec2(.7,4.2)+11.);
float hz=smoothstep(.02,.14,y),cm=c1*.72+c2*.34,cv=smoothstep(.49,.55,cm)*hz,rim=smoothstep(.49,.51,cm)*(1.-smoothstep(.51,.55,cm));
float lt=smoothstep(.45,.55,clamp((c1-fbm(cq*vec2(.34,1.9)+vec2(.10,3.22)))*3.+.5,0.,1.));lt=max(lt,w*(1.-smoothstep(.05,.3,y))*(1.-uDay));
vec3 cs=mix(vec3(.44,.25,.62),vec3(.66,.30,.54),w),cl=mix(vec3(1.25,.52,.74),vec3(1.60,.86,.46),w);
cs=mix(cs,vec3(.64,.54,.80),uMorn);cl=mix(cl,vec3(1.32,.92,.80),uMorn);cs=mix(cs,vec3(.62,.72,.90),uDay);cl=mix(cl,vec3(1.02,1.01,.98),uDay);
cs=mix(vec3(.045,.035,.10),cs,dk);cl=mix(vec3(.20,.09,.18),cl,dk);
c=mix(c,mix(cs,cl,lt),cv*mix(.85,.5,uNight)*(1.-.35*smoothstep(.5,.95,y)));c*=1.-.3*rim*hz;
float sd=smoothstep(.9972,.9977,s);c+=dk*(mix(vec3(1.5,.55,.35)*.5,vec3(.30,.26,.18)*.7,uDay)*pow(s,12.)+mix(vec3(1.7,.9,.5),vec3(1.2,1.1,.9),uDay)*pow(s,60.)*.7+vec3(1.6,.95,.45)*pow(s,300.)*.8);
c=mix(c,mix(vec3(3.,2.5,1.7),vec3(3.2,3.,2.6),uDay),sd*dk*(1.-cv*.7));
vec3 q=floor(d*400.);c+=step(.9982,fract(sin(dot(q,vec3(12.9,78.2,37.7)))*43758.5))*smoothstep(.35,1.,uNight)*smoothstep(.05,.3,y)*(1.-cv)*.9;
float mo=max(dot(d,normalize(vec3(.62,.32,.2))),0.);c+=(vec3(.95,.93,1.)*(smoothstep(.9993,.9995,mo)*1.7+pow(mo,80.)*.16)+vec3(.55,.45,.85)*pow(mo,12.)*.10)*smoothstep(.3,.9,uNight);
c=pow(max(c,vec3(0.)),vec3(2.2));
gl_FragColor=vec4(c,1.);}`}));""")

# reflections: the painted sky only
R("if(uSkyOn>.5&&uDay>0.){float az=atan(d.z,d.x)-atan(s.z,s.x);c=mix(c,min(texture2D(tSky,vec2(fract(az/6.2831853+.6001),.5+asin(clamp(d.y,-1.,1.))/3.1415927)).rgb,vec3(5.)),uDay);}","")
open(P,'w').write(s); print('patch_sky ok',len(s))
