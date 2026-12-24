# marine-drive.html: fireworks (blender/real_fire.js) and keeping people out of the store's picture. Runs after patch_fresh.py (blender/md.sh).
import os,re
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); P=ROOT+'/marine-drive.html'; s=open(P).read()
def R(a,b,n=1):
    global s
    c=s.count(a)
    if c!=n: raise SystemExit('patch_fire: expected %d, found %d: %r'%(n,c,a[:110]))
    s=s.replace(a,b)
R("// ---- Post-processing: HDR scene",open(ROOT+'/blender/real_fire.js').read().replace('//LND',re.search(r'float lnd\(vec2 p\)\{.*?\n',s).group(0).strip())+"// ---- Post-processing: HDR scene")
R("phys(dt);","phys(dt);FW.tick(dt);WINGS.tick(dt);")
R("const hourNow=()=>","const hourNow=()=>self.FWN?21.5:")
# other players' fireworks
R("else if(m.t==='chat'&&typeof m.text==='string')","else if(m.t==='fire'&&P.has(m.id)&&[m.x,m.y,m.z,m.a].every(Number.isFinite)&&Math.hypot(m.x-hero.position.x,m.z-hero.position.z)<2500)FW.play(m.k,m,m.a);\n      else if(m.t==='chat'&&typeof m.text==='string')")
# the store's picture: nobody stands within uHide.z metres of what is shown (0: everyone is drawn)
R("const U={uSun:","const U={uHide:{value:new THREE.Vector3()},uSun:")
R("vT=uv;gl_Position=projectionMatrix*viewMatrix*p;}`,\n fragmentShader:`uniform sampler2D vD;uniform vec3 uSun,uSunCol,uAmb;uniform float uNight,uT,uTn,uTs;","vT=uv;gl_Position=projectionMatrix*viewMatrix*p;if(distance(vW.xz,uHide.xy)<uHide.z)gl_Position=vec4(2.,2.,2.,1.);}`,\n fragmentShader:`uniform sampler2D vD;uniform vec3 uSun,uSunCol,uAmb;uniform float uNight,uT,uTn,uTs;")
R("varying vec3 vW,vN,vC;varying vec2 vT;varying float vH,vS;varying vec4 vQ;void main(){vec3 q,n;","uniform vec3 uHide;varying vec3 vW,vN,vC;varying vec2 vT;varying float vH,vS;varying vec4 vQ;void main(){vec3 q,n;")
R("sun:()=>U.uSun.value}","sun:()=>U.uSun.value,hide:U.uHide.value}")
# softer steps in the comic shading, so a glow is a glow and not rings
R("c=mix(c,hu*max(lq,.04),.55);","c=mix(c,hu*max(lq,.04),.34);")
R("</style>","""#fwb{position:fixed;z-index:3;right:max(16px,env(safe-area-inset-right));bottom:calc(max(24px,env(safe-area-inset-bottom)) + 92px);min-height:46px;padding:4px 16px 0 10px;display:none;align-items:center;gap:9px;font:600 22px/1 var(--fh);letter-spacing:.04em;color:var(--ink);background:var(--yel);border:3px solid var(--ink);border-radius:0;box-shadow:3px 3px 0 var(--ink);touch-action:manipulation}
#fwb kbd{padding:4px 8px 1px;font:600 18px/1 var(--fh);color:var(--paper);background:var(--ink);border:0;border-radius:0;box-shadow:none}#fwb.off{opacity:.45}
.walking #fwb:not([hidden]){display:flex}body.idle #fwb,body.paused #fwb,body.shop #fwb,body.driving #fwb,body.mapopen #fwb{display:none!important}@media(pointer:coarse){#fwb kbd{display:none}#fwb{padding-left:16px}}
</style>""",s.count("</style>") if s.count("</style>")==1 else 1)
open(P,'w').write(s); print('patch_fire ok',len(s))
