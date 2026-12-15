# core.html: present-day South Mumbai only (Nariman Point to CSMT and Marine Lines), in clear late-afternoon light.
# Run after patch_lines.py. Full city stays in marine-lines.html / index.html.
import json,re,sys,os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# ---------------------------------------------------------------- data
X0,X1,Z0,Z1=-320,1960,1880,5460
C=json.load(open(ROOT+'/data/city.json'))
cen=lambda q:(sum(q[::2])/(len(q)//2),sum(q[1::2])/(len(q)//2))
inb=lambda x,z,m=0:X0-m<x<X1+m and Z0-m<z<Z1+m
keep=set(C['lm'].values())|set(C['hide']); nk=far=0
for i,b in enumerate(C['b']):
    x,z=cen(b[2:])
    if inb(x,z) or i in keep: nk+=1; continue
    # the skyline that shows across the bay: tall blocks only, as plain boxes
    if b[0]>=24 and z>-1500: far+=1; continue
    C['b'][i]=[0,0]+[round(x,1),round(z,1)]*3     # index kept, nothing drawn
C['f']=[f for f in C['f'] if inb(f[1],f[2])]
C.pop('bb',None); C.pop('blm',None)
near=lambda l,m:any(inb(l[i],l[i+1],m) for i in range(0,len(l),2))
for k in C['roads']:
    ix=[i for i,l in enumerate(C['roads'][k]) if near(l,260) or k in('primary','trunk') and any(-1700<l[i] and 700<l[i+1]<Z0 for i in range(0,len(l),2))]
    if C.get('ow') and k in C['ow']: C['ow'][k]=[C['ow'][k][i] for i in ix]
    C['roads'][k]=[C['roads'][k][i] for i in ix]
C['rail']=[l for l in C['rail'] if near(l,260)]
C['bridges']=[l for l in C['bridges'] if near(l,120)]
C['seaLink']=[]; C['steps']=[l for l in C.get('steps',[]) if near(l,0)]
C['meta']['core']=[-450,1700,2500,3900]; C['meta'].pop('core2',None)
json.dump(C,open(ROOT+'/data/city-core.json','w'),separators=(',',':'))
L=json.load(open(ROOT+'/models/landmarks.json'))
for k in('LinkBandra','LinkWorli','MountMary','BandraFort','BandraGate','BandraStn','Auto'): L.pop(k,None)
L.update(json.load(open(ROOT+'/models/np-towers.json')))
json.dump(L,open(ROOT+'/models/landmarks-core.json','w'),separators=(',',':'))
print('kept',nk,'skyline',far,'roads',{k:len(v) for k,v in C['roads'].items()})
# ---------------------------------------------------------------- page
s=open(ROOT+'/marine-lines.html').read()
def R(a,b,n=1):
    global s
    c=s.count(a); assert c==n,(c,a[:90]); s=s.replace(a,b)
R("getJSON('data/city.json?v=10')","getJSON('data/city-core.json?v=1')"); R("getJSON('models/landmarks.json?v=14')","getJSON('models/landmarks-core.json?v=1')")
R("BR=[300,1960,1330,3230]","BR=[300,2330,900,3230]")
R("{const A=C.seaLink[0],B=C.seaLink[1],at2","if(C.seaLink.length>1){const A=C.seaLink[0],B=C.seaLink[1],at2")
R("Math.min(4096,ren.capabilities.maxTextureSize));U.uB2","Math.min(3072,ren.capabilities.maxTextureSize));U.uB2")
for n in('Worli','Sea Link','Bandra','Bandra Station','Whole city'): s,k=re.subn(r"\n  \['"+n+r"',[^\n]*","",s); assert k==1,(n,k)
R("START=13;","START=2;")
s=re.sub(r"const LB=\[.*?\]\];","const LB=[['Marine Drive',18.9440,72.8236,25],['Nariman Point',18.9255,72.8225,120],['Malabar Hill',18.9550,72.8035,110],['Wankhede Stadium',18.9389,72.8258,50],['CSMT',18.9400,72.8360,80],['Gateway of India',18.9220,72.8347,45]];",s,1,re.S)
# typed arrays live on the GPU only once uploaded
R("build(C,img);msg.remove()","build(C,img);slim();msg.remove()")
R("const getGLB=u=>","""const slim=()=>{scene.traverse(o=>{if(!o.isMesh||o.isInstancedMesh||o.isSkinnedMesh||!o.geometry||!o.geometry.attributes.position)return;const g=o.geometry,p=g.attributes.position;if(p.count<3000||p.isInterleavedBufferAttribute)return;
  if(!g.boundingSphere)g.computeBoundingSphere();const drop=function(){this.array=new this.array.constructor(0)};for(const k in g.attributes){const a=g.attributes[k];if(a.usage===THREE.StaticDrawUsage&&!a.isInstancedBufferAttribute)a.onUpload(drop)}if(g.index&&p.count>3000)g.index.onUpload(drop)})};
const getGLB=u=>""")
# ---------------------------------------------------------------- light: 0 late afternoon, .5 sunset, 1 night
DAY="\n#ifndef UDAY\n#define UDAY\nuniform float uDay;\n#endif\n"
R("const FOG=`float fogF","const FOG=`"+DAY+"float fogF")
R("const SKYB=`vec3 skyB","const SKYB=`"+DAY+"vec3 skyB")
R("uNight:{value:0},uFogD","uNight:{value:0},uDay:{value:1},uFogD")
R("uNight:U.uNight,uT:U.uT}","uNight:U.uNight,uDay:U.uDay,uT:U.uT}")
R("vec3 c=mix(lo,mi,smoothstep(.0,.15,y));c=mix(c,hi,smoothstep(.12,.36,y));c=mix(c,tp,smoothstep(.32,.85,y));",
"""lo=mix(lo,mix(vec3(.66,.74,.80),vec3(.92,.86,.74),w),uDay);mi=mix(mi,mix(vec3(.46,.61,.76),vec3(.70,.75,.78),w),uDay);hi=mix(hi,vec3(.27,.46,.70),uDay);tp=mix(tp,vec3(.13,.29,.56),uDay);
vec3 c=mix(lo,mi,smoothstep(.0,.15,y));c=mix(c,hi,smoothstep(.12,.36,y));c=mix(c,tp,smoothstep(.32,.85,y));""")
R("cs=mix(vec3(.030,.034,.075),cs,dk)","cs=mix(cs,vec3(.62,.68,.75),uDay);cl=mix(cl,vec3(.98,.97,.94),uDay);cs=mix(vec3(.030,.034,.075),cs,dk)")
R("c+=dk*(vec3(1.5,.62,.22)*pow(s,14.)*.42+vec3(1.6,.95,.45)*pow(s,160.)*.8)","c+=dk*(mix(vec3(1.5,.62,.22)*.42,vec3(.30,.26,.18)*.7,uDay)*pow(s,14.)+vec3(1.6,.95,.45)*pow(s,160.)*.8)")
R("vec3 deep=mix(vec3(.055,.135,.165)","vec3 deep=mix(mix(vec3(.055,.135,.165),vec3(.105,.185,.185),uDay)")
R("c+=vec3(1.9,1.10,.55)*(pow(s,300.)","c+=mix(vec3(1.9,1.10,.55),vec3(1.5,1.35,1.05),uDay)*(pow(s,300.)")
R("uniform float uStreak,uI,uNight;","uniform float uStreak,uI,uNight,uDay;"); R("*uI*vF*(.16+.84*smoothstep(0.,.5,uNight))","*uI*vF*(.16+.84*smoothstep(0.,.5,uNight))*(1.-.9*uDay)")
R("lit=mix(.28,.6,uNight),on","lit=mix(mix(.28,.6,uNight),.015,uDay),on")
R("vec3 sd=mix(vec3(.50,.38,.56),vec3(.50,.52,.88),.55+.45*n.y)","vec3 sd=mix(mix(vec3(.50,.38,.56),vec3(.50,.52,.88),.55+.45*n.y),mix(vec3(.47,.44,.41),vec3(.50,.58,.70),.55+.45*n.y),uDay)")
R("+vec3(1.16,.73,.42)*(1.-smoothstep(.2,.95,uNight))*s1","+mix(vec3(1.16,.73,.42),vec3(1.02,.90,.72),uDay)*(1.-smoothstep(.2,.95,uNight))*s1",2)
R("col=mix(col,mix(vec3(1.,.80,.54)*.95,vec3(1.,.70,.36)*1.3,uNight)*(.80+.35*rm),gl);","vec3 dg=mix(vec3(.05,.065,.08),mix(uFog*.7,uZen,.5),.30+.2*rm);col=mix(col,mix(mix(vec3(1.,.80,.54)*.95,vec3(1.,.70,.36)*1.3,uNight)*(.80+.35*rm),dg,uDay),gl);")
# grade: neutral by day
R("c=mix(c*mix(vec3(.98,.95,1.05),vec3(.90,.94,1.12),uNight)+vec3(.005,.004,.012),c*vec3(1.05,.99,.92),smoothstep(.12,.62,l));","c=mix(mix(c*mix(vec3(.98,.95,1.05),vec3(.90,.94,1.12),uNight)+vec3(.005,.004,.012),c*vec3(1.05,.99,.92),smoothstep(.12,.62,l)),c*vec3(1.01,1.,.985),uDay*.9);")
i=s.index("const K={dusk:"); j=s.index("['#tod','#tod2']"); s=s[:i]+"""const K={day:{zen:0x4f7cae,hor:0xd9dfe0,fog:0xaebbc4,sun:0xffe0b4,amb:0xa2adb8,br:0xc9c6bf,rk:0x8b8780,hs:0xc4d6ec,hg:0x948876,sl:0xffedd2},
  dusk:{zen:0x3a44a0,hor:0xff9a62,fog:0xa98aa6,sun:0xff8c48,amb:0x5f68a4,br:0xb9aeb4,rk:0x7a716c,hs:0x8d93dc,hg:0x6a4658,sl:0xffab62},
  night:{zen:0x03050f,hor:0x2a2350,fog:0x17152e,sun:0x1a1020,amb:0x1c2038,br:0x3a3550,rk:0x24222c,hs:0x8d93dc,hg:0x6a4658,sl:0xffab62}};
const tmp=C3(),S_DAY=new THREE.Vector3(-.74,.50,.45).normalize(),S_DUSK=new THREE.Vector3(-.80,.25,.54).normalize();let sunMoved=false;
// slider: 0 late afternoon, .5 sunset, 1 night
const setT=t=>{const d=Math.max(0,1-t*2),n=d>0?.08:.08+.92*(t*2-1),mixK=(c,k)=>c.set(K.dusk[k]).lerp(tmp.set(K.day[k]),d).lerp(tmp.set(K.night[k]),n*(1-d));U.uNight.value=n*(1-d);U.uDay.value=d;
  U.uSun.value.copy(S_DUSK).lerp(S_DAY,d).normalize();sunMoved=true;
  for(const[k,u]of[['zen','uZen'],['hor','uHor'],['fog','uFog'],['sun','uSunCol'],['amb','uAmb']])mixK(U[u].value,k);U.uSunCol.value.multiplyScalar(1.35-.4*n-.15*d);
  scene.fog.color.copy(U.uFog.value);mixK(greyM.color,'br');mixK(rockM.color,'rk');mixK(hemi.color,'hs');mixK(hemi.groundColor,'hg');mixK(sunL.color,'sl');hemi.intensity=.82-.42*n+.08*d;sunL.intensity=1.95*(1-n)+.1-.25*d};
"""+s[j:]
R("setT(.08);","setT(0);"); R('value="0.08" aria-label="Time of day"','value="0" aria-label="Time of day"',2)
R("if((c.x-sf.x)**2","if(sunMoved||(c.x-sf.x)**2"); R("{sf={x:c.x,z:c.z,n:0};shRender","{sunMoved=false;sf={x:c.x,z:c.z,n:0};shRender")
# ---------------------------------------------------------------- surfaces: clean walls, dry December roads, real-size trees
R("getGLB('models/props-ml.gltf.json?v=1')","getGLB('models/props-core.gltf.json?v=1')")
R("c*=1.+.20*br;c*=mix(1.,.84+.26*blot,pale);","c*=1.+.05*br;c*=mix(1.,.95+.08*blot,pale);")
R("run*pale*.62);c=mix(c,c*vec3(.80,.74,.66),pale*wl*(1.-smoothstep(0.,5.,vW.y))*.5)","run*pale*.16);c=mix(c,c*vec3(.80,.74,.66),pale*wl*(1.-smoothstep(0.,5.,vW.y))*.4)")
R("(sd*(1.+br*.4)+","(sd*(1.+br*.08)+"); R("s1*(1.+br*.3))+c","s1*(1.+br*.06))+c")
R("f*(1.-.35*uNight))+uSunCol","f*(1.-.35*uNight)*(1.-.35*uDay))+uSunCol")
R("pud=smoothstep(.60,.655,wz)","pud=(1.-uDay)*smoothstep(.60,.655,wz)"); R("c*=1.-.38*pud-.10*smoothstep(.45,.6,wz);","c*=1.-.38*pud-.07*smoothstep(.45,.6,wz);")
R("k>.5?.22*(1.-smoothstep(90.,220.","k>.5?.22*(1.-uDay)*(1.-smoothstep(90.,220.")
R("c*=1.+b*.15*nr;","c*=1.+b*.07*nr;")
R("color:0x8d9384,emissive:0x0b0c0a","color:0x8f9a86,emissive:0x070906")
R("s:pm?.75+rnd()*.4:r/3.6}","s:pm?.95+rnd()*.5:r/3.6*1.3}")
R("(1.-.9*uDay)","(1.-uDay)")
R("o.z<9000&&","o.z<3000&&")
R("[18.92766,72.82014],[18.92876,72.82142]","[18.926545,72.819174],[18.92800,72.82050],0,0,1")
s,k=re.subn(r"Dusk(\s*<input)",r"Afternoon\1",s); print('labels',k)
s,k=re.subn(r"Streets and about 11,000 buildings from map data","Streets and buildings from map data",s); print(k)
s,k=re.subn(r" Bandra’s hills from NASA SRTM via Mapzen terrain tiles\."," Hills from NASA SRTM via Mapzen terrain tiles.",s); print(k)
# ---------------------------------------------------------------- real shops
k="   for(const k in It)It[k]=It[k].filter(t=>!inMD(t.x,t.z,k.startsWith('Shop')"; R(k,open(ROOT+'/blender/shops.js').read()+k)
R("gl2*=(.55+.65*smoothstep(.2,1.,sp.y))","gl2=mix(gl2,vec3(dot(gl2,vec3(.3,.6,.1)))*vec3(.95,1.,1.05)*.75,uDay*.7);gl2*=(.55+.65*smoothstep(.2,1.,sp.y))")
R("const slim=()=>","let SHOPS=[],SHOPSET=[];const slim=()=>")
R("getJSON('models/landmarks-core.json?v=1')]).then(([C,img,HG,VG,PG,SG,RG,LJ])=>{LM3=LJ;","getJSON('models/landmarks-core.json?v=1'),getJSON('data/shops-core.json?v=1')]).then(([C,img,HG,VG,PG,SG,RG,LJ,SJ])=>{LM3=LJ;SHOPS=SJ;")
R("run*pale*.16)","run*pale*.07)")
# paved forecourts instead of mud and weeds, a touch more light in the shade
R("cg=mix(cg,gr,smoothstep(.60,.66,z));","cg=mix(cg,gr,smoothstep(.60,.66,z));cg=mix(cg,pv*(.94+.10*z3),.93);")
R("c*=1.;c=(c*(2.51*c+.03))","c*=1.+.16*uDay;c=(c*(2.51*c+.03))")
# ---------------------------------------------------------------- people: real bodies with joint weights (blender/people.py, hero_core.py)
R("models/hero.gltf.json?v=8","models/hero-core.gltf.json?v=1"); R("getGLB('models/props-core.gltf.json?v=1')","Promise.all([getGLB('models/props-core.gltf.json?v=2'),getGLB('models/people-core.gltf.json?v=1')]).then(([a,b])=>{a.scene.children.push(...b.scene.children);return a})")
i=s.index("     q.vertexShader=q.vertexShader.replace('#include <common>',`#include <common>\n       attribute vec2 aP;"); j=s.index("return m};",i); s=s[:i]+open(ROOT+'/blender/walk.js').read()+s[j:]
R("const PM=['ManFar','KurtaFar','SareeFar'].map(k=>{const g=PROPS[k].clone(),m=new THREE.InstancedMesh(g,walkMat(),Math.ceil(NP/3));g.setAttribute('aP',new THREE.InstancedBufferAttribute(new Float32Array(Math.ceil(NP/3)*2),2));return m});",
"const mkW=(k,n)=>{const g=PROPS[k].clone(),m=new THREE.InstancedMesh(g,walkMat(),n);g.setAttribute('aP',new THREE.InstancedBufferAttribute(new Float32Array(n*2),2));return m},PK=['Man','Kurta','Saree','Office','Salwar','Worker'],PM=PK.map(k=>mkW(k+'Far',Math.ceil(NP/6))),PN=PK.map(k=>mkW(k,8)),PCo=[];")
R("PM[i%3].setColorAt(i/3|0,tmp.set(CL[rnd()*CL.length|0]))}","PM[i%6].setColorAt(i/6|0,tmp.set(CL[rnd()*CL.length|0]));PCo.push(tmp.clone())}PN.forEach(m=>{for(let i=0;i<8;i++)m.setColorAt(i,tmp);m.count=0});")
R("PM.forEach((m,i)=>{m.count=Math.ceil((NP-i)/3)});PM.forEach(m=>{","PM.forEach((m,i)=>{m.count=Math.ceil((NP-i)/6)});PM.concat(PN).forEach(m=>{")
R("peds=dt=>{if(!PM[0].visible)return;for(","peds=dt=>{if(!PM[0].visible)return;const c=cam.position;PN.forEach(m=>{m.count=0});for(")
R("po.scale.setScalar(a.sc);po.updateMatrix();const m=PM[k%3],j=k/3|0;m.setMatrixAt(j,po.matrix);m.geometry.attributes.aP.setXY(j,a.ph,onW?-1:a.sit?0:1)}","po.scale.setScalar(a.sc);const h=PN[k%6],m=PM[k%6],j=k/6|0,am=onW?-1:a.sit?0:1;if(h.count<8&&(x-c.x)**2+(y-c.y)**2+(z-c.z)**2<22*22){const n=h.count++;po.updateMatrix();h.setMatrixAt(n,po.matrix);h.setColorAt(n,PCo[k]);h.geometry.attributes.aP.setXY(n,a.ph,am);po.scale.setScalar(1e-4)}po.updateMatrix();m.setMatrixAt(j,po.matrix);m.geometry.attributes.aP.setXY(j,a.ph,am)}PN.forEach(m=>{m.instanceMatrix.needsUpdate=m.geometry.attributes.aP.needsUpdate=m.instanceColor.needsUpdate=true});")
R("<title>","<title>South Mumbai · ") if s.count("<title>")==1 else None
open(ROOT+'/core.html','w').write(s); print('core.html',len(s))
