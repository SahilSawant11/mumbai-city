# Marine Drive rebuild. Runs on the output of patch_hills.py (blender/old/index.before-marine.html is that output)
R0='/Users/sahil/mumbai-city/';s=open(R0+'blender/old/index.before-marine.html').read();J=lambda n:open(R0+'blender/'+n).read()
def R(a,b,c=1):
    global s
    assert s.count(a)==c,(s.count(a),a[:110]);s=s.replace(a,b)
R("landmarks.json?v=13","landmarks.json?v=14")
# hotels stand on their own plots
R("(C.hide||[]).forEach(i=>{if(PH[i])","(C.hide||[]).concat([68,188]).forEach(i=>{if(PH[i])")
R("'Ambassador','Soona','Wankhede'].forEach(k=>{","'Ambassador','Soona','HotelDome','HotelBlue','Wankhede'].forEach(k=>{")
R("  const LMI={};for(const k in (C.lm||{}))",J('marine_row.js')+"  const LMI={};for(const k in (C.lm||{}))")
R("if(W>8&&D>8){const H=decoKit(","if(MDS.has(pi)){flatR.push([pi,Math.atan2(ax,az),h,aA/2,f]);topY[pi]=y1;return}if(W>8&&D>8){const H=decoKit(")
R("  // Mumbai locals: rakes run along",J('marine_build.js')+"  // Mumbai locals: rakes run along")
# window glass on modelled buildings picks up the sky
R("col=mix(col,vec3(1.,.70,.36)*(.62+.75*uNight),gl);gl_FragColor=vec4(mix(col,uFog,fogF(vW)),1.);}`});\n  const lmG","""float gs=step(vC.r*1.5,vC.b)*step(vC.b,.34)*step(abs(n.y),.3);if(gs>.5){vec3 v=normalize(vW-cameraPosition),r=reflect(v,n);float f=.14+.75*pow(1.-max(dot(-v,n),0.),3.);col=mix(col,mix(uFog*.85,uZen*1.1,clamp(r.y*1.5+.1,0.,1.)),f*(1.-.35*uNight))+uSunCol*.8*smoothstep(.95,1.,dot(r,normalize(uSun)))*(1.-uNight);}
    float rm=vn(vW.xy*.9+vW.zz*.7);col=mix(col,mix(vec3(1.,.80,.54)*.95,vec3(1.,.70,.36)*1.3,uNight)*(.80+.35*rm),gl);gl_FragColor=vec4(mix(col,uFog,fogF(vW)),1.);}`});\n  const lmG""")
R("fragmentShader:`uniform vec3 uSun,uSunCol,uAmb,uFog;uniform float uNight,uFogD;varying vec3 vW,vC;${FOG}${NOISE}${SHF}\n    void main(){vec3 n","fragmentShader:`uniform vec3 uSun,uSunCol,uAmb,uFog,uZen;uniform float uNight,uFogD;varying vec3 vW,vC;${FOG}${NOISE}${SHF}\n    void main(){vec3 n")
# paving: brown setts, pale granite along the wall and kerb, a granite band every 24 m, light from the lamps
R("  if(k<.5){vec2 t=fract(vW.xz/.9)","""  if(k>6.8){float m=(v*.5+.5)*w,nr=1.-smoothstep(14.,55.,length(vW-cameraPosition)),e=step(m,1.1)+step(w-1.7,m)+step(fract(u/24.),.026);e=min(e,1.);
    vec2 b=e>.5?vec2(1.2,.55):vec2(.46,.23),q=vec2(u,m)/b;q.x+=.5*mod(floor(q.y),2.);vec2 f=abs(fract(q)-.5),jw=vec2(.5)-.011/b;float jt=max(step(jw.x,f.x),step(jw.y,f.y))*nr,id=hs(floor(q)+3.);
    c=e>.5?vec3(.63,.60,.57):mix(vec3(.315,.288,.278),vec3(.385,.345,.325),vn(vW.xz*.17));c*=1.+(e>.5?.10:.26)*(id-.5)*max(nr,.15);c*=1.-.42*jt;c*=.93+.14*vn(vW.xz*.45);pool=pow(max(0.,cos(u/25.*3.14159)),4.)*smoothstep(0.,w,m)*1.3+.42;}
  else if(k<.5){vec2 t=fract(vW.xz/.9)""")
R("mix(vec3(.86,.64,.16),vec3(.13,.12,.14),step(.5,fract(u/2.4)))","mix(mix(vec3(.86,.64,.16),vec3(.84,.83,.80),step(-220.,vW.x)*step(vW.x,545.)*step(1950.,vW.z)*step(vW.z,4960.)),vec3(.13,.12,.14),step(.5,fract(u/2.4)))")
R("(1.-step(k,.5)*.6)*(1.-smoothstep(120.","(1.-step(k,.5)*.6)*(1.-step(6.8,k)*.8)*(1.-smoothstep(120.")
R("if(k>.5){float gr2","if(k>.5&&k<6.8){float gr2")
R("PR.p.push(x1,y,z1,x2,y,z2);PR.a.push(0,0,1,0,0,0,1,0);","PR.p.push(x1,y,z1,x2,y,z2);if(i)mdu+=Math.hypot(p.x-WL[i-1].x,p.z-WL[i-1].z);PR.a.push(mdu,-1,p.w-1.6,7,mdu,1,p.w-1.6,7);")
R("    const at2=(p,k)=>[p.x-p.nx*k,p.z-p.nz*k];","    const at2=(p,k)=>[p.x-p.nx*k,p.z-p.nz*k];let mdu=0;")
# open promenade: a young tree near the kerb now and then, not a tunnel
R("if(p.w>7)for(const u of i%2?[0]:[0,1.2])if(i%2===0||h[0]<.5){const k=u?p.w*.48:p.w-2.4;if(u&&(p.w<12||h[1]<.55))continue;almond.push(...at2(p,k),3.1+h[0]*1.5)}","if(p.w>7&&i%9===4&&h[0]<.75)almond.push(...at2(p,p.w-2.2),1.9+h[0]*.7)")
R("tmp.set(q%2?0x26262a:0xd9b23a)","tmp.set(q%2?0x232327:0xe9e7e1)")
R("if(i%5===2)twin.push([mx,mz,p.a])","if(i%3===1)twin.push([mx,mz,p.a])");R("else if(i%5===2)twin.push([...at2(p,p.w-.9),p.a])","else if(i%3===1)twin.push([...at2(p,p.w-.9),p.a])")
R("if(i%3===0)refl.push(p.x+p.nx*26,.3,p.z+p.nz*26);","")
R("  const sod=new THREE.Color(1,.72,.35);",J('marine_glow.js')+"  MDsol.forEach(([x,z,hx,hz,h,a])=>solid(x,z,a||0,hx,hz,hgt(x,z)+.5+h));\n  const sod=new THREE.Color(1,.72,.35);")
# keep street trees, stalls and parked cars out of the gardens
R("  const nt=trees.length/3,","  for(let i=trees.length-3;i>=0;i-=3)if(inMD(trees[i],trees[i+1],.5))trees.splice(i,3);\n  const nt=trees.length/3,")
R("for(const k in It)if(k!=='Shutter'&&!k.startsWith('Shop'))It[k]=It[k].filter(","for(const k in It)It[k]=It[k].filter(t=>!inMD(t.x,t.z,k.startsWith('Shop')||k==='Shutter'?2:.3)&&!hedge.some(h=>(h[0]-t.x)**2+(h[1]-t.z)**2<14)&&!MDcar.some(q=>(q.x-t.x)**2+(q.z-t.z)**2<9));for(const A of[parked])for(let i=A.length;i--;)if(inMD(A[i].x,A[i].z,.5)||MDcar.some(q=>(q.x-A[i].x)**2+(q.z-A[i].z)**2<30))A.splice(i,1);for(let i=yard.length;i--;)if(inMD(yard[i][0],yard[i][1],2))yard.splice(i,1);for(let i=signs.length;i--;)if(inMD(signs[i].x,signs[i].z,2))signs.splice(i,1);\n   for(const k in It)if(k!=='Shutter'&&!k.startsWith('Shop'))It[k]=It[k].filter(")
R("const PM2=carMat();['Car','Sedan','Suv','Taxi'].forEach(","const PM2=carMat();['Coupe','Lux'].forEach((k,i)=>{const A=MDcar.filter(t=>t.k===k).map((t,j)=>({...t,s:1,c:[[0xb3161d,0xe8e6e1,0x101114,0xd89a1c,0x1c3f7a],[0x0f1013,0xe9e8e4,0x1b2436,0x8f9298]][i][j%(i?4:5)]}));if(!A.length||!PROPS[k])return;A.forEach(t=>solid(t.x,t.z,t.a,.95,2.3,t.y+1.2));stream(PROPS[k+'Far'],A,320,60,PM2);near[near.length-1].min2=45*45;stream(PROPS[k],A,45,16,PM2)});stream(PROPS.Palm,MDpalm,520,140,treeM());['Car','Sedan','Suv','Taxi'].forEach(")
R("NP=n?Math.min(900,n*3):0","NP=n?Math.min(1500,n*5):0");R("sit:rnd()<.42","sit:rnd()<.5")
R("if(r<.05)put('Cart',ix,iz,","if(r<.05&&(ix-402)**2+(iz-3207)**2>900)put('Cart',ix,iz,")
# the two new cars also drive
R("[1.78,.95,4.15,1.5,.65,2.6]],VK=['Car','Taxi','Bus','Sedan','Suv']","[1.78,.95,4.15,1.5,.65,2.6],[1.92,.7,4.5,1.4,.5,1.8],[1.9,.8,5.15,1.4,.6,2.4]],VK=['Car','Taxi','Bus','Sedan','Suv','Coupe','Lux']")
R("vN=[0,0,0,0,0],vH=[0,0,0,0,0]","vN=[0,0,0,0,0,0,0],vH=[0,0,0,0,0,0,0]")
R('r<.56?0:r<.80?3:4;','r<.56?0:r<.80?3:r<.94?4:r<.965?5:6;')
import re
m=re.search(r"vehicles\.gltf\.json(\?v=(\d+))?",s);s=s.replace(m.group(0),"vehicles.gltf.json?v=%d"%(int(m.group(2) or 0)+1))
open(R0+'index.html','w').write(s)
