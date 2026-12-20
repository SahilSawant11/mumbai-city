# marine-drive.html: real tetrapods. Run after patch_moves.py (blender/md.sh does).
# - The concrete tetrapods along Marine Drive get the real shape: four thick, tapering legs with flat, chamfered ends (not thin
#   six-sided spikes), a darker core where the legs meet, and each one a slightly different grey.
# - They now sit where they do on the real promenade: heaped against the foot of the sea wall, well below the sitting ledge,
#   sloping out and down under the water, so from the ledge you look down onto them with a strip of wall showing between. Below the tide
#   line they are wet and dark with a green tinge; the wall's sea face stains the same way towards the bottom.
# - Cost: near chunks (about 100 m of wall each) use a 10-sided version, far ones a 6-sided one (THREE.LOD picks), so far fewer
#   triangles than before overall. One shared geometry per version.
# - The sea sits a metre lower on average (SEA.msl, tide still 0.55 m either way), so there is a real drop from the ledge to the
#   water. Everything on the water rides the tide already; the wall's sea face goes deeper, spray measures from the new level, and
#   a sloping bank (sand on beaches, rock elsewhere) runs from the land's edge down into the sea so no shore floats. The pile is denser than before (4 per wall segment per row, 3 on phones), and phones (LITE) drop the outer row, which is under water.
import os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P=ROOT+'/marine-drive.html'; s=open(P).read()
def R(a,b,n=1):
    global s
    c=s.count(a)
    if c!=n: raise SystemExit('patch_tetra: expected %d, found %d: %r'%(n,c,a[:90]))
    s=s.replace(a,b)

# ---- the wall's sea face darkens towards the bottom (wet, stained)
R("""for(const[p,o,y]of[[a,o0,y0],[a,o1,y1],[b,o0,y0],[b,o1,y1]]){P.push(p.x-p.nx*o,hgt(p.x,p.z)*.0+y,p.z-p.nz*o);const s2=q===4?1:-1;N.push(up?0:p.nx*s2,up?1:0,up?0:p.nz*s2);C2.push(.70*g,.665*g,.62*g)}""",
  """for(const[p,o,y]of[[a,o0,y0],[a,o1,y1],[b,o0,y0],[b,o1,y1]]){P.push(p.x-p.nx*o,hgt(p.x,p.z)*.0+y,p.z-p.nz*o);const s2=q===4?1:-1;N.push(up?0:p.nx*s2,up?1:0,up?0:p.nz*s2);const wg=q===4&&y<0?.5:1;C2.push(.70*g*wg,.665*g*wg,.62*g*wg*.94)}""")

# ---- the tetrapods themselves
i=s.index("    // tetrapods: four blunt legs each, heaped from the wall down into the water\n")
j=s.index("    // median: painted kerb, clipped hedge, tall twin-arm lamps\n")
old=s[i:j]
if 'setColorAt' not in old or s.count("    // tetrapods: four blunt legs each")!=1: raise SystemExit('patch_tetra: tetrapod block not found')
s=s[:i]+r"""    // tetrapods: real four-legged concrete blocks (thick tapering legs, flat chamfered ends), heaped against the foot of the
    // sea wall well below the sitting ledge and sloping out under the water. Near chunks get a 10-sided version, far ones 6 (LOD).
    {const D=[[0,1,0],[.943,-.333,0],[-.471,-.333,.816],[-.471,-.333,-.816]],
      tg=(S,RG)=>{const P=[],C=[],I=[];let v=0;D.forEach(d=>{const z=new THREE.Vector3(...d),x=new THREE.Vector3(.31,.2,.93).cross(z).normalize(),y=z.clone().cross(x),
        ring=(r,h,ao)=>{for(let k=0;k<S;k++){const a=(k+.5)*2*Math.PI/S,c=Math.cos(a)*r,q=Math.sin(a)*r;P.push(z.x*h+x.x*c+y.x*q,z.y*h+x.y*c+y.y*q,z.z*h+x.z*c+y.z*q);C.push(ao,ao,ao)}};
        RG.forEach(([r,h,ao])=>ring(r,h,ao));for(let l=0;l<RG.length-1;l++)for(let k=0;k<S;k++){const a=v+l*S+k,b=v+l*S+(k+1)%S;I.push(a,b,a+S,b,b+S,a+S)}v+=RG.length*S;
        const[r,h]=RG[RG.length-1];ring(r,h,.97);P.push(z.x*h,z.y*h,z.z*h);C.push(.97,.97,.97);for(let k=0;k<S;k++)I.push(v+S,v+k,v+(k+1)%S);v+=S+1});
       const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(P,3));g.setAttribute('color',new THREE.Float32BufferAttribute(C,3));g.setIndex(I);g.computeVertexNormals();return g},
      GN=tg(10,[[.48,0,.5],[.42,.45,.78],[.34,1.0,.95],[.29,1.1,1]]),GF=tg(6,[[.48,0,.55],[.31,1.1,1]]),
      wetM=o=>{const m=wallL(o),ob=m.onBeforeCompile;m.onBeforeCompile=q=>{ob(q);q.uniforms.uTide=U.uTide;q.fragmentShader=q.fragmentShader.replace('void main() {','uniform float uTide;\nvoid main() {').replace('#include <color_fragment>',`#include <color_fragment>
     {float wt=1.-smoothstep(uTide-.2,uTide+.7,vWs.y),al=wt*smoothstep(uTide-1.4,uTide-.1,vWs.y);diffuseColor.rgb*=mix(vec3(1.),vec3(.46,.47,.43),wt)*mix(vec3(1.),vec3(.9,1.,.88),al*.45);}`)};return m},M0=wetM({color:0xffffff,vertexColors:true});
     let sd=77;const rr=()=>(sd=(sd*16807)%2147483647)/2147483647,o=new THREE.Object3D(),CH=12,NR=LITE?6:7,NU=LITE?3:4,CK=[];let RS=0;
     for(let c=0;c<n-1;c+=CH){const A=[],mid=WL[Math.min(n-1,c+CH/2)];for(let i=c;i<Math.min(n-1,c+CH);i++){const p=WL[i],b=WL[i+1];for(let u=0;u<NU;u++)for(let r=0;r<NR;r++){const t=(u+rr()*.8+(r%2)*.4)/NU,k=2.0+r*1.6+rr()*.6,x=p.x+(b.x-p.x)*t+p.nx*k,z=p.z+(b.z-p.z)*t+p.nz*k;
        A.push([x,SEA.msl+.35-r*.19-(r>2?(r-2)*.05:0)+rr()*.15,z,1.0+rr()*.25,r]);RS=Math.max(RS,Math.hypot(x-mid.x,z-mid.z)+2)}}CK.push([mid,A])}
     for(const g of[GN,GF])g.boundingSphere=new THREE.Sphere(new THREE.Vector3(0,SEA.msl-.6,0),RS);
     for(const[mid,A]of CK){const L=new THREE.LOD();L.position.set(mid.x,0,mid.z);const mN=new THREE.InstancedMesh(GN,M0,A.length),mF=new THREE.InstancedMesh(GF,M0,A.length);
      A.forEach(([x,y,z,s2,r],i)=>{o.position.set(x-mid.x,y,z-mid.z);o.rotation.set(rr()*6.3,rr()*6.3,rr()*6.3);o.scale.setScalar(s2);o.updateMatrix();mN.setMatrixAt(i,o.matrix);mF.setMatrixAt(i,o.matrix);
       const g=.30+rr()*.11,w=.96+rr()*.08;tmp.setRGB(g*w,g*.985,g*.95/w);mN.setColorAt(i,tmp);mF.setColorAt(i,tmp);if(r<5)solid(x,z,0,.8,.8,y+.7*s2)});
      for(const m of[mN,mF])m.userData.noCast=true;L.addLevel(mN,0);L.addLevel(mF,LITE?90:120);scene.add(L)}
     // shore banks: with the sea a metre down, the land's edge would float over the water, so a sloping bank runs from just under
     // the ground's edge down into the sea all round the coast (sand on the beaches, rock elsewhere), traced from the land mask on a
     // 10 m grid. The Marine Drive wall has its own face, so the bank skips it.
     {const S2=2,gw=M.gw,gh=M.gh,lv=(i,j)=>md[(j*gw+i)*4]>127,X=i=>M.x0+(i+.5)*MG,Z=j=>M.z0+(j+.5)*MG,WH=new Set();
      WL.forEach(p=>{for(let a=-1;a<=1;a++)for(let b=-1;b<=1;b++)WH.add((Math.floor(p.x/20)+a)+','+(Math.floor(p.z/20)+b))});
      const V=new Map(),SG=[],vk=(x,z)=>{const k=Math.round(x*4)+','+Math.round(z*4);let v=V.get(k);if(!v){v={x,z,nx:0,nz:0};V.set(k,v)}return v};
      const E=[[0,1],[1,2],[2,3],[3,0]],T={1:[[3,0]],2:[[0,1]],3:[[3,1]],4:[[1,2]],5:[[3,0],[1,2]],6:[[0,2]],7:[[3,2]],8:[[2,3]],9:[[0,2]],10:[[0,1],[2,3]],11:[[1,2]],12:[[1,3]],13:[[0,1]],14:[[0,3]]};
      for(let J=S2;J<gh-2*S2;J+=S2)for(let I=S2;I<gw-2*S2;I+=S2){const k=lv(I,J)|lv(I+S2,J)<<1|lv(I+S2,J+S2)<<2|lv(I,J+S2)<<3;if(!k||k===15)continue;const c=[[I,J],[I+S2,J],[I+S2,J+S2],[I,J+S2]],L4=[k&1,k&2,k&4,k&8];
       let lx=0,lz=0,sx=0,sz=0,nl=0,ns=0;c.forEach(([i,j],q)=>{if(L4[q]){lx+=X(i);lz+=Z(j);nl++}else{sx+=X(i);sz+=Z(j);ns++}});const dx0=sx/ns-lx/nl,dz0=sz/ns-lz/nl;
       for(const pr of T[k]){const P2=pr.map(e=>{const[u,w]=E[e],a=c[u],b=c[w];return[(X(a[0])+X(b[0]))/2,(Z(a[1])+Z(b[1]))/2]}),mx=(P2[0][0]+P2[1][0])/2,mz=(P2[0][1]+P2[1][1])/2;
        if(WH.has(Math.floor(mx/20)+','+Math.floor(mz/20)))continue;let nx=P2[1][1]-P2[0][1],nz=P2[0][0]-P2[1][0];const l=Math.hypot(nx,nz)||1;nx/=l;nz/=l;if(nx*dx0+nz*dz0<0){nx=-nx;nz=-nz}
        const a=vk(...P2[0]),b=vk(...P2[1]);for(const v of[a,b]){v.nx+=nx;v.nz+=nz}SG.push([a,b])}}
      if(SG.length){const sand=(C.areas.sand||[]).map(f=>{let a=1e9,b=-1e9,c=1e9,d=-1e9;for(let i=0;i<f.length;i+=2){a=Math.min(a,f[i]);b=Math.max(b,f[i]);c=Math.min(c,f[i+1]);d=Math.max(d,f[i+1])}return[f,a-14,b+14,c-14,d+14]}),inS=(x,z)=>sand.some(([f,a,b,c,d])=>x>a&&x<b&&z>c&&z<d&&ptIn(f,x,z)),P=[],Cl=[],N=[],I=[],ix=new Map();let n=0;
       V.forEach(v=>{const l=Math.hypot(v.nx,v.nz)||1;v.nx/=l;v.nz/=l;const sd2=inS(v.x,v.z)||inS(v.x-v.nx*12,v.z-v.nz*12),run=sd2?16:6,y0=hgt(v.x,v.z)+.47,y1=SEA.msl-2.2,dy=y0-y1;
        const nn=Math.hypot(dy,run+1.5);P.push(v.x-v.nx*1.5,y0,v.z-v.nz*1.5,v.x+v.nx*run,y1,v.z+v.nz*run);for(let q=0;q<2;q++)N.push(v.nx*dy/nn,(run+1.5)/nn,v.nz*dy/nn);
        const cc=sd2?[.74,.64,.49]:[.44,.42,.39];Cl.push(...cc,...cc.map(x=>x*.7));ix.set(v,n);n+=2});
       SG.forEach(([a,b])=>{const i=ix.get(a),j=ix.get(b);I.push(i,j,i+1,j,j+1,i+1)});
       const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(P,3));g.setAttribute('normal',new THREE.Float32BufferAttribute(N,3));g.setAttribute('color',new THREE.Float32BufferAttribute(Cl,3));g.setIndex(I);
       const m=new THREE.Mesh(g,wetM({color:0xffffff,vertexColors:true,side:THREE.DoubleSide}));m.frustumCulled=false;m.userData.noCast=true;scene.add(m)}}}
"""+s[j:]
# ---- the sea a metre lower (mean level -1 m, tide still 0.55 m either way), so the promenade stands well above the water
R("tideObjs:[],rough:/[?&]rough\\b/.test(location.search),tide:null};","tideObjs:[],rough:/[?&]rough\\b/.test(location.search),tide:null,msl:-1};")
R("const tideAt=h=>SEA.tide!=null?SEA.tide:.55*Math.cos((h-9)*Math.PI/6);","const tideAt=h=>SEA.msl+(SEA.tide!=null?SEA.tide:.55*Math.cos((h-9)*Math.PI/6));")
# the sitting wall's sea face goes down further, below the lowest water
R("[-1.15,1.30],[-1.15,-1.6]],Cc=[.50,.80,.60,.98,.62]","[-1.15,1.30],[-1.15,-3.4]],Cc=[.50,.80,.60,.98,.62]")
# spray and the splash over the wall measure the tide from the new mean level
R("const kE=12-5*(tide+.55)/1.1;","const kE=12-5*(tide-SEA.msl+.55)/1.1;")
R("burst(p,x,Math.max(-.25,top),z,","burst(p,x,Math.max(SEA.msl-.25,top),z,")
R("else if(top>.5&&Z>.5&&Math.random()<Math.min(1,(top-.5)*2.5)*(Z-.5)*.9)","else if(top-SEA.msl>.5&&Z>.5&&Math.random()<Math.min(1,(top-SEA.msl-.5)*2.5)*(Z-.5)*.9)")
# the rough rocks off the other shores sit at the water too
R("for(let i=0;i<tet.length/2;i++){o.position.set(tet[2*i],.6,tet[2*i+1]);","for(let i=0;i<tet.length/2;i++){o.position.set(tet[2*i],.6+SEA.msl,tet[2*i+1]);")
open(P,'w').write(s); print('patch_tetra: ok')
