# marine-drive.html: real tetrapods. Run after patch_moves.py (blender/md.sh does).
# - The concrete tetrapods along Marine Drive get the real shape: four thick, tapering legs with flat, chamfered ends (not thin
#   six-sided spikes), a darker core where the legs meet, and each one a slightly different grey.
# - They now sit where they do on the real promenade: heaped against the foot of the sea wall, well below the sitting ledge,
#   sloping out and down under the water, so from the ledge you look down onto them with a strip of wall showing between. Below the tide
#   line they are wet and dark with a green tinge; the wall's sea face stains the same way towards the bottom.
# - Cost: near chunks (about 100 m of wall each) use a 10-sided version, far ones a 6-sided one (THREE.LOD picks), so far fewer
#   triangles than before overall. One shared geometry per version. The pile is denser than before (4 per wall segment per row, 3 on phones), and phones (LITE) drop the outer row, which is under water.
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
      M0=wallL({color:0xffffff,vertexColors:true}),ob=M0.onBeforeCompile;
     M0.onBeforeCompile=q=>{ob(q);q.uniforms.uTide=U.uTide;q.fragmentShader=q.fragmentShader.replace('void main() {','uniform float uTide;\nvoid main() {').replace('#include <color_fragment>',`#include <color_fragment>
     {float wt=1.-smoothstep(uTide-.2,uTide+.7,vWs.y),al=wt*smoothstep(uTide-1.4,uTide-.1,vWs.y);diffuseColor.rgb*=mix(vec3(1.),vec3(.46,.47,.43),wt)*mix(vec3(1.),vec3(.9,1.,.88),al*.45);}`)};
     let sd=77;const rr=()=>(sd=(sd*16807)%2147483647)/2147483647,o=new THREE.Object3D(),CH=12,NR=LITE?6:7,NU=LITE?3:4,CK=[];let RS=0;
     for(let c=0;c<n-1;c+=CH){const A=[],mid=WL[Math.min(n-1,c+CH/2)];for(let i=c;i<Math.min(n-1,c+CH);i++){const p=WL[i],b=WL[i+1];for(let u=0;u<NU;u++)for(let r=0;r<NR;r++){const t=(u+rr()*.8+(r%2)*.4)/NU,k=2.0+r*1.6+rr()*.6,x=p.x+(b.x-p.x)*t+p.nx*k,z=p.z+(b.z-p.z)*t+p.nz*k;
        A.push([x,0-r*.19-(r>2?(r-2)*.05:0)+rr()*.15,z,1.0+rr()*.25,r]);if(r<4){const t2=t+.5/NU,x2=p.x+(b.x-p.x)*t2+p.nx*(k-.4),z2=p.z+(b.z-p.z)*t2+p.nz*(k-.4);A.push([x2,-.62-r*.19+rr()*.12,z2,1.0+rr()*.25,9])}RS=Math.max(RS,Math.hypot(x-mid.x,z-mid.z)+2)}}CK.push([mid,A])}
     for(const g of[GN,GF])g.boundingSphere=new THREE.Sphere(new THREE.Vector3(0,-.6,0),RS);
     for(const[mid,A]of CK){const L=new THREE.LOD();L.position.set(mid.x,0,mid.z);const mN=new THREE.InstancedMesh(GN,M0,A.length),mF=new THREE.InstancedMesh(GF,M0,A.length);
      A.forEach(([x,y,z,s2,r],i)=>{o.position.set(x-mid.x,y,z-mid.z);o.rotation.set(rr()*6.3,rr()*6.3,rr()*6.3);o.scale.setScalar(s2);o.updateMatrix();mN.setMatrixAt(i,o.matrix);mF.setMatrixAt(i,o.matrix);
       const g=(.30+rr()*.11)*(.5+.5*Math.min(1,Math.max(0,(y+.9)/1.1))),w=.96+rr()*.08;tmp.setRGB(g*w,g*.985,g*.95/w);mN.setColorAt(i,tmp);mF.setColorAt(i,tmp);if(r<5)solid(x,z,0,.8,.8,y+.7*s2)});
      for(const m of[mN,mF])m.userData.noCast=true;L.addLevel(mN,0);L.addLevel(mF,LITE?90:120);scene.add(L)}}
"""+s[j:]
open(P,'w').write(s); print('patch_tetra: ok')
