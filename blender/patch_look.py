p='index.html';s=open(p).read()
def R(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:90]);s=s.replace(a,b)
# ---- shared sky colours
R("// Sky\nconst sky=","""// Sky: a painted monsoon sunset. skyB is the bare gradient, shared by the sea and the haze so everything meets at the horizon
const SKYB=`vec3 skyB(vec3 d,vec3 sun,float n){float y=max(d.y,0.),w=pow(max(dot(normalize(d.xz+1e-5),normalize(sun.xz)),0.),1.6);
vec3 lo=mix(vec3(.56,.33,.56),vec3(1.22,.62,.27),w),mi=mix(vec3(.40,.25,.58),vec3(.98,.33,.37),w),hi=mix(vec3(.17,.17,.50),vec3(.36,.18,.50),w*.7),tp=vec3(.055,.12,.37);
vec3 c=mix(lo,mi,smoothstep(.0,.15,y));c=mix(c,hi,smoothstep(.12,.36,y));c=mix(c,tp,smoothstep(.32,.85,y));
vec3 nt=mix(vec3(.17,.11,.27),vec3(.015,.022,.075),smoothstep(0.,.45,y))+vec3(.12,.04,.03)*w*(1.-smoothstep(0.,.2,y));return mix(c,nt,smoothstep(.05,1.,n));}`;
const sky=""")
i=s.index("fragmentShader:`uniform vec3 uSun,uSunCol,uZen,uHor,uFog;uniform float uNight,uT;varying vec3 vD;");j=s.index("sky.renderOrder=-1")
s=s[:i]+"""fragmentShader:`uniform vec3 uSun,uSunCol,uZen,uHor,uFog;uniform float uNight,uT;varying vec3 vD;
${NOISE}${SKYB}
// one layer of long dry-brushed strokes: x = cover, y = light on the stroke
vec2 strokes(vec2 p,float a,vec2 k,float lo,float hi){float ca=cos(a),sa=sin(a);p=vec2(ca*p.x+sa*p.y,-sa*p.x+ca*p.y);vec2 w=vec2(fbm(p*.55+3.),fbm(p*.55+19.))-.5;vec2 q=p*k+w*vec2(1.,2.4);
 float m=fbm(q),b=vn(q*vec2(2.2,26.))*.6+vn(q*vec2(5.,61.)+9.)*.4,e=m+(b-.5)*.13;float lt=fbm(q+vec2(.10,.34))-m;return vec2(smoothstep(lo,hi,e),clamp(.5-lt*3.2+(b-.5)*.5,0.,1.));}
void main(){vec3 d=normalize(vD);float y=d.y,s=max(dot(d,uSun),0.),w=pow(max(dot(normalize(d.xz+1e-5),normalize(uSun.xz)),0.),1.4),dk=1.-smoothstep(.05,.9,uNight);
vec2 cp=d.xz/(max(y,0.)+.20)+vec2(uT*.0022,0.);
float b0=vn(vec2(cp.x*1.4+cp.y*.9,cp.y*17.-cp.x*9.))-.5;vec3 c=skyB(normalize(vec3(d.x,max(y,0.)+b0*.045*smoothstep(.0,.2,y),d.z)),uSun,uNight);
vec3 plum=mix(vec3(.27,.16,.43),vec3(.52,.19,.40),w),rose=mix(vec3(.70,.33,.55),vec3(1.12,.40,.36),w),gold=mix(vec3(.93,.52,.56),vec3(1.5,.86,.42),w);
plum=mix(vec3(.030,.032,.085),plum,dk);rose=mix(vec3(.065,.055,.14),rose,dk);gold=mix(vec3(.11,.09,.19),gold,dk);
float hz=smoothstep(.015,.10,y);
vec2 A=strokes(cp,.42,vec2(.55,1.5),.47,.56);vec3 cA=mix(plum,rose,smoothstep(.42,.52,A.y));cA=mix(cA,gold,smoothstep(.66,.74,A.y)*(.35+.65*w));c=mix(c,cA,A.x*hz*(.86-.25*smoothstep(.5,.95,y)));
vec2 B=strokes(cp*1.25+7.,.30,vec2(.42,3.4),.55,.62);c=mix(c,mix(rose,gold,smoothstep(.45,.6,B.y)),B.x*hz*.85);
vec2 C=strokes(cp*.8+31.,.52,vec2(.8,1.1),.60,.67);c=mix(c,plum*.82,C.x*hz*.75*(1.-w*.6));
float sd=smoothstep(.9986,.9990,s);c+=dk*(vec3(1.5,.62,.22)*pow(s,14.)*.42+vec3(1.6,.95,.45)*pow(s,160.)*.8);c=mix(c,vec3(3.2,2.3,1.35),sd*dk);
vec3 q=floor(d*400.);float cov=max(A.x,max(B.x,C.x));c+=step(.9982,fract(sin(dot(q,vec3(12.9,78.2,37.7)))*43758.5))*smoothstep(.35,1.,uNight)*smoothstep(.05,.3,y)*(1.-cov)*.9;
float mo=max(dot(d,normalize(vec3(.62,.32,.2))),0.);c+=vec3(.95,.93,1.)*(smoothstep(.99955,.9997,mo)*1.7+pow(mo,80.)*.16)*smoothstep(.3,.9,uNight);
gl_FragColor=vec4(c,1.);}`}));
"""+s[j:]
# ---- sea: broad painted swells carrying the sky's colours
i=s.index("vec3 N=normalize(vec3((sin(p.x*1.7");j=s.index("gl_FragColor=vec4(mix(c,uFog,fogF(vW)),1.);}`})));")
s=s[:i]+"""float dist=length(vW-cameraPosition);vec2 a=vW.xz*.045+vec2(uT*.05,uT*.03),b=vec2(vW.x*.16+vW.z*.05,vW.z*.42-vW.x*.1)+vec2(uT*.10,-uT*.16);float n1=vn(a)+.5*vn(a*2.3+7.),n2=vn(b)+.5*vn(b*2.1+3.),fa=1.-smoothstep(60.,700.,dist),fb=1.-smoothstep(400.,5000.,dist);
vec3 N=normalize(vec3((n1-.75)*1.1*fb+(n2-.75)*1.3*fa,7.,(n2-.75)*1.5*fa+(vn(a+31.)-.5)*1.2*fb));
vec3 Rf=reflect(V,N);Rf.y=abs(Rf.y);float fr=.06+.94*pow(1.-max(dot(-V,N),0.),3.6),s=max(dot(Rf,uSun),0.);
vec3 deep=mix(vec3(.035,.13,.23),vec3(.008,.015,.05),uNight),c=mix(deep+vec3(.02,.06,.07)*smoothstep(.8,1.15,n2)*fa,skyB(Rf,uSun,uNight),fr);
c=mix(c,skyB(Rf,uSun,uNight)*1.08,smoothstep(.98,1.06,n2+(n1-.75)*.5)*.35*fa);
c+=vec3(2.4,1.25,.5)*(pow(s,420.)*2.+smoothstep(.975,.992,s)*smoothstep(.95,1.1,n2+.12*vn(b*5.))*.7)*(1.-smoothstep(.1,.8,uNight));
"""+s[j:].replace("gl_FragColor=vec4(mix(c,uFog,fogF(vW)),1.);}`})));","gl_FragColor=vec4(c,1.);}`})));",1)
R("uniform vec4 uB,uB2;varying vec3 vW;${FOG}\nvoid main(){vec2 tu=","uniform vec4 uB,uB2;varying vec3 vW;${FOG}${NOISE}${SKYB}\nvoid main(){vec2 tu=")
R("V=normalize(vW-cameraPosition);vec2 p=vW.xz*.012;float amp=1.-smoothstep(200.,2500.,length(vW-cameraPosition));","V=normalize(vW-cameraPosition);")
# ---- light: golden sun, violet shade
R("K={dusk:{zen:0x31549c,hor:0xffa968,fog:0xb79cb0,sun:0xff9d52,amb:0x6c78a8","K={dusk:{zen:0x3a3f94,hor:0xff9a62,fog:0xa77fae,sun:0xff8f45,amb:0x5a5c9c")
R("U.uSunCol.value.multiplyScalar(1.5-.5*n)","U.uSunCol.value.multiplyScalar(1.28-.3*n)")
R("HemisphereLight(0x9fb2e0,0x5a4c50,.95),sunL=new THREE.DirectionalLight(0xffbb7c,2.0)","HemisphereLight(0x8d93dc,0x6a4658,.82),sunL=new THREE.DirectionalLight(0xffab62,1.95)")
R("hemi.intensity=.95-.55*n;sunL.intensity=2.0*(1-n)+.1","hemi.intensity=.82-.42*n;sunL.intensity=1.95*(1-n)+.1")
# ---- finish
R("uCam:{value:new THREE.Vector3()},uFog:U.uFog","uCam:{value:new THREE.Vector3()},uSun:U.uSun,uFog:U.uFog")
R("float edge=smoothstep(.03,.12,e)","""// painted finish: flat dabs of colour, brush marks fixed to the world, coloured air
{vec4 P4=uIV*vec4(vU*2.-1.,texture2D(tD,vU).x*2.-1.,1.);vec3 P=P4.xyz/P4.w,D=normalize(P-uCam);float far=step(24000.,d),pk=(far>.5?.0:smoothstep(5.,26.,d)*.85);
 if(pk>.01){vec3 M=vec3(0.);float V2=1e9;float r=clamp(uFoc/d*.16,1.,2.2);for(int k=0;k<4;k++){vec2 sg=vec2(k==0||k==2?-1.:1.,k<2?-1.:1.);vec3 m=vec3(0.),q=vec3(0.);for(int i=0;i<3;i++)for(int j=0;j<3;j++){vec3 t=texture2D(tS,uw+sg*vec2(float(i),float(j))*uPx*r).rgb;t=min(t,2.);m+=t;q+=t*t;}m/=9.;q=abs(q/9.-m*m);float v=q.r+q.g+q.b;if(v<V2){V2=v;M=m;}}c=mix(c,M,pk);}
 if(far<.5){vec3 X=dFdx(P),Y=dFdy(P),Nn=normalize(cross(X,Y)+1e-6),aN=abs(Nn);vec2 sp=aN.y>.6?P.xz:(aN.x>aN.z?P.zy:P.xy);float lv=log2(max(d,4.)/7.),l0=floor(lv),lf=fract(lv),q0=exp2(-l0)*3.2,q1=q0*.5;mat2 ro=mat2(.86,.5,-.5,.86);
  vec2 s0=ro*sp*q0,s1=ro*sp*q1;float b=mix(vn(s0*vec2(.55,3.2))*.65+vn(s0*vec2(1.3,8.)+5.)*.35,vn(s1*vec2(.55,3.2))*.65+vn(s1*vec2(1.3,8.)+5.)*.35,lf)-.5;float nr=smoothstep(2.5,9.,d);
  float L0=dot(c,vec3(.3,.59,.11));c*=1.+b*.34*nr;c+=b*nr*.05*mix(vec3(-.5,.05,1.),vec3(1.,.35,-.6),smoothstep(.15,.6,L0));
  vec3 hz=skyB(normalize(vec3(D.x,.02,D.z)),uSun,uNight);float hh2=exp(-max(0.,(P.y+uCam.y)*.5)/420.),k=1.-exp(-pow(d/3400.,1.15)*(.35+.65*hh2));c=mix(c,hz*.96,clamp(k,0.,1.));}}
float edge=smoothstep(.03,.12,e)""")
R("float l=dot(c,vec3(.299,.587,.114));c=mix(c,c*vec3(.88,.95,1.12),(1.-l)*.4);c=mix(vec3(l),c,1.20);","float l=dot(c,vec3(.299,.587,.114));c=mix(c*mix(vec3(.90,.84,1.22),vec3(.86,.92,1.18),uNight)+vec3(.010,.004,.030),c*vec3(1.05,.99,.92),smoothstep(.12,.62,l));c=mix(vec3(l),c,1.16);")
open(p,'w').write(s)
