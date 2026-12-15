R0='/Users/sahil/mumbai-city/';s=open(R0+'blender/old/index.before-bandra.html').read()
def R(a,b,c=1):
    global s
    assert s.count(a)==c,(s.count(a),a[:100]);s=s.replace(a,b)
R("   const off=c=>c.sec?","""   // Junctions: where three or more road ends meet, or roads cross. One stream at a time goes through
   {const VN=new Map(),ND=[],JG=new Map();LL.forEach(c=>{for(let i=0;i<c.l.length;i+=2){const k=Math.round(c.l[i]/2)+','+Math.round(c.l[i+1]/2);let A=VN.get(k);if(!A)VN.set(k,A=[]);if(!A.some(q=>q[0]===c))A.push([c,i===0||i===c.l.length-2,c.l[i],c.l[i+1]])}});
    VN.forEach(A=>{if(A.length>2||A.length===2&&!(A[0][1]&&A[1][1]))ND.push({x:A[0][2],z:A[0][3],w:Math.max(...A.map(q=>q[0].l.w||8)),ring:A.some(q=>q[0].l.ring),j:null})});
    const JS=[];ND.forEach(n=>{if(n.j)return;const J={x:0,z:0,r:0,m:[],h:new Map(),q:new Map()},st=[n];n.j=J;while(st.length){const a=st.pop();J.m.push(a);if(J.m.length<10)ND.forEach(b=>{if(!b.j&&b.ring===a.ring&&(b.x-a.x)**2+(b.z-a.z)**2<27*27){b.j=J;st.push(b)}})}J.ring=J.m.some(n=>n.ring);JS.push(J)});
    JS.forEach(J=>{J.m.forEach(n=>{for(let i=Math.floor((n.x-16)/24);i<=Math.floor((n.x+16)/24);i++)for(let j=Math.floor((n.z-16)/24);j<=Math.floor((n.z+16)/24);j++)put(JG,i+','+j,[n,J])})});
    LL.forEach(c=>{c.J=[];let cur=null;for(let a=0;;a+=1.5){const s=Math.min(a,c.len);let i=1;while(i<c.cum.length-1&&c.cum[i]<s)i++;const t=(s-c.cum[i-1])/(c.cum[i]-c.cum[i-1]||1),x=c.l[2*i-2]+(c.l[2*i]-c.l[2*i-2])*t,z=c.l[2*i-1]+(c.l[2*i+1]-c.l[2*i-1])*t;let J=null;for(const[n,q]of JG.get(Math.floor(x/24)+','+Math.floor(z/24))||[])if((n.x-x)**2+(n.z-z)**2<Math.min(14,n.w/2+3.2)**2){J=q;break}
      if(cur&&cur[2]!==J)cur=null;if(J){if(!cur)c.J.push(cur=[s,s,J]);cur[1]=s}if(s>=c.len)break}
      for(let i=c.J.length;--i>0;)if(c.J[i][2]===c.J[i-1][2]&&c.J[i][0]-c.J[i-1][1]<32){c.J[i-1][1]=c.J[i][1];c.J.splice(i,1)}})}
   const off=c=>c.sec?""")
R("if(!free(c,of,dr,at,k))return;for(const o of carPts.userData.NR)","if(!free(c,of,dr,at,k)||c.J&&c.J.some(j=>at>j[0]-7&&at<j[1]+7))return;for(const o of carPts.userData.NR)")
R("k.x=X;k.z=Z;k.w=0;","k.x=X;k.z=Z;k.w=0;k.rx=k.hx=null;k.ex=k.ez=0;")
R("const moveCars=dt=>{if(!carPts)return;","let carF=0,simT=0;\nconst moveCars=dt=>{if(!carPts)return;carF++;simT+=dt;")
R("dx=(bx-ax)/sl*k.dir,dz=(bz-az)/sl*k.dir;\n    const x=ax+(bx-ax)*t+dz*k.off,z=az+(bz-az)*t-dx*k.off,","""dx0=(bx-ax)/sl*k.dir,dz0=(bz-az)/sl*k.dir,rx=ax+(bx-ax)*t+dz0*k.off,rz=az+(bz-az)*t-dx0*k.off;
    // corners and lane changes are steered, not jumped
    if(k.hx==null){k.hx=dx0;k.hz=dz0}if(k.rx!=null){const mv=k.v*k.g*dt,jx=k.rx+dx0*mv-rx,jz=k.rz+dz0*mv-rz,jd=jx*jx+jz*jz;if(jd>400){k.ex=k.ez=0;k.hx=dx0;k.hz=dz0}else if(jd>.04){k.ex=(k.ex||0)+jx;k.ez=(k.ez||0)+jz}}k.rx=rx;k.rz=rz;
    {const q=Math.exp(-dt*k.g*k.v*.22);k.ex=(k.ex||0)*q;k.ez=(k.ez||0)*q;const e=1-Math.exp(-dt*k.g*k.v*.42);k.hx+=(dx0-k.hx)*e;k.hz+=(dz0-k.hz)*e}
    const hn=Math.hypot(k.hx,k.hz)||1,dx=k.hx/hn,dz=k.hz/hn,x=rx+k.ex,z=rz+k.ez,""")
R("k.pu=Math.max(0,(k.pu||0)-dt);","""if(k.c.J&&!k.c.l.ring)for(const[j0,j1,J]of k.c.J){const en=((k.dir>0?j0:j1)-k.s)*k.dir,xt=((k.dir>0?j1:j0)-k.s)*k.dir;if(xt<-hl-1)continue;if(J.ring){if(en<-1||en>hl+5+k.v*k.g*.8||(k.dir>0?j0:k.c.len-j1)<3)continue;const X=x+dx*(en+4),Z=z+dz*(en+4);let w=false;for(const o of NR)if(o!==k&&o.c.l.ring&&o.dx!=null){const a=X-o.x,b=Z-o.z,f=a*o.dx+b*o.dz;if(f>-2-SZ[o.ty][2]/2&&f<7+o.v*o.g*1.1&&Math.abs(a*o.dz-b*o.dx)<5){w=true;break}}
          k.jt=w&&k.g<.2?(k.jt||0)+dt:w?k.jt||0:0;if(w&&(k.jt||0)<8+n%5&&en<hl+2+k.v*k.g*.34){k.stop=true;k.jw=carF}break}
        if(en<=hl+.2){J.h.set(k,carF);J.q.delete(k);continue}if(en>hl+6+k.v*k.g*.8)continue;
        let ok=true;const hit=o=>{if(o===k||o.c===k.c&&o.dir===k.dir)return false;const d=o.hx*k.hx+o.hz*k.hz;return d<.9&&d>-.85};J.h.forEach((f,o)=>{if(f<carF-1)J.h.delete(o);else if(hit(o))ok=false});const me=J.q.get(k)||{t:0};J.q.forEach((q,o)=>{if(q.f<carF-1)J.q.delete(o);else if(q.t>me.t+2.5&&hit(o))ok=false});
        if(!ok&&me.t>5+(n%5)&&!(J.g>simT)){ok=true;J.g=simT+1.6}
        if(ok&&!k.stop){J.h.set(k,carF);J.q.delete(k)}else{me.t+=dt;me.f=carF;J.q.set(k,me);if(!ok&&en<hl+1.6+k.v*k.g*.34){k.stop=true;k.jw=carF}}break}
      k.pu=Math.max(0,(k.pu||0)-dt);""")
R("k.w=k.stop?wt+dt:","k.w=k.jw===carF?0:k.stop?wt+dt:")
# Onward road: any road end or mid-road junction here, best free one; sharper turns only when there is nothing else
i=s.index("   carPts.userData.next=k=>{");j=s.index("carPts.userData.free=free;",i)
s=s[:i]+"""   const VA=new Map();LL.forEach(c=>{for(let i=0;i<c.l.length;i+=2)put(VA,ek(c.l[i],c.l[i+1]),[c,i/2])});
   carPts.userData.next=k=>{const l=k.c.l,n=l.length,e=k.dir>0,x=e?l[n-2]:l[0],z=e?l[n-1]:l[1],hx=x-(e?l[n-4]:l[2]),hz=z-(e?l[n-3]:l[3]),hl=Math.hypot(hx,hz)||1,B=[];
     for(const[c,i]of VA.get(ek(x,z))||[])for(const d of[1,-1]){const m=c.l,j=i+d;if(c===k.c&&!c.l.one&&d===-k.dir||c.l.one&&d<0||j<0||j>=m.length/2||c===k.c&&d===k.dir&&i>0&&i<m.length/2-1)continue;const ux=m[2*j]-m[2*i],uz=m[2*j+1]-m[2*i+1],dt=(ux*hx+uz*hz)/(hl*(Math.hypot(ux,uz)||1));if(dt>-.75)B.push([dt>.1?dt+Math.random()*.5:dt-1,c,d,c.cum[i]])}
     if(!B.length)return 0;B.sort((a,b)=>b[0]-a[0]);for(const[,c,d,at]of B){const o1=off(c),of=c.l.one&&k.off?Math.abs(o1)*Math.sign(k.off):o1,a=Math.max(.01,Math.min(c.len-.01,at+d*.01));if(free(c,of,d,a,k)){hop(k,c,d,a);k.off=of;return 1}}return 2};
   // Nowhere left to drive: carry on somewhere out of sight
   carPts.userData.away=k=>{for(let t=0;t<30;t++){const c=carLines[Math.random()*carLines.length|0],at=Math.random()*c.len,x=c.l[0]-cam.position.x,z=c.l[1]-cam.position.z,d=c.l.one||Math.random()<.5?1:-1,of=off(c);if(x*x+z*z<(420+c.len)**2||!free(c,of,d,at,k))continue;hop(k,c,d,at);k.off=of;k.rx=k.hx=null;k.ex=k.ez=0;return true}return false};"""+s[j:]
i=s.index("const r=UD.next(k);if(r!==1){");j=s.index("\n",i)
print(s[i:j])
s=s[:i]+"const r=UD.next(k);if(r!==1){k.s=k.dir>0?k.c.len:0;k.g=0;if(r===0){if(n<NL)k.far=true;else UD.away(k)}}}"+s[j:]
R("if(ok&&!k.stop){J.h.set","if(ok&&!J.h.has(k))for(const o of NR){if(o===k||o.dx==null||o.g>.25)continue;const X=o.x-x,Z=o.z-z,f=X*dx+Z*dz;if(f>en&&f<xt+hl*2+SZ[o.ty][2]/2&&Math.abs(X*dz-Z*dx)<1.6&&o.dx*dx+o.dz*dz>.5){ok=false;break}}\n        if(ok&&!k.stop){J.h.set")
# Last resort: a car stuck a long time slips away once nobody is looking at it
R("      k.pu=Math.max(0,(k.pu||0)-dt);","      k.zz=k.g<.1?(k.zz||0)+dt:0;if(k.zz>18&&((x-cx)*cam.matrixWorld.elements[8]+(z-cz)*cam.matrixWorld.elements[10]>0||(x-cx)**2+(z-cz)**2>130*130)){k.zz=0;if(n<NL)k.far=true;else UD.away(k)}\n      k.pu=Math.max(0,(k.pu||0)-dt);")
# Real one-way tags; the side-by-side guess stays only for width and untagged roads
R("g[Math.floor(g.length*.3)]-1.6))}}))}","g[Math.floor(g.length*.3)]-1.6))}}));\n   RW0.forEach(([k,w,w1])=>(C.roads[k]||[]).forEach((l,i)=>{const f=C.ow&&C.ow[k]&&C.ow[k][i];if(f==null)return;if(f&&!l.one)l.w=Math.min(l.w,w1+1);if(!f&&l.one)l.w=Math.max(l.w,7);l.one=!!f}))}")
R("city.json?v=4","city.json?v=5")
R("  const tot=carLines.reduce(","""  // Roundabouts are cut at every road that meets them, so cars can come off
  {const N2=new Map(),kk=(x,z)=>Math.round(x)+','+Math.round(z);['motorway','trunk','primary','secondary','tertiary'].forEach(k=>(C.roads[k]||[]).forEach(l=>{for(let i=0;i<l.length;i+=2){const q=kk(l[i],l[i+1]);let A=N2.get(q);if(!A)N2.set(q,A=new Set());A.add(l)}}));
   for(let i=carLines.length;i--;){const l=carLines[i].l,n=l.length;if(l[0]!==l[n-2]||l[1]!==l[n-1])continue;const cut=[0];for(let j=2;j<n-2;j+=2)if(N2.get(kk(l[j],l[j+1])).size>1)cut.push(j);cut.push(n-2);if(cut.length<3)continue;
     carLines.splice(i,1);for(let j=1;j<cut.length;j++){const m=l.slice(cut[j-1],cut[j]+2),cum=[0];m.one=l.one;m.w=l.w;m.ring=true;for(let q=2;q<m.length;q+=2)cum.push(cum[cum.length-1]+Math.hypot(m[q]-m[q-2],m[q+1]-m[q-1]));carLines.push({l:m,cum,len:cum[cum.length-1]})}}}
  const tot=carLines.reduce(""")
R("const hd=o.dx*dx+o.dz*dz,ad=Math.abs(hd)","const hd=o.dx*dx+o.dz*dz;if(hd<-.6&&lf<15){const la=ex*dz-ez*dx,q=S[0]/2+SZ[o.ty][0]/2+.35-Math.abs(la);if(q>0){const u=(la>.4?-1:1)*Math.min(1,q)*dt*5*(.3+k.g);k.ex+=dz*u;k.ez-=dx*u}}const ad=Math.abs(hd)")
# Phone controls
R(".walking.flying #alt{bottom:auto;top:96px}}",".walking.flying #alt{bottom:auto;top:96px}.walking.flying #down{display:block}#ask{bottom:232px}#ask kbd{display:none}#ask{padding:0 20px}body{-webkit-user-select:none;user-select:none;-webkit-touch-callout:none}}\n@media(pointer:coarse) and (max-height:500px){#ask{bottom:28px}.walking.flying #alt{top:14px}}")
R("#jump,#swing{display:none;","#jump,#swing,#down{display:none;")
R("#swing{bottom:130px;background:var(--board)}","#swing{bottom:130px;background:var(--board)}#down{right:120px}")
import re
m=re.search(r'<button[^>]*id="jump"[^>]*>[^<]*</button>',s);assert m
s=s.replace(m.group(0),m.group(0)+'<button id="down" type="button">Down</button>')
R("hold($('#jump'),()=>{walk.keys.Space=true},()=>{walk.keys.Space=false});","hold($('#jump'),()=>{walk.keys.Space=true},()=>{walk.keys.Space=false});hold($('#down'),()=>{walk.keys.KeyC=true},()=>{walk.keys.KeyC=false});")
open(R0+'blender/old/index.traffic.html','w').write(s)
