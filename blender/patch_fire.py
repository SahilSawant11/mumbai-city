# marine-drive.html: fireworks (blender/real_fire.js) and the festive lights. Runs after patch_fresh.py (blender/md.sh).
import os,re
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); P=ROOT+'/marine-drive.html'; s=open(P).read()
def R(a,b,n=1):
    global s
    c=s.count(a)
    if c!=n: raise SystemExit('patch_fire: expected %d, found %d: %r'%(n,c,a[:110]))
    s=s.replace(a,b)
R("// ---- Post-processing: HDR scene",open(ROOT+'/blender/real_fire.js').read().replace('//LND',re.search(r'float lnd\(vec2 p\)\{.*?\n',s).group(0).strip())+"// ---- Post-processing: HDR scene")
R("phys(dt);","phys(dt);FW.tick(dt);")
R("const hourNow=()=>","const hourNow=()=>self.FWN?21.5:")
# other players' fireworks
R("else if(m.t==='chat'&&typeof m.text==='string')","else if(m.t==='fire'&&P.has(m.id)&&[m.x,m.y,m.z,m.a].every(Number.isFinite)&&Math.hypot(m.x-hero.position.x,m.z-hero.position.z)<2500)FW.play(m.k,m,m.a);\n      else if(m.t==='chat'&&typeof m.text==='string')")
# strings of coloured bulbs from lamp to lamp along the middle of Marine Drive
R("mkPts(MDlamp,","""{const bp=[],wp=[],CB=[[1,.62,.22],[1,.30,.16],[1,.72,.30],[.95,.22,.55],[1,.62,.22],[.20,.85,.75]].map(q=>new THREE.Color(...q));
    for(let i=1;i<twin.length;i++){const[a,b]=[twin[i-1],twin[i]],d=Math.hypot(b[0]-a[0],b[1]-a[1]);if(d>70||d<8)continue;const n=Math.round(d/1.5);let L=null;for(let k=0;k<=n;k++){const t=k/n,p=[a[0]+(b[0]-a[0])*t,11.4-Math.min(2.6,d*.06)*4*t*(1-t),a[1]+(b[1]-a[1])*t];if(L)wp.push(...L,...p);L=p;if(k&&k<n)bp.push(p[0],p[1]-.12,p[2])}}
    if(bp.length){mkPts(bp,i=>CB[i%CB.length],ptsMat(1.5,0,1.5));const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(wp,3));const w=new THREE.LineSegments(g,new THREE.LineBasicMaterial({color:0x15131a}));w.userData.noCast=true;scene.add(w)}}
   mkPts(MDlamp,""")
# softer steps in the comic shading, so a glow is a glow and not rings
R("c=mix(c,hu*max(lq,.04),.55);","c=mix(c,hu*max(lq,.04),.34);")
R("</style>","""#fwb{position:fixed;z-index:3;right:max(16px,env(safe-area-inset-right));bottom:calc(max(24px,env(safe-area-inset-bottom)) + 92px);min-height:46px;padding:4px 16px 0 10px;display:none;align-items:center;gap:9px;font:600 22px/1 var(--fh);letter-spacing:.04em;color:var(--ink);background:var(--yel);border:3px solid var(--ink);border-radius:0;box-shadow:3px 3px 0 var(--ink);touch-action:manipulation}
#fwb kbd{padding:4px 8px 1px;font:600 18px/1 var(--fh);color:var(--paper);background:var(--ink);border:0;border-radius:0;box-shadow:none}#fwb.off{opacity:.45}
.walking #fwb:not([hidden]){display:flex}body.idle #fwb,body.paused #fwb,body.shop #fwb,body.driving #fwb,body.mapopen #fwb{display:none!important}@media(pointer:coarse){#fwb kbd{display:none}#fwb{padding-left:16px}}
</style>""",s.count("</style>") if s.count("</style>")==1 else 1)
open(P,'w').write(s); print('patch_fire ok',len(s))
