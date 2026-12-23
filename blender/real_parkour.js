// ---- parkour (blender/real_parkour.js, added by blender/patch_parkour.py): the moving part; the poses are in real_moves.js.
// Vault: jog or run into something low (a bench, a railing, a cart: under about 1.25 m) and you vault it, a hand on the top.
// Ledge grab: push into a wall or anything whose top is within reach (about 0.75 to 3.4 m up) and you grab the edge, hang,
// pull up and stand on top; low ones (under 1.6 m) are a quick climb up. Taller walls still climb the old way.
// Wall run: jump while running along a building wall and you run along it for up to about a second; jump again to kick off.
// Landing roll: land from a big drop while moving and you roll out of it, keeping your speed; standing still, a hard landing.
// Other players see all of it: the moves go out with the punches and kicks (real_net.js).
const PK=(()=>{
  let cl=null,wr=null,cd=0,rl=0,du=0;
  const ez=x=>x<=0?0:x>=1?1:x*x*(3-2*x);
  const top=(x,z)=>Math.max(world.topAt(x,z),world.objTop(x,z));
  const busy=()=>walk.fly||walk.drive||walk.ride||walk.boat||walk.swing;
  // grab the edge ahead (dx,dz: into the wall) if its top is within reach; true if a climb starts
  const ledge=(dx,dz)=>{if(cl||busy())return false;const l=Math.hypot(dx,dz);if(l<.01)return false;dx/=l;dz/=l;const p=hero.position;
    let T=-1e9;for(const d of[.5,.75,1])T=Math.max(T,top(p.x+dx*d,p.z+dz*d));const h=T-p.y;if(h<.75||h>3.4)return false;
    // room to stand up there
    if(world.ceilAt(p.x+dx,p.z+dz,T)<T+1.9)return false;
    const low=h<1.6,D=low?.5:.9;cl={t:0,D,low,a:p.clone(),b:new THREE.Vector3(p.x+dx*.95,T,p.z+dz*.95),T,y0:Math.max(p.y,T-1.55)};
    if(wr)end();MOVES.play(low?19:14);walk.yaw=Math.atan2(dx,dz);hero.rotation.y=walk.yaw;walk.v.set(0,0,0);walk.onG=false;return true};
  // the climb, frame by frame: where you are (and no velocity while it lasts)
  const step=(dt,v)=>{const c=cl;c.t+=dt;v.set(0,0,0);const u=Math.min(1,c.t/c.D),{a,b,T}=c,o=new THREE.Vector3();
    if(c.low){const k=ez(u);o.set(a.x+(b.x-a.x)*ez(Math.max(0,(u-.25)/.75)),a.y+(T-a.y)*Math.min(1,k*1.6),a.z+(b.z-a.z)*ez(Math.max(0,(u-.25)/.75)))}
    else if(u<.38){const k=ez(u/.38);o.set(a.x,a.y+(c.y0-a.y)*k,a.z)}
    else if(u<.68){const k=ez((u-.38)/.3);o.set(a.x+(b.x-a.x)*.25*k,c.y0+(T-.35-c.y0)*k,a.z+(b.z-a.z)*.25*k)}
    else{const k=ez((u-.68)/.32),f=.25+.75*k;o.set(a.x+(b.x-a.x)*f,T-.35+.35*Math.min(1,k*2.5),a.z+(b.z-a.z)*f)}
    if(u>=1){cl=null;walk.onG=true;o.copy(b)}return[o.x,o.y,o.z]};
  // vault over something low: up and over, keeping your speed
  const vault=(v,t)=>{if(cl||busy())return;let hs=Math.hypot(v.x,v.z);if(hs<=.1&&du){v.x=Math.sin(walk.yaw);v.z=Math.cos(walk.yaw);hs=1}if(hs>.1&&hs<5.5){v.x*=5.5/hs;v.z*=5.5/hs}v.y=Math.sqrt(40*(Math.max(.3,t)+.25));walk.onG=false;du=0;MOVES.play(13)};
  // a building wall beside you (n: the way to it)
  const wall=(x,y,z,nx,nz)=>[.7,.95,1.2].some(d=>world.topAt(x+nx*d,z+nz*d)>y+1.6);
  const end=()=>{if(!wr)return;wr=null;cd=.3;MOVES.end()};
  // in the air: the wall run. True while it carries you (the page then skips its own gravity)
  const air=(dt,v,im,jp)=>{cd-=dt;if(busy()||cl){if(wr)end();return false}const p=hero.position,hs=Math.hypot(v.x,v.z);
    if(wr){wr.t+=dt;
      // jump: kick off the wall, up and away from it
      if(jp){v.x-=wr.nx*6.5;v.z-=wr.nz*6.5;v.y=8.6;end();cd=.5;return false}
      if(wr.t>1.15||hs<4||im<=0||!wall(p.x,p.y,p.z,wr.nx,wr.nz)){end();return false}
      const ty=2.4-wr.t*5.5;v.y+=(ty-v.y)*Math.min(1,dt*8);if(hs<8.5){v.x*=8.5/hs;v.z*=8.5/hs}return true}
    if(cd>0||hs<5.5||v.y<-5||im<=0)return false;
    const fx=v.x/hs,fz=v.z/hs;for(const s of[1,-1]){const nx=fz*s,nz=-fx*s;if(wall(p.x,p.y,p.z,nx,nz)){wr={t:0,nx,nz};MOVES.play(s>0?15:16);return true}}
    return false};
  // touching down from a fall (v.y still the falling speed)
  const land=v=>{if(wr)end();if(busy()||cl)return;const hs=Math.hypot(v.x,v.z);if(v.y>-11)return;
    if(hs>3.5){if(hs<6.5){v.x*=6.5/hs;v.z*=6.5/hs}rl=performance.now()+680;MOVES.play(17)}else{v.x*=.3;v.z*=.3;MOVES.play(18)}};
  // still rolling (the move is 0.72 s): something low in the way waits until you are up, then you vault it even though it stopped you
  const roll=()=>{const n=performance.now();if(n>=rl)return false;du=rl+300;return true},due=()=>performance.now()<du;
  return{ledge,step,roll,due,vault,air,land,on:()=>!!cl,wall:()=>!!wr,get state(){return{cl,wr}}}})();
