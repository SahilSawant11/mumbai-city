# TEST BUILD ONLY (not for main): ?carcheck shows how many cars vanished or jumped while in view.
import os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P=ROOT+'/marine-drive.html'; s=open(P).read()
a="if(self.DRIVE){DRIVE.idle(dt);DRIVE.draw()}a.needsUpdate=true;carBody.instanceMatrix.needsUpdate"
assert s.count(a)==1
b="""if(/carcheck/.test(location.search)){const Q=self.CARCHK||(self.CARCHK={f:0,vanish:0,seen:0,fr:new THREE.Frustum(),m:new THREE.Matrix4(),sp:new THREE.Sphere(),t0:performance.now(),last:''});Q.f++;
  Q.m.copy(cam.matrixWorld).invert().premultiply(cam.projectionMatrix);Q.fr.setFromProjectionMatrix(Q.m);let nv=0;
  for(const k of cars){const v=k.x!=null&&!k.gone;if(k.cv&&(!v||Math.hypot(k.x-k.cpx,k.z-k.cpz)>25)){Q.vanish++;Q.last=Math.round(k.cpx)+','+Math.round(k.cpz)}
    let iv=false;if(v){const d=Math.hypot(k.x-cam.position.x,k.z-cam.position.z);if(d<250){Q.sp.center.set(k.x,cam.position.y*0+hgt(k.x,k.z)+1,k.z);Q.sp.radius=2.5;iv=Q.fr.intersectsSphere(Q.sp)}k.cpx=k.x;k.cpz=k.z}k.cv=iv;if(iv)nv++}
  Q.seen=nv;if(!Q.el){Q.el=document.createElement('div');Q.el.id='carcheck';Q.el.style.cssText='position:fixed;z-index:2147483647;right:8px;top:8px;padding:6px 9px;font:15px monospace;color:#fff;background:rgba(0,0,0,.75);pointer-events:none;white-space:pre';document.body.append(Q.el)}
  if(Q.f%20===0)Q.el.textContent='CARCHECK '+(window.__ccv||'before fix')+'\\nin view now: '+nv+'\\nvanished in view: '+Q.vanish+'\\nminutes: '+((performance.now()-Q.t0)/6e4).toFixed(1)+'\\nlast at: '+Q.last}
"""
s=s.replace(a,b+a); open(P,'w').write(s); print('patch_carcheck ok')
