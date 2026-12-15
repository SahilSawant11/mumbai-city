R0='/Users/sahil/mumbai-city/';s=open(R0+'blender/old/index.before-colaba.html').read()
def R(a,b,c=1):
    global s
    assert s.count(a)==c,(s.count(a),a[:100]);s=s.replace(a,b)
js=open(R0+'blender/colaba.js').read()
R("let termini=null,","let colaba=null,cwDrop=null,boats=null,kit=null,world0=null;const PLAZA=[1449,5262,1449,5319,1487,5313,1496,5315,1521,5345,1529,5344,1540,5331.5,1550,5330.5,1562,5314,1568,5308,1543,5275,1566,5212,1530,5209.5,1513,5206,1499,5190,1480,5194,1498,5220,1475,5229,1464,5238];let termini=null,")
R("    stationBuild=(solid,walkMat)=>{",js+"    stationBuild=(solid,walkMat)=>{")
R("      const PPL=[],WLK=[];\n","      const PPL=[],WLK=[];kit={batch,vm,sign,signT,name,txt};\n")
R("if(beach)beach(solid,walkMat,tintM,lod)}","if(beach)beach(solid,walkMat,tintM,lod);if(colaba){world0=isLand;colaba(solid,walkMat,tintM,plate,lod,cway,inB);solid(1533,5311,.6623,4.6,7,23.5,13)}}")
R("inST=(x,z)=>{for(","inST=(x,z)=>{if(x>1445&&x<1570&&z>5185&&z<5346&&ptIn(PLAZA,x,z))return true;for(")
# stalls are sited before the rest of the street furniture so nothing else lands on them
R("  const RAD={ShopCloth:200,","""  const cway=[];{const LN=(C.roads.secondary||[]).filter(l=>{for(let i=0;i<l.length;i+=2)if(!(l[i]>1080&&l[i]<1310&&l[i+1]>4950&&l[i+1]<5500))return false;return true}),SP=[];LN.forEach((l,li)=>along(l,3,(x,z)=>SP.push([x,z,li])));
   LN.forEach(l=>along(l,2.75,(x,z,dx,dz)=>{if(z<5015||z>5490)return;for(const k of[1,-1]){const d=l.w/2+1.35,X=x+k*dz*d,Z=z-k*dx*d,fx=k*dz,fz=-k*dx;if(inB(X,Z)||inB(X+fx*1.6,Z+fz*1.6)||onRoad(X,Z,.6)||onRoad(X+fx*1.8,Z+fz*1.8,.2)||SP.some(q=>(q[0]-X-fx*3)**2+(q[1]-Z-fz*3)**2<20)||crossings.some(c=>Math.abs(c[0]-X)<7&&Math.abs(c[1]-Z)<7)||cway.some(q=>(q.x-X)**2+(q.z-Z)**2<6.6))continue;if(Math.sin(X*12.9+Z*78.2)>.82)continue;cway.push({x:X,y:hgt(X,Z)+.53,z:Z,a:Math.atan2(fx,fz)})}}));
   for(const k in It)if(k!=='Shutter'&&!k.startsWith('Shop'))It[k]=It[k].filter(t=>!cway.some(q=>(q.x-t.x)**2+(q.z-t.z)**2<9));for(let i=parked.length;i--;)if(cway.some(q=>(q.x-parked[i].x)**2+(q.z-parked[i].z)**2<90))parked.splice(i,1);for(let i=yard.length;i--;)if(cway.some(q=>(q.x-yard[i][0])**2+(q.z-yard[i][1])**2<90))yard.splice(i,1)}
  const RAD={ShopCloth:200,""")
# walking onto plates built over the water
R("const seaWall=(x,z)=>walk.onG&&!world.isLand(x,z);","const seaWall=(x,z)=>walk.onG&&!world.isLand(x,z)&&world.objTop(x,z)<0;")
# ferry ride
R("const board=()=>{if(!trainNear)return;","""const boatOff=()=>{const F=walk.boat;if(!F)return;if(F.w>0){const p=boats.off();hero.position.set(...p);bodyY=p[1];walk.v.set(0,0,0);walk.onG=true;walk.boat=null;showKeys();ask('')}};
const boatStep=dt=>{const F=walk.boat,k=walk.keys,j=walk.joy,p=hero.position,c=Math.cos(F.a),s=Math.sin(F.a),ox=p.x,oy=p.y,oz=p.z,B=walk.bp;
  const ix=(k.KeyD||k.ArrowRight?1:0)-(k.KeyA||k.ArrowLeft?1:0)+j.x,iz=(k.KeyW||k.ArrowUp?1:0)-(k.KeyS||k.ArrowDown?1:0)-j.y,im=Math.min(1,Math.hypot(ix,iz));const da=Math.atan2(Math.sin(F.a-B.a),Math.cos(F.a-B.a));B.a=F.a;look.yaw+=da;walk.yaw+=da;
  if(im>0){const fx=-Math.sin(look.yaw),fz=-Math.cos(look.yaw),wx=fx*iz-fz*ix,wz=fz*iz+fx*ix,l=Math.hypot(wx,wz)||1,v=2.6*im*dt/l;B.x=Math.max(-1.25,Math.min(1.25,B.x+(wx*c-wz*s)*v));B.z=Math.max(-6.2,Math.min(4.9,B.z+(wx*s+wz*c)*v));const d=Math.atan2(wx,wz)-walk.yaw;walk.yaw+=Math.atan2(Math.sin(d),Math.cos(d))*Math.min(1,dt*10)}
  p.set(F.x+c*B.x+s*B.z,F.y+boats.deck-Math.sin(F.r)*B.x,F.z-s*B.x+c*B.z);bodyY=p.y;hero.rotation.y=walk.yaw;walk.v.set(0,0,0);walk.onG=true;heroPose(dt,im*2.6,false);rope.visible=false;shadow.visible=false;
  ctl.target.set(p.x,p.y+1.4,p.z);const cp=Math.cos(look.pitch),R=look.dist;dv.set(p.x+Math.sin(look.yaw)*cp*R,Math.max(.8,p.y+1.4+Math.sin(look.pitch)*R),p.z+Math.cos(look.yaw)*cp*R);cam.position.x+=p.x-ox;cam.position.y+=p.y-oy;cam.position.z+=p.z-oz;cam.position.lerp(dv,1-Math.exp(-dt*9));cam.lookAt(ctl.target);cam.fov+=(58-cam.fov)*Math.min(1,dt*3);cam.updateProjectionMatrix();sunL.position.copy(p).addScaledVector(U.uSun.value,60);sunL.target.position.copy(p);
  ask(F.w>0?(F.w>26&&F.lap?'Step off at the Gateway':'Step off. Leaving soon'):'');if(F.w<=0)F.lap=1};
const board=()=>{if(walk.boat){boatOff();return}if(boats&&!walk.ride&&!walk.fly){const F=boats.near(hero.position);if(F){walk.swing=null;walk.boat=F;F.lap=0;F.w=Math.min(F.w,6);walk.bp={x:0,z:3.4,a:F.a};walk.yaw=F.a;look.yaw=F.a+Math.PI-.5;look.pitch=.16;look.dist=7.5;hintEl.classList.add('off');return}}if(!trainNear)return;""")
R("if(walk.ride){rideStep(dt);return}","if(walk.ride){rideStep(dt);return}if(walk.boat){boatStep(dt);return}")
R("ask(n&&n.d<5&&Math.abs(n.v)<6?'Board the train':'')}","ask(n&&n.d<5&&Math.abs(n.v)<6?'Board the train':boats&&!walk.fly&&boats.near(hero.position)?'Board the harbour ferry':'')}")
R("if(walk.ride)return;\n  if(e.code==='KeyF'","if(walk.ride)return;if(walk.boat&&e.code==='KeyF'&&!e.repeat){walk.boat=null;ask('');walk.onG=true}if(walk.boat)return;\n  if(e.code==='KeyF'")
R("if(!walk.ride)setFly(!walk.fly)","if(!walk.ride){if(walk.boat){walk.boat=null;ask('');walk.onG=true}setFly(!walk.fly)}")
R("walk.ride=null;ask('');","walk.ride=walk.boat=null;ask('');")
R("const dropAt=i=>{walk.ride=null;","const dropAt=i=>{walk.ride=walk.boat=null;if(i===0&&boats)boats.call();")
R("else if(ex){bodyY=1e9;b=[t.x,gAt(t.x,t.z),t.z]}","else if(ex){const c=ex===2&&cwDrop&&cwDrop();bodyY=1e9;if(c){t.x=c[0];t.z=c[1];f.x=c[2];f.z=c[3]}b=[t.x,gAt(t.x,t.z),t.z]}")
R("['G','Board or leave a train']","['G','Board or leave a train or ferry']")
R("[18.9228,72.8335],[18.9220,72.8347]],","[18.92233,72.83426],[18.92197,72.83457],0,0,1],\n  ['Colaba','कुलाबा',L(18.9222,72.8345,44),L(18.9238,72.8315,6),[18.92374,72.83200],[18.92290,72.83170],0,0,2],")
R("START=5;","START=6;")
R("['चर्चगेट','Churchgate',18.9345,72.8268]","['कुलाबा कॉजवे','Colaba Causeway',18.9240,72.8319],['कुलाबा कॉजवे','Colaba Causeway',18.9222,72.8311],['चर्चगेट','Churchgate',18.9345,72.8268]")
R("k.x=x;k.z=z;k.dx=dx;k.dz=dz;","k.x=x;k.z=z;k.dx=dx;k.dz=dz;k.n=n;")
R("if(ex*ex+ez*ez>(rd+7)**2)continue;","const e2=ex*ex+ez*ez;if(e2>(rd+7)**2||e2<9&&n>o.n&&k.g<.15&&o.g<.15)continue;")
import re
for f in('city.json?v=4','landmarks.json?v=8'): assert s.count(f)>=1,f
s=s.replace('landmarks.json?v=8','landmarks.json?v=9')
open(R0+'index.html','w').write(s)
