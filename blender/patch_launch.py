# marine-drive.html: ready for a crowd. Run last (blender/md.sh does).
# 1. Fewer packets: your state still goes out 10 times a second while anything changes, but while you stand still it goes
#    once a second (others hide a player after 3 s of silence, so 1 s keeps you visible). Cloudflare's free plan counts
#    every incoming packet, so idle players no longer use up the daily allowance.
# 2. WebGL 2 or a clear message: the walls use a texture array, which WebGL 1 can't draw, so a WebGL 1 browser used to start
#    and break. Now it gets the "can't run here" message instead.
# 3. Lost 3D view: when a phone runs low on memory the browser can drop the 3D view and leave a black screen. A message with
#    a Reload button now comes up instead.
import os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P=ROOT+'/marine-drive.html'; s=open(P).read()
def R(a,b,n=1):
    global s
    c=s.count(a)
    if c!=n: raise SystemExit('patch_launch: expected %d, found %d: %r'%(n,c,a[:90]))
    s=s.replace(a,b)

# ---- 1. send once a second while nothing changes (positions within 2 cm count as unchanged)
R("now-sendT>=100){sendT=now;pack();ws.send(buf)}",
  "now-sendT>=100){sendT=now;pack();if(!sameAsLast()||now-lastSent>=1000){lastSent=now;lastB.set(new Uint8Array(buf));ws.send(buf)}}")
R("const recv=b=>{",
  "const lastB=new Uint8Array(SIZE),lastV=new DataView(lastB.buffer);let lastSent=0;\n"
  "  const sameAsLast=()=>{const a=new Uint8Array(buf);for(const o of[4,8,12,36,40,44])if(Math.abs(dv.getFloat32(o,true)-lastV.getFloat32(o,true))>.02)return false;"
  "for(let i=1;i<SIZE;i++)if(!(i>=4&&i<16||i>=36)&&a[i]!==lastB[i])return false;return true};\n"
  "  const recv=b=>{")

# ---- 2. WebGL 2 only
R("gl=cv.getContext('webgl2',o)||cv.getContext('webgl',o);if(!gl)throw Error('no WebGL');",
  "gl=cv.getContext('webgl2',o);if(!gl)throw Error('no WebGL 2');")
R("catch(e){msg.textContent='This browser cannot show 3D. Check that WebGL is turned on, or try another browser.';throw e}",
  "catch(e){msg.textContent='This browser or device cannot run Mumbai at dusk. It needs WebGL 2: try the latest Chrome, Safari or Firefox, and check that hardware acceleration is on.';throw e}\n"
  "cv.addEventListener('webglcontextlost',e=>{e.preventDefault();if(document.getElementById('lost'))return;const d=document.createElement('div');d.id='lost';"
  "d.style.cssText='position:fixed;inset:0;z-index:99;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:18px;padding:24px;text-align:center;background:#2a1c48;color:#fff;font:700 18px/1.35 Mukta,system-ui,sans-serif';"
  "const p=document.createElement('p');p.style.margin='0';p.style.maxWidth='340px';p.textContent='The 3D view stopped, usually because the phone ran low on memory.';"
  "const b=document.createElement('button');b.className='go';b.textContent='Reload';b.onclick=()=>location.reload();d.append(p,b);document.body.append(d)});")

open(P,'w').write(s); print('patch_launch ok',len(s))
