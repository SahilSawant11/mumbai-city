# marine-drive.html: a hand-painted sky. The two sunset paintings are Swingverse's (github.com/earthtojake/swingverse, art/,
# MIT License, credited in assets/sky/LICENSE.txt and on screen), mapped the way Swingverse maps them: one painting on the
# sun's side and one opposite, blended by how far you face the sun, rows spaced like 1-exp(-3.76*height). Here the sun moves,
# so both turn with it. Toned for our colour grade (x.9, saturation 1.2). By day the sky is our soft blue with the paintings'
# clouds as white; at night deep indigo with their clouds faintly lit. Phones load smaller copies, a few seconds after start.
# The photographed sky (assets/real/sky.hdr, 4.4 MB) is no longer loaded.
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
// the sky paintings (Swingverse, MIT): one for the sun's side, one for the other side
U.tPS={value:new THREE.DataTexture(new Uint8Array([0,0,0,255]),1,1,THREE.RGBAFormat)};U.tPS.value.needsUpdate=true;U.tPE={value:U.tPS.value};U.uPOn={value:0};
{let n=0;const ld=(k,f)=>new THREE.TextureLoader().load('assets/sky/'+f+(LITE?'-phone':'')+'.webp',t=>{t.minFilter=t.magFilter=THREE.LinearFilter;t.generateMipmaps=false;U[k].value=t;if(++n===2)U.uPOn.value=1});
 const go=()=>{ld('tPS','sundown');ld('tPE','east')};LITE?setTimeout(go,3000):go()}
// credit for the paintings, beside the map credit
{const add=()=>{const c=document.getElementById('cred');if(c&&!c.querySelector('.skycr')){const a=document.createElement('a');a.className='skycr';a.href='assets/sky/LICENSE.txt';a.textContent=' · Sky paintings © Thompson Labs (Swingverse), MIT';c.appendChild(a)}
 for(const p of document.querySelectorAll('p.credit'))if(!p.querySelector('.skycr')){const a=document.createElement('a');a.className='skycr';a.href='assets/sky/LICENSE.txt';a.textContent='Sky paintings © 2026 Thompson Labs LLC (Swingverse), MIT License.';p.append(' ',a)}};
 document.readyState==='loading'?addEventListener('DOMContentLoaded',add):add()}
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
float el=asin(clamp(y,-1.,1.));vec2 rd=normalize(d.xz+1e-5),sn=normalize(uSun.xz+1e-5);
float rel=atan(rd.x*sn.y-rd.y*sn.x,dot(rd,sn)),west=smoothstep(-.29,.66,dot(rd,sn)),rel2=rel-sign(rel)*3.1415927;
vec3 zen=vec3(.117,.167,.406),pS=texture2D(tPS,vec2(.685+rel*.229,clamp(.136+.9*(1.-exp(-3.76*max(-.08,el))),.015,.996))).rgb,pE=texture2D(tPE,vec2(.445+rel2*.224,clamp(.014+1.32*el,.015,.997))).rgb;
vec3 pp=mix(pE,mix(pS,zen,smoothstep(.382,.88,el)),west);pp=mix(pp,zen,smoothstep(.817,1.445,el));pp=mix(pp,vec3(.26,.227,.446),1.-smoothstep(-.16,.012,el));
float pl=dot(pp,vec3(.31,.56,.13)),cv=clamp((pl-.45)*1.5,0.,1.)*(1.-smoothstep(.54,1.05,el));
vec3 dsk=pp*.9;dsk=max(mix(vec3(dot(dsk,vec3(.2126,.7152,.0722))),dsk,1.2),0.);
float m=clamp((pp.r-pp.b)*1.6+.15,0.,1.)*smoothstep(.03,.16,el)*(1.-smoothstep(.6,1.,el));
vec3 dy=mix(c,mix(c,vec3(1.02,1.02,1.),.75),m*.8),nc=c+vec3(.10,.08,.16)*cv;
c=mix(c,mix(mix(dsk,dy,uDay),nc,smoothstep(.05,1.,uNight)),uPOn);
float sd=smoothstep(.9972,.9977,s);c+=dk*(mix(vec3(1.3,.6,.4)*.45,vec3(.30,.26,.18)*.7,uDay)*pow(s,12.)+mix(vec3(1.5,.9,.55),vec3(1.2,1.1,.9),uDay)*pow(s,60.)*.6+vec3(1.6,.95,.45)*pow(s,300.)*.8);
c=mix(c,mix(vec3(3.,2.6,1.9),vec3(3.2,3.,2.6),uDay),sd*dk*(1.-cv*.8));
vec3 q=floor(d*400.);c+=step(.9982,fract(sin(dot(q,vec3(12.9,78.2,37.7)))*43758.5))*smoothstep(.35,1.,uNight)*smoothstep(.05,.3,y)*(1.-cv)*.9;
float mo=max(dot(d,normalize(vec3(.62,.32,.2))),0.);c+=(vec3(.95,.93,1.)*(smoothstep(.9993,.9995,mo)*1.7+pow(mo,80.)*.16)+vec3(.50,.45,.75)*pow(mo,12.)*.08)*smoothstep(.3,.9,uNight);
c=pow(max(c,vec3(0.)),vec3(2.2));
gl_FragColor=vec4(c,1.);}`}));""")

R("fragmentShader:`uniform sampler2D tSky;uniform float uSkyOn;uniform vec3 uSun","fragmentShader:`uniform sampler2D tSky,tPS,tPE;uniform float uSkyOn,uPOn;uniform vec3 uSun")
# the comic look (pause menu switch), a notch quieter: softer colour steps, lighter dots, fainter colour fringes and ink
R("c=mix(c,hu*max(lq,.04),.75);l=lu3(c);","c=mix(c,hu*max(lq,.04),.55);l=lu3(c);")
R("c=mix(vec3(l),c,1.3);","c=mix(vec3(l),c,1.18);")
R("c*=1.-dt*.38*smoothstep(.55,.15,l);","c*=1.-dt*.24*smoothstep(.55,.15,l);")
R("c=mix(c,vec3(.98,.22,.58),m*.5);c=mix(c,vec3(.10,.78,.92),y*.5);","c=mix(c,vec3(.98,.22,.58),m*.3);c=mix(c,vec3(.10,.78,.92),y*.3);")
R("c=mix(c,vec3(.05,.03,.08),ink(uw,w));","c=mix(c,vec3(.05,.03,.08),ink(uw,w)*.8);")
# reflections: the painted sky only
R("if(uSkyOn>.5&&uDay>0.){float az=atan(d.z,d.x)-atan(s.z,s.x);c=mix(c,min(texture2D(tSky,vec2(fract(az/6.2831853+.6001),.5+asin(clamp(d.y,-1.,1.))/3.1415927)).rgb,vec3(5.)),uDay);}","")
open(P,'w').write(s); print('patch_sky ok',len(s))
