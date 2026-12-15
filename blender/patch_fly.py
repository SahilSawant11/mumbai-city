p='blender/hero.py';s=open(p).read()
def R(a,b,c=1):
    global s
    assert s.count(a)==c,(s.count(a),a[:90]);s=s.replace(a,b)
R("action('Idle',80,idle,5);","""def hover(p):
    s=math.sin(p); return tail(dict(spine=(-.04,0,0),chest=(-.05+.02*s,0,0),head=(.06,0,0),armL=(-.12,-.55-.06*s,0),armR=(-.12,.55+.06*s,0),foreL=(-.45,0,0),foreR=(-.45,0,0),thighL=(-.42+.05*s,-.04,0),shinL=(.75,0,0),thighR=(.06-.05*s,.04,0),shinR=(.30,0,0),footL=(.55,0,0),footR=(.6,0,0)),.45,p,.14),0
def fly(p):
    s=math.sin(p); return tail(dict(spine=(-.10,0,0),chest=(-.14+.015*s,0,0),head=(-.62,0,0),armL=(.30+.02*s,-.34,0),armR=(.30-.02*s,.34,0),foreL=(-.10,0,0),foreR=(-.10,0,0),thighL=(.10+.04*s,-.03,0),thighR=(.16-.04*s,.03,0),shinL=(.10,0,0),shinR=(.22,0,0),footL=(.75,0,0),footR=(.75,0,0)),.10,p*2,.16),0
action('Hover',60,hover,5); action('Fly',24,fly,3); action('Idle',80,idle,5);""")
open(p,'w').write(s)
p='index.html';s=open(p).read()
R("sw:false};\n","sw:false,fly:false,bank:0,dy:0};\n")
# model sits on a pivot at waist height so he can lie into the wind
R("  hero.add(G.scene);HA.m=","  const pv=new THREE.Group();pv.rotation.order='ZXY';pv.position.y=1;G.scene.position.y=-1;pv.add(G.scene);hero.add(pv);HA.pv=pv;HA.m=")
R("T={Idle:0,Walk:0,Run:0,Jump:0,Swing:0};walk.climb","T={Idle:0,Walk:0,Run:0,Jump:0,Swing:0,Hover:0,Fly:0},fs=walk.v.length(),fm=walk.fly?Math.max(0,Math.min(1,(fs-7)/13)):0,ez=Math.min(1,dt*5);\n  HA.pv.rotation.x+=((fm?fm*(1.38-Math.asin(Math.max(-1,Math.min(1,walk.v.y/(fs||1))))*.9):0)-HA.pv.rotation.x)*ez;walk.bank+=((walk.fly?-Math.max(-.9,Math.min(.9,walk.dy*1.6))*fm:0)-walk.bank)*ez;HA.pv.rotation.z=walk.bank;walk.climb")
R("  if(walk.swing||walk.climb>0)T.Swing=1;","  if(walk.fly){T.Fly=fm;T.Hover=1-fm}else if(walk.swing||walk.climb>0)T.Swing=1;")
# controls
R("wantS=k.KeyE||walk.sw,","wantS=(k.KeyE||walk.sw)&&!walk.fly,")
R("  if(walk.onG&&!walk.swing){const sp=","""  if(jp&&!walk.onG&&!walk.fly&&!walk.swing)setFly(true);
  const up=(k.Space?1:0)-(k.KeyC?1:0);
  if(walk.fly){const S=run?78:32,a=look.pitch-.16,pe=Math.abs(a)<.07?0:a-Math.sign(a)*.07,c=Math.cos(pe);
    dv.set(fw.x*c*iz-fw.z*ix*.65,-Math.sin(pe)*iz,fw.z*c*iz+fw.x*ix*.65);if(dv.length()>1)dv.normalize();dv.multiplyScalar(S);dv.y+=up*(run?34:17);if(!im&&!up)dv.y+=Math.sin(performance.now()/520)*.5;
    if(p.y>520&&dv.y>0)dv.y=0;v.lerp(dv,1-Math.exp(-dt*(im||up?2.3:1.9)))}
  else if(walk.onG&&!walk.swing){const sp=""")
R("{const q=v.length();if(q>26&&!walk.onG)","if(!walk.fly){const q=v.length();if(q>26&&!walk.onG)")
R("if(walk.swing||!walk.onG||im>0){if(into>3","if(!walk.fly&&(walk.swing||!walk.onG||im>0)){if(into>3")
R("if(hitW&&im>0&&!walk.swing){v.y=","if(hitW&&im>0&&!walk.swing&&!walk.fly){v.y=")
R("  if(ny<=g){ny=g;if(v.y<0)v.y=0;walk.onG=true;","""  if(walk.fly){walk.onG=false;const fl=g<-1?1.3:g;if(ny<=fl+.05){const land=g>=-1&&up<=0&&Math.hypot(v.x,v.z)<15;ny=fl+(land?0:.06);if(v.y<0)v.y=0;if(land){setFly(false);walk.onG=true;walk.dj=true}}}
  else if(ny<=g){ny=g;if(v.y<0)v.y=0;walk.onG=true;""")
R("d=Math.atan2(Math.sin(d),Math.cos(d));walk.yaw+=d*","d=Math.atan2(Math.sin(d),Math.cos(d));walk.dy=d;walk.yaw+=d*")
R("look.pitch=Math.max(-.35,","look.pitch=Math.max(walk.fly?-1.1:-.35,")
R("look.dist*(1+Math.min(.6,v.length()/60))","look.dist*(1+Math.min(.7,v.length()/75))")
R("  shadow.position.set(p.x,gAt(p.x,p.z)+.06,p.z);","  shadow.position.set(p.x,gAt(p.x,p.z)+.06,p.z);shadow.visible=p.y-gAt(p.x,p.z)<30;trails(dt);wind(v.length());")
R("const stepWalk=dt=>{",r"""// Flight: wind streaks off both hands, plus a synthesised wind sound
const TN=34,trG=new THREE.BufferGeometry(),trP=new Float32Array(TN*12),trA=new Float32Array(TN*4),trH=[[],[]],trI=[];
for(let s=0;s<2;s++)for(let i=0;i<TN-1;i++){const q=(s*TN+i)*2;trI.push(q,q+1,q+3,q,q+3,q+2)}
for(let s=0;s<2;s++)for(let i=0;i<TN;i++)trA[(s*TN+i)*2]=trA[(s*TN+i)*2+1]=1-i/(TN-1);
trG.setAttribute('position',new THREE.BufferAttribute(trP,3));trG.setAttribute('aA',new THREE.BufferAttribute(trA,1));trG.setIndex(trI);
const trM=new THREE.Mesh(trG,new THREE.ShaderMaterial({uniforms:{uK:{value:0}},transparent:true,depthWrite:false,side:THREE.DoubleSide,blending:THREE.AdditiveBlending,vertexShader:`attribute float aA;varying float a;void main(){a=aA;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,fragmentShader:`uniform float uK;varying float a;void main(){gl_FragColor=vec4(vec3(1.,.82,.62)*a*a*uK,1.);}`}));
trM.frustumCulled=false;trM.userData.noCast=true;trM.visible=false;scene.add(trM);const trV=new THREE.Vector3();
const trails=dt=>{const k=walk.fly?Math.max(0,Math.min(1,(walk.v.length()-16)/30)):0,u=trM.material.uniforms.uK;u.value+=(k*.55-u.value)*Math.min(1,dt*4);trM.visible=u.value>.01;
  ['handL','handR'].forEach((n,s)=>{const b=HA[n]||(HA[n]=HA.pv&&HA.pv.getObjectByName(n));if(!b)return;b.getWorldPosition(trV);const H=trH[s];H.unshift(trV.clone());if(H.length>TN)H.pop();
    for(let i=0;i<TN;i++){const q=H[Math.min(i,H.length-1)],o=(s*TN+i)*6,w=.035*(1-i/TN);trP[o]=trP[o+3]=q.x;trP[o+1]=q.y-w;trP[o+4]=q.y+w;trP[o+2]=trP[o+5]=q.z}});trG.attributes.position.needsUpdate=true};
let wnd=null;const wind=sp=>{if(wnd){const k=Math.min(1,sp/78),t=wnd.c.currentTime;wnd.g.gain.setTargetAtTime(walk.on&&walk.fly?.02+k*k*.22:0,t,.15);wnd.f.frequency.setTargetAtTime(260+k*1300,t,.2)}};
const setFly=on=>{if(walk.fly===on)return;walk.fly=on;walk.swing=null;walk.climb=walk.over=0;if(on){if(walk.onG)walk.v.y=13;walk.onG=false;look.dist=Math.max(look.dist,7.5);
    if(!wnd)try{const c=new(window.AudioContext||window.webkitAudioContext)(),b=c.createBuffer(1,c.sampleRate*3,c.sampleRate),a=b.getChannelData(0);let l=0;for(let i=0;i<a.length;i++){l=l*.96+(Math.random()*2-1)*.2;a[i]=l}
      const s=c.createBufferSource(),f=c.createBiquadFilter(),g=c.createGain();s.buffer=b;s.loop=true;f.type='lowpass';g.gain.value=0;s.connect(f);f.connect(g);g.connect(c.destination);s.start();wnd={c,f,g}}catch(_){}}
  $('#swing').textContent=on?'Land':'Fly'};
const stepWalk=dt=>{""")
R("const exitWalk=()=>{walk.on=false;","const exitWalk=()=>{walk.on=false;setFly(false);trM.visible=false;wind(0);")
R("hold($('#swing'),()=>{walk.sw=true},()=>{walk.sw=false});","$('#swing').addEventListener('click',()=>setFly(!walk.fly));")
R("  walk.keys[e.code]=true;","  if(e.code==='KeyF'&&!e.repeat)setFly(!walk.fly);\n  walk.keys[e.code]=true;")
R('class="glass">Swing</button>','class="glass">Fly</button>')
i=s.index('<div id="hint" class="glass">');j=s.index('</div>',i)
s=s[:i]+'<div id="hint" class="glass">Press F to fly, or press Space twice. W flies where you look, Shift goes fast, Space climbs, C descends, A and D turn. Slow down near the ground to land. On foot: WASD to move, Shift to sprint, hold E to swing. Drag or click to look, scroll to zoom, Esc to stop. On a phone: tap Fly, steer with the stick, push it fully for speed.'+s[j:]
R("to run, jump and swing across the rooftops","to run, jump and fly over the city"); R("you can run, jump and swing across the rooftops with","you can run, jump and fly over the city with")
# edge rush at high speed
R("uniform sampler2D tS,tD,tB;","uniform float uSp;uniform sampler2D tS,tD,tB;")
R("vec3 c=fxaa(uw);float d=ld(uw),e=0.;","vec3 c=fxaa(uw);float d=ld(uw),e=0.;if(uSp>.01){vec2 rv=vU-.5;float rk=smoothstep(.2,.7,length(rv))*uSp;vec3 rb=c;for(int i=1;i<6;i++)rb+=texture2D(tS,vU-rv*float(i)*.022*rk).rgb;c=mix(c,rb/6.,min(1.,rk*1.6));}")
R("const mFinal=shm({","const mFinal=shm({uSp:{value:0},")
R("  mFinal.uniforms.uN.value=cam.near;","  mFinal.uniforms.uSp.value=walk.on&&walk.fly?Math.max(0,Math.min(1,(walk.v.length()-34)/40)):0;mFinal.uniforms.uN.value=cam.near;")
open(p,'w').write(s)
