p='blender/hero.py';s=open(p).read()
def R(a,b,c=1):
    global s
    assert s.count(a)==c,(s.count(a),a[:100]);s=s.replace(a,b)
# younger face: larger eyes, slimmer jaw and cheeks
R("HP=[(1.572,-.045,.020,.022),(1.585,-.042,.042,.044),(1.600,-.036,.056,.063),(1.62,-.028,.0645,.075),(1.645,-.021,.0705,.084)","HP=[(1.572,-.048,.016,.020),(1.585,-.045,.034,.042),(1.600,-.039,.047,.060),(1.62,-.030,.0575,.073),(1.645,-.022,.0665,.083)")
R("r=.0128","r=.0150"); R("Ve((-.002*x,.0085,0))","Ve((-.002*x,.0098,0))")
R("d<.0028 else lin(0x5a3218) if d<.0060 else lin(0x1c120e) if d<.0067","d<.0034 else lin(0x6a3c1c) if d<.0072 else lin(0x1c120e) if d<.0080")
R("Ve((t*.0168,-math.sqrt(max(0,.0150**2-(t*.0118)**2)),0))","Ve((t*.0190,-math.sqrt(max(0,.0172**2-(t*.0138)**2)),0))")
R(".0068*(1-t*t)",".0088*(1-t*t)"); R("-.0066*(1-t*t)","-.0078*(1-t*t)"); R("G(z-EZ,.0135); d+=","G(z-EZ,.0155); d+=")
R("1.7365+.0075*","1.7405+.0075*"); R("G(z-1.734,.0085)","G(z-1.738,.0085)")
# flat shoulder yokes that hug the arm
R("[(A+Ve((.0*x,0,.075)),.03,.035),(A+Ve((.018*x,0,.062)),.062,.07),(A+Ve((.036*x,0,.02)),.078,.085),(A+Ve((.046*x,0,-.025)),.074,.08)]","[(A+Ve((-.030*x,0,.060)),.022,.034),(A+Ve((-.008*x,0,.052)),.052,.064),(A+Ve((.014*x,0,.018)),.070,.079),(A+Ve((.026*x,0,-.018)),.073,.080),(A+Ve((.038*x,0,-.058)),.070,.076)]")
R("lambda p,n:(SAFF if p.z<1.421 else TEAL)","TEAL")
# trim is drawn crisply in the page instead of per vertex
R("    if p.z<.712: return SAFF\n    if n.y<-.2 and abs(p.x-.045-.10*max(0,p.z-1.2))<.010: return SAFF\n","")
R("(INK if 1.49-l+.05<p.z<1.49-l+.075 else SAFF)","SAFF")
open(p,'w').write(s)
p='index.html';s=open(p).read()
R("new THREE.MeshToonMaterial({vertexColors:true,skinning:true,gradientMap:grad,side:THREE.DoubleSide,color:0xa8a8b4})","heroMat()")
R("const heroLoad=G=>{","""// Hero cloth: crisp trim, kantha stitching, weave, leather grain and the kite patch, all drawn from the rest pose
const shStd=q=>{for(const k of['uSh','uSh2','uSM','uSM2'])q.uniforms[k]=U[k];
  q.vertexShader=q.vertexShader.replace('#include <common>','#include <common>\\nvarying vec3 vWs,vBp;').replace('#include <begin_vertex>','#include <begin_vertex>\\nvBp=position;').replace('#include <project_vertex>','#include <project_vertex>\\nvWs=(modelMatrix*vec4(transformed,1.)).xyz;')};
const heroMat=()=>{const m=new THREE.MeshStandardMaterial({vertexColors:true,skinning:true,side:THREE.DoubleSide,roughness:.82,metalness:0,extensions:{derivatives:true}});
  m.onBeforeCompile=q=>{shStd(q);q.uniforms.uSun=U.uSun;q.uniforms.uZen=U.uZen;
    q.fragmentShader=q.fragmentShader.replace('#include <common>','#include <common>\\nvarying vec3 vWs,vBp;uniform vec3 uZen;float hB,hK;'+SHF+NOISE)
    .replace('#include <color_fragment>',`#include <color_fragment>
    {vec3 k=vColor,b=vBp;float near2=1.-smoothstep(4.,14.,length(vWs-cameraPosition)),coat=step(k.r*1.7,k.b)*step(.12,k.b)*step(k.g*1.35,k.b),teal=step(k.r*2.,k.g)*step(k.r*2.,k.b)*(1.-coat),saf=step(k.b*3.2,k.r)*step(.55,k.r),lea=(1.-coat)*(1.-teal)*(1.-saf)*step(k.b*1.6,k.r)*step(k.r,.5)*step(b.y,1.44),arm=step(.205,abs(b.x))*step(.95,b.y);hB=0.;hK=lea;
     float an=atan(b.x,-b.z);vec3 c=diffuseColor.rgb;
     // quilted rows of running stitch
     float rw=b.y/.0165+.35*sin(an*3.),rf=abs(fract(rw)-.5),al=(arm>.5?atan(b.z,abs(b.x)-.24)*.055:an*.16)/.0125+.5*mod(floor(rw),2.),st=coat*smoothstep(.10,.04,rf)*step(fract(al),.58);
     c=mix(c,vec3(.62,.70,.86),st*.62*near2);hB+=coat*(smoothstep(0.,.35,rf)*.0011-st*.0003);
     float sk=coat*(1.-arm)*(1.-smoothstep(1.02,1.04,b.y));
     // hem band with a printed zigzag, and the side closure piping
     float hy=b.y-.672,zz=abs(fract(an*9.)-.5)*.026;vec3 hc=mix(vec3(.86,.30,.05),vec3(.93,.83,.62),smoothstep(.0035,.002,abs(hy-.012-zz)));hc=mix(hc,vec3(.10,.40,.40),smoothstep(.0022,.0012,abs(hy-.050)));float hem=sk*step(hy,.052);c=mix(c,hc,hem);
     float px=abs(b.x-.045-.10*max(0.,b.y-1.2)),pip=coat*(1.-arm)*step(.03,b.z)*step(px,.0085);c=mix(c,mix(vec3(.88,.34,.06),vec3(.95,.80,.50),step(.0062,px)),pip);hB+=pip*.0012;
     // paper-kite patch on the back
     vec2 kp=vec2(b.x+.035,b.y-1.285);float kd=abs(kp.x)/.072+abs(kp.y)/.092,bk=coat*step(b.z,-.03)*(1.-arm);
     vec3 kc=kp.y>0.?(kp.x>0.?vec3(.88,.30,.06):vec3(.94,.86,.68)):(kp.x>0.?vec3(.94,.86,.68):vec3(.08,.42,.42));kc=mix(kc,vec3(.13,.09,.14),max(step(abs(kp.x),.0016),smoothstep(.0028,.0014,abs(kp.y-.020+.30*kp.x*kp.x/.072))));
     kc=mix(kc,vec3(.95,.72,.30),step(.90,kd));float kt=step(abs(kp.x-.006*sin(kp.y*120.)),.0022)*step(kp.y,-.09)*step(-.158,kp.y),bw=step(abs(kp.x-.006*sin(kp.y*120.)),.011*abs(fract((kp.y+.09)/.022)-.5)*2.)*step(kp.y,-.102)*step(-.156,kp.y);
     c=mix(c,kc,bk*step(kd,1.));c=mix(c,vec3(.95,.72,.30),bk*max(kt,bw));hB+=bk*step(kd,1.)*.0014;
     // yoke edging, woven scarf, cuffs, skin left smooth
     c=mix(c,mix(vec3(.90,.36,.07),vec3(.95,.82,.55),step(.5,fract(atan(b.z,abs(b.x)-.2)*6.))),teal*step(1.0,b.y)*step(b.y,1.394));
     float wv=sin(b.x*900.)*sin(b.y*900.),sb=saf*step(b.z,-.02)*step(.05,b.x);c*=1.+.10*wv*(1.-hK)*near2*step(b.y,1.545);
     c=mix(c,vec3(.45,.07,.09),sb*step(.5,fract(b.y/.055))*step(fract(b.y/.055),.60));c=mix(c,vec3(.96,.86,.62),sb*(step(.64,fract(b.y/.055))*step(fract(b.y/.055),.67)));
     float gn=vn(b.xy*190.+b.z*150.)*.6+vn(b.yz*420.)*.4;c*=1.+lea*.34*(gn-.5)*near2;hB+=lea*gn*.0007+(1.-lea)*saf*wv*.00015;
     diffuseColor.rgb=c;}`)
    .replace('#include <roughnessmap_fragment>','float roughnessFactor=mix(.86,.46,hK);{float br=step(vColor.b*2.2,vColor.r)*step(.40,vColor.r)*step(vColor.r,.75)*step(vColor.r*.60,vColor.g);roughnessFactor=mix(roughnessFactor,.28,br);}')
    .replace('#include <normal_fragment_maps>',`#include <normal_fragment_maps>
    {vec3 dx=dFdx(-vViewPosition),dy=dFdy(-vViewPosition);float hx=dFdx(hB),hy=dFdy(hB),nf=1.-smoothstep(3.,10.,length(vWs-cameraPosition));vec3 r1=cross(dy,normal),r2=cross(normal,dx);float dt=dot(dx,r1);vec3 gr=sign(dt)*(hx*r1+hy*r2);normal=normalize(abs(dt)*normal-nf*gr);}`)
    .replace('#include <lights_fragment_end>',`#include <lights_fragment_end>
    {float s=shF(vWs+vec3(0.,.04,0.));reflectedLight.directDiffuse*=s;reflectedLight.directSpecular*=s;vec3 V=normalize(vViewPosition);float rm=pow(1.-max(dot(V,normal),0.),3.);reflectedLight.indirectDiffuse+=diffuseColor.rgb*uZen*.30+rm*(uZen*.55+directionalLights[0].color*.10*s)*(.35+.65*smoothstep(-.3,.6,normal.y));}`)};return m};
const heroLoad=G=>{""")
open(p,'w').write(s)
