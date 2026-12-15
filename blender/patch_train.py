R0='/Users/sahil/mumbai-city/';s=open(R0+'index.html').read()
def R(a,b,c=1):
    global s
    assert s.count(a)==c,(s.count(a),a[:90]);s=s.replace(a,b)
def cut(a,b,new):
    global s
    i=s.index(a);j=s.index(b,i);s=s[:i]+new+s[j:]
R("I.push(v,v+1,v+2,v+1,v+3,v+2);v+=4}}\n     const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(P,3));g.setAttribute('normal'","I.push(v,v+2,v+1,v+1,v+2,v+3);v+=4}}\n     const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(P,3));g.setAttribute('normal'")
R("const g=(.20+rr()*.12)*(r>4?.62:r>3?.8:1);m.setColorAt(i,tmp.setRGB(g*1.06,g,g*.93))","const g=(.23+rr()*.13)*(r>4?.62:r>3?.8:1);m.setColorAt(i,tmp.setRGB(g,g*.985,g*.96))")
R("let trains=null,","let trains=null,trainAt=null,trainNear=null,stationBuild=null,stationAt={},")
cut("    trains=dt=>{T0+=dt;","    // permanent way","""    // Stations on the way: trains brake, wait with open doors, and pull out again
    const ST=[['चर्चगेट','Churchgate',18.9353,72.8270],['मरीन लाईन्स','Marine Lines',18.9457,72.8238],['चर्नी रोड','Charni Road',18.9518,72.8187],['ग्रँट रोड','Grant Road',18.9637,72.8163],['मुंबई सेंट्रल','Mumbai Central',18.9697,72.8194],['महालक्ष्मी','Mahalaxmi',18.9826,72.8242],['लोअर परळ','Lower Parel',18.9955,72.8302],['प्रभादेवी','Prabhadevi',19.0075,72.8360],['दादर','Dadar',19.0186,72.8430],['छत्रपती शिवाजी महाराज टर्मिनस','CSMT',18.9424,72.8360],['मशीद','Masjid',18.9515,72.8383],['सँडहर्स्ट रोड','Sandhurst Road',18.9614,72.8400],['भायखळा','Byculla',18.9767,72.8331],['चिंचपोकळी','Chinchpokli',18.9870,72.8330],['करी रोड','Currey Road',18.9943,72.8330],['परळ','Parel',19.0094,72.8375]].map(a=>({m:a[0],n:a[1],p:L(a[2],a[3])}));
    const LEN=NCc*21.3,uS=(c,out,u)=>out?u:c.len-u;
    lines.forEach((c,li)=>{const out=c.out=li%2===0,S=[];ST.forEach(t=>{let d=1e18,s=0;c.P.forEach(q=>{const e=(q[0]-t.p.x)**2+(q[1]-t.p.z)**2;if(e<d){d=e;s=q[2]}});if(d<190*190){s=Math.max(134,s);S.push({t,s,u:Math.max(LEN-4,Math.min(c.len-3,(out?s:c.len-s)+117))})}});c.S=S.sort((a,b)=>a.u-b.u);c.R=[];for(let r=0;r<RK;r++)c.R.push({u:LEN+(c.len-LEN-20)*((r+.3+li*.11)/RK%1),v:12,w:0});c.R.sort((a,b)=>b.u-a.u)});
    const coach=(li,r,k)=>{const c=lines[li],s=uS(c,c.out,c.R[r].u-k*21.3),A=pos(c,s+7),B=pos(c,s-7),x=(A[0]+B[0])/2,z=(A[1]+B[1])/2;return{x,z,y:(isLand(x,z)?hgt(x,z):5)+.6,a:Math.atan2(A[0]-B[0],A[1]-B[1]),v:c.R[r].v*(c.out?1:-1)}};
    trainAt=(li,r,k)=>{const o=coach(li,r,k),c=lines[li],q=c.R[r];o.stop=q.w>0?q.at:null;const n=c.S.find(t=>t.u>q.u+2);o.next=n?n.t.n:null;return o};
    trainNear=p=>{let b=null,bd=1e9;lines.forEach((c,li)=>c.R.forEach((q,r)=>{for(let k=0;k<NCc;k++){const o=coach(li,r,k),dx=p.x-o.x,dz=p.z-o.z;if(dx*dx+dz*dz>400)break*0;const ca=Math.cos(o.a),sa=Math.sin(o.a),l=dx*ca-dz*sa,t=dx*sa+dz*ca,d=Math.abs(l)+Math.max(0,Math.abs(t)-10);if(d<bd){bd=d;b={li,r,k,side:l<0?-1:1,door:Math.abs(t)<3.3?0:t<0?-6.6:6.6,d,v:q.v}}}}));return b};
    trains=dt=>{const n=[0,0],cx=cam.position.x,cz=cam.position.z;dt=Math.min(dt,.1);lines.forEach((c,li)=>{const out=c.out;c.R.forEach((q,r)=>{
        if(q.w>0){q.w-=dt;q.v=0;if(q.w<=0&&q.end&&c.R.some(o=>o!==q&&o.u<LEN+330))q.w=1;else if(q.w<=0&&q.end){q.end=false;q.u=LEN-4;q.done=c.S[0]&&c.S[0].u<LEN+30?null:q.done;if(walk.ride&&walk.ride.li===li&&walk.ride.r===r)getOff()}}
        else{const t=c.S.find(t=>t.u>q.u-.6&&t!==q.done);let lim=t?t.u:c.len-3;for(const o of c.R)if(o!==q&&o.u>q.u)lim=Math.min(lim,o.u-LEN-40);const d=Math.max(0,lim-q.u),V=Math.min(20,Math.sqrt(2*.95*d)+.15);q.v+=Math.max(-2.2*dt,Math.min(.95*dt,V-q.v));if(d<.05)q.v=0;q.u=Math.min(Math.max(lim,q.u),q.u+q.v*dt);
          if(t&&t.u-q.u<.4){q.w=14;q.v=0;q.done=t;q.at=t.t.n}if(q.u>=c.len-3.6){q.end=true;q.w=Math.max(q.w,14)}}
        for(let k=0;k<NCc;k++){const o=coach(li,r,k);if((o.x-cx)**2+(o.z-cz)**2>1500*1500)continue;const e=k===0||k===NCc-1?1:0,fw=(out?1:-1)*(k===0?1:-1)*(e?1:k%2?1:-1);q0.position.set(o.x,o.y,o.z);q0.rotation.set(0,o.a+(fw>0?Math.PI:0),0);q0.updateMatrix();tm[e].setMatrixAt(n[e]++,q0.matrix)}})});
      tm.forEach((m,i)=>{m.count=n[i];m.instanceMatrix.needsUpdate=true})};
    // platforms beside the tracks, where the mapped lines leave room
    stationBuild=(solid,walkMat)=>{const RP=new Map(),o=new THREE.Object3D();C.rail.forEach(l=>{for(let i=2;i<l.length;i+=2){const m=Math.ceil(Math.hypot(l[i]-l[i-2],l[i+1]-l[i-1])/2)||1;for(let k=0;k<m;k++){const x=l[i-2]+(l[i]-l[i-2])*k/m,z=l[i-1]+(l[i+1]-l[i-1])*k/m,g=Math.floor(x/5)+','+Math.floor(z/5);let A=RP.get(g);if(!A)RP.set(g,A=[]);A.push(x,z)}}});
      const clear=(x,z,r)=>{const a=Math.floor(x/5),b=Math.floor(z/5);for(let i=-1;i<2;i++)for(let j=-1;j<2;j++){const A=RP.get((a+i)+','+(b+j));if(A)for(let k=0;k<A.length;k+=2)if((A[k]-x)**2+(A[k+1]-z)**2<r*r)return false}return true};
      const SL=[],CN=[],PO=[],BD={},PP=[],done=[];
      lines.forEach((c,li)=>c.S.forEach(({t,s})=>{let best=null;for(const W of[5,3.6])for(const sd of[1,-1]){if(best)break;const A=[];let ok=0,n2=0;for(let d=-125;d<=125;d+=10){const a=pos(c,s+d-3),b=pos(c,s+d+3),an=Math.atan2(b[0]-a[0],b[1]-a[1]),l=sd*(1.95+W/2),x=(a[0]+b[0])/2+Math.cos(an)*l,z=(a[1]+b[1])/2-Math.sin(an)*l;n2++;if(clear(x,z,W/2+1.6)){ok++;A.push([x,z,an,W,sd,d])}}if(ok/n2>.6)best=A}
        if(!best)return;const mid=best[best.length>>1];if(done.some(q=>(q[0]-mid[0])**2+(q[1]-mid[1])**2<16))return;done.push(mid);if(!stationAt[t.n])stationAt[t.n]=[mid[0],mid[1],mid[2],mid[4]];
        best.forEach((q,i)=>{const[x,z,an,W,sd,d]=q;SL.push(q);solid(x,z,an,W/2,5.1,hgt(x,z)+1.62);if(Math.abs(d)<75){CN.push(q);if(i%2===0)PO.push(q)}if(i%6===3)(BD[t.n]||(BD[t.n]={t,A:[]})).A.push(q);for(let k=0;k<2;k++)if(Math.random()<.62)PP.push([x+Math.cos(an)*(Math.random()-.5)*(W-1.4)+Math.sin(an)*(Math.random()*9-4.5),z-Math.sin(an)*(Math.random()-.5)*(W-1.4)+Math.cos(an)*(Math.random()*9-4.5),an+(sd>0?-Math.PI/2:Math.PI/2)+(Math.random()-.5)*1.2])})}));
      const put=(g,c,A,f)=>{const mt=new THREE.MeshLambertMaterial({color:c});mt.onBeforeCompile=q=>shRecv(q);const m=new THREE.InstancedMesh(g,mt,Math.max(1,A.length));A.forEach((q,i)=>{f(q);o.updateMatrix();m.setMatrixAt(i,o.matrix)});m.frustumCulled=false;scene.add(m);return m},set=(q,y,w)=>{o.position.set(q[0],hgt(q[0],q[1])+y,q[1]);o.rotation.set(0,q[2],0);o.scale.set(w==null?q[3]:w,1,1)};
      put(new THREE.BoxGeometry(1,1.7,10.4),0x8f8a86,SL,q=>set(q,.75));put(new THREE.BoxGeometry(.35,.03,10.4),0xe7c23a,SL,q=>{set(q,1.63,1);const l=-q[4]*(q[3]/2-.55);o.position.x+=Math.cos(q[2])*l;o.position.z-=Math.sin(q[2])*l});
      put(new THREE.BoxGeometry(1,.16,10.4),0x9fb0b4,CN,q=>set(q,5.3,q[3]+.6));put(new THREE.BoxGeometry(.2,3.7,.2),0x5a6a78,PO,q=>set(q,3.45,1));
      for(const k in BD){const{t,A}=BD[k],cv2=document.createElement('canvas');cv2.width=512;cv2.height=160;const g=cv2.getContext('2d');g.fillStyle='#ffc91f';g.fillRect(0,0,512,160);g.strokeStyle='#17131f';g.lineWidth=8;g.strokeRect(10,10,492,140);g.fillStyle='#17131f';g.textAlign='center';const fit2=(s2,y,z)=>{let f=z;do{g.font=`800 ${f}px Mukta,sans-serif`;f-=3}while(g.measureText(s2).width>460&&f>16);g.fillText(s2,256,y)};fit2(t.m,78,62);fit2(t.n.toUpperCase(),132,46);const tx=new THREE.CanvasTexture(cv2);tx.encoding=THREE.sRGBEncoding;
        const m=new THREE.InstancedMesh(new THREE.BoxGeometry(.12,1.15,3.7),new THREE.MeshLambertMaterial({map:tx,emissive:0x3a2c08}),A.length);A.forEach((q,i)=>{set(q,3.55,1);o.rotation.y=q[2]+Math.PI/2;o.updateMatrix();m.setMatrixAt(i,o.matrix)});m.frustumCulled=false;scene.add(m)}
      const PC=[0xf1efe9,0x1c1d22,0x2b2d35,0xd9d5cb,0x6f7a63,0x8f9bb0,0xb9563c,0x3a4a6b,0xe7c14f];['ManFar','KurtaFar','SareeFar'].forEach((k,j)=>{const A=PP.filter((_,i)=>i%3===j);if(!A.length)return;const g=PROPS[k].clone();g.setAttribute('aP',new THREE.InstancedBufferAttribute(new Float32Array(A.length*2),2));const m=new THREE.InstancedMesh(g,walkMat(),A.length);A.forEach(([x,z,a],i)=>{o.position.set(x,hgt(x,z)+1.62,z);o.rotation.set(0,a,0);o.scale.setScalar(.92+i%7*.02);o.updateMatrix();m.setMatrixAt(i,o.matrix);m.setColorAt(i,tmp.set(PC[i*7%PC.length]))});m.frustumCulled=false;m.userData.noCast=true;scene.add(m)});
      if(location.hash==='#walk')console.log('STATIONS',Object.keys(stationAt).join(', '),'platform pieces',SL.length,'people',PP.length,'stops',lines.map(c=>c.S.length).join('/'))};
""")
R("if((dx*dx+dz*dz>400)break*0;","") if s.count("if((dx*dx+dz*dz>400)break*0;") else R("if(dx*dx+dz*dz>400)break*0;","if(dx*dx+dz*dz>400)continue;")
R("return m}),q=new THREE.Object3D();let T0=0;","return m}),q0=new THREE.Object3D(),q=q0;")
R("  world={WL,objTop","  if(stationBuild)stationBuild(solid,walkMat);\n  world={WL,objTop")
# ---- riding
R("const stepWalk=dt=>{\n","""const askEl=$('#ask');let askT='';
const ask=t=>{if(t===askT)return;askT=t;askEl.style.display=t?'flex':'none';askEl.textContent='';if(t){const k=document.createElement('kbd');k.textContent='G';askEl.append(k,t)}};
const getOff=()=>{const R=walk.ride;if(!R)return;walk.ride=null;const o=trainAt(R.li,R.r,R.k),c=Math.cos(o.a),s=Math.sin(o.a),l=R.side*3.3,p=hero.position;p.set(o.x+c*l+s*R.door,o.y+1.1,o.z-s*l+c*R.door);const g=gAt(p.x,p.z);if(g>p.y-1.2&&g<p.y+1)p.y=g;walk.v.set(s*o.v+c*R.side*2,0,c*o.v-s*R.side*2);if(Math.abs(o.v)<1)walk.v.set(0,0,0);walk.onG=false;showKeys()};
const board=()=>{if(!trainNear)return;if(walk.ride){getOff();return}const n=trainNear(hero.position);if(!n||n.d>5||Math.abs(n.v)>6)return;if(walk.fly)setFly(false);walk.swing=null;walk.ride={...n,a0:trainAt(n.li,n.r,n.k).a};const o=trainAt(n.li,n.r,n.k);walk.yaw=Math.atan2(n.side*Math.cos(o.a),-n.side*Math.sin(o.a));look.yaw=walk.yaw+(Math.abs(o.a)<1.57?.75:-.75)*n.side;look.pitch=.10;look.dist=6.5};
askEl.addEventListener('click',board);
const rideStep=dt=>{const R=walk.ride,o=trainAt(R.li,R.r,R.k),p=hero.position,c=Math.cos(o.a),s=Math.sin(o.a),ox=p.x,oy=p.y,oz=p.z,l=R.side*1.50;p.set(o.x+c*l+s*(R.door+.02),o.y+1.12,o.z-s*l+c*(R.door+.02));
  const da=Math.atan2(Math.sin(o.a-R.a0),Math.cos(o.a-R.a0));R.a0=o.a;look.yaw+=da;walk.yaw=Math.atan2(R.side*c,-R.side*s);hero.rotation.y=walk.yaw;walk.v.set(0,0,0);walk.onG=true;heroPose(dt,0,false);rope.visible=false;shadow.visible=false;
  ctl.target.set(p.x,p.y+1.3,p.z);const cp=Math.cos(look.pitch),D=look.dist;dv.set(p.x+Math.sin(look.yaw)*cp*D,Math.max(p.y+1.3+Math.sin(look.pitch)*D,gAt(p.x,p.z)+.4),p.z+Math.cos(look.yaw)*cp*D);cam.position.x+=p.x-ox;cam.position.y+=p.y-oy;cam.position.z+=p.z-oz;cam.position.lerp(dv,1-Math.exp(-dt*9));cam.lookAt(ctl.target);
  cam.fov+=(58-cam.fov)*Math.min(1,dt*3);cam.updateProjectionMatrix();sunL.position.copy(p).addScaledVector(U.uSun.value,60);sunL.target.position.copy(p);
  ask(o.stop?'Get off at '+o.stop:o.next?'Jump off. Next stop, '+o.next:'Jump off')};
let askN=0;
const stepWalk=dt=>{
  if(walk.ride){rideStep(dt);return}
  if(trainNear&&!(askN++%8)){const n=walk.fly&&walk.v.length()>12?null:trainNear(hero.position);ask(n&&n.d<5&&Math.abs(n.v)<6?'Board the train':'')}
""")
R("if(e.code==='KeyF'&&!e.repeat)setFly(!walk.fly);","if(e.code==='KeyG'&&!e.repeat)board();if(walk.ride)return;\n  if(e.code==='KeyF'&&!e.repeat)setFly(!walk.fly);")
R("$('#swing').addEventListener('click',()=>setFly(!walk.fly));","$('#swing').addEventListener('click',()=>{if(!walk.ride)setFly(!walk.fly)});")
R("const exitWalk=()=>{pause(false);","const exitWalk=()=>{pause(false);walk.ride=null;ask('');")
R("['E','Swing'],['Esc','Menu']]","['E','Swing'],['G','Board or leave a train'],['Esc','Menu']]")
R('<div id="hint"></div>','<div id="hint"></div><button id="ask"></button>')
R(".walking #hud,.walking #bar{display:none}","#ask{display:none;position:fixed;z-index:2;left:50%;bottom:104px;transform:translateX(-50%);align-items:center;gap:12px;background:var(--board);color:var(--ink);border-radius:5px;padding:0 20px 0 12px;font-size:19px;white-space:nowrap;box-shadow:0 8px 22px rgba(20,8,40,.4)}#ask kbd{background:var(--ink);color:#fff;box-shadow:none}body:not(.walking) #ask{display:none!important}\n.walking #hud,.walking #bar{display:none}")
R("  ['Wankhede','वानखेडे',L(","  ['Churchgate','चर्चगेट',L(18.9392,72.8262,24),L(18.9352,72.8272,5),[18.9353,72.8270],[18.9420,72.8262],0,'Churchgate'],\n  ['Wankhede','वानखेडे',L(")
R("START=4;","START=5;")
R("const dropAt=i=>{const[,,,,[la,lo],[fa,fo],alt]=VW[i],t=L(la,lo),f=L(fa,fo);let b=null,d=1e18;if(!alt)","const dropAt=i=>{walk.ride=null;const[,,,,[la,lo],[fa,fo],alt,stn]=VW[i],t=L(la,lo),f=L(fa,fo);let b=null,d=1e18;const sq=stn&&stationAt[stn];if(sq)b=[sq[0],gAt(sq[0],sq[1]),sq[1]];else if(!alt)")
R("?v=7'","?v=8'",s.count("?v=7'"))
open(R0+'index.html','w').write(s)
# implausible mapped heights
p=R0+'blender/fix_md.py';f=open(p).read()
if 'implausible' not in f:
    f=f.replace("print('heights set',n)","print('heights set',n)\nfor b in B:\n    if b[0]>330: b[0]=160  # implausible tag, no such tower here");open(p,'w').write(f)
