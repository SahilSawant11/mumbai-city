# marine-drive.html: a GTA-style switch into the game. The first time you press Free roam the camera cuts between a few
# high shots of the city (the Necklace, Wankhede, straight down over Nariman Point) with a white flash at each cut, then
# snaps down in steps onto you on the Air India roof. About 4 seconds; any key, click or tap skips it. Uses the city that is
# already loaded: no new files. Runs last in md.sh.
# The game's own camera keeps running under it: each frame the real camera is saved, the shot is drawn, and the real
# camera is put back once the frame is done, so walking picks up exactly where it would have.
import os
P=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/marine-drive.html'; s=open(P).read()
def R(a,b,n=1):
    global s
    c=s.count(a)
    if c!=n: raise SystemExit('patch_switch: expected %d, found %d: %r'%(n,c,a[:90]))
    s=s.replace(a,b)
SW=r"""const SWT=(()=>{const T=THREE,V=(x,y,z)=>new T.Vector3(x,y,z),sp=V(),sq=new T.Quaternion(),lp=V(),lk=V(),e=t=>t<.5?2*t*t:1-Math.pow(-2*t+2,2)/2;
  let on=false,t0=0,fl=null,last=-1;
  const flash=()=>{if(!fl){fl=document.createElement('div');fl.style.cssText='position:fixed;inset:0;z-index:5;background:#fff;opacity:0;pointer-events:none;transition:opacity .28s ease-out';document.body.append(fl)}
    fl.style.transition='none';fl.style.opacity='.85';requestAnimationFrame(()=>{fl.style.transition='opacity .28s ease-out';fl.style.opacity='0'})};
  const stop=()=>{if(!on)return;on=false;flash();removeEventListener('keydown',stop,true);removeEventListener('pointerdown',stop,true)};
  // shots: [end time s, from cam, to cam, from look, to look]; positions are game metres (+x east, +z south)
  const S=h=>{const p=hero.position,y=p.y;return[
   [1.0,V(-700,460,3700),V(-640,430,3560),V(380,0,2860),V(380,0,2840)],
   [1.9,V(400,280,3700),V(430,250,3640),V(611,20,3439),V(611,20,3439)],
   [2.8,V(p.x+40,y+1100,p.z+30),V(p.x+30,y+1000,p.z+20),V(p.x,y,p.z),V(p.x,y,p.z)],
   [3.3,V(p.x+12,y+420,p.z+8),V(p.x+9,y+300,p.z+6),V(p.x,y,p.z),V(p.x,y,p.z)],
   [3.7,V(p.x+5,y+130,p.z+3),V(p.x+3,y+70,p.z+2),V(p.x,y,p.z),V(p.x,y,p.z)],
   [4.3,null,null,V(p.x,y+1.4,p.z),null]]};
  let sh=null;
  return{get on(){return on},
   go(){if(on||matchMedia('(prefers-reduced-motion:reduce)').matches||/[?&](promo|nointro)/.test(location.search))return;on=true;t0=performance.now();last=-1;sh=null;
     setTimeout(()=>{addEventListener('keydown',stop,true);addEventListener('pointerdown',stop,true)},400)},
   cam(){if(!on)return;if(!sh)sh=S();const t=(performance.now()-t0)/1000;let i=0;while(i<sh.length&&t>sh[i][0])i++;if(i>=sh.length){stop();return}
     const a=i?sh[i-1][0]:0,k=Math.min(1,(t-a)/(sh[i][0]-a)),c=sh[i];if(i!==last){if(last>=0||i===0)flash();last=i}
     sp.copy(cam.position);sq.copy(cam.quaternion);
     if(c[1]){lp.lerpVectors(c[1],c[2],e(k));lk.lerpVectors(c[3],c[4],e(k))}else{const q=sh[i-1];lp.lerp(cam.position,0).copy(q[2]).lerp(sp,e(k));lk.copy(c[3])}
     cam.position.copy(lp);cam.lookAt(lk);cam.updateMatrixWorld();
     queueMicrotask(()=>{cam.position.copy(sp);cam.quaternion.copy(sq);cam.updateMatrixWorld()})}}})();
const enterWalk=()=>{"""
R("const enterWalk=()=>{",SW)
R("if(!walk.started){walk.started=true;const p=SPAWN;","if(!walk.started){walk.started=true;setTimeout(()=>SWT.go(),0);const p=SPAWN;")
R("ren.setRenderTarget(rtS);CELLS.view();ren.render(scene,cam)","SWT.cam();ren.setRenderTarget(rtS);CELLS.view();ren.render(scene,cam)")
open(P,'w').write(s)
print('patch_switch ok',len(s))
