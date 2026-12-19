#version 100
precision highp float;
uniform sampler2D tSky;uniform float uSkyOn;uniform vec3 uSun,uSunCol,uZen,uHor,uFog;uniform float uNight,uT;varying vec3 vD;
float hs(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(hs(i),hs(i+vec2(1,0)),f.x),mix(hs(i+vec2(0,1)),hs(i+1.),f.x),f.y);}
float fbm(vec2 p){float s=0.,a=.5;for(int i=0;i<5;i++){s+=a*vn(p);p=p*2.03+17.;a*=.5;}return s;}
float prs(vec2 p,float w,float t){float s=sin(t)*w,b=.015;p.y-=abs(cos(t))*w*.03;float a=1.-smoothstep(.10,.10+b,length((p-vec2(0.,1.60))*vec2(1.12,.92)));a=max(a,step(abs(p.x),.045)*step(1.4,p.y)*step(p.y,1.52));
 float tw=mix(.15,.205,smoothstep(.85,1.38,p.y))*(1.-smoothstep(1.36,1.48,p.y)*.75);a=max(a,(1.-smoothstep(tw,tw+b,abs(p.x)))*step(.82,p.y)*step(p.y,1.48));
 float l=clamp((.86-p.y)/.86,0.,1.);a=max(a,(1.-smoothstep(.075,.075+b,min(abs(p.x-.07-s*.30*l),abs(p.x+.07+s*.30*l))))*step(0.,p.y)*step(p.y,.87));
 float m=clamp((1.40-p.y)/.62,0.,1.);return max(a,(1.-smoothstep(.045,.045+b,min(abs(p.x-.215-.03*m+s*.22*m),abs(p.x+.215+.03*m+s*.22*m))))*step(.80,p.y)*step(p.y,1.41));}
// x 0..1 across the room, y walking now, z stride angle: walks over, waits, walks back
vec3 prw(float t,float r){float q=fract(t/(9.+9.*r)+r*7.31),a=clamp(q/.28,0.,1.),b=clamp((q-.5)/.28,0.,1.),w=smoothstep(0.,.05,a)*smoothstep(1.,.95,a)+smoothstep(0.,.05,b)*smoothstep(1.,.95,b);return vec3(a-b,w,(a-b)*11.);}
// Wankhede's four masts: light arriving at p with normal n
vec3 fld(vec3 p,vec3 n){vec2 q=p.xz-vec2(611.,3439.);float r=length(q);if(r>110.)return vec3(0.);float m=(1.-smoothstep(91.,93.4,r))*(1.-smoothstep(37.,39.,p.y))+.10*step(93.,r)*step(.4,n.y),s=0.;
 for(int i=0;i<4;i++){float a=i==0?.8378:i==1?2.7402:i==2?3.7350:6.1785;vec3 L=normalize(vec3(611.+cos(a)*113.,63.,3439.-sin(a)*113.)-p);s+=max(dot(n,L),0.)*.8+.10;}
 return vec3(.93,.98,1.)*s*m;}
#ifndef UDAY
#define UDAY
uniform float uDay;
#endif
#ifndef UMORN
#define UMORN
uniform float uMorn;
#endif
vec3 skyB(vec3 d,vec3 sun,float n){float y=max(d.y,0.),w=pow(max(dot(normalize(d.xz+1e-5),normalize(sun.xz)),0.),1.6);
vec3 lo=mix(vec3(1.15,.32,.64),vec3(1.75,.72,.24),w),mi=mix(vec3(.90,.24,.68),vec3(1.45,.38,.42),w),hi=mix(vec3(.48,.20,.82),vec3(.70,.24,.74),w*.8),tp=vec3(.17,.10,.48);
lo=mix(lo,mix(vec3(1.18,.78,.74),vec3(1.46,.88,.56),w),uMorn);mi=mix(mi,mix(vec3(.86,.66,.86),vec3(1.12,.74,.70),w),uMorn);hi=mix(hi,vec3(.58,.56,.86),uMorn);tp=mix(tp,vec3(.32,.38,.72),uMorn);
lo=mix(lo,mix(vec3(.78,.90,1.02),vec3(1.04,.98,.86),w),uDay);mi=mix(mi,mix(vec3(.46,.72,1.02),vec3(.74,.84,.96),w),uDay);hi=mix(hi,vec3(.24,.52,.98),uDay);tp=mix(tp,vec3(.10,.30,.90),uDay);
vec3 c=mix(lo,mi,smoothstep(.0,.13,y));c=mix(c,hi,smoothstep(.10,.34,y));c=mix(c,tp,smoothstep(.30,.80,y));
vec3 nt=mix(vec3(.12,.065,.20),vec3(.028,.022,.085),smoothstep(0.,.42,y))+(vec3(.07,.02,.045)+vec3(.04,.015,0.)*(1.-smoothstep(0.,.04,y)))*(1.-smoothstep(0.,.14,y))+vec3(.10,.03,.04)*w*(1.-smoothstep(0.,.2,y));
return mix(c,nt,smoothstep(.05,1.,n));}
void main(){vec3 d=normalize(vD);float y=d.y,s=max(dot(d,uSun),0.),w=pow(max(dot(normalize(d.xz+1e-5),normalize(uSun.xz)),0.),1.4),dk=1.-smoothstep(.05,.9,uNight);
float yb=(floor(y*14.)+smoothstep(.35,.65,fract(y*14.)))/14.;vec3 c=skyB(vec3(d.x,mix(y,yb,.5*step(0.,y)),d.z),uSun,uNight);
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
gl_FragColor=vec4(c,1.);}