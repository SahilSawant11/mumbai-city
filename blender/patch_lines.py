# Marine Lines, kept real. Reuses the dense block builder with Mumbai heights, paint and roofs. Writes marine-lines.html
R0='/Users/sahil/mumbai-city/';src=open(R0+'blender/patch_block.py').read()
row=open(R0+'blender/block_row.js').read();bld=open(R0+'blender/block_build.js').read()
def sub(t,a,b,c=1):
    assert t.count(a)==c,(t.count(a),a[:90]);return t.replace(a,b)
# area: everything inland of the Western line, Princess Street down to Dhobi Talao
E="(z=>{const A=[[1900,-60],[2150,60],[2400,262],[2600,375],[2800,490],[2950,585],[3080,660],[3260,725]];for(let i=1;i<A.length;i++)if(z<A[i][0])return A[i-1][1]+(A[i][1]-A[i-1][1])*(z-A[i-1][0])/(A[i][0]-A[i-1][0]);return 725})"
row=sub(row,"BR=[440,1960,1330,2800]","BE="+E+",BR=[300,1960,1330,3230]")
row=sub(row,"dbIn=(x,z)=>x>BR[0]&&","dbIn=(x,z)=>x>BE(z)+6&&x>BR[0]&&")
row=sub(row,"   const SG=[];","   for(let z=BR[1];z<BR[3];z++)for(let x=BR[0];x<BE(z)+9;x++)dbSet(x,z,9);\n   const SG=[];")
# the gymkhana grounds between the sea road and the railway: one and two storey pavilions only
row=sub(row,"   polys.slice().forEach((p,i)=>{","   polys.forEach((p,i)=>{const q=p[2];if(LMX.has(i))return;let x=0,z=0;for(let a=0;a<q.length;a+=2){x+=q[a];z+=q[a+1]}x/=q.length/2;z/=q.length/2;if(z>2285&&z<2862&&x>-120&&x<BE(z)+6)p[0]=Math.min(p[0],7)});\n   polys.slice().forEach((p,i)=>{")
# heights: four to six floors nearly everywhere, the odd newer block, a rare tower on a big plot
i=row.index("if(A>125&&A<1500");j=row.index("},\n    tiers=",i)
row=row[:i]+"if(A>260&&A<1500&&r<.012+Math.max(0,c-.6)*.05)return 17+(rr()*12|0);if(A>110&&r<.05+c*.10)return 7+rr()*4|0;return 3+rr()*3.4|0"+row[j:]
i=row.index("tiers=F=>");j=row.index(";\n",i);row=row[:i]+"tiers=F=>[[1,F]]"+row[j:]
# paint: limewash creams, ochres and weathered pastels
i=bld.index("const TINT=[")+len("const TINT=[");j=bld.index("]",i)
bld=bld[:i]+"0xf2e6cc,0xead9b4,0xf0e4d2,0xe6cfa0,0xdcc9a8,0xf3ead8,0xe9d3bd,0xd9b98c,0xc9d3c0,0xbfd0cf,0xe3c3b0,0xd8cdb8,0xe8c98e,0xc99a78"+bld[j:]
bld=sub(bld,"const crown=F>=26&&q.length===8?k%4:9;","const crown=9;")
bld=sub(bld,"rk=pk([0,0,1,1,7,7,0,4])","rk=F<=5?pk([2,2,2,4,0,1,3]):pk([0,0,1,7,4])")
i=bld.index("   // skybridges between roofs");j=bld.index("   // lanes: worn paving");bld=bld[:i]+bld[j:]
bld=sub(bld,"if(rr()<.5){for(const e of[-1,1])box(b.x+bx*w*.5*e","if(false){for(const e of[-1,1])box(b.x+bx*w*.5*e")
bld=sub(bld,"if(F>8&&bl>6&&rr()<.4)","if(F>8&&bl>6&&rr()<.06)")
bld=sub(bld,".29+.36*uNight",".13+.45*uNight")
# pale walls need a gentler sun than the old red and blue ones
bld=sub(bld,"warm=vec3(1.85,.94,.42)","warm=vec3(1.22,.76,.43)")
src=src.replace("J('block_row.js')","ROW").replace("J('block_build.js')","BLD").replace("R0+'block.html'","R0+'marine-lines.html'")
src=sub(src,"if(cx>440&&cx<1330&&cz>1960&&cz<2800||","if(cz>2285&&cz<2862&&cx<"+E+"(cz)+6||cx>"+E+"(cz)+6&&cx>300&&cx<1330&&cz>1960&&cz<3230||")
src=sub(src,"['Girgaon','गिरगाव',L(18.9506,72.8302,120),L(18.9484,72.8262,62),[SPA,SPO],[SFA,SFO]","['Marine Lines','मरीन लाईन्स',L(18.9412,72.8205,70),L(18.9455,72.8262,15),[18.9436,72.8228],[18.9452,72.8250]")
exec(src,{'ROW':row,'BLD':bld,'__name__':'x'})

# ---- Second pass: the sea-facing row, the flyover, the hedges and the opening view, all in the same light as the inland block
P=R0+'marine-lines.html';s=open(P).read()
def R(a,b,c=1):
    global s
    s=sub(s,a,b,c)
# modelled landmarks and the Art Deco row: limewash, rain streaks under ledges, soft coral sun, violet shade
i=s.index("    vec3 col=c*(uAmb*(1.0+.25*n.y)+vec3(.10,.07,.12)");j=s.index("\n",i)
s=s[:i]+"""    float dd=length(vW-cameraPosition),wl=1.-smoothstep(.3,.6,abs(n.y)),al=vW.x*n.z-vW.z*n.x,nf=1.-smoothstep(90.,420.,dd);
    float br=(vn(vec2(al*1.5,vW.y*5.))*.6+vn(vec2(al*4.,vW.y*13.))*.4-.5)*nf,run=smoothstep(.52,.86,vn(vec2(al*2.3,vW.y*.16)+7.))*wl,blot=vn(vec2(al,vW.y)*.22+vW.xz*.02);
    float pale=smoothstep(.30,.62,min(vC.r,vC.g));c*=1.+.20*br;c*=mix(1.,.84+.26*blot,pale);c=mix(c,c*vec3(.60,.57,.55),run*pale*.62);c=mix(c,c*vec3(.80,.74,.66),pale*wl*(1.-smoothstep(0.,5.,vW.y))*.5);
    float s1=smoothstep(-.12,.55,dot(n,normalize(uSun)))*shF(vW+n*.42),up1=smoothstep(0.,26.,vW.y);vec3 sd=mix(vec3(.50,.38,.56),vec3(.50,.52,.88),.55+.45*n.y)*mix(.80,1.,up1)*mix(1.,.34,uNight);
    vec3 col=c*(sd*(1.+br*.4)+vec3(1.16,.73,.42)*(1.-smoothstep(.2,.95,uNight))*s1*(1.+br*.3))+c*vec3(1.,.66,.36)*(.10*(1.-s1)*(1.-up1)+uNight*.34*(1.-smoothstep(0.,34.,vW.y)));"""+s[j:]
# flyover concrete: same light, drips from the parapet, cast joints
i=s.index("   c*=1.-.35*smoothstep(.5,.85,st)*(1.-abs(n.y));");j=s.index("gl_FragColor",i)
s=s[:i]+"""   float wl=1.-abs(n.y),aw=vW.x*n.z-vW.z*n.x;st=vn(vec2(aw*1.7,vW.y*.35));float fi=vn(vec2(aw*5.,vW.y*3.));
   c*=1.-.30*smoothstep(.50,.85,st)*wl;c*=.93+.14*fi;c*=1.-.45*step(fract(aw/12.),.006)*wl;
   float s1=smoothstep(-.12,.55,dot(n,normalize(uSun)))*shF(vW+n*.42);
   vec3 col=c*(mix(vec3(.48,.38,.52),vec3(.50,.52,.84),.55+.45*n.y)*mix(1.,.34,uNight)+vec3(1.16,.73,.42)*(1.-smoothstep(.2,.95,uNight))*s1);"""+s[j:]
# flyover columns on land, each with a crosshead, never on a road
R("  // Sea Link pylons (positions approximate)","""  {const L=[];decks.forEach(([X,Y,Z,w,len,a])=>{if(!isLand(X,Z)||X<150||X>900||Z<2550||Z>3250)return;const n=Math.max(1,Math.round(len/18));for(let k=0;k<n;k++)for(const e of[-1,1]){const t=((k+.5)/n-.5)*len,x=X+Math.sin(a)*t+Math.cos(a)*e*5.6,z=Z+Math.cos(a)*t-Math.sin(a)*e*5.6;if(onRoad(x,z,.2)||(C.rail||[]).some(r=>{for(let i=0;i<r.length;i+=2)if((r[i]-x)**2+(r[i+1]-z)**2<20)return true})||L.some(p=>(p[0]-x)**2+(p[1]-z)**2<36))continue;L.push([x,z,hgt(x,z)])}});
   const c=new THREE.InstancedMesh(new THREE.CylinderGeometry(.85,.95,1,18).translate(0,.5,0),conc,Math.max(1,L.length)),h=new THREE.InstancedMesh(new THREE.CylinderGeometry(1.5,.9,1.1,18),conc,Math.max(1,L.length));
   L.forEach(([x,z,y],i)=>{o.rotation.set(0,0,0);o.position.set(x,y,z);o.scale.set(1,5.3,1);o.updateMatrix();c.setMatrixAt(i,o.matrix);o.position.set(x,y+5.5,z);o.scale.set(1,1,1);o.updateMatrix();h.setMatrixAt(i,o.matrix);solid(x,z,0,.9,.9,y+6)});c.count=h.count=L.length;[c,h].forEach(m=>{m.frustumCulled=false;scene.add(m)});console.log('PIERS',L.length)}
  // Sea Link pylons (positions approximate)""")
# hedges: low, rounded and leafy instead of green boxes
i=s.index("gh=new THREE.BoxGeometry(1,.8,6.1,3,2,9);");j=s.index("gh.computeVertexNormals()}",i)
s=s[:i]+"""gh=new THREE.BoxGeometry(1,.8,6.1,8,5,40);{const a=gh.attributes.position,H=(x,y,z)=>{const q=Math.sin(x*91+y*47+z*13.7)*43758.5;return q-Math.floor(q)-.5};for(let i=0;i<a.count;i++){const x=a.getX(i)*2,y=a.getY(i)/.4,z=a.getZ(i),t=Math.max(0,y),r=Math.max(0,1-.42*t*t*x*x),e=.90+.10*Math.sin(z*2.1)+.06*Math.sin(z*5.3+1),j=H(Math.round(x*9),Math.round(y*9),Math.round(z*9));a.setXYZ(i,x*.5*(1-.16*t*t)*(1+j*.14),(y>0?y*r*e:y)*.40+(y>0?j*.10:0),z+j*.06)}"""+s[j:]
R("H1=new THREE.InstancedMesh(gh,lm(0xffffff),hedge.length)","""leafM=(()=>{const m=new THREE.MeshLambertMaterial({color:0xffffff});m.onBeforeCompile=q=>{shRecv(q);q.fragmentShader=q.fragmentShader.replace('void main() {',`${NOISE}
     void main() {`).replace('#include <color_fragment>',`#include <color_fragment>
     {vec2 u=vec2(vWs.x+vWs.y*.7,vWs.z-vWs.y*.6);float d=length(vWs-cameraPosition),k=1.-smoothstep(25.,90.,d),a=vn(u*17.),b=vn(u*31.+4.),g=vn(u*2.3);diffuseColor.rgb*=mix(1.,.35+1.35*smoothstep(.22,.80,a*.6+b*.4),k)*(.78+.45*g);diffuseColor.rgb=mix(diffuseColor.rgb,diffuseColor.rgb*vec3(1.5,1.25,.7),step(.74,b)*k*.5);}`)};return m})(),H1=new THREE.InstancedMesh(gh,leafM,hedge.length)""")
R("tmp.setHSL(.25+(i%5)*.008,.38,.19+(i%7)*.012)","tmp.setHSL(.27+(i%5)*.008,.36,.17+(i%7)*.010)")
R("MeshLambertMaterial({color:0xa3a08c,emissive:0x0b0c0a,vertexColors:true","MeshLambertMaterial({color:0x8d9384,emissive:0x0b0c0a,vertexColors:true")
# every stop fits in the bar
R(".line button{flex:1 0 63px;",".line button{flex:1 0 56px;")
# open on the promenade, looking down the curve: sea on one side, the row on the other
R("[18.9436,72.8228],[18.9452,72.8250]","[18.94255,72.82324],[18.9395,72.82362]")
open(P,'w').write(s)
