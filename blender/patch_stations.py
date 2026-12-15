import json
R0='/Users/sahil/mumbai-city/';s=open(R0+'blender/old/index.before-stations.html').read()
def R(a,b,c=1):
    global s
    assert s.count(a)==c,(s.count(a),a[:90]);s=s.replace(a,b)
js=open(R0+'blender/stations.js').read()
R("let trains=null,","let termini=null,people=null,beach=null,bodyY=1e9;const extra=[];let trains=null,")
R("    stationBuild=(solid,walkMat)=>{",js+"    stationBuild=(solid,walkMat)=>{")
R("lines.forEach((c,li)=>c.S.forEach(({t,s})=>{let best=null;","lines.forEach((c,li)=>c.S.forEach(({t,s})=>{if(C.pf&&(t.n==='Churchgate'||t.n==='CSMT'))return;let best=null;")
R("if(stationBuild)stationBuild(solid,walkMat);","{const lod=(k,A)=>{if(PROPS[k+'Far']){stream(PROPS[k+'Far'],A,220,200);near[near.length-1].min2=40*40;stream(PROPS[k],A,40,24)}else stream(PROPS[k],A,160,200)};if(termini)termini(solid,walkMat,tintM,plate,lod);if(beach)beach(solid,walkMat,tintM,lod)}if(stationBuild)stationBuild(solid,walkMat);")
R("solid=(x,z,a,hx,hz,top)=>{const e=[x,z,Math.cos(a),Math.sin(a),hx,hz,top],","solid=(x,z,a,hx,hz,top,bot)=>{const e=[x,z,Math.cos(a),Math.sin(a),hx,hz,top,bot],")
R("  const objTop=(x,z,m=0)=>{let t=-9;for(const[ox,oz,c,s,hx,hz,h]of OB.get(Math.floor(x/8)+','+Math.floor(z/8))||[]){const dx=x-ox,dz=z-oz;if(h>t&&","""  const PLT=new Map(),plate=(q,h)=>{let x0=1e9,x1=-1e9,z0=1e9,z1=-1e9;for(let i=0;i<q.length;i+=2){x0=Math.min(x0,q[i]);x1=Math.max(x1,q[i]);z0=Math.min(z0,q[i+1]);z1=Math.max(z1,q[i+1])}for(let i=Math.floor(x0/8);i<=Math.floor(x1/8);i++)for(let j=Math.floor(z0/8);j<=Math.floor(z1/8);j++){const k=i+','+j;let A=PLT.get(k);if(!A)PLT.set(k,A=[]);A.push([q,h])}};
  // underside of whatever roof is above height y
  const ceilAt=(x,z,y)=>{let b=1e9;for(const[ox,oz,c,s,hx,hz,,bt]of OB.get(Math.floor(x/8)+','+Math.floor(z/8))||[]){if(bt==null||bt<=y||bt>=b)continue;const dx=x-ox,dz=z-oz;if(Math.abs(dx*c-dz*s)<hx&&Math.abs(dx*s+dz*c)<hz)b=bt}return b};
  const objTop=(x,z,m=0)=>{let t=-9;const ck=Math.floor(x/8)+','+Math.floor(z/8),PA=PLT.get(ck);if(PA)for(const[q,h]of PA)if(h>t&&ptIn(q,x,z))t=h;for(const[ox,oz,c,s,hx,hz,h,bt]of OB.get(ck)||[]){const dx=x-ox,dz=z-oz;if(h>t&&!(bt!=null&&bodyY<bt)&&""")
R("world={WL,objTop,","world={WL,ceilAt,objTop,")
R("  if(walk.ride){rideStep(dt);return}","  bodyY=hero.position.y;if(walk.ride){rideStep(dt);return}")
R("  const g=gAt(nx,nz);\n  if(walk.fly)","  {const cl=world.ceilAt(nx,nz,p.y);if(ny+1.95>cl){ny=cl-1.95;if(v.y>0)v.y=0}}\n  const g=gAt(nx,nz);\n  if(walk.fly)")
R("dv.set(tx+ex*dd,ty+ey*dd,tz+ez*dd);if(walk.fly)","dv.set(tx+ex*dd,ty+ey*dd,tz+ez*dd);{const cl=Math.min(world.ceilAt(dv.x,dv.z,p.y),world.ceilAt(p.x,p.z,p.y)<1e8&&dd<14?world.ceilAt(p.x,p.z,p.y):1e9);if(dv.y>cl-.5)dv.y=cl-.5}if(walk.fly)")
R("if(sq){b=[sq[0],gAt(sq[0],sq[1]),sq[1]];","if(sq){bodyY=2;b=[sq[0],gAt(sq[0],sq[1]),sq[1]];")
R("    trains=dt=>{const n=[0,0]","    trains=dt=>{for(const f of extra)f(dt);const n=[0,0]")
# keep other things out of the station halls
R("  const onRail=(x,z,r)=>","""  const STR=C.pf?[[761,3869,.165,28,98],[787,4018,.19,21,60],[1613,3180,.10,47,80],[1621.9,3274.3,.10,51,19]]:[],inST=(x,z)=>{for(const[a,b,r,w,l]of STR){const dx=x-a,dz=z-b,c=Math.cos(r),s=Math.sin(r);if(Math.abs(dx*c-dz*s)<w&&Math.abs(dx*s+dz*c)<l)return true}return false};
  polys.forEach((b,i)=>{if(LMX.has(i)||!STR.length)return;const q=b[2];let x=0,z=0;for(let k=0;k<q.length;k+=2){x+=q[k]*2/q.length;z+=q[k+1]*2/q.length}if(inST(x,z)){b[0]=.05;LMX.set(i,null)}});
  const onRail=(x,z,r)=>""")
R("const inB=(x,z)=>(cells","const inB=(x,z)=>inST(x,z)||(cells")
R("||onRail(cx,cz,","||inST(cx,cz)||ptIn(C.areas.sand[0],cx,cz)||[[w/2,0],[-w/2,0],[0,d/2],[0,-d/2]].some(([u,v])=>ptIn(C.areas.sand[0],cx+u*Math.cos(a)-v*Math.sin(a),cz+u*Math.sin(a)+v*Math.cos(a)))||onRail(cx,cz,")
R("[18.9535,72.8155],[18.9470,72.8160]]","[18.95520,72.81090],[18.95545,72.80900],0,0,1]")
R("[la,lo],[fa,fo],alt,stn]=VW[i]","[la,lo],[fa,fo],alt,stn,ex]=VW[i]")
R("trainCall(stn)}","trainCall(stn)}else if(ex){bodyY=1e9;b=[t.x,gAt(t.x,t.z),t.z]}")
R("city.json?v=3","city.json?v=4")
R("    [['green','#3f5a3a'],['pitch'","    {const f=C.areas.sand[0];g.lineCap=g.lineJoin='round';g.strokeStyle='#c9a979';g.lineWidth=46*sx;const e=f.slice(2*(f.length/2-11));path(e.concat(f.slice(0,6)));g.stroke()}\n    [['green','#3f5a3a'],['pitch'")
open(R0+'index.html','w').write(s)
