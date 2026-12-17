// Trees, palms and hedges leaf by leaf, with one leaf material (aC alpha: 0 wood, .55 leaf deep inside the crown .. 1 leaf on the outside)
const leafMt=k=>leafMt[k]||(leafMt[k]=new THREE.ShaderMaterial({uniforms:U,side:THREE.DoubleSide,defines:{SHAPE:k},vertexShader:`attribute vec4 aC;uniform float uT;varying vec3 vW,vN,vP;varying vec4 vK;varying vec2 vT;varying float vI;void main(){vec3 q=position;vI=.5;vec4 p=vec4(q,1.);vec3 n=normal;vK=aC;vT=uv;vP=q;
  #ifdef USE_INSTANCING
  p=instanceMatrix*p;n=mat3(instanceMatrix)*n;vI=fract(sin(dot(instanceMatrix[3].xz,vec2(12.99,78.23)))*437.58);
  #endif
  p=modelMatrix*p;float f=dot(p.xyz,vec3(.9,.5,.7)),gs=.6+.4*sin(uT*.35+f*.05);
  #if SHAPE==3
  gs*=.12;
  #endif
  p.xyz+=aC.a*gs*.055*vec3(sin(uT*1.7+f),.4*sin(uT*2.3+f*1.7),cos(uT*1.4+f*1.3));vW=p.xyz;vN=normalize(n);gl_Position=projectionMatrix*viewMatrix*p;}`,
 fragmentShader:`uniform vec3 uSun,uSunCol,uAmb;uniform float uNight,uT;varying vec3 vW,vN,vP;varying vec4 vK;varying vec2 vT;varying float vI;${FOG}${NOISE}${SHF}
 void main(){vec3 d=vK.rgb,N=normalize(vN),V=normalize(cameraPosition-vW),S=normalize(uSun);float lf=step(.5,vK.a),ao=mix(1.,clamp((vK.a-.55)/.45,0.,1.),lf);
 #if SHAPE>0
 if(lf>.5){float l=vT.x,w=abs(vT.y);
  #if SHAPE==2
  float ol=pow(max(sin(l*2.8+.22),0.),.6),s=(l-w*.22)*4.6,q=w*4.6,sc=fract(s)-.5,qc=fract(q)-.5,sd=sign(vT.y),hp=hs(vec2(floor(s)+floor(vP.x*5.),sd+floor(vP.z*5.))),id=hs(vec2(floor(s)+floor(q)*9.,sd*step(0.,sc)+floor(vP.x*3.)));
  ol*=.62+.38*hp;float lfl=1.-length(vec2((abs(sc)-.19)/.185,qc/.45)),px=max(fwidth(l)*9.,fwidth(vT.y)*4.6);
  float fine=max(lfl,max(.030-abs(sc),(.022-w)*9.)),e=max(min(ol-w,mix(fine,.35-abs(sc),smoothstep(.5,1.1,px))),(.022-w)*step(l,.95));
  d*=mix(.78+.46*id,1.,smoothstep(.5,1.1,px));
  #else
  float e=pow(max(sin(l*3.1416),0.),.75)*(1.-.25*l)-w;
  #endif
  if(e<0.)discard;d*=.9+.16*smoothstep(0.,.1,w);}
 #endif
 if(lf<.5)d*=.72+.56*vn(vec2(vW.x*9.+vW.z*9.,vW.y*2.5));
 #if SHAPE==1||SHAPE==2
 if(lf>.5)d*=mix(vec3(.98,1.04,.90),vec3(1.16,1.08,.95),vI)*(.92+.22*vn(vP.xz*1.1+vP.y));
 #endif
 float sh=shF(vW+S*.35),nl=dot(N,S),wr=mix(max(nl,0.),max((nl+.35)/1.35,0.),lf),bk=pow(max(dot(-V,S),0.),3.)*.8+.35*max(0.,-nl);
 vec3 am=mix(uAmb*(.62+.34*N.y),uAmb*(.90+.20*N.y)*mix(.62,1.12,ao),lf);
 vec3 c=d*(am+vec3(.015)+uSunCol*wr*1.35*sh*mix(.55,1.,ao))+lf*bk*(.25+.75*sh)*mix(.5,1.,ao)*uSunCol*d*vec3(1.1,1.12,.5)*.85;
 c+=lf*uSunCol*pow(max(dot(normalize(S+V),N),0.),22.)*.10*sh*ao;c=LIN(c);
 if(lf>.5){c+=d*uAmb*.045*mix(.5,1.,ao)+LIN(d)*vec3(1.,.62,.30)*smoothstep(.2,.9,uNight)*(.04+.13*vn(vW.xz*.09+3.))*mix(.5,1.,ao);c=mix(vec3(dot(c,vec3(.25,.65,.10))),c,.84);}
 gl_FragColor=vec4(c,1.);}`}));
const PLJ={g:null},plantLoad=()=>Promise.all([fetch('assets/real/plants.json').then(r=>r.json()),fetch('assets/real/plants.bin').then(r=>r.arrayBuffer())]).then(x=>{PLJ.g=x});
const hedgeL=[];let leafInit=null,hedgeLOD=()=>{};
{const rng=seed=>()=>{seed|=0;seed=seed+0x6D2B79F5|0;let t=Math.imul(seed^seed>>>15,1|seed);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296};
class Geo {
  constructor() { this.p = []; this.n = []; this.t = []; this.c = []; this.i = []; }
  get empty() { return !this.i.length; }
  vert(p, n, uv, c) { this.p.push(...p); this.n.push(...n); this.t.push(...uv); this.c.push(...c); return this.p.length / 3 - 1; }
  // corners anticlockwise seen from outside; n may be one normal or four
  quad(a, b, c, d, n, uv, col) {
    const N = n[0].length ? n : [n, n, n, n], k = this.vert(a, N[0], uv[0], col); this.vert(b, N[1], uv[1], col); this.vert(c, N[2], uv[2], col); this.vert(d, N[3], uv[3], col);
    this.i.push(k, k + 1, k + 2, k, k + 2, k + 3);
  }
  box(x0, x1, y0, y1, z0, z1, c) {
    const q = this.quad.bind(this);
    q([x0, y0, z1], [x1, y0, z1], [x1, y1, z1], [x0, y1, z1], [0, 0, 1], [[x0, y0], [x1, y0], [x1, y1], [x0, y1]], c);
    q([x1, y0, z0], [x0, y0, z0], [x0, y1, z0], [x1, y1, z0], [0, 0, -1], [[x1, y0], [x0, y0], [x0, y1], [x1, y1]], c);
    q([x1, y0, z1], [x1, y0, z0], [x1, y1, z0], [x1, y1, z1], [1, 0, 0], [[z1, y0], [z0, y0], [z0, y1], [z1, y1]], c);
    q([x0, y0, z0], [x0, y0, z1], [x0, y1, z1], [x0, y1, z0], [-1, 0, 0], [[z0, y0], [z1, y0], [z1, y1], [z0, y1]], c);
    q([x0, y1, z1], [x1, y1, z1], [x1, y1, z0], [x0, y1, z0], [0, 1, 0], [[x0, z1], [x1, z1], [x1, z0], [x0, z0]], c);
    q([x0, y0, z0], [x1, y0, z0], [x1, y0, z1], [x0, y0, z1], [0, -1, 0], [[x0, z0], [x1, z0], [x1, z1], [x0, z1]], c);
  }
  // tube along points [x,y,z,r]
  tube(P, seg, c, cap = true) {
    const base = this.p.length / 3, v = new THREE.Vector3(), a = new THREE.Vector3(), b = new THREE.Vector3(); let len = 0;
    P.forEach((q, i) => {
      const o = P[Math.max(0, i - 1)], e = P[Math.min(P.length - 1, i + 1)]; v.set(e[0] - o[0], e[1] - o[1], e[2] - o[2]).normalize();
      a.set(Math.abs(v.y) > .9 ? 1 : 0, Math.abs(v.y) > .9 ? 0 : 1, 0).cross(v).normalize(); b.crossVectors(v, a); if (i) len += Math.hypot(q[0] - o[0], q[1] - o[1], q[2] - o[2]);
      for (let j = 0; j <= seg; j++) { const t = j / seg * Math.PI * 2, x = Math.cos(t), y = Math.sin(t), n = [a.x * x + b.x * y, a.y * x + b.y * y, a.z * x + b.z * y]; this.vert([q[0] + n[0] * q[3], q[1] + n[1] * q[3], q[2] + n[2] * q[3]], n, [j / seg * Math.max(.3, q[3] * 6.28), len], c); }
    });
    for (let i = 0; i < P.length - 1; i++) for (let j = 0; j < seg; j++) { const k = base + i * (seg + 1) + j, m = k + seg + 1; this.i.push(k, k + 1, m + 1, k, m + 1, m); }
    if (cap) { const e = P[P.length - 1], k = this.vert([e[0], e[1], e[2]], [v.x, v.y, v.z], [0, 0], c), m = base + (P.length - 1) * (seg + 1); for (let j = 0; j < seg; j++) this.i.push(m + j, m + j + 1, k); }
  }
}

const fin=(P,N,C,U2,I)=>{const g=new THREE.BufferGeometry(),n=P.length/3,q=(a,m)=>{const o=new (m===255?Uint8Array:Int8Array)(a.length);for(let i=0;i<a.length;i++)o[i]=Math.round(Math.max(-1,Math.min(1,a[i]))*m);return o};g.setAttribute('position',new THREE.BufferAttribute(P instanceof Float32Array?P:new Float32Array(P),3));
  const n4=new Int8Array(n*4);for(let i=0;i<n;i++)for(let k=0;k<3;k++)n4[4*i+k]=Math.round(Math.max(-1,Math.min(1,N[3*i+k]))*127);g.setAttribute('normal',new THREE.BufferAttribute(n4,4,true));g.setAttribute('aC',new THREE.BufferAttribute(q(C,255),4,true));g.setAttribute('uv',new THREE.BufferAttribute(U2?q(U2,127):new Int8Array(n*2),2,true));g.setIndex(new THREE.BufferAttribute(new Uint32Array(I),1));return g};
const palm = (seed, near) => {
  const r = rng(seed), H = 8.2 + r() * 2.6, lean = .5 + r() * 1.1, T = new Geo(), P = [], N = near ? 12 : 5;
  const top = t => [lean * t * t, H * t, .25 * Math.sin(t * 3 + seed)];
  for (let i = 0; i <= N; i++) { const t = i / N; P.push([...top(t), .125 + .11 * Math.exp(-t * 9) + .012 * Math.sin(i * 2.4)]); } T.tube(P, near ? 12 : 6, [1, 1, 1]);
  const V = [], Nn = [], Cc = [], I = [], cr = top(1), v = new THREE.Vector3(), d = new THREE.Vector3(), sd = new THREE.Vector3(), up = new THREE.Vector3(), q = new THREE.Vector3(), out = new THREE.Vector3();
  const vert = (p, n, c, a) => { V.push(p.x, p.y, p.z); Nn.push(n.x, n.y, n.z); Cc.push(c[0], c[1], c[2], a); return V.length / 3 - 1; };
  const F = near ? 25 : 15;
  for (let f = 0; f < F; f++) {
    const age = f / F, az = f * 2.39996 + r() * .3, dead = age > .955, el = 1.32 - age * 1.75 + (r() - .5) * .18, len = (3.5 + r() * .9) * (dead ? .8 : 1) * (age < .1 ? .75 : 1), n = near ? 42 : 13, hue = r();
    const g = dead ? [.20, .12, .055] : [.050 + .030 * hue + .035 * age, .098 + .040 * hue + .02 * age, .020 + .010 * hue]; v.set(cr[0], cr[1] + .05, cr[2]); let e = el; const st = len / n, rib = []; let pa = -1;
    for (let i = 0; i <= n; i++) {
      const t = i / n; e -= (1.15 + .5 * age) * (.35 + t) / n * (dead ? .6 : 1.25); d.set(Math.cos(az) * Math.cos(e), Math.sin(e), Math.sin(az) * Math.cos(e)); v.addScaledVector(d, st); sd.set(-Math.sin(az), 0, Math.cos(az)); up.crossVectors(sd, d).normalize(); if (up.y < 0 && e > -1.5) up.negate();
      rib.push(v.clone()); const w = .022 * (1 - t * .85) + .003, c = [.16, .17, .06], a0 = vert(q.copy(v).addScaledVector(sd, w), up, c, 1); vert(q.copy(v).addScaledVector(sd, -w), up, c, 1); if (pa >= 0) I.push(pa, pa + 1, a0 + 1, pa, a0 + 1, a0); pa = a0;
      if (t < .08) continue; const L = .88 * Math.sin(Math.PI * Math.min(1, .18 + t * .86)) ** .7 * (near ? 1 : 1.1), bw = (near ? .052 : .12) * (1 - .3 * t);
      for (const z of [-1, 1]) {
        const dr = .30 + .65 * t + .35 * age + r() * .22 + (dead ? .9 : 0), fw = .55 + .5 * t + (r() - .5) * .12; out.copy(sd).multiplyScalar(z * Math.cos(fw)).addScaledVector(d, Math.sin(fw)); const m1 = q.copy(v).addScaledVector(out, L * .5).addScaledVector(up, .10 * L - dr * L * .13).clone(), m2 = q.copy(v).addScaledVector(out, L * .94).clone(); m2.y -= dr * L * .62;
        const s = new THREE.Vector3().copy(d).multiplyScalar(bw), nn = new THREE.Vector3().copy(up).addScaledVector(out, .35).normalize(), k = .8 + r() * .45, cc = g.map(x => x * k), tip = g.map((x, j) => x * k * [1.35, 1.12, .9][j]);
        const a = vert(q.copy(v), nn, cc, .4), b = vert(q.copy(m1).add(s), nn, cc, 1), c1 = vert(q.copy(m1).sub(s), nn, cc, 1), e1 = vert(m2, nn, tip, 1); I.push(a, b, c1, b, e1, c1);
      }
    }
  }
  if (near) for (let i = 0; i < 7; i++) { const a = i * .9, x = cr[0] + Math.cos(a) * .26, z = cr[2] + Math.sin(a) * .26, y = cr[1] - .12 - .1 * (i % 2); T.tube([[x, y + .13, z, .04], [x, y + .06, z, .115], [x, y - .04, z, .125], [x, y - .14, z, .05]], 8, [.75, .8, .3]); }
  // trunk, nuts and leaves in one piece; trunk parts carry alpha 0
  { const n0 = V.length / 3, n1 = T.p.length / 3; for (let i = 0; i < n1; i++) { const nut = T.c[3 * i] < 1; Cc.push(...(nut ? [.16, .17, .05] : [.17, .145, .115]), 0); } return fin([...V, ...T.p], [...Nn, ...T.n], Cc.map((c, i) => i % 4 === 3 ? c : Math.pow(c, 1 / 2.2)), null, [...I, ...T.i.map(i => i + n0)]); }
};

// a metre of clipped hedge: leaves scattered over a rounded box, most facing out, a few stray shoots on top
const hedge = (count, size) => {
  const r = rng(3), P = [], N = [], U = [], C = [], I = [], n = new THREE.Vector3(), a = new THREE.Vector3(), b = new THREE.Vector3(), p = new THREE.Vector3(), o = new THREE.Vector3();
  for (let i = 0; i < count; i++) {
    const top = r() < .42, sd = r() < .5 ? -1 : 1, stray = r() < .05; if (top) p.set((r() - .5) * .74, .66 + r() * .07 + (stray ? r() * .16 : 0), r() - .5); else p.set(sd * (.34 + r() * .06), r() * .7, r() - .5);
    n.set(top ? p.x * 1.2 : sd, top ? 1 : .25, 0).normalize(); o.copy(n).add(a.set(r() - .5, r() - .5, r() - .5).multiplyScalar(1.5)).normalize(); a.set(r() - .5, r() * .6, r() - .5).cross(o).normalize(); b.crossVectors(o, a); const L = (.030 + r() * .024) * size, W = L * .55, k = P.length / 3, y = r(), g = .75 + .5 * r();
    for (const [x, w] of [[0, -1], [1, -1], [1, 1], [0, 1]]) { const q = p.clone().addScaledVector(a, (x * 2 - 1) * L).addScaledVector(b, w * W); P.push(q.x, q.y, q.z); const m = n.clone().lerp(o, .4).normalize(); N.push(m.x, m.y, m.z); U.push(x, w); C.push((.046 + .035 * y) * g, (.088 + .032 * y) * g, .022 * g, 1); } I.push(k, k + 1, k + 2, k, k + 2, k + 3);
  }
return fin(P, N, C.map((c, i) => i % 4 === 3 ? c : Math.pow(c, 1 / 2.2)), U, I);
};

// a lighter tree for further away: one leaf in k, each bigger by s
const thin=(g,k,s)=>{const P=g.attributes.position.array,N=g.attributes.normal.array,C=g.attributes.aC.array,T=g.attributes.uv.array,I=g.index.array,p=[],n=[],c=[],t=[],ix=[],map=new Map();const add=(i,x,y,z)=>{p.push(x,y,z);for(let j=0;j<3;j++)n.push(N[4*i+j]/127);for(let j=0;j<4;j++)c.push(C[4*i+j]/255);t.push(T[2*i]/127,T[2*i+1]/127);return p.length/3-1};let q=0;
  for(let a=0;a<I.length;){const i=I[a];if(C[4*i+3]<128){for(let j=0;j<3;j++){const v=I[a+j];if(!map.has(v))map.set(v,add(v,P[3*v],P[3*v+1],P[3*v+2]));ix.push(map.get(v))}a+=3;continue}
    const vs=[...new Set([I[a],I[a+1],I[a+2],I[a+3],I[a+4],I[a+5]])];if(q++%k===0&&vs.length<=4){let x=0,y=0,z=0;vs.forEach(v=>{x+=P[3*v]/vs.length;y+=P[3*v+1]/vs.length;z+=P[3*v+2]/vs.length});const m=new Map();vs.forEach(v=>m.set(v,add(v,x+(P[3*v]-x)*s,y+(P[3*v+1]-y)*s,z+(P[3*v+2]-z)*s)));for(let j=0;j<6;j++)ix.push(m.get(I[a+j]))}a+=6}
  return fin(p,n,c,t,ix)};
// every leaf card becomes two smaller ones, turned apart, so no single leaf looks large
const split=(g,k)=>{const P=g.attributes.position.array,N=g.attributes.normal.array,C=g.attributes.aC.array,T=g.attributes.uv.array,I=g.index.array,p=[],n=[],c=[],t=[],ix=[],map=new Map(),add=(i,x,y,z)=>{p.push(x,y,z);for(let j=0;j<3;j++)n.push(N[4*i+j]/127);for(let j=0;j<4;j++)c.push(C[4*i+j]/255);t.push(T[2*i]/127,T[2*i+1]/127);return p.length/3-1},v=new THREE.Vector3(),m=new THREE.Vector3(),a=new THREE.Vector3(),b=new THREE.Vector3(),w=new THREE.Vector3();let q=0;
  for(let e=0;e<I.length;){const i=I[e];if(C[4*i+3]<128){for(let j=0;j<3;j++){const o=I[e+j];if(!map.has(o))map.set(o,add(o,P[3*o],P[3*o+1],P[3*o+2]));ix.push(map.get(o))}e+=3;continue}
    const vs=[...new Set([I[e],I[e+1],I[e+2],I[e+3],I[e+4],I[e+5]])];m.set(0,0,0);vs.forEach(o=>m.add(v.set(P[3*o],P[3*o+1],P[3*o+2]).divideScalar(vs.length)));const at=(o,u)=>u.set(P[3*o],P[3*o+1],P[3*o+2]).sub(m);at(vs[0],a);at(vs[1],b);at(vs[2],w);const L=b.clone().sub(a).multiplyScalar(.5),n0=L.clone().cross(w.clone().sub(b)).normalize();
    for(const z of[-1,1]){const an=z*(.45+(q*.618%1)*.5),ti=z*.35,M=new Map();vs.forEach(o=>{at(o,v).multiplyScalar(k).applyAxisAngle(n0,an).applyAxisAngle(L.clone().normalize(),ti).addScaledVector(L,z*.42).addScaledVector(n0,z*L.length()*.18).add(m);M.set(o,add(o,v.x,v.y,v.z))});for(let j=0;j<6;j++)ix.push(M.get(I[e+j]))}q++;e+=6}
  return fin(p,n,c,t,ix)};
const crown=g=>{const P=g.attributes.position.array,N=g.attributes.normal.array,C=g.attributes.aC.array,n=P.length/3,m=[0,0,0],e=[0,0,0];let q=0;
  for(let i=0;i<n;i++)if(C[4*i+3]>128){q++;for(let j=0;j<3;j++)m[j]+=P[3*i+j]}for(let j=0;j<3;j++)m[j]/=q;for(let i=0;i<n;i++)if(C[4*i+3]>128)for(let j=0;j<3;j++)e[j]+=(P[3*i+j]-m[j])**2;for(let j=0;j<3;j++)e[j]=Math.sqrt(e[j]/q)*1.9;
  for(let i=0;i<n;i++)if(C[4*i+3]>128){const d=[0,1,2].map(j=>(P[3*i+j]-m[j])/e[j]),l=Math.hypot(...d)||1,v=d.map((x,j)=>x/l/e[j]),w=Math.hypot(...v)||1,o=v.map((x,j)=>x/w*.62+N[4*i+j]/127*.38),k=Math.hypot(...o)||1;for(let j=0;j<3;j++)N[4*i+j]=Math.round(o[j]/k*127);
    const t=Math.max(0,Math.min(1,(l-.25)/.7))*.7+.3*Math.max(0,Math.min(1,d[1]*.5+.5));C[4*i+3]=Math.round(255*(.56+.44*t))}};
leafInit=()=>{const[J,B]=PLJ.g;for(const[k,nm]of[['rain','Rain'],['broad','Gul']]){const get=e=>{const p=new Float32Array(B.slice(e.p[0],e.p[0]+e.p[1]*4)),n=new Int8Array(B,...e.n),c=new Uint8Array(B,...e.c),u=new Int8Array(B,...e.u),C=new Float32Array(c.length),tn=k==='rain'?[.80,.78,.70]:[.76,.75,.66];for(let i=0;i<c.length;i++)C[i]=c[i]/255*(i%4<3&&c[i|3]>128?tn[i%4]:1);return fin(p,Array.from(n,v=>v/127),C,Array.from(u,v=>v/127),new Uint32Array(B.slice(e.i[0],e.i[0]+e.i[1]*4)))};
    const A=get(J[k]),F=get(J[k+'Far']);A.computeBoundingBox();const b=A.boundingBox,s=9.4/Math.max(b.max.x-b.min.x,b.max.z-b.min.z),cx=0;for(const g of[A,F]){const P=g.attributes.position.array;for(let i=0;i<P.length;i++)P[i]*=s;g.boundingBox=null;crown(g)}const rn=k==='rain';PROPS[nm]=rn?split(A,.66):A;PROPS[nm+'Far']=rn?split(F,.70):F;PROPS[nm+'Mid']=thin(F,2,1.35)}
  PROPS.PalmNear=palm(11,true);PROPS.Palm=palm(11,false);
  const N=hedge(900,1),F=hedge(260,1.75);PROPS.Hedge=N;PROPS.HedgeFar=F};
// leafy blocks over every clipped hedge near the camera
hedgeLOD=()=>{const Z=hedgeLOD,c=cam.position;if(!hedgeL.length||!PROPS.Hedge)return;if(!Z.m){Z.m=[[PROPS.Hedge,220],[PROPS.HedgeFar,700]].map(([g,n])=>{const m=new THREE.InstancedMesh(g,leafMt(3),n);m.frustumCulled=false;m.count=0;m.userData.noCast=true;m.userData.n=n;scene.add(m);return m});Z.x=1e9;Z.o=new THREE.Object3D()}
  if((c.x-Z.x)**2+(c.z-Z.z)**2<9)return;Z.x=c.x;Z.z=c.z;const A=[],o=Z.o;for(const h of hedgeL){const d=(h[0]-c.x)**2+(h[2]-c.z)**2;if(d<130*130)A.push([d,h])}A.sort((a,b)=>a[0]-b[0]);let n=0,f=0;for(const[d,h]of A){const m=d<26*26&&n<220?0:1;if(m&&f>=700)break;o.position.set(h[0],h[1],h[2]);o.rotation.set(0,h[3]+(h[0]*7.3%1>.5?Math.PI:0),0);o.scale.set(h[4]/.74,h[5]/.7,1.03);o.updateMatrix();Z.m[m].setMatrixAt(m?f++:n++,o.matrix)}
  Z.m[0].count=n;Z.m[1].count=f;Z.m.forEach(m=>{m.instanceMatrix.needsUpdate=true})};
}
