# marine-drive.html: a minimap with every player, a big map to drop a marker on, and a pin or edge arrow guiding you to it (blender/real_map.js).
# Run last (blender/md.sh does). Works with or without the comic HUD (blender/patch_hud.py): its colours and fonts are used when present.
# - The city data is kept for the map (self.MAPSRC) until the map has been drawn once, then let go.
# - Losing the mouse lock while the map is open doesn't pause the game; standby waits while the map is open.
# - The older simple minimap from blender/patch_hud.py (#mmap), if there, is switched off: this one replaces it.
import os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P=ROOT+'/marine-drive.html'; s=open(P).read()
def R(a,b,n=1):
    global s
    c=s.count(a)
    if c!=n: raise SystemExit('patch_map: expected %d, found %d: %r'%(n,c,a[:90]))
    s=s.replace(a,b)
# the map's script reaches the game's parts through self.MDMAP (the game's script may be one closed block, see blender/patch_hud.py)
MD="self.MDMAP={get world(){return world},get hero(){return hero},get cam(){return cam},get walk(){return walk},get HERE(){return HERE},get edgeX(){return edgeX},get gAt(){return gAt},get cv(){return cv},get SOCIAL(){return SOCIAL}};"
R('world={WL,ceilAt,','self.MAPSRC=C;'+MD+'world={WL,ceilAt,')
R('if(!document.pointerLockElement&&walk.on&&!walk.pause)pause(true)','if(!document.pointerLockElement&&walk.on&&!walk.pause&&!self.MAPOPEN)pause(true)')
# standby (blender/patch_hud.py) treats an open map as busy
if "busy=!B.classList.contains('walking')||" in s:
    R("busy=!B.classList.contains('walking')||","busy=!B.classList.contains('walking')||B.classList.contains('mapopen')||")
# the older minimap from blender/patch_hud.py stops drawing
OLD="setInterval(()=>{const B=document.body;if(!B.classList.contains('walking')||B.classList.contains('idle')"
if OLD in s:
    R(OLD,"setInterval(()=>{const B=document.body;if(self.MINIMAP||!B.classList.contains('walking')||B.classList.contains('idle')")
CSS=r"""
/* ---- minimap and map marker (blender/patch_map.py) */
#mmap{display:none!important}
#mini{display:none;position:fixed;z-index:5;top:calc(max(14px,env(safe-area-inset-top)) + 52px);right:max(16px,env(safe-area-inset-right));width:156px;height:156px;min-height:0;padding:0;margin:0;
 background:#2b2933;border:3px solid var(--ink,#111014);border-radius:0;box-shadow:3px 3px 0 var(--ink,#111014);cursor:pointer;transition:opacity .6s;touch-action:manipulation;-webkit-tap-highlight-color:transparent}
/* the game styles every canvas as full screen; these two stay inside their boxes */
#mini canvas,#bigmap canvas{position:static;inset:auto;left:auto;top:auto;right:auto;bottom:auto;transform:none}
#mini canvas{display:block;width:100%;height:100%}
#mini kbd{position:absolute;right:-3px;bottom:-3px;min-width:20px;height:20px;padding:1px 4px 0;box-sizing:border-box;font:600 17px/18px var(--fh,Teko,Mukta,system-ui,sans-serif);color:var(--ink,#111014);background:var(--paper,#fff6e0);border:2px solid var(--ink,#111014);border-radius:0;box-shadow:none}
#mini:active{transform:translate(2px,2px);box-shadow:1px 1px 0 var(--ink,#111014)}
.walking #mini{display:block}
body.idle #mini,body.paused #mini,body.mapopen #mini,body.idle #wpin,body.paused #wpin,body.mapopen #wpin{opacity:0!important;pointer-events:none}
@media(pointer:coarse){#mini{width:112px;height:112px;top:calc(max(14px,env(safe-area-inset-top)) + 48px)}}
@media(pointer:coarse) and (max-height:500px){#mini{width:92px;height:92px;top:calc(max(10px,env(safe-area-inset-top)) + 50px)}}
#bigmap{display:none;position:fixed;inset:0;z-index:40;background:rgba(17,16,20,.8);touch-action:none}
body.mapopen #bigmap{display:block}
#bigmap .fr{position:absolute;left:max(14px,env(safe-area-inset-left));right:max(18px,env(safe-area-inset-right));top:max(14px,env(safe-area-inset-top));bottom:max(18px,env(safe-area-inset-bottom));
 border:3px solid var(--ink,#111014);box-shadow:4px 4px 0 var(--ink,#111014);background:#2b2933;overflow:hidden}
#bigmap canvas{display:block;width:100%;height:100%;touch-action:none;cursor:crosshair}
#bigmap .x{position:absolute;top:10px;right:10px;width:44px;height:44px;min-height:0;padding:0;margin:0;background:var(--paper,#fff6e0);border:3px solid var(--ink,#111014);border-radius:0;box-shadow:3px 3px 0 var(--ink,#111014);cursor:pointer}
#bigmap .x i,#bigmap .x i::after{position:absolute;left:8px;top:17px;width:22px;height:4px;background:var(--ink,#111014);transform:rotate(45deg)}
#bigmap .x i::after{content:'';left:0;top:0;transform:rotate(90deg)}
#bigmap .x:active,#bigmap .clr:active{transform:translate(2px,2px);box-shadow:1px 1px 0 var(--ink,#111014)}
#bigmap .cap{position:absolute;left:10px;bottom:10px;display:flex;align-items:center;gap:8px;pointer-events:none}
#bigmap .cap span{padding:5px 12px 1px;font:600 22px/1 var(--fh,Teko,Mukta,system-ui,sans-serif);letter-spacing:.04em;text-transform:uppercase;color:var(--ink,#111014);background:var(--yel,#ffd21f);border:3px solid var(--ink,#111014);box-shadow:3px 3px 0 var(--ink,#111014)}
#bigmap .clr{pointer-events:auto;height:36px;min-height:0;margin:0;padding:3px 12px 0;font:600 20px/1 var(--fh,Teko,Mukta,system-ui,sans-serif);letter-spacing:.04em;text-transform:uppercase;color:var(--ink,#111014);background:var(--paper,#fff6e0);border:3px solid var(--ink,#111014);border-radius:0;box-shadow:3px 3px 0 var(--ink,#111014);cursor:pointer}
#bigmap .clr[hidden]{display:none}
#wpin{position:fixed;left:0;top:0;z-index:2;display:flex;flex-direction:column;align-items:center;gap:1px;pointer-events:none;will-change:transform;transition:opacity .4s}
#wpin[hidden]{display:none}
#wpin b{font:600 19px/1 var(--fh,Teko,Mukta,system-ui,sans-serif);letter-spacing:.05em;color:var(--paper,#fff6e0);text-shadow:2px 2px 0 #111014,-1px -1px 0 #111014,1px -1px 0 #111014,-1px 1px 0 #111014;white-space:nowrap}
#wpin svg{display:block;filter:drop-shadow(2px 2px 0 #111014)}
#wpin .a{display:none}
#wpin.edge{flex-direction:column-reverse}#wpin.edge .p{display:none}#wpin.edge .a{display:block}
#wpop{position:fixed;left:50%;top:32%;z-index:2;transform:translate(-50%,-50%);padding:6px 16px 2px;font:600 28px/1 var(--fh,Teko,Mukta,system-ui,sans-serif);letter-spacing:.05em;text-transform:uppercase;color:var(--ink,#111014);
 background:var(--yel,#ffd21f);border:3px solid var(--ink,#111014);box-shadow:4px 4px 0 var(--ink,#111014);opacity:0;pointer-events:none}
#wpop.on{animation:wpop 1.8s ease-out}
@keyframes wpop{0%{opacity:0;transform:translate(-50%,-50%) scale(.8)}12%{opacity:1;transform:translate(-50%,-50%) scale(1)}75%{opacity:1}100%{opacity:0}}
body.idle #wpop{display:none}
@media(prefers-reduced-motion:reduce){#wpop.on{animation-duration:1.2s}}
"""
R('</style></head>',CSS+'</style></head>')
R('</body>','<script>\n'+open(ROOT+'/blender/real_map.js').read()+'</script>\n</body>')
open(P,'w').write(s); print('patch_map ok',len(s))
