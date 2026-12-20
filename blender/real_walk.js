//@@stroll
  // one person walking (blender/real_walk.js, blender/patch_walk.py). Every few frames they look a few steps ahead and
  // pick a clear line: round stalls, benches, vendors, people standing about and people coming the other way. Then they
  // ease onto it like a spring, so nobody snaps sideways, bumps and shakes. Speed eases in and out too, and the legs
  // move with the speed they really walk at, so feet don't slide.
  const lane=(g,s0,o,L)=>{for(let d=.7;d<=L;d+=.75){at(s0+g.dir*d,o);if(objTop(P.x,P.z,.24)>.75)return false}return true};
  const stroll=(a,g,dt,vt)=>{
    if(a.Wf==null){if(!(a.fy>-1e9))a.fy=a.yaw;a.Wf=.9+R()*.2;a.Wl=0;a.Ws=0;a.Wt=0;a.Wc=[];a.Wsl=1;a.Wq=0}
    at(a.s,a.o);const w=P.w||3,lo=-w+.35,hi=w-.2;a.n=(a.n||0)+1;a.Wt-=dt;
    if(a.n%3===a.k%3||a.Wo==null){
      let tg=Math.max(lo,Math.min(hi,g.o+a.off)),slow=1;const L=1.7+a.v*1.3,Q=[];a.Wc.length=0;
      for(const b of near){if(b===a||b.g===g)continue;const ds=(b.s-a.s)*g.dir,dz=b.o-a.o;
        if(Math.abs(ds)<.9&&Math.abs(dz)<.9)a.Wc.push(b);
        if(ds<-.3||ds>L+3)continue;const mv=b.v>.2,opp=mv&&b.g&&b.g.dir!==g.dir;
        if(ds>L&&!(opp&&ds/(a.v+b.v+.01)<2.4))continue;if(Math.abs(b.o-tg)>2&&Math.abs(dz)>1.4)continue;Q.push([ds,b,opp,mv])}
      if(walk.on&&hp.y<3){const ds=(hS-a.s)*g.dir,hv=Math.hypot(walk.v.x,walk.v.z);if(ds>-1-hv*.12&&ds<2.6+hv*.5){Q.push([Math.max(0,ds),{o:hO,v:hv,me:1},hv>.3,hv>.3]);if(a.lt<0&&Math.abs(hO-a.o)<1&&R()<.5)a.lt=1.5;if(hv>7&&ds<4)a.st2=1.6}}
      // the line they'd like, unless it runs into somebody (or cuts across somebody beside them) or something solid; then
      // the nearest clear one, keeping to the side already chosen so they don't swing back and forth
      const rad=(b,opp,mv)=>b.me?1.15:opp?.8:mv?.7:.78;
      const okP=o=>{for(const[ds,b,opp,mv]of Q){if(Math.abs(o-b.o)<rad(b,opp,mv))return false;if(Math.abs(ds)<.7&&(b.o-a.o)*(b.o-o)<0)return false}return true};
      const own=okP(tg)&&lane(g,a.s,tg,L),keep=a.Wo!=null&&Math.abs(a.Wo-tg)>.05&&okP(a.Wo)&&lane(g,a.s,a.Wo,L);a.Wr=own?(a.Wr||0)+dt*3:0;
      if(keep&&(!own||a.Wr<.8))tg=a.Wo;
      else if(!own){const pf=(a.Wt>0&&a.Ws)||Math.sign(a.o-tg)||(R()<.5?1:-1);let got=null;
        for(let k=1;k<=12&&got==null;k++)for(const sd of[pf,-pf]){const o=tg+sd*k*.25;if(o<lo||o>hi||!okP(o)||!lane(g,a.s,o,L))continue;got=o;if(a.Ws!==sd||a.Wt<=0){a.Ws=sd;a.Wt=1.4}break}
        if(got!=null)tg=got;else{tg=Math.max(lo,Math.min(hi,a.o));slow=.12;for(const[ds,b,opp,mv]of Q)if(Math.abs(tg-b.o)<rad(b,opp,mv)&&mv&&!opp&&ds>.4){slow=Math.max(.12,Math.min(1,b.v/(a.v+.01)));break}}}
      // stuck a while with nowhere to go: a walker on their own turns round
      a.Wq=slow<.2&&a.v<.2?a.Wq+dt*3:0;if(a.Wq>3&&g.A.length===1&&g.role==='walk'){g.dir*=-1;a.Wq=0;a.Wt=0}
      a.Wo=tg;a.Wsl=slow}
    // ease sideways like a spring (no overshoot), and forward speed eases in and out
    a.Wl+=((a.Wo-a.o)*4.5-a.Wl*4.2)*Math.min(dt,.05);const lm=vt>2?1.3:a.Wsl<.5||a.Wc.length?.9:.6;a.Wl=Math.max(-lm,Math.min(lm,a.Wl));
    let v=vt*a.Wf*a.Wsl*(1-.3*Math.min(1,Math.abs(a.Wl)));if(a.st2>0){a.st2-=dt;v=0}
    // stay level with the others in the group
    if(g.A.length>1&&vt>0){let m=0;for(const b of g.A)m+=b.s-b.sb*g.dir;m/=g.A.length;v+=Math.max(-.35,Math.min(.35,((m+a.sb*g.dir)-a.s)*g.dir*.8))}
    v=Math.max(0,v);a.v+=(v-a.v)*Math.min(1,dt*(v<a.v?3.2:1.7));
    const s0=a.s,o0=a.o;a.s+=a.v*g.dir*dt;a.o+=a.Wl*dt;
    // a little personal space with anyone very close
    for(const b of a.Wc){const ds=a.s-b.s,dz=a.o-b.o,d=Math.hypot(ds,dz);if(d<.55){const k=(.55-d)*Math.min(1,dt*3)/(d||.01);a.s+=(d?ds:-g.dir*.01)*k;a.o+=(d?dz:.01)*k}}
    // never step into a stall or a bench: slide along it, and plan again next frame
    const bl=(s,o)=>{at(s,o);return objTop(P.x,P.z,.16)>.75};
    if(bl(a.s,a.o)&&!bl(s0,o0)){if(!bl(a.s,o0)){a.o=o0;a.Wl*=.3}else if(!bl(s0,a.o)){a.s=s0;a.v*=.5}else{a.s=s0;a.o=o0;a.v*=.5;a.Wl=0}a.Wo=null}
    a.o=Math.max(-w+.15,Math.min(w,a.o));at(a.s,a.o);a.x=P.x;a.z=P.z;
    const sp=Math.hypot(a.v,a.Wl),mv=sp>.12&&(a.v>.08||vt>0);
    if(mv){if(a.v>.15||Math.abs(a.Wl)>.3)a.fy+=angD(Math.atan2(P.tx*g.dir*a.v+P.lx*a.Wl,P.tz*g.dir*a.v+P.lz*a.Wl),a.fy)*Math.min(1,dt*5);const c=a.v>1.9?CLP.run:a.wk===CLP.run?CLP.walk:a.wk;set(a,c);a.ph+=sp*dt*6.2832/((SP[a.k][a.clip]||1.4)*a.sc)}
    return mv};
//@@buyer
      else if(g.st===3||g.st===4){const a=g.A[0],[x,z]=spot(g.c,g.i);if(g.st===3){
          // walking up to the stall (blender/real_walk.js): round the cart and the vendor behind it by its corners, never
          // through them, turning smoothly, slowing as they arrive
          const t=g.c.t,q=g.c.q,fx=Math.cos(t.a)*q,fz=-Math.sin(t.a)*q,sx=Math.sin(t.a),sz=Math.cos(t.a),wp=(u,v)=>[t.x+fx*u+sx*v,t.z+fz*u+sz*v];
          const pu=(a.x-t.x)*fx+(a.z-t.z)*fz,pv=(a.x-t.x)*sx+(a.z-t.z)*sz,sv=(x-t.x)*sx+(z-t.z)*sz;
          if(g.Wp==null){g.Wp=pu>1.05?(Math.abs(pv-sv)<.35?3:2):Math.abs(pv)>1.4?1:0;g.Wv=Math.abs(pv)>.35?Math.sign(pv):sv>=0?1:-1;a.Wh=a.yaw>-1e9?a.yaw:Math.atan2(x-a.x,z-a.z);g.gt=0;a.want=0;a.Gb=null}
          // then out in front of the counter and straight in to their place, not along the row through the other customers
          const[fx2,fz2]=wp(2.15,sv);if(g.Wp===0&&Math.abs(pv)>1.4)g.Wp=1;if(g.Wp===1&&pu>1.95)g.Wp=2;if(g.Wp===2&&Math.hypot(fx2-a.x,fz2-a.z)<.35)g.Wp=3;
          const[tx,tz]=g.Wp===0?wp(pu<-2.2?-2.2:pu,g.Wv*1.65):g.Wp===1?wp(2.3,g.Wv*1.65):g.Wp===2?[fx2,fz2]:[x,z];
          const dx=x-a.x,dz=z-a.z,d=Math.hypot(dx,dz);
          if(g.Wp===3&&d<.15||(g.gt=(g.gt||0)+dt)>18){g.gt=0;g.st=4;g.t=12+R()*20;a.v=0;g.Wp=null}
          else{const ex=tx-a.x,ez=tz-a.z,hd=Math.atan2(ex,ez);a.Wh+=Math.max(-3.2*dt,Math.min(3.2*dt,angD(hd,a.Wh)));
            const sp=g.Wp===3?Math.min(1.05,d*1.3+.12):1.1;a.v+=(sp-a.v)*Math.min(1,dt*2.5);let ux=Math.sin(a.Wh),uz=Math.cos(a.Wh);
            // make room for anyone right in front
            for(const b of near){if(b===a)continue;const bx=a.x-b.x,bz=a.z-b.z,bd=Math.hypot(bx,bz);if(bd<.6&&bd>.01){ux+=bx/bd*(.6-bd)*1.5;uz+=bz/bd*(.6-bd)*1.5}}
            const ul=Math.hypot(ux,uz)||1;ux/=ul;uz/=ul;let nx=a.x+ux*a.v*dt,nz=a.z+uz*a.v*dt;
            if(objTop(nx,nz,.18)>.75){if(objTop(nx,a.z,.18)<=.75)nz=a.z;else if(objTop(a.x,nz,.18)<=.75)nx=a.x;else{nx=a.x;nz=a.z;a.v*=.5}}
            a.x=nx;a.z=nz;{const q2=inv(a.x,a.z);a.s=q2[0];a.o=q2[1]}a.fy=a.Wh;set(a,CLP.walk);a.ph+=a.v*dt*6.2832/((SP[a.k][1]||1.5)*a.sc)}}
//@@pause
      else if(g.st===2){const a=g.A[0];
        // a walker stops for a bit (blender/real_walk.js): walks over to the sea wall to look out, stops to check the
        // phone, or stops and looks round. They slow down to stop instead of freezing mid-stride.
        if(!g.Wy){const q=R();g.Wy=q<.5?'sea':q<.82?'phone':'look';g.Wo0=g.o;g.Wa=0;if(g.Wy==='sea'){at(a.s,a.o);g.o=(P.w||3)-.5}}
        if(g.Wy==='sea'&&!g.Wa&&Math.abs(a.o-g.o)>.3&&(g.Wn=(g.Wn||0)+dt)<8){g.t+=dt;stroll(a,g,dt,.75);turn(a,dt)}
        else{g.Wa=1;const mv=stroll(a,g,dt,a.Wc&&a.Wc.some(b=>Math.abs(b.x-a.x)<.75&&Math.abs(b.z-a.z)<.75)?.5:0);if(mv){turn(a,dt)}else{a.v=0;at(a.s,a.o);
          if(g.Wy==='sea'){a.fy=Math.atan2(P.lx,P.lz);a.cl=a.cl0||(a.cl0=pick([CLP.look,CLP.look,CLP.idle,CLP.phone]));a.want=0}
          else if(g.Wy==='phone'){a.cl=a.cl0||(a.cl0=pick([CLP.phone,CLP.text,CLP.text]));a.want=0}
          else{a.cl=CLP.idle;a.Gt=(a.Gt||0)-dt;if(a.Gt<0){a.Gt=1.5+R()*2.5;a.want=(R()<.5?-1:1)*(.5+R()*.6)}}
          set(a,a.cl);turn(a,dt,2.4)}}
        if(g.t<0){a.cl0=0;a.want=0;g.st=0;g.t=20+R()*30;g.o=g.Wo0;g.Wy=0;g.Wn=0}}
//@@glance
        if(r==='walk'){const a=g.A[0];
          // a walker on their own glances out to sea now and then, or at somebody passing (blender/real_walk.js)
          a.Gt=(a.Gt==null?3+R()*8:a.Gt)-dt;if(a.Gt<0){if(a.Gb!=null){a.Gb=null;a.want=0;a.Gt=5+R()*10}else{a.Gt=1.2+R()*2.2;let b=0;if(R()<.4)for(const c of near)if(c!==a&&c.v>.2&&Math.abs(c.s-a.s)<4&&Math.abs(c.o-a.o)<2.5){b=c;break}a.Gb=b||0}}
          if(a.Gb!=null){at(a.s,a.o);const y=a.Gb?Math.atan2(a.Gb.x-a.x,a.Gb.z-a.z):Math.atan2(P.lx,P.lz);a.want=Math.max(-1.1,Math.min(1.1,angD(y,a.yaw)))}}
