# marine-drive.html: small living details. Run after patch_road.py (blender/md.sh does).
# - Blowing leaves: dry leaves and scraps of paper lie on the promenade near you. They ride the same sea breeze as the palms
#   (same direction, same gusts rolling inland, same strength by the hour), so they lie still in the calm at dawn and skitter
#   inland in the evening gusts, cartwheeling, a scrap of paper now and then lifting into the air, and they pile up against
#   the kerb. Walking through them kicks them about. One instanced draw, 12 triangles each, no textures; new ones only appear
#   out of sight. Fewer on phones (LITE).
# - Art Deco details on the Marine Drive row: each building's name in raised brass letters standing on its entrance canopy
#   (a small built-in stroke font, near version of the building only), and the front balconies get rounded ends.
import os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P=ROOT+'/marine-drive.html'; s=open(P).read()
def R(a,b,n=1):
    global s
    c=s.count(a)
    if c!=n: raise SystemExit('patch_deco: expected %d, found %d: %r'%(n,c,a[:90]))
    s=s.replace(a,b)

# ---- rounded balcony ends: the straight run stops one balcony depth short of each end and a quarter round takes it back to the wall
R("""  const balcony = (t0, t1, y, o, kind) => {
    band(P, t0, t1, y - .12, y + .05, 0, o, trim);
    if (kind === 0) { band(P, t0, t1, y + .05, y + .88, o - .12, o - .01, base); band(P, t0, t1, y + .88, y + .97, o - .17, o + .05, trim); if (near) for (const h of [.28, .48, .68]) band(P, t0 + .05, t1 - .05, y + h, y + h + .06, o - .02, o + .025, accent); }
    else {
      const ic = col('#3c3f3f'); for (const h of near ? [.18, .46, .74, .98] : [.5, .98]) band(M, t0, t1, y + h, y + h + .035, o - .07, o - .03, ic);
      if (near) { const n = Math.round((t1 - t0) / .9); for (let i = 0; i <= n; i++) { const t = t0 + .03 + (t1 - t0 - .06) * i / n; band(M, t - .018, t + .018, y + .05, y + 1, o - .07, o - .03, ic); } }
      else band(M, t0, t1, y + .1, y + .95, o - .07, o - .05, col('#6a6a66'));
    }
    for (const [a, b] of [[t0, t0 + .1], [t1 - .1, t1]]) band(P, a, b, y + .05, y + .92, 0, o - .02, base);
  };""","""  // a quarter round about the wall point tc, from straight out (th 0) to along the wall (th pi/2) on side s, radii o0..o1
  const arcB = (g, tc, s, y0, y1, o0, o1, c, th0 = 0, th1 = Math.PI / 2, S = 4) => {
    const [x, z, nx, nz] = on(tc), tx = nz, tz = -nx, dir = th => { const u = Math.cos(th), v = Math.sin(th) * s; return [nx * u + tx * v, 0, nz * u + tz * v]; }, pt = (th, R, y) => { const d = dir(th); return [x + d[0] * R, y, z + d[2] * R]; };
    for (let i = 0; i < S; i++) {
      let a = th0 + (th1 - th0) * i / S, b = th0 + (th1 - th0) * (i + 1) / S; if (s < 0) [a, b] = [b, a];
      const ua = tc + s * o1 * Math.sin(a), ub = tc + s * o1 * Math.sin(b);
      g.quad(pt(a, o1, y0), pt(b, o1, y0), pt(b, o1, y1), pt(a, o1, y1), [dir(a), dir(b), dir(b), dir(a)], [[ua, y0], [ub, y0], [ub, y1], [ua, y1]], c);
      if (o1 - o0 > .015) {
        g.quad(pt(a, o1, y1), pt(b, o1, y1), pt(b, o0, y1), pt(a, o0, y1), [0, 1, 0], [[ua, o1], [ub, o1], [ub, o0], [ua, o0]], c);
        g.quad(pt(a, o0, y0), pt(b, o0, y0), pt(b, o1, y0), pt(a, o1, y0), [0, -1, 0], [[ua, o0], [ub, o0], [ub, o1], [ua, o1]], c);
      }
    }
  };
  const balcony = (t0, t1, y, o, kind, rd) => {
    const rn = rd && near && t1 - t0 > 2 * o + .5, a0 = rn ? t0 + o : t0, a1 = rn ? t1 - o : t1;
    const B = (g, y0, y1, p0, p1, c) => { band(g, a0, a1, y0, y1, p0, p1, c); if (rn) { arcB(g, a0, -1, y0, y1, p0, p1, c); arcB(g, a1, 1, y0, y1, p0, p1, c); } };
    B(P, y - .12, y + .05, 0, o, trim);
    if (kind === 0) { B(P, y + .05, y + .88, o - .12, o - .01, base); B(P, y + .88, y + .97, o - .17, o + .05, trim); if (near) for (const h of [.28, .48, .68]) B(P, y + h, y + h + .06, o - .02, o + .025, accent); }
    else {
      const ic = col('#3c3f3f'); for (const h of near ? [.18, .46, .74, .98] : [.5, .98]) B(M, y + h, y + h + .035, o - .07, o - .03, ic);
      if (near) { const n = Math.round((a1 - a0) / .9); for (let i = 0; i <= n; i++) { const t = a0 + .03 + (a1 - a0 - .06) * i / n; band(M, t - .018, t + .018, y + .05, y + 1, o - .07, o - .03, ic); }
        if (rn) for (const [tc, sd] of [[a0, -1], [a1, 1]]) for (const th of [.52, 1.05]) arcB(M, tc, sd, y + .05, y + 1, o - .07, o - .03, ic, th - .02, th + .02, 1); }
      else B(M, y + .1, y + .95, o - .07, o - .05, col('#6a6a66'));
    }
    if (!rn) for (const [a, b] of [[t0, t0 + .1], [t1 - .1, t1]]) band(P, a, b, y + .05, y + .92, 0, o - .02, base);
  };""")
# the front bays get the rounded ones; washing hangs on the straight part only
R("balcony(m - bw / 2 - .35, m + bw / 2 + .35, y, 1.05, 1 - kind); if (near && r() < .34) wash(m - bw / 2 - .2, m + bw / 2 + .2, y, 1.05); }",
  "balcony(m - bw / 2 - .35, m + bw / 2 + .35, y, 1.05, 1 - kind, true); if (near && r() < .34) { const e = bw + .7 > 2.6 ? .75 : -.2; wash(m - bw / 2 + e, m + bw / 2 - e, y, 1.05); } }")

# ---- the name on the entrance canopy: brass letters 0.5 m tall standing on its front edge
R("  band(P, t0 - .6, t1 + .6, 3.55, 3.95, 0, 3.4, dk); band(P, t0 - .65, t1 + .65, 3.68, 3.8, 3.35, 3.46, accent);\n",
  """  band(P, t0 - .6, t1 + .6, 3.55, 3.95, 0, 3.4, dk); band(P, t0 - .65, t1 + .65, 3.68, 3.8, 3.35, 3.46, accent);
  if (near) {
    const name = DECO_NAMES[(seed * 5 + 1) % DECO_NAMES.length], brass = col('#c7a35b'), lh = .5, gap = .13, sw = .07, o0 = 3.12, o1 = 3.19, yb = 3.95;
    let lw = .3, wid = 0; for (const ch of name) wid += ch === ' ' ? lw * .9 : (DECO_FONT[ch] ? DECO_FONT[ch][0] : 1) * lw + gap; wid -= gap;
    if (wid > 5.8) { const k = 5.8 / wid; lw *= k; wid = 5.8; }
    const F3 = (t, y, o) => { const [x, z, nx, nz] = on(t); return [x + nx * o, y, z + nz * o]; }, [, , fnx, fnz] = on(mid), TT = [fnz, 0, -fnx];
    // a quad wound so that it faces n (the face is seen from the side n points to)
    const q4 = (a, b, c, d, n) => { const u = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], v = [c[0] - a[0], c[1] - a[1], c[2] - a[2]], x = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]];
      if (x[0] * n[0] + x[1] * n[1] + x[2] * n[2] < 0) M.quad(d, c, b, a, n, [[0, 0], [1, 0], [1, 1], [0, 1]], brass); else M.quad(a, b, c, d, n, [[0, 0], [1, 0], [1, 1], [0, 1]], brass); };
    const stroke = (t0s, y0s, t1s, y1s) => {
      let dt = t1s - t0s, dy = y1s - y0s; const l = Math.hypot(dt, dy) || 1; dt /= l; dy /= l; const pt = -dy * sw / 2, py = dt * sw / 2, et = dt * sw / 2, ey = dy * sw / 2;
      const C = [[t0s - et + pt, y0s - ey + py], [t1s + et + pt, y1s + ey + py], [t1s + et - pt, y1s + ey - py], [t0s - et - pt, y0s - ey - py]], fn = [fnx, 0, fnz];
      q4(...C.map(([t, y]) => F3(t, y, o1)), fn);
      for (let i = 0; i < 4; i++) { const [ta, ya] = C[i], [tb, yb2] = C[(i + 1) % 4], et2 = tb - ta, ey2 = yb2 - ya, ll = Math.hypot(et2, ey2) || 1, nt = -ey2 / ll, ny = et2 / ll;
        q4(F3(ta, ya, o0), F3(tb, yb2, o0), F3(tb, yb2, o1), F3(ta, ya, o1), [TT[0] * nt, ny, TT[2] * nt]); }
    };
    let tc = mid - wid / 2;
    for (const ch of name) {
      if (ch === ' ') { tc += lw * .9; continue; } const g = DECO_FONT[ch]; if (!g) { tc += lw + gap; continue; }
      for (const pl of g[1]) for (let i = 1; i < pl.length; i++) stroke(tc + pl[i - 1][0] * g[0] * lw, yb + sw / 2 + pl[i - 1][1] * (lh - sw), tc + pl[i][0] * g[0] * lw, yb + sw / 2 + pl[i][1] * (lh - sw));
      tc += g[0] * lw + gap;
    }
  }
""")
# names (made up, in the style of the row) and a tall, narrow Art Deco stroke font: [width, polylines in a 0..1 box]
R("const makeBuilding = (","""const DECO_NAMES = ['SAGAR MAHAL', 'SEA BREEZE', 'MARINE VIEW', 'SHANTI NIWAS', 'CHANDRA KIRAN', 'KINARA', 'SURYA MAHAL', 'OCEAN CREST', 'NEELAM', 'PRABHAT', 'ANAND BHAVAN', 'RATNAKAR', 'SUNDER NIVAS', 'JAL DARSHAN'];
const DECO_FONT = (() => { const O = [[.25, 0], [0, .25], [0, .75], [.25, 1], [.75, 1], [1, .75], [1, .25], [.75, 0], [.25, 0]], Pb = [[0, 0], [0, 1], [.8, 1], [1, .85], [1, .6], [.8, .45], [0, .45]];
  return { A: [1, [[[0, 0], [.5, 1], [1, 0]], [[.22, .42], [.78, .42]]]], B: [1, [[[0, 0], [0, 1], [.75, 1], [.92, .86], [.92, .66], [.75, .53], [0, .53]], [[.75, .53], [1, .38], [1, .15], [.85, 0], [0, 0]]]],
    C: [1, [[[1, 1], [.25, 1], [0, .75], [0, .25], [.25, 0], [1, 0]]]], D: [1, [[[0, 0], [0, 1], [.7, 1], [1, .7], [1, .3], [.7, 0], [0, 0]]]],
    E: [.85, [[[1, 1], [0, 1], [0, 0], [1, 0]], [[0, .55], [.75, .55]]]], F: [.85, [[[1, 1], [0, 1], [0, 0]], [[0, .55], [.75, .55]]]],
    G: [1, [[[1, .8], [.8, 1], [.2, 1], [0, .8], [0, .2], [.2, 0], [1, 0], [1, .45], [.55, .45]]]], H: [1, [[[0, 0], [0, 1]], [[1, 0], [1, 1]], [[0, .55], [1, .55]]]],
    I: [.15, [[[.5, 0], [.5, 1]]]], J: [.9, [[[1, 1], [1, .2], [.8, 0], [.2, 0], [0, .2]]]], K: [1, [[[0, 0], [0, 1]], [[1, 1], [0, .42]], [[.32, .6], [1, 0]]]],
    L: [.85, [[[0, 1], [0, 0], [1, 0]]]], M: [1.2, [[[0, 0], [0, 1], [.5, .42], [1, 1], [1, 0]]]], N: [1, [[[0, 0], [0, 1], [1, 0], [1, 1]]]], O: [1, [O]],
    P: [1, [Pb]], Q: [1, [O, [[.6, .25], [1, -.05]]]], R: [1, [Pb, [[.5, .45], [1, 0]]]],
    S: [1, [[[1, 1], [.2, 1], [0, .8], [0, .66], [.2, .52], [.8, .52], [1, .36], [1, .2], [.8, 0], [0, 0]]]], T: [1, [[[0, 1], [1, 1]], [[.5, 1], [.5, 0]]]],
    U: [1, [[[0, 1], [0, .2], [.2, 0], [.8, 0], [1, .2], [1, 1]]]], V: [1, [[[0, 1], [.5, 0], [1, 1]]]], W: [1.3, [[[0, 1], [.2, 0], [.5, .6], [.8, 0], [1, 1]]]],
    X: [1, [[[0, 0], [1, 1]], [[0, 1], [1, 0]]]], Y: [1, [[[0, 1], [.5, .5], [1, 1]], [[.5, .5], [.5, 0]]]], Z: [1, [[[0, 1], [1, 1], [0, 0], [1, 0]]]] };
})();
const makeBuilding = (""")

# ---- blowing leaves and paper on the promenade
R("""      DS.needsUpdate=DY.needsUpdate=true;if(ch){DM.instanceMatrix.needsUpdate=true;if(DM.instanceColor)DM.instanceColor.needsUpdate=true}};
""","""      DS.needsUpdate=DY.needsUpdate=true;if(ch){DM.instanceMatrix.needsUpdate=true;if(DM.instanceColor)DM.instanceColor.needsUpdate=true}};
    // blowing leaves and paper (blender/patch_deco.py): they ride the palms' breeze, gust for gust, and pile up at the kerb
    const NLV=LITE?70:160,LV=[],lvG=new THREE.BufferGeometry();
    {const p=[0,.014,0,0,0,-.5,.34,0,-.2,.34,0,.2,0,0,.5,-.34,0,.2,-.34,0,-.2];lvG.setAttribute('position',new THREE.Float32BufferAttribute(p,3));lvG.setIndex([0,1,2,0,2,3,0,3,4,0,4,5,0,5,6,0,6,1]);lvG.computeVertexNormals()}
    const lvM=new THREE.ShaderMaterial({uniforms:U,side:THREE.DoubleSide,vertexShader:`varying vec3 vW,vN,vC;void main(){vC=vec3(1.);
      #ifdef USE_INSTANCING_COLOR
      vC=instanceColor;
      #endif
      vec4 p=instanceMatrix*vec4(position,1.);vW=p.xyz;vN=mat3(instanceMatrix)*normal;gl_Position=projectionMatrix*viewMatrix*p;}`,
      fragmentShader:`uniform vec3 uSun,uSunCol,uAmb;uniform float uNight;varying vec3 vW,vN,vC;${FOG}${SHF}
      void main(){vec3 N=normalize(vN);if(!gl_FrontFacing)N=-N;vec3 S=normalize(uSun);float sh=shF(vW+vec3(0.,.1,0.));vec3 c=vC*(uAmb*(.8+.3*N.y)+uSunCol*(.15+max(dot(N,S),0.))*1.2*sh);gl_FragColor=vec4(LIN(c),1.);}`});
    const LM=new THREE.InstancedMesh(lvG,lvM,NLV);LM.frustumCulled=false;LM.instanceMatrix.setUsage(THREE.DynamicDrawUsage);LM.userData.noCast=true;scene.add(LM);details.push(LM);
    const LCOL=[[.55,.38,.18],[.62,.47,.22],[.45,.30,.16],[.70,.55,.30],[.52,.25,.12],[.42,.37,.20]],PCOL=[[.86,.84,.78],[.80,.76,.66],[.90,.88,.84]];
    ro.position.set(0,-1e4,0);ro.rotation.set(0,0,0);ro.scale.setScalar(1e-4);ro.updateMatrix();
    for(let k=0;k<NLV;k++){const pa=k%7===0;LV.push({on:false,pa,x:0,z:0,h:0,vx:0,vz:0,vh:0,yw:0,rl:0,pt:0,th:pa?.3+Math.random()*.3:.45+Math.random()*.35,sp:Math.random()<.5?-1:1,ph:Math.random()*6.3,w:pa?.12+Math.random()*.06:.05+Math.random()*.03,l:pa?.14+Math.random()*.06:.07+Math.random()*.05,kb:false});
      LM.setMatrixAt(k,ro.matrix);LM.setColorAt(k,cc.setRGB(...(pa?PCOL:LCOL)[Math.random()*(pa?3:6)|0]))}
    let lvN=[],lvT=0;
    const lvSpot=(d0,d1,hid)=>{const c=hero.position,L2=lvN.length?lvN:sp;if(!L2.length)return null;for(let k=0;k<10;k++){const i=L2[Math.random()*L2.length|0];let u=Math.random()*1.7-.85;if(hid&&Math.random()<.7&&(promP[i+3]*U.uWnd.value.x-promP[i+2]*U.uWnd.value.y)*u>0)u=-u;const x=promP[i]+promP[i+3]*promP[i+4]*u,z=promP[i+1]-promP[i+2]*promP[i+4]*u,d=Math.hypot(x-c.x,z-c.z);
        if(d<d0||d>d1||onRoad(x,z,.25)||(hid&&!lifeOut(x,z,40)))continue;return[x,z]}return null};
    const leafTick=(dt,c,spd)=>{lvT-=dt;if(lvT<0){lvT=1;lvN=sp.filter(i=>Math.hypot(promP[i]-c.x,promP[i+1]-c.z)<60)}
      const W=U.uWnd.value,T=U.uT.value,wx=W.x,wz=W.y,Z=W.z;let ch=false,n=0;
      LV.forEach((e,k)=>{
        if(!e.on||((e.x-c.x)**2+(e.z-c.z)**2>65*65&&lifeOut(e.x,e.z,50))||(e.kb&&Math.random()<dt*.25&&lifeOut(e.x,e.z,20))){const p=lvSpot(rFirst?2:12,rFirst?50:55,!rFirst);
          if(!p){if(e.on){e.on=false;ro.position.set(0,-1e4,0);ro.scale.setScalar(1e-4);ro.rotation.set(0,0,0);ro.updateMatrix();LM.setMatrixAt(k,ro.matrix);ch=true}return}
          e.on=true;e.x=p[0];e.z=p[1];e.h=e.vh=e.vx=e.vz=0;e.yw=Math.random()*6.3;e.rl=Math.random()<.5?0:Math.PI;e.pt=0;e.kb=false;e.mv=true}
        // the same gust the palms feel here, rolling inland
        const w=(e.x*wx+e.z*wz)*.15,g=Z*(.62+.38*Math.sin(T*.75-w)+.18*Math.sin(T*1.9-w*1.7)),dr=Math.max(0,g-e.th)/(1.2-e.th),side=Math.sin(T*1.3+e.ph)*.35*dr,top=(e.pa?2.4:1.6)*dr;
        let tx=(wx-wz*side)*top,tz=(wz+wx*side)*top;
        // walking through them kicks them about
        if(walk.on&&spd>1.2){const dx=e.x-c.x,dz=e.z-c.z;if(dx*dx+dz*dz<.36&&Math.abs(c.y-hgt(e.x,e.z)-.53)<1.2){tx+=walk.v.x*.8+dx*2;tz+=walk.v.z*.8+dz*2;if(e.h<.01)e.vh=.8+Math.random()*.8;e.kb=false}}
        const sv=Math.hypot(e.vx,e.vz),air=e.h>.005;
        if(!air&&dr>.7&&Math.random()<dt*(e.pa?.6:.15))e.vh=.7+Math.random()*(e.pa?1.6:.8);
        if(!e.mv&&top<.01&&!air&&e.vh===0)return;
        const q=Math.min(1,dt*(air?1.2:top>.01?2.5:4));e.vx+=(tx-e.vx)*q;e.vz+=(tz-e.vz)*q;
        if(e.vh!==0||air){e.vh-=(e.pa?2.2:4)*dt;e.vh*=1-Math.min(1,dt*(e.pa?1.5:.6));e.h+=e.vh*dt;if(e.h<=0){e.h=0;e.vh=0}}
        let nx=e.x+e.vx*dt,nz=e.z+e.vz*dt;
        if(onRoad(nx,nz,.1)){nx=e.x;nz=e.z;e.vx=e.vz=0;e.kb=true}
        e.x=nx;e.z=nz;const s2=Math.hypot(e.vx,e.vz);
        if(e.h>0){e.rl+=dt*(3+s2*2)*e.sp;e.pt=Math.sin(T*5+e.ph)*.6;e.yw+=dt*e.sp*1.5}
        else if(s2>.15){if(e.pa){e.yw+=dt*e.sp*s2*.8;e.pt=Math.sin(T*9+e.ph)*.15}else e.rl+=dt*s2*9*e.sp;}
        else{const r0=Math.round(e.rl/Math.PI)*Math.PI;e.rl+=(r0-e.rl)*Math.min(1,dt*6);e.pt*=1-Math.min(1,dt*6)}
        e.mv=s2>.02||air||Math.abs(e.rl-Math.round(e.rl/Math.PI)*Math.PI)>.01||Math.abs(e.pt)>.01;
        ro.position.set(e.x,hgt(e.x,e.z)+.535+e.h+e.w*.5*Math.abs(Math.sin(e.rl)),e.z);ro.rotation.set(e.pt,e.yw,e.rl,'YXZ');ro.scale.set(e.w/.68,1,e.l);ro.updateMatrix();LM.setMatrixAt(k,ro.matrix);ch=true;n++});
      if(ch)LM.instanceMatrix.needsUpdate=true;if(rFirst&&LM.instanceColor)LM.instanceColor.needsUpdate=true};
""")
R("const roadTick=(dt,t,on)=>{KC.visible=KF.visible=DM.visible=on;","const roadTick=(dt,t,on)=>{KC.visible=KF.visible=DM.visible=LM.visible=on;")
R("DOG.forEach(g=>{g.on=false});CW.forEach(w=>{w.s=2})}","DOG.forEach(g=>{g.on=false});CW.forEach(w=>{w.s=2});LV.forEach(e=>{e.on=false})}")
R("dogTick(dt,t,c,h,spd);rFirst=false};","dogTick(dt,t,c,h,spd);leafTick(dt,c,spd);rFirst=false};")

open(P,'w').write(s); print('patch_deco ok',len(s))
