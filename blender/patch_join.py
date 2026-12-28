# marine-drive.html: no freeze when another player turns up. Before, their character was built and drawn in the same frame: the
# graphics chip had to prepare new shaders (hair, robe, wings, their outfit) and take in their pictures all at once, which could stop the
# whole game for a second or more on a laptop or phone. Now a new player's character is built hidden; their outfit's body and pictures
# load first, then its shaders are prepared in the background (like the start-up warm-up, blender/patch_smooth.py) and its pictures go
# to the chip a few milliseconds at a time. Only then does the player appear, usually well under a second later. Run last (blender/md.sh does).
import os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P=ROOT+'/marine-drive.html'; s=open(P).read()
def R(a,b,n=1):
    global s
    c=s.count(a)
    if c!=n: raise SystemExit('patch_join: expected %d, found %d: %r'%(n,c,a[:90]))
    s=s.replace(a,b)

# ---- FIT.pre(outfit): load that outfit's body pack and its pictures; resolves once they are in (or after 6 s)
R("return{look,list,get:id=>by.get(id),u,set,dress,wear,wing,glsl}})();",
  "const pre=id=>{const f=pick(id);return pkGeo(f.pack).then(G=>{const T=[];for(const pt of['body','head'])if(G[pt])T.push(pkTex(pt==='body'?f.skin:f.pack,pt+'_c'),pkTex(f.pack,pt+'_n'));if(G.hair)T.push(pkTex(f.pack,'hair_c'));\n"
  "    const t0=performance.now();return new Promise(ok=>{const go=()=>T.every(t=>t.image&&t.version>0)||performance.now()-t0>6000?ok():setTimeout(go,50);go()})})};\n"
  "  return{look,list,get:id=>by.get(id),u,set,dress,wear,wing,glsl,pre}})();")

# ---- prepare one character off to the side: shaders in the background, then pictures in small helpings
R("const tx=o=>{if(ws&&ws.readyState===1)ws.send(JSON.stringify(o))};self.NETTX=tx;",
  "const tx=o=>{if(ws&&ws.readyState===1)ws.send(JSON.stringify(o))};self.NETTX=tx;\n"
  "  // one character at a time, so a second one never borrows a shader the first is still preparing\n"
  "  const later=ms=>new Promise(r=>setTimeout(r,ms));let queue=Promise.resolve();\n"
  "  const ready=async root=>{const gl=ren.getContext(),AU=gl.ACTIVE_UNIFORMS,PX=gl.getExtension('KHR_parallel_shader_compile'),had=new Set(ren.info.programs),mats=new Set(),\n"
  "      lights=scene.children.filter(o=>o.isLight),px=Object.create(scene,{traverseVisible:{value:f=>lights.forEach(f)},traverse:{value:f=>root.traverse(f)}}),\n"
  "      own=Object.prototype.hasOwnProperty.call(gl,'getProgramParameter'),gp=gl.getProgramParameter,chk=ren.debug.checkShaderErrors;\n"
  "    // send the shaders without reading them back (three.js would wait for each), as the start-up warm-up does\n"
  "    ren.debug.checkShaderErrors=false;gl.getProgramParameter=function(p,k){return k===AU?0:gp.call(gl,p,k)};\n"
  "    try{ren.compile(px,cam);root.traverse(o=>{if(o.material&&!Array.isArray(o.material))mats.add(o.material)})}finally{if(own)gl.getProgramParameter=gp;else delete gl.getProgramParameter;ren.debug.checkShaderErrors=chk}\n"
  "    const L=ren.info.programs.filter(p=>!had.has(p)),t0=performance.now();\n"
  "    if(PX)while(performance.now()-t0<1e4&&L.some(p=>!gl.getProgramParameter(p.program,PX.COMPLETION_STATUS_KHR)))await later(30);\n"
  "    for(const p of L){const u=p.getUniforms(),n=new u.constructor(gl,p.program);if(!gl.getProgramParameter(p.program,gl.LINK_STATUS))console.error('shader',p.name,gl.getProgramInfoLog(p.program));u.seq=n.seq;u.map=n.map;await BREATH()}\n"
  "    for(const m of mats){const q=ren.properties.get(m);if(q.currentProgram&&q.uniforms){const u=q.currentProgram.getUniforms();q.uniformsList=u.constructor.seqWithValue(u.seq,q.uniforms)}}\n"
  "    let t=performance.now();for(const m of mats)for(const k in m){const x=m[k];if(x&&x.isTexture&&x.version>0&&x.image&&!x.isDataTexture){ren.initTexture(x);if(performance.now()-t>8){await BREATH();t=performance.now()}}}};")

# ---- a new character waits, hidden, until its outfit is in and its shaders and pictures are ready
R("sc.userData.acts=acts;FIT.dress(mats,p.o,sc,p.w);const av={root,pv,sc,mixer,acts,mats,meshes,hand,tag:t,bub:bb,rope:r};",
  "sc.userData.acts=acts;FIT.dress(mats,p.o,sc,p.w);const av={root,pv,sc,mixer,acts,mats,meshes,hand,tag:t,bub:bb,rope:r,ok:false};\n"
  "    const pk=FIT.pre(p.o).catch(()=>{});queue=queue.then(()=>pk).then(()=>later(0)).then(()=>ready(root)).catch(e=>console.warn('player warm-up',e)).then(()=>{av.ok=true});")
R("if(i>=MAXA||(!p.av&&(lite&&now-lastAv<1500||!(lastAv=now,mkAv(p))))){hide(p);return}",
  "if(i>=MAXA||(!p.av&&(lite&&now-lastAv<1500||!(lastAv=now,mkAv(p))))||!p.av.ok){hide(p);return}")

open(P,'w').write(s); print('patch_join ok',len(s))
