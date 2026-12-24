// ---- wings (put after FIT by blender/patch_wings.py): feather by feather, drawn in one go and moved by the graphics chip.
// Each wing is an arm (shoulder, elbow, wrist, tip) with flight feathers along it and rows of smaller ones over their roots, front and
// back. uP: how open (0 folded behind you, 1 spread), the beat, how fast the air goes by. They hang from the chest bone, so they go with
// every move, for you and for other players: folded on foot, half open in a jump, spread and beating in the air.
// WINGS.wear(root, id): put a pair on a hero model ('' takes them off). Ids: wing-dawn, wing-raven, wing-ember (blender/real_store.js sells them),
// and creator-wings, the creator's own (AFTERGLOW, blender/real_afterglow.js).
const WINGS=(()=>{
  // colours: near the root, at the tip, the shaft and the light through them
  const LOOK={'wing-dawn':[0xe8c795,0x9a5c2c,0xffe9bf],'wing-raven':[0x1b1c24,0x07080c,0x39415c],'wing-ember':[0x8e1a12,0xf0a030,0xffd27a]};
  let geo=null;const make=()=>{if(geo)return geo;const F=[],rnd=(()=>{let s=11;return()=>(s=(s*16807)%2147483647)/2147483647})();
    // a feather: where on the arm (0 shoulder, 1 elbow, 2 wrist, 3 tip), its direction open and folded (degrees, 0 out, -90 down), length, width, layer, tone
    const f=(u,o,c,l,w,z,t)=>F.push([u,o*Math.PI/180,c*Math.PI/180,l*(.96+rnd()*.08),w,z,t+(rnd()-.5)*.16]);
    const n=(k,g)=>{for(let i=0;i<k;i++)g(i/(k-1))},j=a=>(rnd()-.5)*a;
    n(11,t=>f(2+t,-84+t*78,-96+t*9,.80+.34*Math.sin(t*2.2+.35),.062,-.004-t*.008,.0));          // primaries
    n(15,t=>f(.55+t*1.45,-101+t*17,-99+t*4,.58+.24*t,.066,-.002,.05));                            // secondaries
    n(7,t=>f(.05+t*.6,-104,-101+t*2,.44+.14*t,.066,.004,.1));                                     // next to the body
    for(const s of[1,-1]){ // over their roots, on both faces
      n(26,t=>f(t*2.9,-100+t*t*72+j(4),-98+t*8+j(4),.36+.10*Math.sin(t*3),.052,s*.016,.22));
      n(30,t=>f(t*2.85,-98+t*t*66+j(6),-97+t*8+j(6),.23,.044,s*.026,.36));
      n(34,t=>f(t*2.8,-94+t*t*58+j(9),-95+t*9+j(9),.145,.037,s*.035,.5));
      n(38,t=>f(t*2.75,-84+t*t*50+j(14),-88+t*9+j(14),.095,.032,s*.038,.62))}
    n(44,t=>f(t*2.75,-60+t*t*40+j(24),-60+j(24),.07,.032,0,.72));n(44,t=>f(t*2.75,-20+t*t*22+j(30),10+j(30),.045,.030,j(.05),.8)); // the rounded front edge
    const q=new THREE.PlaneGeometry(2,1,2,typeof LITE!=='undefined'&&LITE?4:7),g=new THREE.InstancedBufferGeometry(),N=F.length*2,A=new Float32Array(N*4),B=new Float32Array(N*4);
    F.forEach((a,i)=>{for(const s of[0,1]){const k=(i*2+s)*4;A.set([a[0],a[1],a[2],a[3]],k);B.set([a[4],a[5],a[6],s?-1:1],k)}});
    g.index=q.index;g.setAttribute('position',q.attributes.position);g.setAttribute('aA',new THREE.InstancedBufferAttribute(A,4));g.setAttribute('aB',new THREE.InstancedBufferAttribute(B,4));g.instanceCount=N;return geo=g};
  const mat=id=>{const c=LOOK[id].map(h=>new THREE.Color(h));return new THREE.ShaderMaterial({side:THREE.DoubleSide,uniforms:{...U,uP:{value:new THREE.Vector4(0,0,0,0)},c0:{value:c[0]},c1:{value:c[1]},c2:{value:c[2]}},
    vertexShader:`attribute vec4 aA,aB;uniform vec4 uP;varying vec3 vW,vN;varying vec2 vF;varying float vT2,vL;
     vec2 d(float a){return vec2(cos(a),sin(a));}
     void main(){float o=uP.x,u=aA.x,y=position.y+.5,x=position.x,s=aB.w;
      // the arm, folded to open: lengths then angles
      vec3 L=vec3(.40,.54,.52),a=mix(vec3(1.30,-1.02,-1.50),vec3(.72,.16,-.20),o);
      vec2 p=d(a.x)*L.x*min(u,1.)+d(a.y)*L.y*clamp(u-1.,0.,1.)+d(a.z)*L.z*clamp(u-2.,0.,1.);
      // the feather: widest past the middle, a round tip, bending with the air
      float an=mix(aA.z,aA.y,o),l=aA.w*mix(.93,1.,o),w=aB.x*mix(.80,1.12,o)*sqrt(max(0.,1.-pow(max(y-.62,0.)/.38,2.)))*(.62+.38*smoothstep(0.,.45,y));vec2 f=d(an-.10*y*y),e=vec2(-f.y,f.x);
      p+=f*l*y+e*x*w;float z=aB.y*(1.-.75*y)+(1.-x*x)*.010+y*y*l*(.05+.05*sin(u*7.+aB.z*30.)*(1.-o));
      // the beat turns each wing about the shoulder, the tip a little behind; folded, they lie back
      float lag=p.x*.55,ph=uP.y,b=mix(.60,.24,o)+uP.z*sin(ph-lag)*(.55+.25*p.x)-uP.w*.10*p.x;z+=uP.z*cos(ph-lag)*y*l*.16;
      vec3 q=vec3(p.x*cos(b)+z*sin(b),p.y,-p.x*sin(b)+z*cos(b)),n=normalize(vec3(sin(b)-e.x*x*.5*cos(b),-e.y*x*.5,cos(b)));q.x*=s;n.x*=s;q.x+=s*.055;
      vF=vec2(x,y);vT2=aB.z;vL=u;vec4 wp=modelMatrix*vec4(q,1.);vW=wp.xyz;vN=mat3(modelMatrix)*n;gl_Position=projectionMatrix*viewMatrix*wp;}`,
    fragmentShader:`uniform vec3 uSun,uSunCol,uAmb,c0,c1,c2;uniform float uNight,uT;varying vec3 vW,vN;varying vec2 vF;varying float vT2,vL;${FOG}${NOISE}${SHF}
     void main(){float ax=abs(vF.x),y=vF.y;
      // barbs slant from the shaft; a few splits at the edge
      float br=sin((y*46.+ax*9.)+vT2*40.),sp=vn(vec2(y*9.+vT2*31.,sign(vF.x)*3.+vT2*17.));if(ax>1.-.32*smoothstep(.66,.80,sp)*smoothstep(.25,.6,y))discard;
      vec3 N=normalize(vN),V=normalize(cameraPosition-vW),S=normalize(uSun);if(dot(N,V)<0.)N=-N;
      float t=clamp(y*.85-vT2*.5+.1,0.,1.);vec3 d=mix(c0,c1,t*t);d=mix(d,c2,(1.-smoothstep(.03,.10,ax))*.55);d*=(.88+.12*br)*(.34+.66*smoothstep(.05,.62,y))*(.55+.45*smoothstep(1.02,.62,ax))*(1.+.22*sign(vF.x)*smoothstep(0.,.5,ax))*(.93+.14*vn(vW.xy*7.+vT2*9.));
      float sh=shF(vW+N*.10+vec3(0.,.04,0.)),nd=dot(N,S),df=max((nd+.3)/1.3,0.),th=pow(max(dot(-V,S),0.),3.)*.8+max(-nd,0.)*.35;
      vec3 c=d*(uAmb*(.86+.28*N.y)+vec3(.02)+uSunCol*(df*1.0+th*.5)*sh)+uSunCol*c2*pow(max(dot(normalize(S+V),N),0.),24.)*.16*sh;
      float nt=smoothstep(.2,.9,uNight);c+=d*vec3(1.,.66,.38)*nt*(.20+.25*max(N.y,0.)+.10*pow(1.-abs(dot(N,V)),2.));gl_FragColor=vec4(c,1.);}`})};
  const live=new Set();
  const wear=(root,id,ch,L)=>{AFTERGLOW.wear(root,id==='creator-wings',ch,L);const old=root.userData.wings;if(old&&old.id===id)return;if(old){old.m.parent&&old.m.parent.remove(old.m);old.m.material.dispose();live.delete(old);root.userData.wings=null}if(!LOOK[id]||!ch)return;
    const m=new THREE.Mesh(make(),mat(id));m.frustumCulled=false;m.userData.noCast=true;m.matrixAutoUpdate=false;m.matrix.copy(L).multiply(new THREE.Matrix4().makeTranslation(0,1.34,-.125));ch.add(m);const w={id,m,root,o:0,ph:0,b:0,sp:0,p:new THREE.Vector3(),n:0};root.userData.wings=w;live.add(w)};
  const wp=new THREE.Vector3();
  // how open and how hard they beat comes from the clips playing on that model (acts: name -> action)
  const tick=dt=>{AFTERGLOW.tick(dt);for(const w of live){let r=w.root;while(r.parent)r=r.parent;if(!r.isScene){if(++w.n>600)live.delete(w);continue}w.n=0;const A=w.root.userData.acts||{},g=k=>A[k]&&A[k].getEffectiveWeight?A[k].getEffectiveWeight():0,fly=g('Fly'),hov=g('Hover'),jmp=g('Jump')+g('Swing');
    w.m.getWorldPosition(wp);const v=w.p.lengthSq()?wp.distanceTo(w.p)/Math.max(dt,1e-3):0,up=(wp.y-w.p.y)/Math.max(dt,1e-3);w.p.copy(wp);w.sp+=(Math.min(v,60)-w.sp)*Math.min(1,dt*4);
    const show=w.root.userData.wingShow?.86:0,O=Math.max(show,Math.min(1,fly+hov+jmp*.75)),B=hov*.62+fly*(up>1?.55:.20)+jmp*.22+(show?.07:0);w.o+=(O-w.o)*Math.min(1,dt*(O>w.o?6:3));w.b+=(B-w.b)*Math.min(1,dt*4);w.ph+=dt*(show&&!hov&&!fly?1.6:hov*7.5+fly*(up>1?8:3.2)+jmp*6+1.2);
    w.m.material.uniforms.uP.value.set(w.o+.015*Math.sin(w.ph*.5),w.ph%6.28318,w.b+.012,Math.min(1,w.sp/30))}};
  return{wear,tick,ids:Object.keys(LOOK),LOOK}})();
