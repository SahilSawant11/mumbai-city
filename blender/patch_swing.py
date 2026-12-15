p='index.html';s=open(p).read()
def R(a,b,c=1):
    global s
    assert s.count(a)==c,(s.count(a),a[:90]);s=s.replace(a,b)
# line of sight for the grapple
R("if(sc>bs){bs=sc;best=new THREE.Vector3(q[n],ty,q[n+1])}","if(sc>bs){let ok=true;for(const f of[.3,.6,.85])if(topAt(p.x+dx*f,p.z+dz*f)>p.y+1.5+(ty-p.y-1.5)*f+.5){ok=false;break}if(ok){bs=sc;best=new THREE.Vector3(q[n],ty,q[n+1])}}")
# attach without snapping, hop off the ground, cooldown after wall contact
R("  if(wantS&&!walk.swing){const dir=","  walk.cd=Math.max(0,(walk.cd||0)-dt);const tie=A=>{const d=A.distanceTo(p);walk.slow=0;return{A,L:d,T:Math.max(8,Math.min(d*.82,A.y-gAt(A.x*.5+p.x*.5,A.z*.5+p.z*.5)-4.5,A.y-gAt(p.x,p.z)-4.5))}};\n  if(wantS&&!walk.swing&&!walk.cd){const dir=")
R("if(A){walk.swing={A,L:A.distanceTo(p)*.92};if(walk.onG){v.y=7;walk.onG=false}}}","if(A){walk.swing=tie(A);if(walk.onG){v.y=8;v.addScaledVector(dir,4);walk.onG=false}}}")
R("if(B&&B.distanceTo(A)>10)walk.swing={A:B,L:B.distanceTo(p)*.9}}}","if(B&&B.distanceTo(A)>10)walk.swing=tie(B)}\n    walk.slow=v.length()<5?(walk.slow||0)+dt:0;if(walk.slow>.35){walk.swing=null;walk.cd=.35;v.y=Math.max(v.y,6);v.addScaledVector(mv,5)}}")
R("walk.swing.L=Math.max(8,walk.swing.L-dt*2);","{const S=walk.swing;S.L=S.L>S.T?Math.max(S.T,S.L-dt*9):Math.max(8,S.L-dt*1.5)}")
# walls: slide along them; run up and over instead of stopping dead
R("  const seaWall=(x,z)=>","""  if(world.hitAt(nx,nz,ny)===2&&world.hitAt(p.x,p.z,ny)!==2){let wx=0,wz=0;for(let q=0;q<12;q++){const c=Math.cos(q*.5236),e=Math.sin(q*.5236);if(world.topAt(nx+c*.9,nz+e*.9)>ny+.45){wx-=c;wz-=e}}
    const wl=Math.hypot(wx,wz);if(wl>.1){wx/=wl;wz/=wl;const into=-(v.x*wx+v.z*wz),sp=v.length();if(into>0){v.x+=wx*into;v.z+=wz*into;
      if(walk.swing||!walk.onG||im>0){if(into>3||walk.climb>0){if(walk.swing)walk.swing=null;walk.cd=.3;if(im>0){v.y=Math.max(v.y,Math.min(15,8+into*.45));walk.climb=.3;walk.onG=false;walk.over=.35}}}}
      nx=p.x+v.x*dt;nz=p.z+v.z*dt;ny=p.y+v.y*dt}}
  else if(walk.over>0){walk.over-=dt;if(im>0&&!(walk.climb>0)){v.addScaledVector(mv,dt*26);}}
  const seaWall=(x,z)=>""")
R("if(hitW&&im>0&&!walk.swing){v.y=Math.max(v.y,7);ny=p.y+7*dt;walk.onG=false;walk.climb=.25}","if(hitW&&im>0&&!walk.swing){v.y=Math.max(v.y,9);ny=p.y+v.y*dt;walk.onG=false;walk.climb=.25;walk.cd=.3;walk.over=.35}")
open(p,'w').write(s)
