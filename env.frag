#version 100
precision highp float;
uniform vec3 uSun;uniform float uNight;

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
return mix(c,nt,smoothstep(.05,1.,n));}uniform sampler2D tSky;uniform float uSkyOn;
vec3 envR(vec3 r,vec3 s,float n){vec3 d=normalize(vec3(r.x,max(r.y,.015),r.z)),c=pow(max(skyB(d,s,n),vec3(0.)),vec3(2.2));
return c*mix(vec3(.16,.15,.14),vec3(1.),smoothstep(-.02,.16,r.y));}
void main(){gl_FragColor=vec4(envR(vec3(0.,.3,1.),uSun,uNight),1.);}