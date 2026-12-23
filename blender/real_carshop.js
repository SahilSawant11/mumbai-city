// ---- the store's cars (added by blender/patch_cars.py): what is on the Cars page, the one shown beside you, and driving off in it.
// The shown car is a plain Group from LUX.car, only on your screen; "Drive it" parks a real one in its place through DRIVE and gets you in.
const CARSHOP=[
  {id:'vayu',k:'Vayu',line:'Low, quick sports coupe',free:true,cols:[0xc8141e,0x15161a,0xe9e8e4]},
  {id:'shahi',k:'Shahi',line:'Tall, quiet luxury saloon',free:false,cols:[0x5a1a24,0x15161a,0xe9e8e4]},
  {id:'sahyadri',k:'Sahyadri',line:'Boxy go-anywhere 4x4',free:true,cols:[0x4a5a48,0x15161a,0xe9e8e4]}];
const MD_CARS=(()=>{let mine=null,shown=null,at=null;
  // a spot with room beside you, else in front, clear of walls and of cars already parked; it keeps the same spot while the store is open
  const place=k=>{if(at)return at;const d=LUX.D[k],W=d.W*2+.4,Ln=5.4,h=hero.position,y0=walk.yaw,s=Math.sin(y0),c=Math.cos(y0),P=self.DRIVE&&DRIVE.parked||[];
    const ok=q=>!world.blocked(q.x,q.z)&&!P.some(e=>Math.hypot(e.x-q.x,e.z-q.z)<4)&&[[-.5,-1],[.5,-1],[-.5,1],[.5,1],[-.5,0],[.5,0]].every(e=>{const S=Math.sin(q.a),C=Math.cos(q.a),x=q.x+C*e[0]*W+S*e[1]*Ln/2,z=q.z-S*e[0]*W+C*e[1]*Ln/2;return!world.blocked(x,z)&&(!q.st||world.objTop(x,z)<hgt(x,z)+.9)});
    // up on a roof, or no room here: the nearest clear bit of street, on the left side of the road
    const street=()=>{const A=[];for(const l of world.roads)for(let i=0;i<l.length-2;i+=2){const dx=l[i+2]-l[i],dz=l[i+3]-l[i+1],L=Math.hypot(dx,dz);if(L<1)continue;for(let t=4;t<L;t+=8){const x=l[i]+dx*t/L+dz/L*2.6,z=l[i+1]+dz*t/L-dx/L*2.6,d=Math.hypot(x-h.x,z-h.z);if(d<500)A.push({x,z,a:Math.atan2(dx,dz),r:1,st:1,d})}}return A.sort((p,q)=>p.d-q.d).find(ok)};
    const Q=[[1.2,3.4],[1.2,-3.4],[5.5,0],[-5,0],[5,4],[5,-4],[1.2,6.5],[1.2,-6.5]].map(([f,r])=>({x:h.x+s*f+c*r,z:h.z+c*f-s*r,a:y0,r}));
    at=(h.y-hgt(h.x,h.z)<3.5&&Q.find(ok))||street()||Q[0];at.y=(world.isLand(at.x,at.z)?hgt(at.x,at.z):-3.5)+.58;return at};
  const hide=()=>{if(shown)scene.remove(shown);shown=null;at=null};
  const show=(it,col)=>{if(!world||typeof LUX==='undefined')return null;const q=place(it.k);if(shown)scene.remove(shown);
    const g=shown=LUX.car(it.k,col,vehMat('Car'));g.position.set(q.x,q.y,q.z);g.rotation.y=q.a;g.traverse(o=>{o.frustumCulled=false});scene.add(g);return q};
  // the last one you took from here goes, unless you're in it
  const remove=()=>{const DR=self.DRIVE;if(mine&&DR&&DR.car!==mine){const i=DR.parked.indexOf(mine);if(i>=0)DR.parked.splice(i,1)}mine=null};
  const drive=(it,col)=>{const DR=self.DRIVE;if(!DR||!DR.park)return null;remove();const q=place(it.k),c=DR.park(it.k,{x:q.x,z:q.z,a:q.a,col});hide();if(!c)return null;mine=c;DR.enter(c);return c};
  return{catalog:CARSHOP,name:it=>LUX.D[it.k].name,show,hide,drive,mine:()=>mine}})();
window.MD_CARS=MD_CARS;
